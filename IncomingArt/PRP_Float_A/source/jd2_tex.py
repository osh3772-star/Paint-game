"""JellyDrift C-group v2: procedural PBR texture generator (numpy/PIL, tileable).
Usage: python3 jd2_tex.py <ASSET_ID> <OUTDIR>
Writes <MAT>_alb.png (sRGB), _rgh.png, _met.png, _nrm.png (tangent-space normal
from a height field) for every material of the asset. All patterns are tileable
so box/cylindrical UVs with any integer tile count join seamlessly.
No text, numbers, logos or watermarks anywhere.
"""
import sys, os, math
import numpy as np
from PIL import Image

# ---------------------------------------------------------------- tileable noise
def vnoise(size, cx, cy, seed):
    """Tileable value noise, cells cx (x) by cy (y). Returns float array 0..1."""
    rng = np.random.default_rng(seed)
    g = rng.random((cy, cx))
    xs = (np.arange(size) / size * cx) % cx
    ys = (np.arange(size) / size * cy) % cy
    x0 = np.floor(xs).astype(int); y0 = np.floor(ys).astype(int)
    fx = xs - x0; fy = ys - y0
    sx = fx * fx * (3 - 2 * fx); sy = fy * fy * (3 - 2 * fy)
    x1 = (x0 + 1) % cx; y1 = (y0 + 1) % cy
    v00 = g[np.ix_(y0, x0)]; v10 = g[np.ix_(y0, x1)]
    v01 = g[np.ix_(y1, x0)]; v11 = g[np.ix_(y1, x1)]
    top = v00 * (1 - sx)[None, :] + v10 * sx[None, :]
    bot = v01 * (1 - sx)[None, :] + v11 * sx[None, :]
    return top * (1 - sy)[:, None] + bot * sy[:, None]

def fbm(size, base_cx, base_cy, octaves, seed, persistence=0.5):
    out = np.zeros((size, size)); amp = 1.0; tot = 0.0
    for i in range(octaves):
        out += amp * vnoise(size, base_cx * (2 ** i), base_cy * (2 ** i), seed + i * 977)
        tot += amp; amp *= persistence
    out /= tot
    return (out - out.min()) / max(1e-9, out.max() - out.min())

def blotches(size, n, seed, rmin, rmax):
    """Soft gaussian blobs with periodic wrap. Returns 0..1 mask."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    acc = np.zeros((size, size))
    for _ in range(n):
        cx = rng.uniform(0, size); cy = rng.uniform(0, size)
        r = rng.uniform(rmin, rmax); a = rng.uniform(0.4, 1.0)
        dx = ((xx - cx + size / 2) % size) - size / 2
        dy = ((yy - cy + size / 2) % size) - size / 2
        acc += a * np.exp(-(dx * dx + dy * dy) / (2 * r * r))
    return np.clip(acc / max(1e-9, acc.max()), 0, 1)

def streaks(size, seed, along='y', strength=1.0):
    """Brushed streaks: fast variation across the streak, slow along it."""
    if along == 'y':   # vertical streaks: vary fast in x, slow in y
        n = fbm(size, 48, 3, 3, seed)
    else:
        n = fbm(size, 3, 48, 3, seed)
    return n

def height_to_normal(h, strength):
    gx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5 * strength
    gy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5 * strength
    n = np.stack([-gx, -gy, np.ones_like(h)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    return ((n * 0.5 + 0.5) * 255).astype(np.uint8)

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def _as_img(c):
    a = np.asarray(c, float)
    return a[None, None, :] if a.ndim == 1 else a

def lerp_color(c0, c1, t):
    t = t[..., None]
    return _as_img(c0) * (1 - t) + _as_img(c1) * t

def save_set(outdir, name, alb, rgh, met, h, nrm_strength):
    os.makedirs(outdir, exist_ok=True)
    Image.fromarray(np.clip(alb, 0, 255).astype(np.uint8), 'RGB').save(
        os.path.join(outdir, name + '_alb.png'))
    Image.fromarray(np.clip(rgh * 255, 0, 255).astype(np.uint8), 'L').save(
        os.path.join(outdir, name + '_rgh.png'))
    Image.fromarray(np.clip(met * 255, 0, 255).astype(np.uint8), 'L').save(
        os.path.join(outdir, name + '_met.png'))
    Image.fromarray(height_to_normal(h, nrm_strength), 'RGB').save(
        os.path.join(outdir, name + '_nrm.png'))
    print('TEX', name)

# ---------------------------------------------------------------- material recipes
def mat_shell(size, seed):
    """Painted fibreglass #F4F8E8: faint panel grime + fine grain."""
    base = np.array([244, 248, 232], float)
    grime = fbm(size, 3, 3, 4, seed)                     # broad tonal patches
    grain = vnoise(size, 128, 128, seed + 5)
    alb = base[None, None, :] * (0.94 + 0.06 * grime[..., None])
    alb = alb * (0.97 + 0.03 * grain[..., None])
    alb = lerp_color([226, 232, 205], alb, smoothstep(0.35, 0.7, grime))
    h = 0.5 + 0.25 * grain + 0.25 * grime
    rgh = 0.55 + 0.10 * (grime - 0.5) + 0.05 * (grain - 0.5)
    met = np.zeros((size, size))
    return alb, np.clip(rgh, 0.3, 0.8), met, h, 1.2

def mat_rubber(size, seed, base=(24, 37, 59)):
    """Dark rubber #18253B: fine grain, near-matte."""
    grain = vnoise(size, 96, 96, seed + 3)
    f = fbm(size, 4, 4, 3, seed)
    alb = np.array(base, float)[None, None, :] * (0.90 + 0.16 * grain[..., None])
    alb = alb * (0.95 + 0.08 * f[..., None])
    h = 0.5 + 0.5 * grain
    rgh = np.clip(0.92 + 0.06 * (f - 0.5), 0.8, 1.0)
    return alb, rgh, np.zeros((size, size)), h, 1.0

def mat_metal_teal(size, seed, base=(53, 119, 132)):
    """Painted teal metal #357784: vertical brush + chipped paint specks."""
    br = streaks(size, seed, 'y')
    chips = smoothstep(0.82, 0.95, vnoise(size, 90, 90, seed + 11))
    f = fbm(size, 5, 5, 3, seed + 2)
    alb = np.array(base, float)[None, None, :] * (0.88 + 0.20 * br[..., None])
    alb = lerp_color([26, 52, 62], alb, 1 - chips)       # chips show dark bare metal
    alb = alb * (0.94 + 0.08 * f[..., None])
    h = 0.5 + 0.3 * br + 0.2 * f
    rgh = np.clip(0.48 + 0.18 * (br - 0.5) + 0.25 * chips, 0.3, 0.85)
    met = 0.65 * (1 - chips) + 0.85 * chips
    return alb, rgh, met, h, 1.6

def mat_team_white(size, seed):
    """Team slot: plain white with only a whisper of grain (game tints it)."""
    grain = vnoise(size, 64, 64, seed + 7)
    alb = np.ones((size, size, 3)) * (247 + 6 * grain[..., None])
    h = 0.5 + 0.2 * grain
    return alb, np.full((size, size), 0.6), np.zeros((size, size)), h, 0.8

def mat_signal(size, seed):
    """Signal lime #D1FF48: clean, slightly glossy."""
    grain = vnoise(size, 64, 64, seed + 9)
    alb = np.array([209, 255, 72], float)[None, None, :] * (0.96 + 0.05 * grain[..., None])
    h = 0.5 + 0.2 * grain
    return alb, np.full((size, size), 0.35) + 0.05 * grain, np.full((size, size), 0.1), h, 0.8

def mat_ballast(size, seed):
    """Dark submerged ballast: near-black blue with pale speckle (growth)."""
    base = np.array([16, 26, 42], float)
    spk = smoothstep(0.86, 0.97, vnoise(size, 110, 110, seed + 13))
    f = fbm(size, 4, 4, 3, seed)
    alb = base[None, None, :] * (0.9 + 0.2 * f[..., None])
    alb = lerp_color([150, 160, 150], alb, 1 - spk * 0.7)
    h = 0.5 + 0.3 * f + 0.2 * spk
    return alb, np.clip(0.9 + 0.08 * (f - 0.5), 0.8, 1.0), np.zeros((size, size)), h, 1.4

def mat_net(size, seed):
    """Rubber net #3E5878 (v3: lightened from #283952 so the mound does not
    read near-black at distance) with a woven diagonal crosshatch."""
    base = np.array([62, 88, 120], float)
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    cells = 14.0
    s1 = 0.5 + 0.5 * np.sin((xx + yy) * 2 * math.pi * cells / size)
    s2 = 0.5 + 0.5 * np.sin((xx - yy) * 2 * math.pi * cells / size)
    weave = np.clip(s1 * s2, 0, 1) ** 0.6               # raised cord crossings
    f = fbm(size, 4, 4, 3, seed)
    alb = base[None, None, :] * (0.68 + 0.55 * weave[..., None])
    alb = alb * (0.90 + 0.16 * f[..., None])
    h = 0.25 + 0.75 * weave
    rgh = np.clip(0.95 - 0.10 * weave, 0.8, 1.0)
    return alb, rgh, np.zeros((size, size)), h, 2.8

def mat_strap(size, seed):
    """Thick dark crossing strap #22344F: corded edges, worn centre."""
    base = np.array([46, 66, 96], float)
    f = fbm(size, 6, 6, 4, seed)
    grain = vnoise(size, 96, 96, seed + 4)
    alb = base[None, None, :] * (0.88 + 0.22 * f[..., None])
    alb = alb * (0.96 + 0.06 * grain[..., None])
    h = 0.5 + 0.3 * f + 0.2 * grain
    return alb, np.clip(0.88 + 0.08 * (f - 0.5), 0.75, 1.0), np.zeros((size, size)), h, 1.2

def mat_trap(size, seed):
    """Fish-trap wire metal: dark teal with a fine square wire grid."""
    base = np.array([42, 94, 106], float)
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    cells = 22.0
    gx = np.abs(np.sin(xx * math.pi * cells / size))
    gy = np.abs(np.sin(yy * math.pi * cells / size))
    wire = np.clip(np.minimum(gx, gy) * 3.0, 0, 1) ** 0.5  # thin bright wires
    f = fbm(size, 5, 5, 3, seed)
    alb = base[None, None, :] * (0.75 + 0.45 * wire[..., None])
    alb = alb * (0.92 + 0.10 * f[..., None])
    h = 0.3 + 0.7 * wire
    rgh = np.clip(0.55 - 0.15 * wire + 0.1 * (f - 0.5), 0.35, 0.8)
    return alb, rgh, np.full((size, size), 0.6), h, 2.0

def mat_rope(size, seed):
    """Desaturated grey-beige rope: diagonal twist stripes, matte."""
    base = np.array([138, 131, 120], float)
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    tw = 0.5 + 0.5 * np.sin((xx + yy * 0.35) * 2 * math.pi * 10 / size)
    f = fbm(size, 5, 5, 3, seed)
    alb = base[None, None, :] * (0.85 + 0.25 * tw[..., None])
    alb = alb * (0.92 + 0.12 * f[..., None])
    h = 0.3 + 0.7 * tw
    return alb, np.clip(0.95 - 0.05 * tw, 0.85, 1.0), np.zeros((size, size)), h, 1.8

def mat_barrel(size, seed):
    """Waste drum: desaturated blue-grey #5E6E75, brushed, rust blotches.
    v3: more, larger blotches + slightly lower rust threshold for richer
    variation across the shell (the dent rust itself is geometry now)."""
    base = np.array([94, 110, 117], float)
    rust_c = np.array([88, 70, 60], float)              # desaturated brown-grey
    br = streaks(size, seed, 'y')
    rust = np.clip(smoothstep(0.58, 0.85, fbm(size, 3, 3, 4, seed + 21)) * 0.6
                   + blotches(size, 34, seed + 31, 25, 150) * 0.35, 0, 1)
    f = fbm(size, 6, 6, 3, seed + 2)
    alb = base[None, None, :] * (0.88 + 0.20 * br[..., None])
    alb = lerp_color(rust_c, alb, 1 - rust)
    alb = alb * (0.94 + 0.08 * f[..., None])
    h = 0.5 + 0.25 * br + 0.35 * rust
    rgh = np.clip(0.62 + 0.30 * rust + 0.10 * (br - 0.5), 0.4, 0.98)
    met = 0.35 * (1 - rust) + 0.10 * rust
    return alb, rgh, met, h, 1.6

def mat_barrel_rust(size, seed):
    """Heavy rust inside the dent: dark brown-grey, very rough.
    v3: fine pale speckle so the patch does not read as one flat tint."""
    base = np.array([102, 78, 66], float)
    dark = np.array([68, 52, 44], float)
    f = fbm(size, 4, 4, 4, seed)
    bl = blotches(size, 30, seed + 41, 30, 110)
    spk = smoothstep(0.82, 0.95, vnoise(size, 120, 120, seed + 17))
    alb = lerp_color(dark, base, f)
    alb = alb * (0.9 + 0.2 * bl[..., None])
    alb = lerp_color([150, 128, 105], alb, 1 - spk * 0.45)
    h = 0.5 + 0.5 * f
    return alb, np.clip(0.93 + 0.05 * (f - 0.5), 0.85, 1.0), np.full((size, size), 0.1), h, 1.8

def mat_dark_metal(size, seed):
    """Dark teal steel for hoops/handle #2A5E6A, brushed."""
    return mat_metal_teal(size, seed, base=(42, 94, 106))

RECIPES = {
    'PRP_Float_A': [
        ('Float_Shell', 1024, mat_shell, 101),
        ('Float_Rubber', 512, mat_rubber, 102),
        ('Float_Metal', 1024, mat_metal_teal, 103),
        ('Float_Team', 512, mat_team_white, 104),
        ('Float_Signal', 512, mat_signal, 105),
        ('Float_Ballast', 512, mat_ballast, 106),
    ],
    'PRP_Net_A': [
        ('Net_Rubber', 1024, mat_net, 201),
        ('Net_Strap', 512, mat_strap, 202),
        ('Net_Trap', 1024, mat_trap, 203),
        ('Net_Rope', 512, mat_rope, 204),
        ('Net_Shell', 512, mat_shell, 205),
        ('Net_Signal', 512, mat_signal, 206),
    ],
    'PRP_Barrel_A': [
        ('Barrel_Body', 1024, mat_barrel, 301),
        ('Barrel_Rust', 512, mat_barrel_rust, 302),
        ('Barrel_Metal', 512, mat_dark_metal, 303),
    ],
}

if __name__ == '__main__':
    asset, outdir = sys.argv[1], sys.argv[2]
    for name, size, fn, seed in RECIPES[asset]:
        alb, rgh, met, h, ns = fn(size, seed)
        save_set(outdir, name, alb, rgh, met, h, ns)
    print('TEX DONE', asset, len(RECIPES[asset]), 'materials')
