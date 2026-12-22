"""Neoul: an original sea-slug people. Shapes, weights and paint for the crew bodies and crests.

Species marks: a breaking-wave curl on the brow, two ringed feelers, a frilled mantle
instead of hair, and a gill flower at the tail. Skin is pastel with ringed spots.
"""
from kit import *

HEAD, NECK, HAND, FOOT, TRUNK, PLUME, GLOVE, SHORTS, LIMB = range(9)
CAP, FRILL, FEELER, CURL, SPIKE = range(20, 25)

def rgb(h): return V(*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
CREW = {
    'Popo': dict(head=(1., 1., 1.), jowl=1.0, eye=dict(x=.119, z=-.040, a=.060, b=.074, n=2.25, slant=.0, lash=.15),
                 skin='ffe3cc', deep='ffa988', spot='ff9d86', blush='ff8f8f', iris=('5a2a18', 'ffb347'), mouth='omega',
                 glove='fff7e6', cuff='ff8a5c', boot='fff3dc', sole='3a3357', trim='ffb52e', shorts='3b4a7a', hem='ffd166', leg=1.0),
    'Duru': dict(head=(1.05, 1.01, .965), jowl=1.05, eye=dict(x=.123, z=-.040, a=.061, b=.064, n=2.6, slant=.22, lash=.0),
                 skin='b8ecdc', deep='63c4b4', spot='1f9c98', blush='ff9a86', iris=('0d2a5a', '35d0ff'), mouth='smirk',
                 glove='24345c', cuff='c8f135', boot='2b3a66', sole='f3f6ff', trim='c8f135', shorts='1f2a4a', hem='c8f135', leg=1.10),
    'Miru': dict(head=(.955, .985, 1.03), jowl=.93, eye=dict(x=.114, z=-.038, a=.056, b=.078, n=2.1, slant=.08, lash=1.),
                 skin='dccbfa', deep='a98be6', spot='7a55c9', blush='ff8fc0', iris=('3a1660', 'ff7ad1'), mouth='soft',
                 glove='4a3276', cuff='ffd98a', boot='5a3f8f', sole='fff1d6', trim='ffd98a', shorts='38265e', hem='ffd98a', leg=.94),
}
HC = V(0, -.005, 1.350)          # skull centre, bind space

# ---------------------------------------------------------------- body fields
def head_field(c):
    s = V(*c['head']); j = c['jowl']
    def f(p):
        a = ellipsoid(p, HC + V(0, .012, .036), V(.262, .250, .224) * s)
        b = ellipsoid(p, HC + V(0, -.012, -.056), V(.284 * j, .240, .170) * s)
        d = smin(a, b, .10)
        n = ellipsoid(p, HC + V(0, -.236, -.052), (.030, .022, .020))     # a hint of a muzzle
        return smin(d, n, .055)
    return f
def neck_field(p): return cone(p, (0, .010, 1.0), (0, .006, 1.17), .056, .060)

def hand_field(p):
    """Left hand in bind pose. Three soft fingers and a thumb, glove cuff at the wrist."""
    h = J['HandL']; a, n, s = PALM
    def at(x, y, z): return h + a * x + s * y + n * z
    q = np.stack([(p - h) @ a, (p - h) @ s, (p - h) @ n], -1)
    d = ellipsoid(q, (.050, 0, .000), (.062, .060, .037))
    for y, l, r in FINGERS:
        d = smin(d, cone(q, (.074, y * .92, .000), (.074 + l * .5, y * 1.10, .004), r * 1.04, r), .014)
        d = smin(d, cone(q, (.074 + l * .5, y * 1.10, .004), (.074 + l, y * 1.22, .012), r, r * .93), .010)
    d = smin(d, cone(q, (.028, -.040, .006), (.060, -.082, .018), .027, .0245), .016)
    d = smin(d, cone(q, (.060, -.082, .018), (.088, -.094, .024), .0245, .022), .010)
    cuff = np.maximum(cone(q, (-.075, 0, 0), (.004, 0, 0), .066, .050), -(q[..., 0] + .066))
    cuff = smax(cuff, -(q[..., 0] + .066), .012)
    bore = cone(q, (-.12, 0, 0), (-.045, 0, 0), .058, .050)
    cuff = smax(cuff, -bore, .006)
    lip = np.sqrt((np.sqrt(q[..., 1] ** 2 + q[..., 2] ** 2) - .0605) ** 2 + (q[..., 0] + .060) ** 2) - .0095
    return smin(smin(d, cuff, .020), lip, .006)
_a = unit(V(.068, 0, -.087)); PALM = (_a, unit(V(-.087, 0, -.068)), V(0, 1, 0))
FINGERS = ((-.036, .070, .0225), (.001, .077, .0235), (.037, .066, .0215))

def boot_field(p):
    x = p[..., 0]; q = p.copy(); q[..., 0] = x - .116
    shaft = cone(q, (0, .006, .09), (-.008, -.012, .262), .074, .080)
    foot = ellipsoid(q, (0, -.045, .080), (.080, .150, .074))
    toe = ellipsoid(q, (.002, -.118, .070), (.088, .088, .064))
    d = smin(smin(shaft, foot, .05), toe, .045)
    d = smax(d, .022 - q[..., 2], .010)
    top = q[..., 2] - .276
    d = smax(d, top, .008)
    d = smax(d, -cone(q, (-.006, -.008, .215), (-.009, -.012, .34), .066, .072), .006)
    r = np.sqrt((q[..., 0] + .008) ** 2 + (q[..., 1] + .012) ** 2)
    d = smin(d, np.sqrt((r - .080) ** 2 + ((q[..., 2] - .262) * .72) ** 2) - .0145, .006)   # rolled cuff
    t = np.clip((q[..., 1] - .024) / (-.115 - .024), 0, 1)
    flat = np.sqrt(q[..., 0] ** 2 + (q[..., 1] - mix(.024, -.115, t)) ** 2) - mix(.080, .090, t)
    h = np.abs(q[..., 2] - .019) - .019
    e = np.stack([flat + .010, h + .010], -1)
    sole = np.minimum(e.max(-1), 0) + norm(np.maximum(e, 0)) - .010
    # tread notches along the rim
    ang = np.arctan2(q[..., 0], -(q[..., 1] + .045)); sole = sole + .0035 * step(.5, .9, np.cos(ang * 14)) * step(.030, .012, q[..., 2])
    return smin(d, sole, .005)

def shorts_field(c):
    k = c['leg']
    def f(p):
        q = mirror(p)
        hip = ellipsoid(q, (0, .006, .660), (.158, .130, .104))
        leg = cone(q, (.082, .002, .625), (.112, -.018, .455), .092 * k, .104 * k)
        d = smin(hip, leg, .045)
        cut = -(q[..., 2] - .462 - .10 * (q[..., 0] - .11))
        d = smax(d, cut, .012)
        return smax(d, -cone(q, (.108, -.014, .525), (.114, -.020, .40), .082 * k, .095 * k), .006)
    return f
def leg_field(c):
    k = c['leg']
    def f(p):
        return smin(cone(p, J['ThighL'] - V(0, 0, .03), J['ShinL'], .078 * k, .064 * k),
                    cone(p, J['ShinL'], J['FootL'] + V(0, 0, .09), .064 * k, .057 * k), .02)
    return f
def arm_field(c):
    k = .5 + .5 * c['leg']
    return lambda p: smin(cone(p, J['ArmL'], J['ForeL'], .056 * k, .048 * k), cone(p, J['ForeL'], J['HandL'], .048 * k, .044 * k), .02)
def trunk_field(p):
    return smin(smin(cone(p, (0, 0, .70), (0, .0, .985), .108, .080), cone(mirror(p), (.03, 0, .985), J['ArmL'], .060, .050), .05), neck_field(p), .03)

# ---------------------------------------------------------------- weights
LIMBS = {
    'arm': (('CollarL', 'ArmL', 'ForeL', 'HandL'),
            lambda a, b, c: [(a - .055, 'CollarL'), (a + .006, 'DeltoidL'), (a + .075, 'ArmL'), (b - .045, 'ArmL'), (b, 'ElbowL'),
                             (b + .045, 'ForeL'), (b + .115, 'TwistL'), (c - .006, 'WristL'), (c + .024, 'HandL')]),
    'leg': (('Hips', 'ThighL', 'ShinL', 'FootL'),
            lambda a, b, c: [(a - .02, 'Hips'), (a + .085, 'ThighL'), (b - .05, 'ThighL'), (b, 'KneeL'), (b + .05, 'ShinL'),
                             (c - .055, 'ShinL'), (c + .0, 'FootL')]),
}
def limb(p, kind):
    joints, plan = LIMBS[kind]; L = [float(norm(J[b] - J[a])) for a, b in zip(joints[:-1], joints[1:])]
    a = L[0]; b = a + L[1]; c = b + L[2]
    return chain(p, joints, plan(a, b, c))
def torso_weights(p, arms=True, coat=0.):
    w = hats(p[:, 2], [(.690, 'Hips'), (.785, 'Spine'), (.905, 'Chest'), (1.060, 'Chest'), (1.105, 'Neck')])
    if arms:
        for side in (1, -1):
            q = p * V(side, 1, 1); _, a = limb(q, 'arm')
            axis = unit(J['ForeL'] - J['ArmL']); s = (q - J['ArmL']) @ axis
            t = step(-.050, .045, s) * step(.075, .150, q[:, 0])
            if side < 0: a = {k[:-1] + 'R' if k[-1] == 'L' else k: v for k, v in a.items()}
            w = blend(w, a, t)
    if coat:
        for side, tag in ((1, 'L'), (-1, 'R')):
            t = coat * step(.74, .60, p[:, 2]) * step(.0, .09, p[:, 0] * side)
            w = blend(w, {'Thigh' + tag: np.ones(len(p), F)}, t)
    return w

def grip_keys(m, tag):
    """Curl fingers by bending two virtual knuckles. Returns absolute vertex positions."""
    h = J['HandL']; a, n, s = PALM; side = 1 if tag == 'L' else -1
    p = m.v * V(side, 1, 1); q = np.stack([(p - h) @ a, (p - h) @ s, (p - h) @ n], -1)
    def bend(q, plan):
        r = q.copy()
        for i, (y, l, rad) in enumerate(FINGERS):
            near = step(.021, .013, np.abs(q[:, 1] - y * mix(.92, 1.2, np.clip((q[:, 0] - .074) / l, 0, 1))))
            a1, a2, fan = plan[i]
            z0 = q[:, 2]; x = q[:, 0]; k1, k2 = .070, .070 + l * .48
            t1 = step(k1 - .014, k1 + .014, x) * near; t2 = step(k2 - .010, k2 + .010, x) * near
            # distal segment first, then the whole finger about the knuckle
            X, Z = x.copy(), z0.copy()
            c, d = np.cos(a2 * t2), np.sin(a2 * t2); X, Z = k2 + (X - k2) * c - Z * d, (X - k2) * d + Z * c
            X, Z = np.where(t2 > 0, X, x), np.where(t2 > 0, Z, z0)
            c, d = np.cos(a1 * t1), np.sin(a1 * t1); X2, Z2 = k1 + (X - k1) * c - Z * d, (X - k1) * d + Z * c
            hit = near > .001
            r[hit, 0] = X2[hit]; r[hit, 2] = Z2[hit]; r[:, 1] += np.where(hit, fan * t1 * (x - k1), 0)
        th = plan[3]; t = step(-.040, -.062, q[:, 1]) * step(.012, .040, q[:, 0])
        base = V(.030, -.046, .008); u = r[:, :3] - base
        c, d = np.cos(th[0] * t), np.sin(th[0] * t); y, z = u[:, 1] * c + u[:, 2] * d, -u[:, 1] * d + u[:, 2] * c
        c, d = np.cos(th[1] * t), np.sin(th[1] * t); x2, y2 = u[:, 0] * c - y * d, u[:, 0] * d + y * c
        T = base + np.column_stack([x2, y2, z]); r = np.where((t > 0)[:, None], T, r)
        return r
    plans = {'Grip': [(1.42, 1.38, 0), (1.46, 1.42, 0), (1.42, 1.38, 0), (1.25, -.15)],
             'Peace': [(-.06, .0, -.42), (-.06, 0, .30), (1.55, 1.45, 0), (1.35, -.2)],
             'Spread': [(-.12, -.05, -.34), (-.12, -.05, 0), (-.12, -.05, .34), (-.25, .25)]}
    out = {}
    for k, plan in plans.items():
        r = bend(q, plan); w = h + r[:, :1] * a + r[:, 1:2] * s + r[:, 2:] * n
        out[k + tag] = w * V(side, 1, 1)
    return out

# ---------------------------------------------------------------- parts
def petal_ring(center, axis, up, count, length, width, spread, part, bone, waves=2.2, twist=0.):
    out = []; side = unit(np.cross(axis, up))
    for i in range(count):
        ang = mix(-spread, spread, i / (count - 1)); d = unit(axis * .62 + up * np.cos(ang) + side * np.sin(ang))
        nt = 15; t = np.linspace(0, 1, nt); L = length * (1 - .16 * abs(ang) / spread)
        curve = unit(axis * 1. - up * .15)
        mid = center + d * (L * t)[:, None] + curve * (.34 * L * t ** 2)[:, None]
        across = unit(np.cross(d, curve)); w = width * np.sin(np.pi * np.clip(t * .90 + .08, 0, 1)) ** .75
        nv = 9; v = np.linspace(-1, 1, nv); nrm = unit(np.cross(across, d))
        rip = .20 * width * np.sin(2 * np.pi * waves * t)[:, None] * np.abs(v)[None] ** 2 * np.sign(v)[None]
        cup = -.35 * width * (v ** 2)[None] * np.sin(np.pi * t)[:, None]
        base = mid[:, None] + across * (w[:, None] * v[None])[..., None] + nrm * (rip + cup)[..., None]
        th = (.0065 * (1 - .55 * np.abs(v) ** 3))[None, :, None]
        ring = np.concatenate([base + nrm * th, (base - nrm * th)[:, ::-1]], 1)
        m = sheet(ring, part, closed_v=True)
        m.uvw[:, 0] = np.repeat(t, 2 * nv); m.uvw[:, 1] = np.tile(np.concatenate([np.abs(v), np.abs(v)[::-1]]), nt); m.uvw[:, 2] = i
        m.loose = np.repeat(.75 * t ** 1.3, 2 * nv).astype(F)
        c = m.v - (mid[:, None] * np.ones((1, 2 * nv, 1))).reshape(-1, 3)
        if (m.n * c).sum() < 0: m.f = m.f[:, ::-1]; m.n = -m.n
        m.w = {bone: np.ones(len(m.v), F)}
        out.append(m)
    return Mesh.join(out)

def body(name, detail=1.):
    c = CREW[name]; k = detail; parts = []
    hf = head_field(c)
    head = solid(lambda p: smin(hf(p), neck_field(p), .03), (-.34, -.31, 1.02), (.34, .30, 1.645), .0075, int(3600 * k), HEAD)
    ang = np.arctan2(head.v[:, 0], -(head.v[:, 1] - .02)); front = head.v[:, 1] < .06
    head.face = np.column_stack([ang * .262, head.v[:, 2] - HC[2]]).astype(F); head.on = front.astype(F)
    t = step(1.060, 1.140, head.v[:, 2]); head.w = {'Neck': 1 - t, 'Head': t}
    parts.append(head)
    glove = solid(hand_field, (.38, -.13, .50), (.60, .09, .80), .0042, int(2300 * k), GLOVE)
    _, w = limb(glove.v, 'arm'); q = (glove.v - J['HandL']) @ PALM[0]
    glove.w = blend(w, {'HandL': np.ones(len(q), F)}, step(-.030, .012, q)); parts += [glove, glove.mirrored()]
    boot = solid(boot_field, (0, -.24, -.02), (.24, .14, .31), .0058, int(2100 * k), FOOT)
    t = step(-.055, -.118, boot.v[:, 1]) * step(.16, .11, boot.v[:, 2]); s = step(.115, .245, boot.v[:, 2])
    boot.w = {'ToeL': t * (1 - s), 'FootL': (1 - t) * (1 - s), 'ShinL': s}; parts += [boot, boot.mirrored()]
    sh = solid(shorts_field(c), (-.27, -.17, .42), (.27, .17, .79), .0075, int(1500 * k), SHORTS)
    w = {'Hips': np.ones(len(sh.v), F)}
    for side, tag in ((1, 'L'), (-1, 'R')):
        t = step(.0, .055, sh.v[:, 0] * side) * step(.665, .560, sh.v[:, 2]); w = blend(w, {'Thigh' + tag: np.ones(len(sh.v), F)}, t)
    sh.w = w; parts.append(sh)
    leg = solid(leg_field(c), (0, -.15, .17), (.22, .12, .72), .0085, int(520 * k), LIMB); _, leg.w = limb(leg.v, 'leg')
    arm = solid(arm_field(c), (.08, -.10, .60), (.56, .10, 1.09), .0085, int(620 * k), LIMB); _, arm.w = limb(arm.v, 'arm')
    parts += [leg, leg.mirrored(), arm, arm.mirrored()]
    tr = solid(trunk_field, (-.24, -.15, .62), (.24, .15, 1.13), .010, int(500 * k), TRUNK); tr.w = torso_weights(tr.v); parts.append(tr)
    parts.append(petal_ring(V(0, .118, .690), unit(V(0, 1, .05)), V(0, 0, 1), 7, .165, .036, 1.95, PLUME, 'Hips'))
    m = Mesh.join(parts)
    keys = {}
    for tag, side in (('R', -1), ('L', 1)):
        sel = (m.part == GLOVE) & (m.v[:, 0] * side > 0); sub = Mesh(m.v[sel], np.zeros((0, 3), int), m.n[sel], 0)
        for n, co in grip_keys(sub, tag).items():
            full = m.v.copy(); full[sel] = co; keys[n] = full
    field = lambda p: np.minimum.reduce([hf(p), neck_field(p), boot_field(mirror(p)), shorts_field(c)(p), leg_field(c)(mirror(p)), hand_field(mirror(p))])
    return m, keys, field

# ---------------------------------------------------------------- crests
def head_ray(hf, d, r0=.36):
    """March inward along unit directions d until the skull surface."""
    t = np.full(len(d), r0, F); o = HC + V(0, 0, .01)
    for _ in range(40): t -= np.clip(hf(o + d * t[:, None]), -.02, .05) * .9
    return o + d * t[:, None]
def crown_dir(az, pol):
    """az=0 faces forward. The mantle's pole leans back so the brow sits higher than the nape."""
    lean = .42; v = np.stack([np.sin(pol) * np.sin(az), -np.sin(pol) * np.cos(az), np.cos(pol)], -1)
    c, s = np.cos(lean), np.sin(lean)
    return np.stack([v[..., 0], v[..., 1] * c + v[..., 2] * s, -v[..., 1] * s + v[..., 2] * c], -1).astype(F)
def keyed(az, table):
    """Smooth periodic interpolation of (angle in degrees, value), mirrored left to right."""
    a = np.abs((np.degrees(az) + 180) % 360 - 180); xs, ys = zip(*table)
    i = np.clip(np.searchsorted(xs, a, 'right') - 1, 0, len(xs) - 2); xs, ys = np.array(xs, float), np.array(ys, float)
    t = np.clip((a - xs[i]) / (xs[i + 1] - xs[i]), 0, 1); t = t * t * (3 - 2 * t)
    return ys[i] + (ys[i + 1] - ys[i]) * t

def mantle(hf, border, fringe=(), thick=.018, n=150, nt=11, part=CAP):
    """Cap that hugs the skull and rolls under at its border. fringe=[(angle, half width, depth, skew, point)] in degrees."""
    az = np.linspace(-np.pi, np.pi, n, endpoint=False)
    edge = keyed(az, border) * np.pi / 180
    drop = np.zeros(n)
    for a, w, h, skew, point in fringe:
        x = ((np.degrees(az) - a + 180) % 360 - 180) / w; u = np.where(x < skew, (x - skew) / (1 + skew), (x - skew) / (1 - skew))
        drop = np.maximum(drop, h * np.maximum(1 - np.abs(np.clip(u, -1, 1)) ** point, 0) ** (1 / point) * (np.abs(x) < 1))
    edge = edge + np.radians(drop)
    prof = np.concatenate([np.linspace(.02, 1, nt), [1.012, 1.006, .985, .93]])
    lift = np.concatenate([thick * (1 + .35 * step(.55, .95, np.linspace(.02, 1, nt))), [thick * .92, thick * .35, -.002, -.004]])
    P = np.empty((n, len(prof), 3), F); N = P.copy()
    for j, (t, h) in enumerate(zip(prof, lift)):
        d = crown_dir(az, edge * t); q = head_ray(hf, d); g = unit(gradient(hf, q, .004)); P[:, j] = q + g * h; N[:, j] = g
    m = sheet(P, part, closed_u=True)
    m.uvw[:, 0] = np.repeat(az / np.pi, len(prof)); m.uvw[:, 1] = np.tile(prof, n)
    a = m.v - HC
    if (m.n * a).sum() < 0: m.f = m.f[:, ::-1]; m.n = -m.n
    # close the crown with a fan
    m = Mesh(np.vstack([m.v, P[:, 0].mean(0)[None] + V(0, 0, .0006)]), np.vstack([m.f, np.column_stack([np.arange(n) * len(prof), (np.arange(n) + 1) % n * len(prof), np.full(n, len(m.v))])]),
             np.vstack([m.n, unit(P[:, 0].mean(0) - HC)[None]]), part)
    m.uvw[:-1, 0] = np.repeat(az / np.pi, len(prof)); m.uvw[:-1, 1] = np.tile(prof, n)
    f = m.f[-n:]; a = np.cross(m.v[f[:, 1]] - m.v[f[:, 0]], m.v[f[:, 2]] - m.v[f[:, 0]])
    if (a * m.n[-1]).sum() < 0: m.f[-n:] = f[:, ::-1]
    root = P[:, nt - 1] - N[:, nt - 1] * thick * .45; nrm = N[:, nt - 1]
    tang = unit(np.roll(P[:, nt - 1], -1, 0) - np.roll(P[:, nt - 1], 1, 0)); down = unit(np.cross(tang, nrm))
    down = np.where(((P[:, nt - 1] - P[:, nt - 3]) * down).sum(-1, keepdims=True) < 0, -down, down)
    return m, az, root, nrm, down

def feelers(hf, az=.86, pol=.62, length=.215, lean=.46, back=-.02, curl=.0, size=1.30, droop=0., rings=5.5):
    """Ringed stalks. Returned as (field, bounds) pairs for the left side."""
    d = crown_dir(np.array([az]), np.array([pol])); o = head_ray(hf, d)[0]
    up = unit(V(lean, back, 1.)); side = V(1, 0, 0)
    ctrl = [o - up * .02, o + up * length * .30, o + up * length * .66 + side * curl * .35 * length + V(0, -.012, -droop * .2),
            o + up * length + side * curl * length + V(0, -.030, -droop)]
    path = spline(ctrl, 9); t = np.linspace(0, 1, len(path))
    rad = size * (.0155 - .003 * np.sin(np.pi * np.clip(t * 1.9, 0, 1)) + .0125 * step(.40, .72, t) - .0095 * step(.86, 1., t))
    def f(p):
        a = path[:-1]; best = np.full(p.shape[:-1], 9, F); s = np.zeros_like(best)
        for i in range(len(path) - 1):
            e = path[i + 1] - path[i]; L = float(e @ e); u = np.clip(((p - path[i]) @ e) / L, 0, 1)
            q = norm(p - path[i] - u[..., None] * e) - mix(rad[i], rad[i + 1], u); hit = q < best
            best = np.where(hit, q, best); s = np.where(hit, (i + u) / (len(path) - 1), s)
        ring = np.cos((s - .44) * 2 * np.pi * rings / .56) * step(.40, .50, s) * step(1., .90, s)
        return best - .0034 * size * ring
    lo = path.min(0) - .045; hi = path.max(0) + .045
    return f, lo, hi, path

def feeler_mesh(hf, tris=900, **kw):
    f, lo, hi, path = feelers(hf, **kw)
    m = solid(f, lo, hi, .0036, tris, FEELER)
    q = path[None] - m.v[:, None]; s = np.argmin((q * q).sum(-1), 1) / (len(path) - 1)
    m.uvw[:, 0] = s; m.loose = (.92 * s ** 1.5).astype(F)
    return Mesh.join([m, m.mirrored()])

def wave_curl(hf, scale=1.15, flip=1, part=CURL, tris=1000, pol=46):
    """The species mark: a cresting wave above the brow, seen as an open spiral from the front."""
    o = head_ray(hf, crown_dir(np.array([0.]), np.array([np.radians(pol)])))[0]
    pts = [(-.100, .050, -.050), (-.066, .016, .012), (-.012, -.014, .066), (.052, -.030, .082), (.100, -.040, .050), (.102, -.046, .004), (.066, -.048, -.012), (.042, -.046, .012), (.056, -.043, .032)]
    path = spline([o + V(x * flip, y, z) * scale for x, y, z in pts], 7); t = np.linspace(0, 1, len(path))
    rad = scale * mix(.052, .0125, step(.0, .86, t) ** .85)
    f = lambda p: tube(p, path, rad, squash=((0, 1, .1), 1.25))
    m = solid(f, path.min(0) - .08, path.max(0) + .08, .0050, tris, part)
    q = path[None] - m.v[:, None]; m.uvw[:, 0] = np.argmin((q * q).sum(-1), 1) / (len(path) - 1); m.loose = (.16 * m.uvw[:, 0]).astype(F)
    return m, f

def spikes(specs, tris, blend_k=.016, voxel=.0058, part=SPIKE):
    """Smoothly merged cerata. specs=[(control points, base radius, tip radius, squash)]"""
    items = []
    for ctrl, r0, r1, sq in specs:
        path = spline(ctrl, 6); t = np.linspace(0, 1, len(path))
        items.append((path, mix(r0, r1, t ** 1.15) * (1 + .20 * np.sin(np.pi * t)), sq))
    def f(p):
        d = np.full(p.shape[:-1], 9, F)
        for path, rad, sq in items:
            pad = float(rad.max()) + 2.5 * blend_k; near = ((p > path.min(0) - pad) & (p < path.max(0) + pad)).all(-1)
            if near.any(): d[near] = smin(d[near], tube(p[near], path, rad, squash=sq), blend_k)
        return d
    allp = np.vstack([i[0] for i in items]); m = solid(f, allp.min(0) - .07, allp.max(0) + .07, voxel, tris, part)
    best = np.full(len(m.v), 9., F); s = np.zeros(len(m.v), F)
    for path, rad, sq in items:
        q = path[None] - m.v[:, None]; e = np.sqrt((q * q).sum(-1)) - rad[None]; i = np.argmin(e, 1); e = e[np.arange(len(e)), i]
        hit = e < best; best = np.where(hit, e, best); s = np.where(hit, i / (len(path) - 1), s)
    m.uvw[:, 0] = s; m.loose = (.85 * s ** 1.6).astype(F)
    return m, f

def crest(kind, crew='Popo'):
    hf = head_field(CREW[crew]); out = []; o = lambda az, pol: head_ray(hf, crown_dir(np.array([np.radians(az)]), np.array([np.radians(pol)])))[0]
    if kind == 'popo':          # round bob with a scalloped fringe and a frilled hem
        m, az, root, nrm, down = mantle(hf, [(0, 72), (50, 80), (76, 104), (100, 116), (140, 116), (180, 112)],
                                        [(-54, 17, 17, .2, 2), (-26, 18, 23, .1, 2), (4, 18, 20, 0, 2), (33, 18, 24, -.1, 2), (59, 15, 14, -.2, 2)], thick=.021)
        w = keyed(az, [(0, .0), (56, .0), (84, .070), (125, .108), (180, .098)])
        out += [m, ruffle(root, unit(nrm * .80 + down * .72), unit(nrm * .72 - down * .80), w, 11, .025, .0100, FRILL, nt=6, closed=True, curl=.8),
                ruffle(root - down * .034 + nrm * .010, unit(nrm * 1. + down * .25), unit(nrm * .25 - down * 1.), w * .56, 9, .018, .0085, FRILL, nt=5, phase=1.3, closed=True, curl=.6),
                wave_curl(hf)[0], feeler_mesh(hf)]
    elif kind == 'duru':        # soft mohawk and two hand-like fans, after the blue glaucus
        m, az, root, nrm, down = mantle(hf, [(0, 68), (45, 78), (76, 98), (110, 108), (180, 106)],
                                        [(-50, 20, 20, -.5, 1.4), (-20, 22, 27, -.5, 1.4), (12, 20, 21, -.5, 1.4), (40, 18, 15, -.4, 1.4)], thick=.022)
        specs = []
        for pol, L, r in [(10, .105, .044), (-14, .125, .047), (-40, .120, .046), (-66, .100, .042), (-90, .078, .036)]:
            b = o(0, pol) if pol >= 0 else o(180, -pol); up = unit(b - HC); back = unit(V(0, 1., .15))
            specs.append(([b - up * .030, b + up * L * .45 + back * L * .10, b + up * L * .85 + back * L * .42, b + up * L * 1.0 + back * L * .80], r, .019, ((1, 0, 0), .84)))
        for sg in (1, -1):
            b = o(86 * sg, 78); outw = V(sg, 0, 0)
            for a, L, r in [(-14, .120, .024), (22, .160, .026), (56, .175, .027), (90, .155, .026), (126, .115, .023)]:
                a = np.radians(a); d = unit(V(.62 * sg, np.sin(a), np.cos(a))); tip = V(0, .10, .22)
                specs.append(([b - outw * .030, b + d * L * .42, b + d * L * .80 + tip * L * .12, b + d * L * 1.08 + tip * L * .42], r * 1.05, r * .72, None))
        sp, _ = spikes(specs, 6000, blend_k=.014)
        out += [m, sp, wave_curl(hf, scale=1.08, flip=-1)[0], feeler_mesh(hf, length=.165, lean=.62, back=.10, size=1.42, rings=4.5)]
    elif kind == 'miru':        # parted curtain and long side veils
        m, az, root, nrm, down = mantle(hf, [(0, 60), (22, 66), (60, 92), (90, 116), (140, 120), (180, 118)],
                                        [(-33, 33, 34, -.45, 1.8), (33, 33, 34, .45, 1.8), (-66, 14, 16, -.3, 1.8), (66, 14, 16, .3, 1.8)], thick=.020)
        w = keyed(az, [(0, .0), (62, .0), (90, .058), (180, .074)])
        out += [m, ruffle(root, unit(nrm * .55 + down * .9), unit(nrm * .9 - down * .55), w, 11, .016, .0095, FRILL, nt=5, closed=True, curl=.4)]
        for s in (1, -1):
            b = o(88 * s, 62)
            path = spline([b + V(-.02 * s, 0, .02), b + V(.050 * s, .012, .024), b + V(.098 * s, .014, -.074), b + V(.092 * s, -.002, -.190), b + V(.104 * s, -.020, -.300), b + V(.150 * s, -.030, -.372)], 12)
            t = np.linspace(0, 1, len(path)); rad = .047 * (np.sin(np.pi * np.clip(t * .80 + .20, 0, 1)) ** .7) + .012
            f = lambda p, path=path, rad=rad: tube(p, path, rad, squash=((0, 1, 0), .72))
            lock = solid(f, path.min(0) - .07, path.max(0) + .07, .0062, 1100, SPIKE)
            q = path[None] - lock.v[:, None]; lock.uvw[:, 0] = np.argmin((q * q).sum(-1), 1) / (len(path) - 1); lock.loose = (.95 * step(.12, 1., lock.uvw[:, 0])).astype(F)
            out.append(lock)
            sel = slice(6, len(path)); tn = unit(np.gradient(path, axis=0))[sel]; outw = unit(np.cross(tn, V(0, 1, 0)) * -s); outw = np.where((outw[:, :1] * s) < 0, -outw, outw)
            for sgn, ww, ph in ((1, .058, 0.), (-1, .036, 1.4)):
                r = ruffle(path[sel] + outw * sgn * rad[sel][:, None] * .72, outw * sgn, np.tile(V(0, -1, 0), (len(tn), 1)), ww, 6.5, .019, .009, FRILL, nt=5, phase=ph, taper=.12)
                r.loose = (.95 * step(.05, 1., r.uvw[:, 0]) * (.75 + .25 * r.uvw[:, 1])).astype(F); out.append(r)
        out += [wave_curl(hf, scale=1.12)[0], feeler_mesh(hf, length=.245, lean=.40, curl=.30, droop=.030, size=1.18, rings=6.5)]
    m = Mesh.join(out)
    m.v = m.v - J['Head']
    return m
