"""Copies the generated UI sprites into Assets/Art/UI and builds the derived variants the game needs.

    python Tools/UILibrary.py ["<folder with Sliced_Sprites>"]

Each sprite keeps its name. Transparent margin is trimmed on the right and top until both sides are
multiples of 4 so Unity can block-compress it; left and bottom edges do not move, so nine-slice
borders measured from those sides stay valid. Assets/Art/UI/library.json records what was trimmed.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "aI 이미지 생성" / "Sliced_Sprites"
DEST = ROOT / "Assets" / "Art" / "UI"
DERIVED = DEST / "Derived"


def trim4(img: Image.Image):
    """Remove up to 3 transparent columns on the right and rows on top."""
    w, h = img.size
    cut_r, cut_t = w % 4, h % 4
    alpha = np.asarray(img.getchannel("A"))
    if cut_r and alpha[:, w - cut_r:].max() > 0:
        raise ValueError("right margin is not transparent")
    if cut_t and alpha[:cut_t, :].max() > 0:
        raise ValueError("top margin is not transparent")
    return img.crop((0, cut_t, w - cut_r, h)), cut_r, cut_t


def save(img: Image.Image, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, optimize=True)


def copy_library():
    if not SOURCE.is_dir():
        sys.exit(f"Sliced sprites not found: {SOURCE}")
    records = []
    for sheet in sorted(p for p in SOURCE.iterdir() if p.is_dir()):
        for src in sorted(sheet.glob("*.png")):
            img = Image.open(src).convert("RGBA")
            ow, oh = img.size
            img, cut_r, cut_t = trim4(img)
            save(img, DEST / sheet.name / src.name)
            records.append({"file": f"{sheet.name}/{src.name}", "source": [ow, oh], "size": list(img.size),
                            "trim_right": cut_r, "trim_top": cut_t})
    return records


def load(rel: str) -> Image.Image:
    return Image.open(DEST / rel).convert("RGBA")


def derive():
    """Variants the game needs that the sheets do not contain as-is. Filled in by build_derived()."""
    made = []
    for name, img in build_derived():
        img, _, _ = trim4(pad4(img))
        save(img, DERIVED / name)
        made.append({"file": f"Derived/{name}", "size": list(img.size)})
    return made


def pad4(img: Image.Image) -> Image.Image:
    """Grow the canvas to a multiple of 4 plus margin on the right and top only."""
    w, h = img.size
    nw, nh = w + (-w) % 4, h + (-h) % 4
    if (nw, nh) == (w, h):
        return img
    out = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    out.paste(img, (0, nh - h))
    return out


def hsv(a: np.ndarray):
    rgb = a[..., :3].astype(float) / 255
    mx, mn = rgb.max(-1), rgb.min(-1)
    d = mx - mn + 1e-6
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    return h, d / (mx + 1e-6), mx


def empty_team_bar():
    """01_01 with the baked lime and pink fills replaced by the empty track, so the game can draw live fills.
    Fill interiors (sprite pixels): left x 145-688, right x 960-1501, rows 92-146."""
    a = np.asarray(load("01_HUD_Battle_Gauges/01_HUD_Battle_Gauges_01.png")).copy()
    _, s, v = hsv(a)
    for x0, x1, sample in ((112, 692, 200), (956, 1538, 1450)):
        for y in range(88, 150):
            row = a[y, x0:x1]
            # Near-black outline pixels read as saturated; only bright colour is fill.
            vivid = (s[y, x0:x1] > 0.25) & (v[y, x0:x1] > 0.3)
            row[vivid] = a[y, sample]
    return Image.fromarray(a)


def center_on(img: Image.Image, cx: float, cy: float, half: int) -> Image.Image:
    """Square canvas of side 2*half centered on (cx, cy)."""
    out = Image.new("RGBA", (2 * half, 2 * half), (0, 0, 0, 0))
    out.paste(img, (int(round(half - cx)), int(round(half - cy))), img)
    return out


def special_gauge():
    """Base, fill and ready states of the special gauge on one shared canvas centered on the ring,
    so radial fill sweeps around the real center and the three can be drawn in the same rect."""
    empty = load("01_HUD_Battle_Gauges/01_HUD_Battle_Gauges_02.png")
    charging = np.asarray(load("01_HUD_Battle_Gauges/01_HUD_Battle_Gauges_03.png")).astype(float)
    full = load("01_HUD_Battle_Gauges/01_HUD_Battle_Gauges_04.png")
    h, s, v = hsv(charging)
    pink = (np.minimum(abs(h - 0.92), 1 - abs(h - 0.92)) < 0.08) & (s > 0.3) & (charging[..., 3] > 40)
    ys, xs = np.nonzero(pink)
    cx, cy = xs.mean(), ys.mean()
    radius = np.hypot(xs - cx, ys - cy).mean()
    # The frame carries a faint pink fringe; keep only the segment annulus.
    yy, xx = np.indices(pink.shape)
    ring = np.hypot(xx - cx, yy - cy)
    core = pink & (v > 0.75)
    r_in, r_out = np.percentile(ring[core], [0.5, 99.5])
    pink &= (ring >= r_in - 2) & (ring <= r_out + 2)
    lit = pink & (v > 0.75)
    dim = pink & ~lit
    # Light the unlit segments in place: same shapes, lit color, their own shading scaled up.
    segments = np.zeros_like(charging)
    segments[lit] = charging[lit]
    lit_rgb = np.median(charging[lit][:, :3], axis=0)
    # Brightness relative to the unlit segments' own median, so relit ones match the lit ones.
    shade = np.clip(v[dim] / max(np.median(v[dim]), 1e-3), 0.6, 1.25)
    segments[dim, :3] = np.clip(lit_rgb[None, :] * shade[:, None], 0, 255)
    segments[dim, 3] = charging[dim, 3]
    half = int(np.ceil(max(cx, cy, empty.width - cx, empty.height - cy))) + 8
    # Ready state: scale 01_04 so its lime ring matches the pink ring.
    fa = np.asarray(full).astype(float)
    fh, fs, fv = hsv(fa)
    lime = (abs(fh - 0.21) < 0.07) & (fs > 0.4) & (fv > 0.6) & (fa[..., 3] > 200)
    ly, lx = np.nonzero(lime)
    fcx, fcy = lx.mean(), ly.mean()
    # The glowing badge at the top right pulls the centroid; refit on the ring itself.
    for _ in range(3):
        dist = np.hypot(lx - fcx, ly - fcy)
        keep = dist < np.percentile(dist, 80)
        fcx, fcy = lx[keep].mean(), ly[keep].mean()
    # Segments sit inside the glow ring; compare the inner band only.
    dist = np.hypot(lx - fcx, ly - fcy)
    inner = dist < np.percentile(dist, 60)
    k = radius / dist[inner].mean()
    big = full.resize((round(full.width * k), round(full.height * k)), Image.LANCZOS)
    # The glow reaches past the empty gauge; grow the shared canvas so nothing is clipped.
    half = max(half, int(np.ceil(max(fcx * k, fcy * k, big.width - fcx * k, big.height - fcy * k))) + 4)
    base = center_on(empty, cx, cy, half)
    fill = center_on(Image.fromarray(segments.astype(np.uint8)), cx, cy, half)
    ready = center_on(big, fcx * k, fcy * k, half)
    return base, fill, ready


def blank_stepper():
    """04_16 without the baked OPTION text; the game writes the value in the inner box."""
    a = np.asarray(load("04_Options_Settings_Controls/04_Options_Settings_Controls_16.png")).copy()
    for y in range(34, 112):
        a[y, 140:500] = a[y, 150]
    return Image.fromarray(a)


def meter_fill():
    """Lights of 02_16 alone, all 14 segments lit, to lay over the empty track 02_15.
    Segments repeat every ~30.4 px from x 27 to 449; the art lit only the first 12."""
    a = np.asarray(load("02_Lobby_Menu_Panels_Buttons/02_Lobby_Menu_Panels_Buttons_16.png")).copy()
    _, s, v = hsv(a)
    lights = (s > 0.3) & (v > 0.35) & (a[..., 3] > 40)
    lights[:20], lights[70:] = False, False
    out = np.zeros_like(a)
    out[lights] = a[lights]
    last = out[:, 360:391].copy()
    for shift in (30, 61):
        region = out[:, 360 + shift:391 + shift]
        take = last[..., 3] > region[..., 3]
        region[take] = last[take]
    return Image.fromarray(out)


def progress_bar():
    """02_19 split into an empty track and the lime fill alone, so thin meters can stretch.
    The fill well of the track is x 26-450, y 24-64 of 476x92."""
    a = np.asarray(load("02_Lobby_Menu_Panels_Buttons/02_Lobby_Menu_Panels_Buttons_19.png")).copy()
    _, s, _ = hsv(a)
    track = a.copy()
    fill = np.zeros_like(a)
    for y in range(18, 70):
        lime = s[y, 18:380] > 0.25
        fill[y, 18:380][lime] = a[y, 18:380][lime]
        track[y, 18:380][lime] = a[y, 420]
        if 22 <= y <= 66:
            track[y, 26:451] = a[y, 420]
    return Image.fromarray(track), Image.fromarray(fill[18:70, 18:380])


def minimap_frame():
    """01_14 without the tick marks at the middle of each side, which would smear under nine-slice.
    Each tick is covered by a plain stretch of the same edge, shifted by whole grid cells (56 x 62 px)
    so the interior grid lines stay continuous; the sides borrow from one cell away, which is clean."""
    a = np.asarray(load("01_HUD_Battle_Gauges/01_HUD_Battle_Gauges_14.png")).copy()
    a[16:124, 466:546] = a[16:124, 354:434]      # top
    a[564:668, 466:546] = a[564:668, 354:434]    # bottom
    a[306:374, 0:126] = a[368:436, 0:126]        # left
    a[306:374, 840:960] = a[244:312, 840:960]    # right
    return Image.fromarray(a)


def slider():
    """Ink-drop slider split into parts. Track: 04_05 without its knob (the knob's columns are covered
    from two tick periods, 130 px, to the right). Fill: the lime band of 04_07 on the same 544x120
    canvas, extended to the track end. Knob: the lime drop of 04_05 alone.
    The track well runs x 18-528 of 544."""
    empty = np.asarray(load("04_Options_Settings_Controls/04_Options_Settings_Controls_05.png")).copy()
    full = np.asarray(load("04_Options_Settings_Controls/04_Options_Settings_Controls_07.png"))
    # Keep only the drop and its outline: lime pixels grown by the outline width.
    knob = empty[0:116, 80:172].copy()
    _, ks, kv = hsv(knob)
    drop = ndimage.binary_dilation((ks > 0.35) & (kv > 0.35), iterations=7)
    knob[~drop] = 0
    track = empty.copy()
    track[:, 80:172] = empty[:, 210:302]
    _, s, v = hsv(full)
    band = (s > 0.35) & (v > 0.35) & (full[..., 3] > 40)
    band[:36], band[82:] = False, False
    band[:, 476:] = False
    fill = np.zeros_like(empty)
    w = min(fill.shape[1], full.shape[1])
    fill[:, :w][band[:, :w]] = full[:, :w][band[:, :w]]
    fill[:, 470:530] = fill[:, 400:460]
    return Image.fromarray(track), Image.fromarray(fill), Image.fromarray(knob)


def tint_base(rel: str) -> Image.Image:
    """A coloured sprite turned white where it was saturated, so a multiply tint gives any colour
    with the original shading. Outlines and dark shadow stay dark."""
    a = np.asarray(load(rel)).astype(float)
    _, s, v = hsv(a)
    body = (s > 0.3) & (a[..., 3] > 0)
    ref = np.median(v[body])
    level = np.clip(v / ref, 0, 1.15)
    out = a.copy()
    for c in range(3):
        out[..., c] = np.where(body, np.clip(level * 255, 0, 255), a[..., c])
    return Image.fromarray(out.astype(np.uint8))


def lifebuoy():
    """Rescue timer: the dark empty buoy 10_04 and the glowing full buoy 10_02 on one canvas, both centred
    on their own ring, so a radial fill of the second over the first reads as the rescue filling up."""
    empty = load("10_SalmonRun_Coop_HUD_Parts/10_SalmonRun_Coop_HUD_Parts_04.png")
    full = load("10_SalmonRun_Coop_HUD_Parts/10_SalmonRun_Coop_HUD_Parts_02.png")
    def centre(img):
        ys, xs = np.nonzero(np.asarray(img)[..., 3] > 128)
        return (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, max(xs.max() - xs.min(), ys.max() - ys.min()) / 2
    ex, ey, er = centre(empty)
    fx, fy, fr = centre(full)
    k = er / fr * 1.04
    full = full.resize((round(full.width * k), round(full.height * k)), Image.LANCZOS)
    half = int(max(er, fr * k)) + 12
    return center_on(empty, ex, ey, half), center_on(full, fx * k, fy * k, half)


def _ink_shape(size, body, radius, outline, fill_level, highlight, shade, shadow, glare=True, dots=True, border=0):
    """Draw a tintable panel in the sheets' style at 4x and scale down: hard black drop shadow, thick black
    outline, a light fill that a multiply tint turns into any colour, a glossy band along the top, glare
    strokes in the top-left corner and halftone dots in the bottom-right corner. Decorations stay inside
    the nine-slice border so the stretched middle is plain."""
    from PIL import ImageDraw
    S = 4
    W, H = size
    x0, y0, x1, y1 = body
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    sx, sy = shadow
    d.rounded_rectangle(((x0 + sx) * S, (y0 + sy) * S, (x1 + sx) * S, (y1 + sy) * S), radius * S, fill=(0, 0, 0, 255))
    d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), radius * S, fill=(0, 0, 0, 255))
    inner = (x0 + outline, y0 + outline, x1 - outline, y1 - outline)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(tuple(v * S for v in inner), max(1, radius - outline) * S, fill=255)
    paint = Image.new("RGBA", img.size, (0, 0, 0, 0))
    p = ImageDraw.Draw(paint)
    g = round(255 * fill_level)
    p.rectangle((0, 0, W * S, H * S), fill=(g, g, g, 255))
    ix0, iy0, ix1, iy1 = inner
    hl = round(255 * highlight)
    p.rectangle((0, iy0 * S, W * S, (iy0 + max(2, (iy1 - iy0) * .09)) * S), fill=(hl, hl, hl, 255))
    sh = round(255 * shade)
    p.rectangle((0, (iy1 - max(2, (iy1 - iy0) * .1)) * S, W * S, H * S), fill=(sh, sh, sh, 255))
    if glare:
        for off, width in ((14, 3.2), (24, 1.8)):
            p.line(((ix0 + 4) * S, (iy0 + off) * S, (ix0 + off) * S, (iy0 + 4) * S), fill=(255, 255, 255, 255), width=round(width * S))
    if dots and border:
        step = 6
        for cy in np.arange(iy1 - 3, H - border - 1, -step):
            for cx in np.arange(ix1 - 3, W - border - 1, -step):
                t = 1 - min(1, np.hypot(ix1 - cx, iy1 - cy) / (border * .95))
                if t <= 0:
                    continue
                r = 1.6 * t * S
                p.ellipse((cx * S - r, cy * S - r, cx * S + r, cy * S + r), fill=(sh, sh, sh, 255))
    img.paste(paint, (0, 0), mask)
    return img.resize((W, H), Image.LANCZOS)


def ink_box():
    """Tintable panel for every flat box the game draws. 168x168, body (4,4)-(152,152), nine-slice border 46."""
    return _ink_shape((168, 168), (4, 4, 152, 152), 30, 7, .84, 1.0, .68, (5, 7), border=46)


def ink_bar():
    """Tintable thin bar for flat strips 10-33 units tall. 120x40, body (2,2)-(114,32), caps 20."""
    return _ink_shape((120, 40), (2, 2, 114, 32), 15, 4, .9, 1.0, .74, (3, 5), glare=False, dots=False)


def ink_pill():
    """Tintable row pill without the sheet pill's end-cap gloss arcs. 240x80, body (3,3)-(232,71), caps 44."""
    return _ink_shape((240, 80), (3, 3, 232, 71), 34, 5, .88, 1.0, .72, (4, 6), glare=False, dots=False)


def hard_focus_pill():
    """The lime focus pill 02_10 without its soft outer glow: everything outside the black outline is
    cut, and a solid black offset shadow is laid under it, like the sheets' other hard-shadowed parts."""
    a = np.asarray(load("02_Lobby_Menu_Panels_Buttons/02_Lobby_Menu_Panels_Buttons_10.png")).astype(float)
    dark = (a[..., :3].max(axis=2) < 70) & (a[..., 3] > 180)
    body = ndimage.binary_fill_holes(dark)
    parts, count = ndimage.label(body)
    if count > 1:
        sizes = ndimage.sum(body, parts, range(1, count + 1))
        body = parts == (1 + int(np.argmax(sizes)))
    keep = ndimage.binary_dilation(body, iterations=1)
    out = a.copy()
    out[..., 3] = np.where(keep, a[..., 3], 0)
    shadow = np.zeros_like(out)
    dy, dx = 12, 9
    moved = np.zeros_like(keep)
    moved[dy:, dx:] = keep[:-dy, :-dx]
    shadow[..., 3] = np.where(moved, 220, 0)
    base = Image.fromarray(shadow.astype(np.uint8))
    base.alpha_composite(Image.fromarray(out.astype(np.uint8)))
    return base


def _icon_flat(a: np.ndarray, out_px: int = 160) -> Image.Image:
    """One icon family for the hub tabs: the source shape in three flat tones (white, grey, black lines),
    a thick black outline and a hard black shadow, so painted, glossy and flat sources read alike."""
    img = Image.fromarray(a.astype(np.uint8))
    bbox = img.getbbox()
    img = img.crop(bbox)
    scale = (out_px - 36) / max(img.size)
    img = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))), Image.LANCZOS)
    a = np.asarray(img).astype(float)
    canvas = np.zeros((out_px, out_px, 4))
    oy, ox = (out_px - a.shape[0]) // 2 - 4, (out_px - a.shape[1]) // 2 - 4
    canvas[oy:oy + a.shape[0], ox:ox + a.shape[1]] = a
    alpha = canvas[..., 3] / 255
    shape = alpha > 0.35
    lum = (0.3 * canvas[..., 0] + 0.59 * canvas[..., 1] + 0.11 * canvas[..., 2]) / 255
    _, sat, val = hsv(canvas)
    tone = np.where(val < 0.18, 26, np.where(lum < 0.36, 200, 255))
    outline = ndimage.binary_dilation(shape, iterations=6) & ~shape
    body = shape | outline
    out = np.zeros_like(canvas)
    for c in range(3):
        out[..., c] = np.where(shape, tone, 16)
    out[..., 3] = np.where(body, 255, 0)
    moved = np.zeros_like(body)
    moved[7:, 5:] = body[:-7, :-5]
    base = np.zeros_like(canvas)
    base[..., 3] = np.where(moved & ~body, 225, 0)
    result = Image.fromarray(base.astype(np.uint8))
    result.alpha_composite(Image.fromarray(out.astype(np.uint8)))
    return result


def _exit_glyph() -> np.ndarray:
    """A door with an arrow leaving it, drawn as a white shape with dark inner lines."""
    from PIL import ImageDraw
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 28, 150, 228), 14, fill=(255, 255, 255, 255))
    d.rounded_rectangle((62, 50, 128, 206), 8, fill=(30, 30, 30, 255))
    d.polygon([(110, 106), (178, 106), (178, 76), (236, 128), (178, 180), (178, 150), (110, 150)], fill=(255, 255, 255, 255))
    return np.asarray(img).astype(float)


def _glyph(draw_fn) -> np.ndarray:
    """A 256px canvas drawn by draw_fn(d, W, K): W white fills, K dark inner lines."""
    from PIL import ImageDraw
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    draw_fn(d, (255, 255, 255, 255), (30, 30, 30, 255))
    return np.asarray(img).astype(float)


def _g_host(d, W, K):
    # A room card with a plus: make a room.
    d.rounded_rectangle((34, 44, 222, 212), 30, fill=W)
    d.rectangle((112, 76, 144, 180), fill=K)
    d.rectangle((76, 112, 180, 144), fill=K)


def _g_code(d, W, K):
    # A hash sign: join by code.
    for x in (82, 146):
        d.polygon([(x + 18, 30), (x + 46, 30), (x + 12, 226), (x - 16, 226)], fill=W)
    for y in (82, 146):
        d.rectangle((28, y, 228, y + 30), fill=W)


def _g_search(d, W, K):
    # A magnifier: browse rooms.
    d.line((150, 150, 222, 222), fill=W, width=42)
    d.ellipse((24, 24, 176, 176), fill=W)
    d.ellipse((58, 58, 142, 142), fill=K)


def _g_target(d, W, K):
    # A target: practice.
    d.ellipse((20, 20, 236, 236), fill=W)
    d.ellipse((54, 54, 202, 202), fill=K)
    d.ellipse((84, 84, 172, 172), fill=W)
    d.ellipse((112, 112, 144, 144), fill=K)


def _g_pencil(d, W, K):
    # A pencil: nickname.
    d.polygon([(178, 22), (234, 78), (92, 220), (36, 164)], fill=W)
    d.polygon([(36, 164), (92, 220), (22, 236)], fill=W)
    d.line((60, 180, 194, 46), fill=K, width=10)


def _g_swap(d, W, K):
    # Two arrows passing: switch game.
    d.polygon([(30, 70), (170, 70), (170, 34), (232, 96), (170, 158), (170, 122), (30, 122)], fill=W)
    d.polygon([(226, 186), (86, 186), (86, 222), (24, 160), (86, 98), (86, 134), (226, 134)], fill=W)


def _g_stream(d, W, K):
    # A spray gun: body, tank, barrel and grip.
    d.rounded_rectangle((40, 92, 200, 146), 18, fill=W)
    d.rectangle((196, 104, 238, 132), fill=W)
    d.polygon([(70, 140), (118, 140), (100, 220), (54, 220)], fill=W)
    d.rounded_rectangle((92, 40, 168, 96), 14, fill=W)
    d.rectangle((104, 54, 156, 82), fill=K)


def _g_wheel(d, W, K):
    # A roller: drum and handle.
    d.rounded_rectangle((20, 120, 210, 196), 26, fill=W)
    d.line((36, 158, 194, 158), fill=K, width=8)
    d.line((206, 152, 236, 40), fill=W, width=28)
    d.rounded_rectangle((210, 22, 248, 62), 10, fill=W)


def _g_focus(d, W, K):
    # A long charger: thin barrel, scope and stock.
    d.rectangle((20, 120, 236, 146), fill=W)
    d.polygon([(20, 112), (84, 112), (84, 198), (40, 198)], fill=W)
    d.rounded_rectangle((110, 74, 196, 110), 12, fill=W)
    d.ellipse((182, 78, 210, 106), fill=K)


def _g_arc(d, W, K):
    # A bucket that slings ink in an arc.
    d.polygon([(48, 92), (208, 92), (186, 226), (70, 226)], fill=W)
    d.rectangle((56, 120, 200, 132), fill=K)
    d.arc((60, 10, 196, 150), 190, 350, fill=W, width=18)


def _g_spin(d, W, K):
    # A spinning gatling: drum with barrels.
    d.ellipse((30, 70, 150, 190), fill=W)
    for y in (88, 120, 152):
        d.rounded_rectangle((120, y, 238, y + 22), 8, fill=W)
    d.ellipse((66, 106, 114, 154), fill=K)


def _g_burst(d, W, K):
    # A blaster: round nozzle that bursts.
    d.rounded_rectangle((36, 96, 160, 156), 20, fill=W)
    d.polygon([(66, 150), (112, 150), (96, 226), (50, 226)], fill=W)
    pts = []
    for i in range(16):
        r = 62 if i % 2 == 0 else 34
        a = i * np.pi / 8
        pts.append((190 + r * np.cos(a), 126 + r * np.sin(a)))
    d.polygon(pts, fill=W)
    d.ellipse((172, 108, 208, 144), fill=K)


def icon_more():
    """Menu and weapon-class icons in the same flat family as the hub tabs, drawn from simple shapes."""
    shapes = {"icon_host": _g_host, "icon_code": _g_code, "icon_search": _g_search, "icon_target": _g_target,
              "icon_pencil": _g_pencil, "icon_swap": _g_swap,
              "icon_k0": _g_stream, "icon_k1": _g_wheel, "icon_k2": _g_focus, "icon_k3": _g_arc,
              "icon_k4": _g_spin, "icon_k5": _g_burst}
    return {k: _icon_flat(_glyph(f)) for k, f in shapes.items()}


def icon_family():
    sources = {
        "icon_squid": "01_HUD_Battle_Gauges/01_HUD_Battle_Gauges_06.png",
        "icon_scroll": "09_Raiders_Map_Icons_Markers/09_Raiders_Map_Icons_Markers_11.png",
        "icon_gear": "09_Raiders_Map_Icons_Markers/09_Raiders_Map_Icons_Markers_12.png",
        "icon_rosette": "12_Dialogue_Event_Voting_UI/12_Dialogue_Event_Voting_UI_11.png",
    }
    out = {k: _icon_flat(np.asarray(load(v)).astype(float)) for k, v in sources.items()}
    out["icon_style"] = _icon_flat(np.asarray(Image.open(DEST / "Derived/splat_white.png").convert("RGBA")).astype(float))
    out["icon_exit"] = _icon_flat(_exit_glyph())
    return out


def wave_white():
    """The ink wave 11_20 as a plain white silhouette (halftone specks kept as alpha), so any colour can be multiplied in."""
    a = np.asarray(load("11_HeroMode_SkillTree_UI/11_HeroMode_SkillTree_UI_20.png")).astype(float)
    out = np.zeros_like(a)
    out[..., :3] = 255
    out[..., 3] = a[..., 3]
    return Image.fromarray(out.astype(np.uint8))


def splat_big():
    """The white splat at 4x with its edge re-cut sharp: bicubic upscale, then a narrow smoothstep on alpha,
    so large splats (title plate, backdrops) stay crisp instead of blurring."""
    a = np.asarray(Image.open(DEST / "Derived/splat_white.png").convert("RGBA"))
    alpha = Image.fromarray(a[..., 3]).resize((a.shape[1] * 4, a.shape[0] * 4), Image.BICUBIC)
    t = np.asarray(alpha).astype(float) / 255
    t = np.clip((t - 0.42) / 0.16, 0, 1)
    t = t * t * (3 - 2 * t)
    out = np.zeros((t.shape[0], t.shape[1], 4), np.uint8)
    out[..., :3] = 255
    out[..., 3] = (t * 255).astype(np.uint8)
    return Image.fromarray(out)


def logo_lockup() -> Image.Image:
    """The title lockup baked as one picture: SPLATOON in white over a pink offset, 4 + RAIDERS in the sheets' lime
    with drips, condensed heavy lettering with per-letter tilt and baseline jitter, one merged 12px black outline,
    a hard black drop shadow, and an overall slant. Baking it gives a true stroke instead of stacked text copies."""
    from PIL import ImageDraw, ImageFont
    font_path = "C:/Windows/Fonts/impact.ttf"
    lime, white, pink, black = (212, 239, 1, 255), (255, 255, 255, 255), (255, 52, 150, 255), (0, 0, 0, 255)
    canvas = Image.new("RGBA", (1500, 760), (0, 0, 0, 0))
    lines = [("SPLATOON", 230, white, (40, 40), True), ("4 + RAIDERS", 186, lime, (96, 300), False)]
    tilts = [-3, 2, -2, 3, -1, 2, -3, 1, 2, -2, 3]
    lifts = [0, -6, 4, -4, 6, -2, 4, -6, 2, -4, 5]
    STROKE = 12

    def glyph(ch, font, color, stroke):
        box = font.getbbox(ch, stroke_width=stroke)
        img = Image.new("RGBA", (box[2] - box[0] + 60, box[3] - box[1] + 60), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((30 - box[0], 30 - box[1]), ch, font=font, fill=color,
                                 stroke_width=stroke, stroke_fill=color)
        return img

    placed = []  # (char, font, x, y, tilt, fill, pinkback)
    for text, size, fill, (x0, y0), back in lines:
        font = ImageFont.truetype(font_path, size)
        x = x0
        for i, ch in enumerate(text):
            if ch == " ":
                x += font.getlength(" ") * 0.7
                continue
            placed.append((ch, font, x, y0 + lifts[i % len(lifts)], tilts[i % len(tilts)], fill, back))
            x += font.getlength(ch) * 0.96

    def stamp(layer, ch, font, x, y, tilt, color, stroke, dx=0, dy=0):
        g = glyph(ch, font, color, stroke).rotate(tilt, resample=Image.BICUBIC, expand=True)
        layer.alpha_composite(g, (int(x + dx), int(y + dy)))

    pinkl = Image.new("RGBA", canvas.size); shadow = Image.new("RGBA", canvas.size)
    outline = Image.new("RGBA", canvas.size); fills = Image.new("RGBA", canvas.size)
    for ch, font, x, y, tilt, fill, back in placed:
        if back:
            stamp(pinkl, ch, font, x, y, tilt, pink, STROKE, 18, 20)
        stamp(shadow, ch, font, x, y, tilt, black, STROKE, 10, 12)
        stamp(outline, ch, font, x, y, tilt, black, STROKE)
        stamp(fills, ch, font, x, y, tilt, fill, 0)
    # Drips under RAIDERS: lime runs with the same black outline.
    d_out, d_fill = ImageDraw.Draw(outline), ImageDraw.Draw(fills)
    d_sh = ImageDraw.Draw(shadow)
    for cx, top, length in ((560, 470, 70), (845, 468, 110), (1150, 474, 56)):
        for d, grow, color, off in ((d_sh, STROKE, black, (10, 12)), (d_out, STROKE, black, (0, 0)), (d_fill, 0, lime, (0, 0))):
            ox, oy = off
            d.rounded_rectangle((cx - 13 - grow + ox, top - 10 + oy, cx + 13 + grow + ox, top + length + oy), 13 + grow, fill=color)
            d.ellipse((cx - 19 - grow + ox, top + length - 20 - grow + oy, cx + 19 + grow + ox, top + length + 18 + grow + oy), fill=color)
    # A hard white gloss notch on the upper-left of the white line, like the sheets' lettering highlight.
    out = Image.new("RGBA", canvas.size)
    for layer in (pinkl, shadow, outline, fills):
        out.alpha_composite(layer)
    # Overall slant: tops lean right.
    k = np.tan(np.radians(8))
    out = out.transform(out.size, Image.AFFINE, (1, k, -k * out.size[1] * 0.5, 0, 1, 0), resample=Image.BICUBIC)
    out = out.crop(out.getbbox())
    return pad4(out)


def fade_h():
    """White fading to clear from left to right, for a scrim that separates a menu column from the 3D scene."""
    x = np.linspace(0, 1, 256)
    alpha = np.clip(1 - x, 0, 1) ** 1.4
    a = np.zeros((8, 256, 4), np.uint8)
    a[..., :3] = 255
    a[..., 3] = (alpha * 255).astype(np.uint8)[None, :]
    return Image.fromarray(a)


def halftone():
    """Halftone dot field fading from the top-right corner, white for tinting; a mood decal."""
    from PIL import ImageDraw
    S, W = 4, 320
    img = Image.new("RGBA", (W * S, W * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    step = 12
    for cy in range(step // 2, W, step):
        for cx in range(step // 2 + (cy // step % 2) * step // 2, W, step):
            t = 1 - min(1, np.hypot(W - cx, cy) / (W * .95))
            r = 4.6 * t * t * S
            if r > .4 * S:
                d.ellipse((cx * S - r, cy * S - r, cx * S + r, cy * S + r), fill=(255, 255, 255, 255))
    return img.resize((W, W), Image.LANCZOS)


def build_derived():
    base, fill, ready = special_gauge()
    track, lime = progress_bar()
    slide_track, slide_fill, slide_knob = slider()
    buoy_base, buoy_fill = lifebuoy()
    return [
        ("hud_team_bar_empty.png", empty_team_bar()),
        ("special_gauge_base.png", base),
        ("special_gauge_fill.png", fill),
        ("special_gauge_ready.png", ready),
        ("stepper_blank.png", blank_stepper()),
        ("meter_fill.png", meter_fill()),
        ("bar_track.png", track),
        ("bar_fill.png", lime),
        ("minimap_frame.png", minimap_frame()),
        ("slider_track.png", slide_track),
        ("slider_fill.png", slide_fill),
        ("slider_knob.png", slide_knob),
        ("swatch_white.png", tint_base("13_Character_Customize_UI/13_Character_Customize_UI_03.png")),
        ("buoy_base.png", buoy_base),
        ("buoy_fill.png", buoy_fill),
        ("box_ink.png", ink_box()),
        ("bar_ink.png", ink_bar()),
        ("halftone.png", halftone()),
        ("pill_ink.png", ink_pill()),
        ("fade_h.png", fade_h()),
        ("wave_white.png", wave_white()),
        ("splat_big.png", splat_big()),
        ("logo_lockup.png", logo_lockup()),
        ("button_focus_hard.png", hard_focus_pill()),
        *((k + ".png", v) for k, v in icon_family().items()),
        *((k + ".png", v) for k, v in icon_more().items()),
        ("ribbon_white.png", tint_base("05_Result_Victory_Banners/05_Result_Victory_Banners_01.png")),
        ("splat_white.png", tint_base("05_Result_Victory_Banners/05_Result_Victory_Banners_23.png")),
    ]


if __name__ == "__main__":
    library = copy_library()
    derived = derive()
    (DEST / "library.json").write_text(json.dumps({"source": str(SOURCE), "sprites": library, "derived": derived},
                                                  ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"UILIBRARY {len(library)} sprites, {len(derived)} derived -> {DEST}")
