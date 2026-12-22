"""Flicker of a moving camera: python Tools/shimmer.py <before tag> <after tag> run0 run1 ...
Second difference of three neighbouring frames in lightness, so steady motion counts little and sparkle counts fully."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
P = Path(__file__).resolve().parent.parent / 'QA/Place'
def grey(f):
    c = np.asarray(Image.open(f).convert('RGB'), np.float32)
    return c @ np.array([.2126, .7152, .0722], np.float32)
for r in sys.argv[3:]:
    out = []
    for tag in sys.argv[1:3]:
        f = [P / f'{tag}-{r}-{k:02d}.png' for k in range(12)]
        if not f[0].exists(): out.append([np.nan] * 4); continue
        g = [grey(x) for x in f]
        far, near, s1, s2 = [], [], [], []
        for a, b, c in zip(g, g[1:], g[2:]):
            d = np.abs(2 * b - a - c); h = len(d)
            u, v = d[int(.30 * h):int(.50 * h)], d[int(.50 * h):int(.85 * h)]
            far.append(u.mean()); near.append(v.mean()); s1.append((u > 60).mean() * 100); s2.append((v > 60).mean() * 100)
        out.append([np.mean(x) for x in (far, near, s1, s2)])
    print(r, '  '.join(f'{n} {a:.2f}->{b:.2f}' for n, a, b in zip(('far', 'near', 'far>60 %', 'near>60 %'), *out)))
