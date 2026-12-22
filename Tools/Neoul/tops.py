"""Seven garments, cut around the Neoul body. Each returns (mesh, field) in bind space."""
from paint import *

CLOTH, COLLAR, CUFF, POCKET, TRIM, HARD, HOOD, SCARF = range(40, 48)
A0, A1, A2 = J['ArmL'], J['ForeL'], J['HandL']; U1, U2 = unit(A1 - A0), unit(A2 - A1); L1, L2 = float(norm(A1 - A0)), float(norm(A2 - A1))

def along(q):
    """Distance down the left arm, and the angle around it (0 = top/outside)."""
    s1 = (q - A0) @ U1; s2 = (q - A1) @ U2; s = np.where(s1 < L1, s1, L1 + np.maximum(s2, 0)); u = np.where((s1 < L1)[..., None], U1, U2)
    c = np.where((s1 < L1)[..., None], A0 + s1[..., None] * U1, A1 + s2[..., None] * U2); r = q - c; top = unit(np.cross(V(0, 1, 0), u)); top = np.where(top[..., 2:] < 0, -top, top)
    return s, np.arctan2(r[..., 1], (r * top).sum(-1)), norm(r)
def point(s): return A0 + U1 * s if s <= L1 else A1 + U2 * (s - L1)
def sleeve(q, end, r0, rm, r1, bore=.010, puff=0.):
    tip = point(end); u = U1 if end <= L1 else U2
    if end <= L1: d = cone(q, A0 - U1 * .03, tip + u * .02, r0, r1)
    else: d = smin(cone(q, A0 - U1 * .03, A1, r0, rm), cone(q, A1, tip + u * .02, rm, r1), .03)
    if puff: d = smin(d, ellipsoid(q, point(end * .56), V(1, 1, 1) * (r0 + puff)), .03)
    d = smax(d, (q - tip) @ u, .010)
    return smax(d, -cone(q, tip - u * .045, tip + u * .03, r1 - bore - .004, r1 - bore), .006)
def shell(q, hem, rh, rt=.094, depth=.84, sh=.066, slope=0., neck=.071, bore=.012, waist=None):
    e = q.copy(); e[..., 1] = e[..., 1] / depth
    if waist: d = smin(cone(e, (0, 0, hem - .03), (0, 0, waist[0]), rh, waist[1]), cone(e, (0, 0, waist[0]), (0, 0, .975), waist[1], rt), .04)
    else: d = cone(e, (0, 0, hem - .03), (0, 0, .975), rh, rt)
    d = smin(d * .93, cone(q, (.03, 0, .985), A0, sh, sh - .004), .050)
    low = hem + slope * q[..., 1] - q[..., 2]
    d = smax(d, low, .012); d = smax(d, -cone(e, (0, 0, hem - .10), (0, 0, hem + .035), rh - bore, rh - bore - .010) * .93, .007)
    return smax(d, -cone(q, (0, .004, 1.012), (0, -.004, 1.22), neck, neck + .02), .008)
def ringneck(q, r=.072, z=1.030, t=.0125, tilt=.12):
    k = np.sqrt(q[..., 0] ** 2 + (q[..., 1] - .004) ** 2) - r
    return np.sqrt(k ** 2 + ((q[..., 2] - z - tilt * q[..., 1]) * .8) ** 2) - t
def band(q, s, r, half, t):
    """Ribbed cuff around the arm at distance s."""
    a, _, rad = along(q); e = np.stack([np.abs(rad - r) - t, np.abs(a - s) - half], -1) + .005
    return np.minimum(e.max(-1), 0) + norm(np.maximum(e, 0)) - .005

LO, HI = (-.40, -.24, .58), (.40, .24, 1.14)
def piece(f, tris, part, lo=LO, hi=HI, voxel=.0072, coat=0., bone=None):
    m = solid(f, lo, hi, voxel, tris, part)
    m.w = {bone: np.ones(len(m.v), F)} if bone else torso_weights(m.v, coat=coat)
    return m

def top(kind):
    M = lambda f: (lambda p: f(mirror(p))); parts = []
    if kind == 'shirt-coral':       # roomy tee
        f = M(lambda q: smin(shell(q, .690, .182), sleeve(q, .150, .078, 0, .096), .035)); c = M(ringneck)
        parts = [piece(f, 4600, CLOTH, coat=.35), piece(c, 700, COLLAR, (-.11, -.11, .99), (.11, .12, 1.08), .0045)]
    elif kind == 'shirt-reef':      # snug swim guard, long raglan sleeves
        f = M(lambda q: smin(shell(q, .705, .160, .090, waist=(.80, .122)), sleeve(q, .330, .066, .062, .060, .008), .030)); c = M(lambda q: ringneck(q, .069, 1.040, .019))
        parts = [piece(f, 4800, CLOTH, coat=.3), piece(c, 800, COLLAR, (-.11, -.11, .99), (.11, .12, 1.09), .0045)]
    elif kind == 'shirt-dune':      # loose wrap shirt with a scarf
        f = M(lambda q: smin(shell(q, .665, .196, depth=.82, slope=-.12), sleeve(q, .205, .080, 0, .108), .035))
        def scarf(p):
            a = np.arctan2(p[..., 0], -p[..., 1]); r = np.sqrt(p[..., 0] ** 2 + (p[..., 1] - .004) ** 2)
            d = np.sqrt((r - .088) ** 2 + ((p[..., 2] - 1.028 - .16 * p[..., 1] + .012 * np.sin(a * 3)) * .82) ** 2) - (.026 + .004 * np.sin(a * 5 + 1))
            k = ellipsoid(p, (.040, -.112, .998), (.026, .022, .024)); t = cone(p, (.044, -.118, .985), (.074, -.146, .888), .012, .024); t2 = cone(p, (.036, -.118, .985), (.030, -.150, .905), .011, .021)
            return smin(smin(d, k, .012), np.minimum(t, t2), .008)
        parts = [piece(f, 4400, CLOTH, coat=.45), piece(scarf, 1500, SCARF, (-.15, -.20, .84), (.15, .14, 1.08), .0052)]
    elif kind == 'outfit-hoodie':
        f = M(lambda q: smin(shell(q, .690, .180, .100, sh=.074), sleeve(q, .372, .080, .080, .086), .040))
        hem = M(lambda q: smax(np.abs(shell(q, .672, .170, .10, neck=.02, bore=.016)) - .012, np.abs(q[..., 2] - .690) - .020, .008))
        def hood(p):
            o = ellipsoid(p, (0, .078, 1.030), (.150, .092, .092)); i = ellipsoid(p, (0, .058, 1.092), (.118, .088, .104)); r = smax(o, -i, .016)
            lap = M(lambda q: cone(q, (.098, .030, 1.052), (.022, -.104, .996), .032, .022))(p); return smin(r, lap, .030)
        pocket = lambda p: smax(np.abs(f(p) - .004) - .008, np.maximum(box(p, (0, -.2, .772), (.092 - .28 * np.maximum(p[..., 2] - .772, 0), .16, .046), .014), p[..., 1] + .02), .006)
        cord = M(lambda q: np.minimum(cone(q, (.026, -.128, .984), (.034, -.150, .890), .0062, .0062), cone(q, (.034, -.150, .890), (.035, -.152, .866), .0095, .0085)))
        cuff = M(lambda q: band(q, .386, .070, .022, .011))
        parts = [piece(f, 4600, CLOTH, coat=.3), piece(hem, 900, CUFF, coat=.35), piece(cuff, 900, CUFF, (-.52, -.12, .60), (.52, .12, .86)), piece(hood, 1900, HOOD, (-.20, -.17, .92), (.20, .20, 1.15), .0062, bone='Chest'),
                 piece(pocket, 700, POCKET, (-.13, -.22, .69), (.13, -.02, .84), .0052, coat=.15), piece(cord, 420, HARD, (-.06, -.18, .84), (.06, -.10, 1.01), .0042, bone='Chest')]
    elif kind == 'outfit-jacket':    # cropped puffer
        def f0(q):
            d = smin(shell(q, .735, .172, .108, sh=.084, neck=.078), sleeve(q, .365, .090, .090, .080), .035); s, _, _ = along(q); arm = step(-.01, .06, s) * step(.12, .17, q[..., 0])
            return d - .0085 * mix(np.abs(np.sin((q[..., 2] - .735) * np.pi / .068)) ** .6, np.abs(np.sin(s * np.pi / .070)) ** .6, arm)
        f = M(f0)
        def collar(p):
            r = np.sqrt((p[..., 0] / 1.05) ** 2 + (p[..., 1] - .006) ** 2); e = np.stack([np.abs(r - .092 - .10 * (p[..., 2] - 1.03)) - .015, np.abs(p[..., 2] - 1.040 - .10 * p[..., 1]) - .034], -1) + .013
            return smax(np.minimum(e.max(-1), 0) + norm(np.maximum(e, 0)) - .013, -box(p, (0, -.13, 1.05), (.012 + .30 * np.maximum(p[..., 2] - 1.01, 0), .08, .12), .004), .010)
        hem = M(lambda q: smax(np.abs(shell(q, .690, .158, .10, neck=.02, bore=.018)) - .012, np.abs(q[..., 2] - .722) - .020, .008)); cuff = M(lambda q: band(q, .384, .068, .020, .011))
        zipper = lambda p: smax(np.abs(f(p) - .001) - .0075, np.maximum(np.abs(p[..., 0]) - .0085, np.maximum(p[..., 1], np.abs(p[..., 2] - .868) - .148)), .003)
        parts = [piece(f, 5600, CLOTH), piece(collar, 1000, COLLAR, (-.14, -.13, .97), (.14, .13, 1.11), .0052, bone='Chest'), piece(hem, 900, CUFF, coat=.25), piece(cuff, 900, CUFF, (-.52, -.12, .60), (.52, .12, .86)),
                 piece(zipper, 420, HARD, (-.03, -.22, .70), (.03, 0, 1.04), .0045)]
    elif kind == 'outfit-sailor':
        f = M(lambda q: smin(shell(q, .720, .178, .096), sleeve(q, .128, .072, 0, .082, puff=.022), .030))
        def flap(p):
            b = f(p); back = p[..., 1] > 0; wide = np.maximum(np.abs(p[..., 0]) - .132, .915 - p[..., 2]); q = mirror(p); front = np.maximum(np.abs(q[..., 0] - .020 - .62 * np.maximum(p[..., 2] - .905, 0)) - .036, .915 - p[..., 2])
            return smax(np.abs(b - .012) - .0085, np.where(back, wide, front), .008)
        bow = M(lambda q: smin(ellipsoid(q, (.040, -.150, .905), (.040, .017, .026)), ellipsoid(q, (0, -.155, .905), (.016, .018, .017)), .006)); tail = M(lambda q: cone(q, (.012, -.152, .895), (.036, -.168, .825), .009, .017))
        parts = [piece(f, 4600, CLOTH, coat=.3), piece(flap, 1900, COLLAR, (-.17, -.22, .89), (.17, .18, 1.08), .0056), piece(lambda p: smin(bow(p), tail(p), .006), 1100, SCARF, (-.10, -.20, .79), (.10, -.10, .95), .0045, bone='Chest')]
    elif kind == 'outfit-sport':     # sleeveless jersey over a snug base
        f = M(lambda q: smin(shell(q, .690, .178, .100, sh=.058), sleeve(q, .034, .070, 0, .084), .025)); base = M(lambda q: sleeve(q, .285, .060, .058, .057, .006)); c = M(lambda q: ringneck(q, .074, 1.026, .0135))
        parts = [piece(f, 4300, CLOTH, coat=.35), piece(base, 1500, TRIM, (-.50, -.12, .66), (.50, .12, 1.09)), piece(c, 700, COLLAR, (-.11, -.12, .98), (.11, .12, 1.08), .0045)]
    else: raise ValueError(kind)
    m = Mesh.join(parts); m.loose = (step(.80, .68, m.v[:, 2]) * .35).astype(F)
    return m, f

# ---------------------------------------------------------------- cloth paint
SET = {'shirt-coral': dict(base='fff4e6', two='ff7a5c', dark='2f3a66', acc='ffc94d'), 'shirt-reef': dict(base='25406e', two='2fd0c8', dark='14233f', acc='e9ff5a'),
       'shirt-dune': dict(base='f6e3c1', two='c98a5a', dark='5a4334', acc='7fd3c9'), 'outfit-hoodie': dict(base='f4f1ff', two='6a5acd', dark='2c2750', acc='ffcf4a'),
       'outfit-jacket': dict(base='ffffff', two='26304f', dark='171d33', acc='ffd23f'), 'outfit-sailor': dict(base='fdfdff', two='2c3f7c', dark='1b2750', acc='ff6f7d'),
       'outfit-sport': dict(base='ffffff', two='262b45', dark='171a2c', acc='c6ff3d')}
def polar(p): return np.arctan2(p[:, 0], -p[:, 1])
def wave_line(x, y, amp, length, half): return edge(np.abs(y - amp * np.sin(x * 2 * np.pi / length)) - half, .0009)
def shell_print(x, y, r):
    """Fan shell: the crew's badge. Signed coverage of fill and of its ribs."""
    a = np.arctan2(x, y + r * .55); d = np.sqrt(x ** 2 + (y + r * .55) ** 2); rim = r * (1.45 + .07 * np.abs(np.cos(a * 5.6)))
    f = edge(np.maximum(d - rim, np.abs(a) - .98), .0012); rib = f * step(.055, .025, np.abs(((a * 5.6 / np.pi) % 1) - .5)) * step(r * .35, r * .6, d)
    return f, rib

def top_paint(kind, T, field):
    p, n, part = T['p'], T['n'], T['part']; q = mirror(p); N = len(p); c = SET[kind]; base, two, dark, acc = (rgb(c[k]) for k in ('base', 'two', 'dark', 'acc'))
    ao = occlusion(field, p, n, .055); s, ang, _ = along(q); arm = step(.0, .02, s) * step(.150, .185, q[:, 0]); front = p[:, 1] < 0; x, z = p[:, 0], p[:, 2]; a = polar(p)
    col = np.tile(base, (N, 1)); team = np.zeros(N, F); gloss = np.full(N, .10, F); glow = np.zeros(N, F)
    is_ = lambda k: part == k
    def lay(colour, m, dye=None):
        nonlocal col, team
        col = over(col, colour, m); team = team * (1 - m) + (0 if dye is None else dye) * m
    white = V(1, 1, 1)
    if kind == 'shirt-coral':
        lay(white, step(.05, .062, s) * arm, 1.); hem = step(.722, .720, z) * (1 - arm); lay(white, hem, 1.); lay(two, is_(COLLAR) * 1., .0)
        back = (~front) * (1 - arm); f, r = shell_print(x, z - .855, .062); lay(white, f * back, 1.); lay(base, r * back)
        f, r = shell_print(x - .058, z - .905, .021); lay(two, f * front); lay(base, r * front)
        lay(dark, step(.0028, .0014, np.abs(s - .055)) * arm); lay(dark, step(.0026, .0012, np.abs(z - .7245)) * (1 - arm))
    elif kind == 'shirt-reef':
        lay(white, arm, 1.); seam = q[:, 0] + .62 * (z - .985); lay(white, step(.128, .132, seam) * step(.80, .84, z), 1.)
        lay(acc, step(.0050, .0036, np.abs(seam - .128)) * step(.80, .84, z)); lay(two, is_(COLLAR) * 1.)
        for i, h in enumerate((.775, .800, .825)): lay(two if i % 2 else acc, wave_line(a * .13, z - h, .0055, .052, .0034) * (1 - arm))
        lay(dark, step(.262, .270, s) * arm); lay(acc, step(.004, .0028, np.abs(s - .262)) * arm); gloss[:] = .45
    elif kind == 'shirt-dune':
        wrap = p[:, 0] * .82 + (z - .86) * .60; lay(two, step(.004, .0025, np.abs(wrap)) * front * (1 - arm)); lay(mix(base, two, .22), step(-.001, .001, wrap) * front * (1 - arm))
        lay(two, step(.170, .173, s) * arm); lay(white, step(.012, .010, np.abs(s - .150)) * arm, 1.); lay(two, step(.700, .698, z + .12 * p[:, 1] * 0) * (1 - arm))
        lay(white, step(.0095, .0082, np.abs(z - .722)) * (1 - arm), 1.)
        for i in range(7): lay(acc, edge(np.abs(((a * 7 / np.pi + i) % 2) - 1) * .02 + np.abs(z - .722) - .0052, .001) * (1 - arm) * (i == 0))
        lay(white, is_(SCARF) * 1., 1.); lay(base, is_(SCARF) * step(.10, .02, np.abs(np.sin(a * 9 + z * 55))) * .55)
    elif kind == 'outfit-hoodie':
        lay(white, (is_(HOOD) | is_(CUFF)) * 1., 1.); lay(white, step(.150, .154, s) * step(.262, .258, s) * arm, 1.); lay(two, step(.0042, .003, np.abs(np.abs(s - .206) - .060)) * arm)
        inner = is_(HOOD) * step(.35, .7, n[:, 2]) * step(1.00, 1.03, z) * (p[:, 1] > -.02); lay(two, inner)
        lay(mix(base, two, .16), is_(POCKET) * 1.); lay(acc, is_(HARD) * 1.); back = (~front) * is_(CLOTH) * (1 - arm)
        lay(white, edge(np.abs(np.sqrt(x ** 2 + (z - .838) ** 2) - .052) - .0065) * back, 1.); lay(white, wave_line(x, z - .838, .011, .046, .0062) * edge(np.sqrt(x ** 2 + (z - .838) ** 2) - .046) * back, 1.)
        rib = is_(CUFF) * step(.35, .05, np.abs(np.sin(np.where(q[:, 0] > .3, ang * 16, a * 42)))); col = col * (1 - .20 * rib)[:, None]
    elif kind == 'outfit-jacket':
        body_ = is_(CLOTH) * 1.; lay(white, body_, 1.); lay(two, body_ * arm * step(.040, .044, s)); lay(two, body_ * step(.945, .949, z) * (1 - arm)); lay(acc, body_ * step(.0045, .0034, np.abs(z - .947)) * (1 - arm)); lay(acc, body_ * step(.0045, .0034, np.abs(s - .042)) * arm)
        lay(two, (is_(CUFF) | is_(COLLAR)) * 1.); lay(acc, is_(HARD) * 1.); f, r = shell_print(x, z - .842, .046); back = (~front) * is_(CLOTH) * (1 - arm); lay(base, f * back); lay(two, r * back)
        gloss[is_(CLOTH)] = .62; rib = is_(CUFF) * step(.35, .05, np.abs(np.sin(np.where(q[:, 0] > .3, ang * 16, a * 42)))); col = col * (1 - .25 * rib)[:, None]
    elif kind == 'outfit-sailor':
        flap = is_(COLLAR) * 1.; lay(white, flap, 1.); d = np.where(p[:, 1] > 0, np.minimum(.132 - q[:, 0], z - .915), np.minimum(.036 - np.abs(q[:, 0] - .020 - .62 * np.maximum(z - .905, 0)), z - .915))
        for h in (.014, .024): lay(base, flap * step(.0034, .0022, np.abs(d - h)))
        lay(white, step(.108, .111, s) * arm, 1.); lay(base, step(.003, .002, np.abs(s - .117)) * arm); lay(two, step(.742, .740, z) * (1 - arm) * is_(CLOTH)); lay(base, step(.003, .002, np.abs(z - .732)) * (1 - arm) * is_(CLOTH)); lay(acc, is_(SCARF) * 1.)
    elif kind == 'outfit-sport':
        lay(white, is_(CLOTH) * 1., 1.); side = np.abs(np.abs(a) - np.pi / 2) - .30; lay(two, edge(side * .15, .001) * is_(CLOTH) * (1 - arm)); lay(acc, step(.0045, .0032, np.abs(side * .15)) * is_(CLOTH) * (1 - arm))
        lay(two, (is_(TRIM) | is_(COLLAR)) * 1.); lay(acc, is_(TRIM) * step(.0050, .0036, np.abs(s - .262))); lay(acc, is_(CLOTH) * step(.004, .003, np.abs(z - .706)) * (1 - arm))
        def digit(u, v):         # a big rounded 4, one number per side of the match
            k = lambda ax, ay, bx, by: norm(np.column_stack([u, v]) - V(ax, ay) - np.clip(((np.column_stack([u, v]) - V(ax, ay)) @ (V(bx, by) - V(ax, ay))) / ((V(bx, by) - V(ax, ay)) @ (V(bx, by) - V(ax, ay))), 0, 1)[:, None] * (V(bx, by) - V(ax, ay)))
            return np.minimum(np.minimum(k(.010, .046, -.032, -.012), k(-.032, -.012, .034, -.012)), k(.016, .014, .016, -.046))
        g = digit(-x, z - .850); back = (~front) * is_(CLOTH) * (1 - arm); lay(two, edge(g - .0135) * back); lay(base, edge(g - .0085) * back); g = digit(x * 1.9, (z - .885) * 1.9); f = front * is_(CLOTH) * (1 - arm); lay(base, edge(g - .0100) * f)
    knit = noise(p, 520) * .5 + np.sin(z * 2400) * np.sin((a * .13 + s) * 2400) * .25 + .25
    col = col * (1 + (knit - .5) * .05)[:, None]; k = np.clip(1 - ao, 0, 1) ** 1.1; col = col * mix(V(1, 1, 1), V(.52, .46, .62), k[:, None]); sag = noise(p * V(1, 1, .45), 26, 2); col = col * (1 + (sag - .5) * .07)[:, None]
    return np.clip(col, 0, 1), np.zeros(N, F), np.column_stack([team, gloss, glow])
