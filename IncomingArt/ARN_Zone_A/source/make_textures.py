"""PBR texture set generator for JellyDrift HQ rebuild (PIL + numpy).
Generates 1024px basecolor/roughness/metallic/normal maps per material.
Run: python3 make_textures.py <out_dir>
"""
import sys, os
import numpy as np
from PIL import Image

SIZE = 1024
rng = np.random.default_rng(20261217)

def noise(octaves=(4, 8, 16, 32), weights=(0.5, 0.28, 0.14, 0.08), seed=0):
    r = np.random.default_rng(seed)
    h = np.zeros((SIZE, SIZE), dtype=np.float32)
    for o, w in zip(octaves, weights):
        g = r.random((o, o)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((SIZE, SIZE), Image.BILINEAR)
        h += np.asarray(im, dtype=np.float32) / 255.0 * w
    return h / sum(weights)

def streaks(seed=0, vertical=True):
    """long streak noise: low-res in one axis, high in the other"""
    r = np.random.default_rng(seed)
    g = r.random((8, 128)).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((SIZE, SIZE), Image.BILINEAR)
    a = np.asarray(im, dtype=np.float32) / 255.0
    return a if vertical else a.T

def to_img(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def normal_from_height(h, strength=2.0):
    gy, gx = np.gradient(h)
    nx = -gx * strength
    ny = -gy * strength
    nz = np.ones_like(h)
    n = np.stack([nx, ny, nz], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-8
    rgb = ((n * 0.5 + 0.5) * 255).astype(np.uint8)
    return Image.fromarray(rgb, 'RGB')

def save_set(out, name, base_rgb, rough, metal, height, nstrength=2.0):
    os.makedirs(out, exist_ok=True)
    to_img(base_rgb).save(f"{out}/{name}_base.png")
    to_img(rough).save(f"{out}/{name}_rough.png")
    to_img(metal).save(f"{out}/{name}_metal.png")
    normal_from_height(height, nstrength).save(f"{out}/{name}_normal.png")
    print("wrote", name)

def hexcol(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], dtype=np.float32)

def base_layer(hexcol_, n, amp, seed):
    c = hexcol_
    mod = 1.0 + (n - 0.5) * 2 * amp
    return np.clip(c[None, None, :] * mod[..., None], 0, 255)

def main(out):
    # ---- rubber #18253B ----
    n = noise(seed=11); nf = noise(octaves=(32, 64, 128), weights=(0.5, 0.3, 0.2), seed=12)
    base = base_layer(hexcol('#18253B'), n, 0.10, 11) + (nf - 0.5)[..., None] * 10
    save_set(out, 'rubber', base, 200 + (n - 0.5) * 40, np.zeros((SIZE, SIZE)), nf, 1.5)
    # ---- shell #F4F8E8 ----
    n = noise(seed=21); bands = np.tile((np.sin(np.linspace(0, 40, SIZE)) * 0.5 + 0.5)[:, None], (1, SIZE))
    base = base_layer(hexcol('#F4F8E8'), n, 0.05, 21)
    base = base * (0.97 + bands[..., None] * 0.03)
    save_set(out, 'shell', base, 125 + (n - 0.5) * 45, np.zeros((SIZE, SIZE)), n * 0.5 + bands * 0.1, 1.0)
    # ---- signal #D1FF48 ----
    st = streaks(seed=31); n = noise(seed=32)
    grime = np.clip(st * 1.4 - 0.55, 0, 1)  # dark streaks
    base = base_layer(hexcol('#D1FF48'), n, 0.06, 32)
    base = base * (1 - grime[..., None] * 0.18)
    save_set(out, 'signal', base, 90 + (n - 0.5) * 55 + grime * 60, np.zeros((SIZE, SIZE)), n, 1.2)
    # ---- corroded metal #357784 ----
    n = noise(seed=41); blotch = noise(octaves=(4, 8), weights=(0.7, 0.3), seed=42)
    rust_mask = np.clip((blotch - 0.58) * 6.0, 0, 1)
    rust_col = hexcol('#7A4A26'); rust_col2 = hexcol('#8C5A2B')
    base = base_layer(hexcol('#357784'), n, 0.12, 41)
    rust = rust_col[None, None, :] * (0.8 + blotch[..., None] * 0.4)
    base = base * (1 - rust_mask[..., None]) + rust * rust_mask[..., None]
    # pale patina patches
    pat = np.clip((noise(seed=43) - 0.62) * 5, 0, 1)
    base = base * (1 - pat[..., None] * 0.5) + hexcol('#9FC4BC')[None, None, :] * (pat[..., None] * 0.5)
    rough = 115 + (n - 0.5) * 70 + rust_mask * 130
    metal = 220 * (1 - rust_mask) + 10 * rust_mask
    save_set(out, 'metal_corr', base, rough, metal, blotch, 2.5)
    # ---- gold #FFCE47 ----
    st = streaks(seed=51); n = noise(seed=52)
    base = base_layer(hexcol('#FFCE47'), n, 0.05, 52) * (0.94 + st[..., None] * 0.08)
    save_set(out, 'gold', base, 82 + (n - 0.5) * 40 + st * 25, np.full((SIZE, SIZE), 190.0), n, 1.0)
    # ---- team orange #FF6129 ----
    n = noise(seed=61); nf = noise(octaves=(32, 64), weights=(0.6, 0.4), seed=62)
    wear = np.clip((nf - 0.72) * 6, 0, 1)
    base = base_layer(hexcol('#FF6129'), n, 0.07, 61)
    base = base * (1 - wear[..., None] * 0.35) + 235 * wear[..., None]
    save_set(out, 'team_orange', base, 128 + (n - 0.5) * 40 + wear * 50, np.full((SIZE, SIZE), 12.0), n, 1.2)
    # ---- team blue #245AFF ----
    n = noise(seed=71); nf = noise(octaves=(32, 64), weights=(0.6, 0.4), seed=72)
    wear = np.clip((nf - 0.72) * 6, 0, 1)
    base = base_layer(hexcol('#245AFF'), n, 0.07, 71)
    base = base * (1 - wear[..., None] * 0.35) + 235 * wear[..., None]
    save_set(out, 'team_blue', base, 128 + (n - 0.5) * 40 + wear * 50, np.full((SIZE, SIZE), 12.0), n, 1.2)
    # ---- lens (pale glass) #DFF2F0 ----
    n = noise(seed=81)
    base = base_layer(hexcol('#DFF2F0'), n, 0.03, 81)
    save_set(out, 'lens', base, 32 + (n - 0.5) * 20, np.full((SIZE, SIZE), 25.0), n, 0.8)
    print('DONE', out)

if __name__ == '__main__':
    main(sys.argv[1])
