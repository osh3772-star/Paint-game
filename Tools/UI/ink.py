"""Original ink wave, award medals and small HUD marks. python Tools/UI/ink.py <out folder>"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as blur, gaussian_filter1d
from icons import Pad, K, INK, LIME, CREAM, curve, shower, snail

WHITE = (255, 255, 255)


def wave(w=1600, h=200, seed=7):
    """White ink edge that tiles sideways: solid below, round crests and loose drops above."""
    k = 3; W, H = w * k, h * k; rng = np.random.default_rng(seed)
    x = np.arange(W) / W * 2 * np.pi
    line = np.full(W, .50)
    for n, a, p in ((2, .07, .4), (3, .06, 2.1), (5, .05, 4.0), (7, .03, 1.2)): line -= a * np.sin(n * x + p)
    yy = np.arange(H)[:, None] / H
    field = (yy > line[None]).astype(float)
    im = Image.new("L", (W * 3, H)); d = ImageDraw.Draw(im)
    spots = []
    for i in range(13):
        cx = (i + rng.uniform(.15, .85)) / 13 * W; r = rng.uniform(.10, .20) * H; cy = line[int(cx) % W] * H - r * rng.uniform(.05, .75)
        spots.append((cx, cy, r * 1.3, r))
        if i % 2 == 0: spots.append((cx + rng.uniform(-1, 1) * r, cy - r * rng.uniform(.6, 1.0), r * .5, r * .62))
    for s in range(3):
        for cx, cy, rx, ry in spots: d.ellipse((cx + s * W - rx, cy - ry, cx + s * W + rx, cy + ry), fill=255)
    field = np.maximum(field, np.asarray(im)[:, W:2 * W] / 255)
    soft = gaussian_filter1d(gaussian_filter1d(field, 8.5 * k, axis=1, mode="wrap"), 8.5 * k, axis=0, mode="nearest")
    solid = soft > .5
    im = Image.new("L", (W * 3, H)); d = ImageDraw.Draw(im)
    for i in range(8):
        cx = (i + rng.uniform(.2, .8)) / 8 * W; r = rng.uniform(.022, .055) * H
        top = np.argmax(solid[:, int(cx) % W]); cy = top - r * rng.uniform(1.9, 3.2)
        if cy < r * 1.3: continue
        for s in range(3): d.ellipse((cx + s * W - r, cy - r * 1.18, cx + s * W + r, cy + r), fill=255)
    a = np.maximum(solid, np.asarray(im)[:, W:2 * W] > 0).astype(float)
    a = a.reshape(h, k, w, k).mean((1, 3))
    out = np.full((h, w, 4), 255.); out[..., 3] = a * 255
    return Image.fromarray(out.round().astype(np.uint8), "RGBA")


def splat(w=1340, h=1140, seed=int(os.environ.get("SEED", 8))):
    """White ink splat: a round body, arms that swell at the tip, thrown drops. Smooth at any size."""
    k = 2; W, H = w * k, h * k; rng = np.random.default_rng(seed)
    im = Image.new("L", (W, H)); d = ImageDraw.Draw(im)
    cx, cy, R = W * .5, H * .5, H * .185
    def dot(x, y, r): d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    dot(cx, cy, R); dot(cx - R * .45, cy + R * .3, R * .72); dot(cx + R * .5, cy - R * .22, R * .7); dot(cx + R * .25, cy + R * .5, R * .6)
    n = 11
    for i in range(n):
        a = 2 * np.pi * (i + rng.uniform(-.22, .22)) / n; far = R * (rng.uniform(1.45, 1.95) if i % 2 else rng.uniform(1.2, 1.4)); tip = R * rng.uniform(.17, .27)
        for s in np.linspace(.5, 1, 60):
            r = R * .26 * (1 - s) ** .8 + R * .075 + (tip - R * .075) * np.clip((s - .8) / .2, 0, 1) ** 1.5
            dot(cx + np.cos(a) * far * s * 1.1, cy + np.sin(a) * far * s, r)
        if i % 3 != 1:
            q = far * rng.uniform(1.3, 1.42); r = R * rng.uniform(.1, .17); b = a + rng.uniform(-.07, .07)
            for s in range(5): dot(cx + np.cos(b) * (q + s * r * .3) * 1.1, cy + np.sin(b) * (q + s * r * .3), r * (.62 + .1 * s))
    soft = blur(np.asarray(im) / 255., 8 * k)
    a = np.clip((soft - .5) * 14 + .5, 0, 1)
    hard = blur(np.asarray(im) / 255., 1.2 * k); a = np.maximum(a, np.where(soft < .32, np.clip((hard - .5) * 4 + .5, 0, 1), 0))
    a = a.reshape(h, k, w, k).mean((1, 3)); ys, xs = np.where(a > .01)
    a = np.pad(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 6)
    out = np.full(a.shape + (4,), 255.); out[..., 3] = a * 255
    return Image.fromarray(out.round().astype(np.uint8), "RGBA")


def medal(kind):
    """Scalloped gold medal on a two-tail ribbon; the sign in the middle tells the award."""
    p = Pad(256, 300); cx, cy = 128, 117
    ribbon = {"paint": (LIME, (160, 190, 0)), "ko": ((255, 60, 150), (190, 20, 100)), "help": ((40, 220, 250), (0, 150, 190)), "rain": ((255, 176, 32), (205, 116, 0))}[kind]
    tails = [[(84, 168), (124, 190), (108, 288), (84, 262), (50, 276)], [(172, 168), (132, 190), (148, 288), (172, 262), (206, 276)]]
    masks = [p.fill(t) for t in tails]
    t = np.linspace(0, 2 * np.pi, 720, endpoint=False); r = 98 + 7 * np.cos(14 * t)
    seal = p.fill(np.stack([cx + np.cos(t) * r, cy + np.sin(t) * r], 1))
    hull = p.grow(masks[0] | masks[1] | seal, 8)
    p.paint(np.roll(hull, (6 * K, 4 * K), (0, 1)), INK); p.paint(hull, INK)
    for m, tone in zip(masks, ribbon):
        p.paint(m, tone)
    p.paint(p.fill([(84, 168), (100, 176), (78, 268), (66, 272)]), CREAM, .55); p.paint(p.fill([(172, 168), (156, 176), (178, 268), (190, 272)]), CREAM, .35)
    p.paint(p.grow(seal, 6), INK); p.paint(seal, (255, 196, 26))
    yy, xx = np.indices(seal.shape); g = np.clip(((yy / K - cy) + (xx / K - cx) * .4) / 190 + .5, 0, 1)
    p.paint(seal * np.clip(1 - g * 1.7, 0, 1), (255, 240, 130)); p.paint(seal * np.clip(g * 1.7 - .8, 0, 1), (214, 128, 0))
    inner = p.disc(cx, cy, 76); p.paint(p.grow(inner, 4), (168, 96, 0)); p.paint(inner, (255, 214, 64))
    p.paint(inner & ~np.roll(inner, (9 * K, 5 * K), (0, 1)), (200, 126, 0)); p.paint(inner & ~np.roll(inner, (-6 * K, -4 * K), (0, 1)), (255, 244, 170))
    if kind == "paint":
        head = p.fill(curve([(78, 80), (120, 74), (170, 78), (176, 92), (170, 108), (120, 112), (80, 108), (74, 94)]))
        rod = p.line([(176, 92), (190, 96), (186, 124), (134, 130), (130, 146)], [8]); grip = p.line([(130, 146), (128, 172)], [16])
        drip = p.line([(94, 106), (94, 128)], [13, 11]) | p.line([(112, 106), (112, 119)], [11, 9]); sign, extra = head | drip, rod | grip
    elif kind == "ko":
        sign = p.fill(np.stack([cx + np.cos(t) * np.where((t * 8 / np.pi).astype(int) % 2 == 0, 56, 30), cy + np.sin(t) * np.where((t * 8 / np.pi).astype(int) % 2 == 0, 56, 30)], 1)[::1])
        pts = [(cx + np.cos(a) * q, cy + np.sin(a) * q) for a, q in ((i * np.pi / 9 - np.pi / 2, 60 if i % 2 == 0 else 36) for i in range(18))]
        sign = p.fill(pts); extra = np.zeros_like(sign)
    elif kind == "help":
        def heart(x, y, s): return p.disc(x - 13 * s, y - 8 * s, 15 * s) | p.disc(x + 13 * s, y - 8 * s, 15 * s) | p.fill([(x - 26.5 * s, y - 1 * s), (x + 26.5 * s, y - 1 * s), (x, y + 30 * s)])
        sign = heart(cx, cy, 1.75); extra = np.zeros_like(sign)
    else:
        c, d = shower(p, cx, cy - 6, 1.75); sign, extra = c, d
    p.paint(p.grow(sign | extra, 5), INK); p.paint(extra, WHITE if kind == "rain" else (200, 204, 214)); p.paint(sign, WHITE)
    p.paint(sign & ~np.roll(sign, (-7 * K, -4 * K), (0, 1)), (208, 212, 224))
    if kind == "ko":
        for s in (-1, 1): p.paint(p.line([(cx - 17, cy - 17 * s), (cx + 17, cy + 17 * s)], [11]), INK)
    if kind == "help": p.paint(p.line([(cx - 20, cy), (cx + 20, cy)], [12]) | p.line([(cx, cy - 20), (cx, cy + 20)], [12]), INK)
    p.paint(p.line(curve([(62, 74), (80, 50), (106, 38)], False), [4, 9, 4]), (255, 255, 230), .9)
    return p.image()


def mark(kind, size=128):
    """Single white mark with a black rim for the HUD."""
    p = Pad(size, size); s = size / 128
    if kind == "heart":
        m = p.disc(44 * s, 48 * s, 24 * s) | p.disc(84 * s, 48 * s, 24 * s) | p.fill([(22.5 * s, 58 * s), (105.5 * s, 58 * s), (64 * s, 106 * s)]) | p.fill([(44 * s, 40 * s), (84 * s, 40 * s), (84 * s, 66 * s), (44 * s, 66 * s)])
    elif kind == "drop":
        m = p.disc(64 * s, 76 * s, 32 * s) | p.fill(curve([(64 * s, 14 * s), (80 * s, 40 * s), (95 * s, 68 * s), (64 * s, 84 * s), (33 * s, 68 * s), (48 * s, 40 * s)]))
    elif kind == "seed":
        m = p.disc(62 * s, 74 * s, 36 * s) | p.line([(70 * s, 40 * s), (78 * s, 22 * s), (94 * s, 20 * s)], [13 * s, 11 * s, 9 * s])
    else: a, b = shower(p, 64 * s, 58 * s, 1.35 * s); m = a | b
    hull = p.grow(m, 8 * s); p.paint(np.roll(hull, (4 * K, 3 * K), (0, 1)), INK); p.paint(hull, INK); p.paint(m, WHITE)
    p.paint(m & ~np.roll(m, (-7 * K, -5 * K), (0, 1)), (196, 196, 204))
    if kind in ("drop", "seed"): p.paint(p.line(curve([(46 * s, 82 * s), (46 * s, 68 * s), (54 * s, 58 * s)], False), [5 * s, 8 * s, 5 * s]), (150, 150, 160))
    return p.image()


def arc(u=2.6):
    """White ink crown that curves around the reticle and points at whoever hit you. The reticle is 114.5 units below its centre."""
    p = Pad(320, 170); P = lambda r, a: (160 + r * u * np.sin(np.radians(a)), 382.6 - r * u * np.cos(np.radians(a)))
    t = np.linspace(-31, 31, 249); body = (1 - (np.abs(t) / 31) ** 2) ** .7; outer = 103 + 9 * body
    for at, tall, wide in ((0, 26, 7), (-13.5, 11, 4.4), (14.5, 9, 4), (-23, 6, 3.2), (23.5, 7, 3.4)):
        outer += tall * np.clip(1 - np.abs(t - at) / wide, 0, 1) ** 1.5
    m = p.fill([P(r, a) for r, a in zip(outer, t)] + [P(r, a) for r, a in zip((103 - 3 * body)[::-1], t[::-1])])
    p.paint(p.grow(m, 3.6 * u), INK); p.paint(m, WHITE)
    return p.image()


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    wave().save(out + "/wave_crest.png")
    big = splat(); big.save(out + "/splat_big.png"); big.resize((big.width * 230 // big.height, 230), Image.LANCZOS).save(out + "/splat_white.png")
    for k in ("paint", "ko", "help", "rain"): medal(k).save(f"{out}/award_{k}.png")
    for k in ("heart", "drop", "seed", "rain"): mark(k).save(f"{out}/mark_{k}.png")
    arc().save(out + "/hit_arc.png")
