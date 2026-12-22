"""Texel painting. Returns albedo, skin mask (alpha) and a second map: R team dye, G gloss, B glow.

The same face drawing is evaluated in Assets/Resources/Neoul.shader. Here it is only baked
into the preview texture used by the editable .blend files.
"""
from species import *

def noise(p, scale, seed=0):
    """Cheap smooth value noise in bind space."""
    q = p * scale + seed * 17.3; i = np.floor(q); f = q - i; f = f * f * (3 - 2 * f); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                k = i + V(a, b, c); h = np.sin(k @ V(127.1, 311.7, 74.7)) * 43758.5453; h = h - np.floor(h)
                out = out + h * (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
    return out.astype(F)
def over(rgbv, colour, a): return rgbv + (colour - rgbv) * a[:, None]
def edge(d, w=.0011): return step(w, -w, d)            # 1 inside a signed distance

def spots(p, centres, base, dark, lite):
    for c, r in centres:
        d = norm(p - V(*c)); base = over(base, dark, step(r * 1.06, r * .94, d) * .85); base = over(base, lite, step(r * .60, r * .48, d) * .8)
    return base

def body_paint(name, T, m, field):
    c = CREW[name]; p, n, part, uvw = T['p'], T['n'], T['part'], T['uvw']; q = mirror(p); N = len(p)
    ao = occlusion(field, p, n)
    skin, deep, spot = rgb(c['skin']), rgb(c['deep']), rgb(c['spot'])
    col = np.tile(skin, (N, 1)); team = np.zeros(N, F); gloss = np.full(N, .22, F); glow = np.zeros(N, F); mask = np.zeros(N, F)

    s = part == HEAD
    mask[s] = 1; z = p[:, 2] - HC[2]; front = step(.10, -.12, p[:, 1])
    k = step(.02, .20, z) * .55 + (1 - front) * .55
    col = np.where(s[:, None], over(col, deep, np.clip(k, 0, .8)), col)
    chin = step(-.10, -.20, z) * front; col = np.where(s[:, None], over(col, deep, chin * .22), col)
    hf = head_field(c); dots = []
    for a, pol, r in [(34, 66, .019), (47, 74, .013), (40, 86, .009), (56, 92, .011)]:
        for sg in (1, -1): dots.append((head_ray(hf, crown_dir(np.array([np.radians(a * sg)]), np.array([np.radians(pol)])))[0], r))
    if name != 'Popo': col = np.where(s[:, None], spots(p, dots, col, spot, mix(skin, V(1, 1, 1), .5)), col)
    fx, fz = T['face'][:, 0], T['face'][:, 1]; e = c['eye']
    b = np.exp(-(((np.abs(fx) - e['x'] - .040) / .034) ** 2 + ((fz - e['z'] + .070) / .021) ** 2) * 1.1) * T['on']
    col = np.where(s[:, None], over(col, rgb(c['blush']), b * .62), col)
    if name == 'Popo':
        for i, (dx, dz) in enumerate([(-.016, .004), (0, -.006), (.017, .003)]):
            d = np.sqrt((np.abs(fx) - e['x'] - .040 - dx) ** 2 + (fz - e['z'] + .068 - dz) ** 2); col = np.where(s[:, None], over(col, spot, step(.0046, .0034, d) * .8), col)

    s = part == LIMB; mask[s] = 1
    fade = step(.70, .40, p[:, 2]) * (q[:, 0] < .2) * .35 + step(.30, .46, q[:, 0]) * .30
    col = np.where(s[:, None], over(col, deep, fade), col)

    s = part == GLOVE; g = np.stack([(q - J['HandL']) @ PALM[0], (q - J['HandL']) @ PALM[2], (q - J['HandL']) @ PALM[1]], -1)
    gl = np.tile(rgb(c['glove']), (N, 1)); gloss[s] = .45
    cuff = step(-.020, -.026, g[:, 0]); gl = over(gl, rgb(c['cuff']), cuff)
    tip = step(.112, .128, g[:, 0] + .20 * np.abs(g[:, 1])); gl = over(gl, rgb(c['cuff']), tip)
    pad = edge(np.sqrt((g[:, 0] - .046) ** 2 + g[:, 1] ** 2) - .027) * step(-.2, -.6, n @ PALM[1]) * 0 + edge(np.sqrt(((g[:, 0] - .048) / 1.1) ** 2 + g[:, 1] ** 2) - .023) * step(-.35, -.6, np.where(p[:, 0] < 0, (n * V(-1, 1, 1)) @ PALM[1], n @ PALM[1]))
    gl = over(gl, rgb(c['trim']), pad); lip = step(.010, .007, np.abs(g[:, 0] + .060)); gl = over(gl, rgb(c['glove']) * .92, lip * 1.)
    line = step(.0022, .0010, np.abs(g[:, 0] + .023)); gl = gl * (1 - .35 * line)[:, None]
    team = np.where(s, np.maximum(cuff * (1 - lip), pad), team); col = np.where(s[:, None], gl, col)

    s = part == FOOT; bx = q[:, 0] - .116; by, bz = p[:, 1], p[:, 2]
    bt = np.tile(rgb(c['boot']), (N, 1)); gloss[s] = .62
    sole = step(.0395, .0375, bz); toe = step(.004, -.004, by + .128 + .32 * (bz - .06) ** 1 * (bz > .06)) * (1 - sole)
    bt = over(bt, rgb(c['cuff']), toe); roll = step(.2425, .2455, bz); bt = over(bt, rgb(c['trim']), roll)
    bt = over(bt, rgb(c['sole']), sole); stripe = step(.0055, .0045, np.abs(bz - .0215)); bt = over(bt, rgb(c['trim']), stripe * .9)
    band = step(.0095, .0083, np.abs(bz - .165 - .25 * by)); bt = over(bt, rgb(c['sole']), band * .85)
    btn = edge(np.sqrt((by + .010) ** 2 + (bz - .163) ** 2) - .0165) * step(.045, .060, bx); bt = over(bt, rgb(c['trim']), btn)
    seam = step(.0022, .0010, np.abs(by + .128 + .32 * (bz - .06) * (bz > .06) + .0065)) * (1 - sole); bt = bt * (1 - .28 * seam)[:, None]
    team = np.where(s, np.maximum(toe, 0) * .9, team); col = np.where(s[:, None], bt, col)

    s = part == SHORTS; sh = np.tile(rgb(c['shorts']), (N, 1)); line = bz - .462 - .10 * (q[:, 0] - .11)
    hem = step(.034, .032, line); sh = over(sh, rgb(c['hem']), hem); gloss[s] = .10
    side = step(.0115, .0100, np.abs(p[:, 1] - .004)) * step(.10, .13, q[:, 0]) * (1 - hem); sh = over(sh, rgb(c['hem']), side)
    st = step(.0016, .0008, np.abs(line - .040)) * (np.sin(np.arctan2(p[:, 1], q[:, 0] - .11) * 46) > -.2); sh = over(sh, mix(rgb(c['shorts']), V(1, 1, 1), .45), st * .8)
    col = np.where(s[:, None], sh, col)

    s = part == TRUNK; col = np.where(s[:, None], np.where((p[:, 2] > 1.02)[:, None], over(np.tile(skin, (N, 1)), deep, np.full(N, .25, F)), rgb(c['shorts'])), col); mask[s] = (p[s, 2] > 1.02)

    s = part == PLUME; t, w = uvw[:, 0], uvw[:, 1]
    pl = mix(mix(skin, V(1, 1, 1), .3), V(1, 1, 1), step(.35, 1., t)[:, None]); vein = step(.10, .04, w) * step(.95, .7, t); pl = pl * (1 - .22 * vein)[:, None]
    team = np.where(s, step(.05, .55, t) * .95, team); glow = np.where(s, step(.55, 1., t) * .8 + step(.75, .98, w) * .5, glow); gloss[s] = .5; col = np.where(s[:, None], pl, col)

    grain = noise(p, 420) * .5 + noise(p, 170, 3) * .5; col = col * (1 + (grain - .5) * .035)[:, None]
    warm = mix(V(.60, .42, .46), V(.40, .40, .58), (1 - mask)[:, None])
    k = np.clip((1 - ao) * 1.0, 0, 1) ** 1.15; col = col * mix(V(1, 1, 1), warm, k[:, None])
    return np.clip(col, 0, 1), mask, np.column_stack([team, gloss, glow])

def crest_paint(kind, T):
    """Crests are painted near white so the team dye owns the hue. Root to tip is dark to bright."""
    p, n, part, uvw, loose = T['p'], T['n'], T['part'], T['uvw'], T['loose']; N = len(p)
    tone = {'popo': ('ffeade', 'fffaf0'), 'duru': ('d9f5ef', 'f6fffb'), 'miru': ('ecdfff', 'fff6ff')}.get(kind, ('e4f0ff', 'ffffff'))
    lo, hi = rgb(tone[0]), rgb(tone[1]); t = np.zeros(N, F); team = np.full(N, 1., F); glow = np.zeros(N, F); gloss = np.full(N, .55, F); shade = np.ones(N, F)
    s = part == CAP; u = uvw[:, 1]; az = uvw[:, 0]
    groove = np.abs(np.sin(az * np.pi * 8.5)); shade = np.where(s, 1 - .13 * step(.34, .02, groove) * step(.25, .8, u), shade); t = np.where(s, .15 + .35 * u, t)
    s = part == FRILL; u = uvw[:, 1]; t = np.where(s, .35 + .65 * step(.2, 1., u), t); team = np.where(s, 1 - .75 * step(.80, .93, u), team)
    glow = np.where(s, step(.72, .97, u) * .75, glow); vein = np.abs(np.sin(uvw[:, 0] * np.pi * 40)); shade = np.where(s, 1 - .11 * step(.25, .05, vein) * step(.9, .5, u) - .10 * step(0, -1, uvw[:, 2]), shade)
    s = part == FEELER; u = uvw[:, 0]; ring = .5 + .5 * np.cos((u - .44) * 2 * np.pi * {'duru': 4.5, 'miru': 6.5}.get(kind, 5.5) / .56); club = step(.42, .50, u)
    t = np.where(s, .2 + .8 * club, t); shade = np.where(s, 1 - .26 * club * step(.45, .05, ring) * step(1., .92, u), shade); team = np.where(s, 1 - .62 * club * step(.5, .85, ring) - .3 * step(.90, .97, u), team); glow = np.where(s, club * .55 + step(.88, .98, u) * .45, glow)
    s = part == CURL; u = uvw[:, 0]; foam = step(.80, .88, u); t = np.where(s, .30 + .5 * u, t); team = np.where(s, 1 - .85 * foam, team); glow = np.where(s, foam * .25, glow)
    s = part == SPIKE; u = uvw[:, 0]; t = np.where(s, .2 + .8 * u, t); team = np.where(s, 1 - .72 * step(.70, .95, u), team); glow = np.where(s, step(.60, 1., u) * .7, glow)
    for a in (.42, .56, .68): shade = np.where(s, shade * (1 - .10 * step(.014, .004, np.abs(u - a))), shade)
    col = mix(lo, hi, t[:, None]) * shade[:, None]
    under = step(.1, -.7, n[:, 2]); col = col * mix(V(1, 1, 1), V(.80, .74, .86), under[:, None]) * (1 + (noise(p, 300) - .5) * .03)[:, None]
    return np.clip(col, 0, 1), np.zeros(N, F), np.column_stack([team, gloss, glow])

# ---------------------------------------------------------------- face
def face_layer(name, X, Z, on, px=.0009, lid=(0, 0), smile=.75, jaw=0., resolve=0., worry=0., gaze=(0, 0)):
    """Returns (rgb, coverage, brightness kept through shading). Mirrors the shader line for line."""
    c = CREW[name]; e = c['eye']; N = len(X); out = np.zeros((N, 3), F); cov = np.zeros(N, F)
    A, B = rgb(c['iris'][0]), rgb(c['iris'][1]); ink = rgb('2a1533')
    def put(col, a):
        nonlocal out, cov
        a = np.clip(a, 0, 1) * on; out = out * (1 - a[:, None]) + col * a[:, None]; cov = cov + (1 - cov) * a
    for k, side in enumerate((-1, 1)):
        x = (X * side - e['x']) / e['a']; y = (Z - e['z']) / e['b']; aa = px / e['a'] * 1.2
        near = (np.abs(x) < 1.7) & (np.abs(y) < 1.8); L = lid[k]
        top0 = np.maximum(1 - np.minimum(np.abs(x), 1) ** e['n'], 0) ** (1 / e['n'])
        shut = mix(-.34 + .22 * x * x, .20 - .52 * x * x, smile)
        lidy = mix(1.12, shut, L) - (e['slant'] + .42 * resolve) * (1 - x) * .5 + .20 * worry * (x - .3) * -1
        low = mix(-1.1, shut - .02, L) + .10 * smile * (1 - .4 * x * x) * (1 - L)
        U = np.minimum(top0, lidy); D = np.maximum(-top0, low); D = np.minimum(D, U)
        inside = step(1 + aa, 1 - aa, np.abs(x)) * step(-aa, aa, U - y) * step(-aa, aa, y - D) * near
        white = mix(V(1, .985, .97), V(.74, .74, .90), step(.15, .95, y)[:, None]); put(white, inside)
        gx, gy = x - side * gaze[0] + .06, y - gaze[1] + .02
        r = np.sqrt((gx / .90) ** 2 + (gy / .93) ** 2); iris = step(1 + aa, 1 - aa, r)
        wave = step(.02, -.02, gy + .20 + .07 * np.sin(x * 5.2 + 1.2 * side))
        col = mix(A[None], B[None], step(.55, -.80, gy)[:, None]); col = mix(col, mix(B, V(1, 1, 1), .38)[None], (wave * .75)[:, None]); col = col * mix(1, .45, step(.80, .98, r))[:, None]
        put(col, inside * iris); pr = np.sqrt((gx / .46) ** 2 + ((gy - .08) / .54) ** 2); put(ink * .55, inside * step(1.06, .94, pr))
        sx = X * 1. - side * e['x']; h1 = np.sqrt(((sx / e['a'] + .32) / .30) ** 2 + ((y - .42) / .27) ** 2); h2 = np.sqrt(((sx / e['a'] - .36) / .15) ** 2 + ((y + .44) / .125) ** 2)
        put(V(1, 1, 1), inside * step(1.08, .92, h1)); put(V(1, 1, 1), inside * step(1.1, .9, h2) * .92)
        th = (.170 + .060 * x) * mix(1, .85, L) * np.sqrt(np.maximum(1 - np.minimum(np.abs(x) / 1.03, 1) ** 5, 0)); lash = step(1.03 + aa, 1.03 - aa, np.abs(x)) * step(th + aa, th - aa, np.abs(y - U - th * .35)) * near; put(ink, lash)
        fl = (x - .92) / .50; yy = np.interp(.92, [0, 1], [0, 1]) * 0 + (np.minimum((1 - .92 ** e['n']) ** (1 / e['n']), mix(1.12, mix(-.34 + .22 * .85, .20 - .52 * .85, smile), L) - (e['slant'] + .42 * resolve) * .04)); flick = (fl > 0) & (fl < 1)
        lw = (.12 + .05 * e['lash']) * (1 - fl); put(ink, flick * step(lw + aa, lw - aa, np.abs(y - yy - fl * (.26 + .16 * e['lash']))) * near)
        bx = (X * side - e['x'] - .004) / .034; tilt = -.0085 * resolve + .010 * worry; by = Z - (e['z'] + e['b'] + .026 - .012 * resolve + .006 * smile); by = by + (1 - bx) * (.5 * resolve * .012) - (1 - bx) * .5 * worry * .013 + .0045 * bx * bx
        bt = .0074 * np.sqrt(np.maximum(1 - np.minimum(np.abs(bx), 1) ** 4, 0)); put(mix(rgb(c['deep']), A, .55), step(1.02, .96, np.abs(bx)) * step(bt + px, bt - px, np.abs(by)))
    mz = e['z'] - e['b'] - .020; w = mix(.025, .037, smile) * (1 + .15 * jaw); x = X / w; ax = np.minimum(np.abs(x), 1)
    omega = {'omega': 1., 'smirk': 0., 'soft': .0}[c['mouth']]; skew = {'omega': 0., 'smirk': .0045, 'soft': 0.}[c['mouth']]
    curve = mix(.0095 * smile * x * x - .003, -.0052 * np.abs(np.sin(np.pi * np.clip(x, -1, 1))) + .0035 * ax ** 3, omega * (1 - jaw)) * 1.15 + skew * x - .010 * worry * x * x
    y = Z - mz; depth = jaw * .034 * np.sqrt(np.maximum(1 - ax * ax, 0)); m = (np.abs(x) < 1)
    hole = m * step(-px, px, curve - y) * step(-px, px, y - curve + depth) * step(.02, .10, jaw); put(rgb('7a1f3d'), hole)
    tongue = np.sqrt((X / (w * .62)) ** 2 + ((y - curve + jaw * .034) / (.017 * jaw + 1e-5)) ** 2); put(rgb('ff7f8e'), hole * step(1.06, .94, tongue))
    put(rgb('5b2338'), step(1.08, 1.0, np.abs(x)) * step(.0036 + px, .0036 - px, np.abs(y - curve)));
    return out, cov

def bake(m, uv, size, painter):
    tri, bary = raster(m, uv, size); T = texels(m, tri, bary); known = tri >= 0
    col, mask, extra = painter(T); img = np.zeros((size, size, 3), F); al = np.zeros((size, size, 1), F); ex = np.zeros((size, size, 3), F)
    img[T['y'], T['x']] = col; al[T['y'], T['x'], 0] = mask; ex[T['y'], T['x']] = extra
    return dict(albedo=fill(img, known), alpha=fill(al, known)[..., 0], extra=fill(ex, known), T=T, known=known)
