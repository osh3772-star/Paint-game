"""Original crew mark (a sea snail with ringed feelers) and the special-gauge badge.
python Tools/UI/icons.py <out folder>   Writes the crew mark, the signs of ultimates and skills, and the special gauge.
The lime parts sit in the hue band that UITeamSwap.shader turns into the team colour."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as blur

K = 4
LIME, LIGHT, DARK = (214, 240, 6), (240, 255, 110), (160, 190, 0)
CREAM, SHADE, INK, RED = (255, 253, 240), (226, 224, 196), (13, 13, 16), (255, 74, 44)


def curve(points, closed=True, n=24):
    """Catmull-Rom through the points."""
    p = np.array(points, float); m = len(p); out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i + j) % m] if closed else p[min(max(i + j, 0), m - 1)] for j in (-1, 0, 1, 2))
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: out.append(p[-1:])
    return np.concatenate(out)


class Pad:
    def __init__(self, w, h):
        self.w, self.h = w * K, h * K
        self.rgb = np.zeros((self.h, self.w, 3)); self.a = np.zeros((self.h, self.w))

    def fill(self, pts):
        im = Image.new("L", (self.w, self.h)); ImageDraw.Draw(im).polygon([(x * K, y * K) for x, y in pts], fill=255)
        return np.asarray(im) > 0

    def disc(self, x, y, rx, ry=None, turn=0):
        ry = ry or rx; t = np.linspace(0, 2 * np.pi, 96, endpoint=False); c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
        return self.fill(np.stack([x + np.cos(t) * rx * c - np.sin(t) * ry * s, y + np.cos(t) * rx * s + np.sin(t) * ry * c], 1))

    def line(self, pts, widths):
        """A stroke with round caps whose width runs through the given values."""
        pts = np.asarray(pts, float); w = np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, len(widths)), widths)
        im = Image.new("L", (self.w, self.h)); d = ImageDraw.Draw(im)
        for i in range(len(pts) - 1):
            for t in np.linspace(0, 1, max(2, int(np.hypot(*(pts[i + 1] - pts[i])) * K / 2))):
                x, y = (pts[i] * (1 - t) + pts[i + 1] * t) * K; r = (w[i] * (1 - t) + w[i + 1] * t) * K / 2
                d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        return np.asarray(im) > 0

    def grow(self, mask, r):
        return edt(~mask) <= r * K

    def shrink(self, mask, r):
        return edt(mask) > r * K

    def paint(self, mask, color, alpha=1.0):
        m = mask.astype(float) * alpha
        a = m + self.a * (1 - m)
        for i in range(3):
            self.rgb[..., i] = np.where(a > 0, (color[i] * m + self.rgb[..., i] * self.a * (1 - m)) / np.maximum(a, 1e-6), 0)
        self.a = a

    def soft(self, field, color):
        self.paint(np.ones_like(field, bool) * 1.0 * field, color)

    def image(self):
        # Average premultiplied so edges stay clean, then bleed colour outward for bilinear sampling.
        pm = self.rgb * self.a[..., None]
        f = lambda x: x.reshape(self.h // K, K, self.w // K, K, -1).mean((1, 3))
        a = f(self.a[..., None])[..., 0]; rgb = f(pm) / np.maximum(a, 1e-4)[..., None]
        near = edt(a < .02, return_distances=False, return_indices=True); rgb = rgb[near[0], near[1]]
        return Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).round().astype(np.uint8), "RGBA")


def snail(pad, ox=0, oy=0, s=1.0):
    """Masks of the mark, facing left, in 300x280 units."""
    P = lambda pts: [(ox + x * s, oy + y * s) for x, y in pts]
    m = {}
    m["shell"] = pad.fill(P(curve([(184, 26), (232, 36), (268, 76), (274, 126), (252, 174), (206, 200), (152, 196), (112, 160), (104, 108), (134, 52)])))
    m["body"] = pad.fill(P(curve([(66, 88), (104, 98), (122, 134), (134, 178), (196, 196), (252, 206), (290, 232), (276, 250), (200, 254), (120, 254), (60, 246), (30, 212), (20, 160), (32, 110)])))
    m["skirt"] = pad.fill(P(curve([(44, 226), (90, 226), (140, 224), (190, 220), (236, 222), (288, 234), (284, 254), (262, 262), (246, 252), (226, 264), (206, 254), (184, 266), (162, 256), (140, 266), (118, 256), (96, 264), (76, 252), (56, 254)])))
    fl = curve([(50, 104), (36, 70), (24, 38)], False); fr = curve([(92, 104), (100, 68), (108, 34)], False)
    m["feelers"] = pad.line(P(fl), [22 * s, 26 * s, 34 * s]) | pad.line(P(fr), [22 * s, 26 * s, 34 * s])
    m["tips"] = pad.disc(*P([(23, 34)])[0], 17 * s) | pad.disc(*P([(109, 30)])[0], 17 * s)
    m["rings"] = pad.line(P([(18, 66), (46, 56)]), [6 * s]) | pad.line(P([(88, 60), (118, 58)]), [6 * s])
    t = np.linspace(0, 1, 90); ang = np.radians(140) + t * np.pi * 3.5; r = 66 * (1 - t) ** .8 + 3
    m["spiral"] = pad.line(P(np.stack([190 + np.cos(ang) * r, 114 + np.sin(ang) * r * .96], 1)), [15 * s, 14 * s, 9 * s])
    m["eyes"] = pad.disc(*P([(42, 158)])[0], 11.5 * s, 17 * s) | pad.disc(*P([(82, 157)])[0], 11.5 * s, 17 * s)
    m["glints"] = pad.disc(*P([(38, 150)])[0], 4.6 * s) | pad.disc(*P([(78, 149)])[0], 4.6 * s)
    m["cheeks"] = pad.disc(*P([(28, 182)])[0], 9 * s, 6 * s) | pad.disc(*P([(112, 182)])[0], 9 * s, 6 * s)
    m["smile"] = pad.line(P(curve([(52, 184), (62, 192), (73, 184)], False)), [6 * s])
    m["all"] = m["shell"] | m["body"] | m["skirt"] | m["feelers"] | m["tips"]
    return m


def crew(out=False):
    p = Pad(300, 280); m = snail(p, 8, 4, .95)
    hull = p.grow(m["all"], 9)
    p.paint(np.roll(hull, (7 * K, 5 * K), (0, 1)), INK)
    p.paint(hull, INK)
    p.paint(m["feelers"], LIME); p.paint(m["rings"] & m["feelers"], INK); p.paint(m["tips"], CREAM)
    p.paint(p.grow(m["feelers"] | m["tips"], 0) & p.grow(m["body"], 5) & ~m["body"], INK)
    p.paint(m["skirt"], CREAM); p.paint(m["skirt"] & ~np.roll(m["skirt"], -7 * K, 0), SHADE)
    p.paint(p.grow(m["body"], 0) , LIME)
    low = m["body"] & ~np.roll(m["body"], (-14 * K, -4 * K), (0, 1)); p.paint(low, DARK)
    p.paint(p.grow(m["skirt"], 5) & ~m["skirt"] & m["body"], INK); p.paint(m["skirt"], CREAM)
    p.paint(p.grow(m["shell"], 8), INK); p.paint(m["shell"], LIME)
    p.paint(m["shell"] & ~np.roll(m["shell"], (-16 * K, -10 * K), (0, 1)), DARK)
    p.paint(p.grow(m["spiral"], 3.2) & m["shell"], INK); p.paint(m["spiral"] & m["shell"], CREAM)
    shine = p.line([(8 + .95 * x, 4 + .95 * y) for x, y in curve([(148, 62), (166, 46), (192, 40)], False)], [7, 11, 6]); p.paint(shine, LIGHT)
    head = p.line([(8 + .95 * x, 4 + .95 * y) for x, y in curve([(34, 138), (40, 118), (54, 106)], False)], [5, 8, 5]); p.paint(head, LIGHT)
    p.paint(m["eyes"], INK); p.paint(m["glints"], (255, 255, 255)); p.paint(m["smile"], INK)
    if out:
        p.rgb = p.rgb * .42 + 10
        a = p.line([(66, 44), (234, 232)], [30]) | p.line([(234, 44), (66, 232)], [30])
        p.paint(p.grow(a, 9), INK); p.paint(a, RED)
        p.paint(p.shrink(a, 9) & ~np.roll(p.shrink(a, 9), (4 * K, 0), (0, 1)), (255, 150, 120))
    return p.image()


def glyph(size=160):
    """White, grey and black menu icon."""
    p = Pad(size, size); m = snail(p, 9, 13, .455)
    hull = p.grow(m["all"], 6)
    p.paint(np.roll(hull, (6 * K, 5 * K), (0, 1)), INK); p.paint(hull, INK)
    p.paint(m["feelers"] | m["tips"], (255, 255, 255))
    p.paint(p.grow(m["body"], 3) & (m["feelers"] | m["tips"]) & ~m["body"], INK)
    p.paint(m["body"] | m["skirt"], (255, 255, 255))
    p.paint(p.grow(m["shell"], 5), INK); p.paint(m["shell"], (255, 255, 255))
    p.paint(m["spiral"] & m["shell"], INK)
    p.paint(m["shell"] & ~np.roll(m["shell"], (-6 * K, -4 * K), (0, 1)), (190, 190, 190))
    p.paint(m["eyes"], INK)
    return p.image()


def shower(pad, x, y, s):
    """The special's own sign: a cloud and three falling drops."""
    cloud = pad.disc(x - 15 * s, y - 6 * s, 13 * s) | pad.disc(x + 1 * s, y - 15 * s, 16 * s) | pad.disc(x + 17 * s, y - 6 * s, 12 * s) | pad.fill([(x - 15 * s, y - 8 * s), (x + 17 * s, y - 8 * s), (x + 17 * s, y + 6 * s), (x - 15 * s, y + 7 * s)])
    drops = np.zeros_like(cloud)
    for dx, dy in ((-14, 16), (1, 23), (16, 16)):
        cx, cy = x + dx * s, y + dy * s
        drops |= pad.disc(cx, cy + 3 * s, 5.4 * s) | pad.fill([(cx - 4.8 * s, cy + 1 * s), (cx, cy - 9 * s), (cx + 4.8 * s, cy + 1 * s)])
    return cloud, drops


def spiral(p, x, y, r, turns, w0, w1, start=0):
    t = np.linspace(0, 1, 90); a = start + t * turns * 2 * np.pi
    return p.line(np.stack([x + np.cos(a) * r * t, y + np.sin(a) * r * t], 1), [w0, w1])


def sign(name):
    """White glyphs with a dark rim: ult_0..7 for the ultimates, sub_0..4 for the thrown skills."""
    p = Pad(128, 128); arc = lambda x, y, r, a, b: np.stack([x + np.cos(np.radians(np.linspace(a, b, 40))) * r, y + np.sin(np.radians(np.linspace(a, b, 40))) * r], 1)
    cut = np.zeros((128 * K, 128 * K), bool); kind, n = name.split("_"); n = int(n)
    if kind == "ult":
        if n == 0: c, d = shower(p, 63, 58, 1.65); m = c | d
        if n == 1:
            m = p.fill(curve([(10, 104), (22, 74), (40, 44), (66, 24), (94, 28), (110, 48), (104, 66), (90, 66), (92, 54), (80, 48), (72, 62), (80, 84), (118, 104)]))
            cut = p.line(curve([(34, 92), (42, 66), (58, 48)], False), [3, 7, 3])
        if n == 2:
            m = p.disc(54, 78, 42, 27) | p.fill(curve([(84, 74), (100, 58), (98, 36), (112, 44), (124, 36), (120, 58), (108, 72), (92, 92)])) | p.line(curve([(52, 54), (50, 38), (36, 28)], False), [7, 7]) | p.line(curve([(52, 54), (54, 38), (68, 28)], False), [7, 7])
            cut = p.disc(32, 74, 5) | p.line(curve([(18, 90), (40, 94), (62, 88)], False), [2, 5, 2])
        if n == 3: m = spiral(p, 64, 64, 48, 2.35, 9, 17)
        if n == 4: m = p.line(arc(64, 92, 48, 180, 360), [11, 11]) | p.line([(10, 98), (118, 98)], [12, 12]) | spiral(p, 64, 76, 23, 1.75, 7, 10, 1.2)
        if n == 5:
            m = p.disc(64, 64, 10)
            for i in range(8): a = np.radians(i * 45 + 22.5); m |= p.line([(64 + np.cos(a) * 21, 64 + np.sin(a) * 21), (64 + np.cos(a) * 50, 64 + np.sin(a) * 50)], [7, 13])
        if n == 6: m = spiral(p, 64, 64, 32, 2.1, 7, 12, .4) | p.line(arc(64, 64, 51, 200, 292), [3, 10]) | p.line(arc(64, 64, 51, 20, 112), [3, 10])
        if n == 7: m = (p.disc(58, 66, 46) & ~p.disc(76, 54, 39)) | p.disc(90, 44, 8) | p.disc(78, 68, 5)
    else:
        if n == 0: m = p.disc(58, 76, 36) | p.line(curve([(78, 46), (86, 30), (102, 22)], False), [12, 8]); cut = p.line(arc(58, 76, 24, 190, 250), [3, 7])
        if n == 1: m = p.disc(96, 44, 21) | p.line(arc(30, 100, 19, 180, 360), [9, 9]) | p.line(curve([(49, 100), (60, 72), (78, 60)], False), [9, 7])
        if n == 2: m = p.fill([(20, 108), (108, 108), (92, 84), (36, 84)]) | p.line([(64, 86), (64, 56)], [22, 20]) | p.disc(64, 42, 25); cut = p.line(arc(64, 42, 15, 185, 250), [3, 6])
        if n == 3: m = p.disc(64, 92, 48, 17) | p.disc(64, 78, 28, 20) | p.line([(64, 46), (64, 26)], [9, 9]) | p.line([(94, 54), (106, 38)], [9, 9]) | p.line([(34, 54), (22, 38)], [9, 9]); cut = p.disc(64, 74, 8)
        if n == 4:
            m, d = shower(p, 64, 62, 1.62)
            for x in (38, 62, 86): m |= p.line([(x + 6, 82), (x - 6, 108)], [9, 9])
    m &= ~cut; rim = p.grow(m, 7)
    p.paint(rim, INK); p.paint(m, (255, 255, 255))
    return p.image()


def badge(src, x, y, r, ready):
    """Repaints only the badge's face; the ring around it is untouched."""
    im = np.asarray(Image.open(src).convert("RGBA")).astype(float); h, w = im.shape[:2]
    p = Pad(w, h); face = p.disc(x, y, r)
    p.paint(face, (17, 17, 20)); p.paint(face & ~p.disc(x, y - 3, r), (34, 34, 40))
    # The sign itself is drawn by the game: every weapon has its own ultimate.
    if ready: p.paint(np.clip(blur(p.disc(x, y, r * .45).astype(float), 7 * K), 0, .6) * face, (150, 190, 0))
    top = np.asarray(p.image()).astype(float); a = top[..., 3:] / 255
    im[..., :3] = im[..., :3] * (1 - a) + top[..., :3] * a
    return im


if __name__ == "__main__":
    out = sys.argv[1]; src = sys.argv[2] if len(sys.argv) > 2 else "Assets/Art/UI/Derived"; os.makedirs(out, exist_ok=True)
    crew().save(out + "/crew.png"); crew(True).save(out + "/crew_out.png"); glyph().save(out + "/icon_crew.png")
    for name in [f"ult_{i}" for i in range(8)] + [f"sub_{i}" for i in range(5)]: sign(name).save(f"{out}/{name}.png")
    save = lambda im, n: Image.fromarray(im.clip(0, 255).round().astype(np.uint8), "RGBA").save(out + "/" + n)
    save(badge(src + "/special_gauge_base.png", 466, 139, 55, False), "special_gauge_base.png")
    save(badge(src + "/special_gauge_ready.png", 461, 131, 60, True), "special_gauge_ready.png")
