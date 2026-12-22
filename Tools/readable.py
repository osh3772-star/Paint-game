"""How well ink and rivals stand out: python Tools/readable.py <before tag> <after tag> [tints...]
Reads QA/Place/<tag><tint>-r<map>-<view>{a,b,c}.png (bare, with rivals, painted) from Tools/PlaceShots.sh ... read0,read1,read2,read3."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd

DIR = Path(__file__).resolve().parent.parent / 'QA/Place'

def lab(path):
    c = np.asarray(Image.open(path).convert('RGB').reduce(2), np.float32) / 255
    c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]], np.float32).T
    x = c @ m / np.array([.95047, 1, 1.08883], np.float32)
    f = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

def de2000(p, q):
    L1, a1, b1 = np.moveaxis(p, -1, 0); L2, a2, b2 = np.moveaxis(q, -1, 0)
    c = (np.hypot(a1, b1) + np.hypot(a2, b2)) / 2
    g = 1.5 - .5 * np.sqrt(c ** 7 / (c ** 7 + 25. ** 7))
    a1, a2 = a1 * g, a2 * g
    C1, C2 = np.hypot(a1, b1), np.hypot(a2, b2)
    h1, h2 = np.degrees(np.arctan2(b1, a1)) % 360, np.degrees(np.arctan2(b2, a2)) % 360
    dh = (h2 - h1 + 180) % 360 - 180
    dL, dC, dH = L2 - L1, C2 - C1, 2 * np.sqrt(C1 * C2) * np.sin(np.radians(dh / 2))
    L, C, h = (L1 + L2) / 2, (C1 + C2) / 2, (h1 + dh / 2) % 360
    T = 1 - .17 * np.cos(np.radians(h - 30)) + .24 * np.cos(np.radians(2 * h)) + .32 * np.cos(np.radians(3 * h + 6)) - .2 * np.cos(np.radians(4 * h - 63))
    SL = 1 + .015 * (L - 50) ** 2 / np.sqrt(20 + (L - 50) ** 2)
    SC, SH = 1 + .045 * C, 1 + .015 * C * T
    R = -2 * np.sqrt(C ** 7 / (C ** 7 + 25. ** 7)) * np.sin(np.radians(60 * np.exp(-((h - 275) / 25) ** 2)))
    x, y, z = dL / SL, dC / SC, dH / SH
    return np.sqrt(np.maximum(0, x * x + y * y + z * z + R * y * z))

def busy(a, mask):
    # Lightness contrast inside a tenth of a degree or so, away from rivals and ink: what the eye takes for clutter.
    L = a[..., 0]
    m = nd.uniform_filter(L, 7); s = np.sqrt(np.maximum(0, nd.uniform_filter(L * L, 7) - m * m))
    return s[mask].mean()

if __name__ == '__main__':
    tags = sys.argv[1:3]; tints = sys.argv[3:] or ['0']
    for t in tints:
        print(f'palette {t}   (each pair: {tags[0]} -> {tags[1]})')
        for m in range(4):
            row = []
            for tag in tags:
                ink, weak, foe, thin, noise, near, chroma = [], [], [], [], [], [], []
                for v in range(5):
                    f = [DIR / f'{tag}{t}-r{m}-{v}{k}.png' for k in 'abc']
                    if not f[0].exists(): continue
                    a, b, c = map(lab, f)
                    d = de2000(a, c); on = nd.binary_opening(d > 6, iterations=1)
                    solid = nd.binary_erosion(nd.binary_closing(on, iterations=1), iterations=2)
                    if solid.sum() > 200: ink.append(d[solid].mean()); weak.append((d[solid] < 20).mean())
                    e = de2000(a, b); who = nd.binary_opening(e > 3, iterations=1)
                    lab_, n = nd.label(nd.binary_dilation(who, iterations=2))
                    for i in range(1, n + 1):
                        body = (lab_ == i) & who
                        if body.sum() < 90: continue
                        foe.append(e[body].mean()); thin.append((e[body] < 12).mean())
                    band = np.zeros(d.shape, bool); band[int(.32 * len(d)):int(.50 * len(d))] = True
                    noise.append(busy(a, band))
                    band[:] = False; band[int(.50 * len(d)):int(.80 * len(d))] = True
                    near.append(busy(a, band))
                    chroma.append(np.hypot(a[..., 1], a[..., 2])[band].mean())
                row.append([np.mean(x) if x else np.nan for x in (ink, weak, foe, thin, noise, near, chroma)])
            r = np.array(row)
            names = ['ink dE', 'ink<20', 'rival dE', 'rival<12', 'clutter far', 'clutter near', 'chroma']
            print(f'  map {m}  ' + '  '.join(f'{n} {r[0, i]:.2f}->{r[1, i]:.2f}' for i, n in enumerate(names)))
