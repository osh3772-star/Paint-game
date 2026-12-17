"""Convert a grayscale height PNG to an OpenGL tangent-space normal map
(+X right, +Y up in UV space — Blender and Unity convention).
Usage: python3 height2normal.py <height.png> <normal.png> [strength]
PIL rows run top-to-bottom (V down), so ny = +dh/dV_down * strength.
"""
import sys
import numpy as np
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
strength = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0

im = Image.open(src).convert('L')
h = np.asarray(im, dtype=np.float32) / 255.0
dx = np.zeros_like(h)
dy = np.zeros_like(h)
dx[:, 1:-1] = (h[:, 2:] - h[:, :-2]) * 0.5
dy[1:-1, :] = (h[2:, :] - h[:-2, :]) * 0.5
nx = -dx * strength
ny = dy * strength
nz = np.ones_like(h)
inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
nx *= inv; ny *= inv; nz *= inv
rgb = np.stack([(nx * 0.5 + 0.5) * 255,
                (ny * 0.5 + 0.5) * 255,
                (nz * 0.5 + 0.5) * 255], axis=-1)
Image.fromarray(rgb.astype(np.uint8), 'RGB').save(dst)
print("NORMALMAP", dst)
