"""Popo's dive form, a small sea snail. run.ps1 form.py  writes popo-ripple.fbx, popo-ripple.png and QA/Snail/form.npz
Flags (second UV set): x = team dye, -1 = skin. y = gloss, -2 = eye, drawn without shading."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from shape import *
SOFT, FRILL, COIL, RIDGE, LOW, BOSS, FACE, EYE, LID, LASH, HORN, CURL = range(12)
HC, HR = V(0, -.255, .245), V(.176, .162, .158)
SHELL = Coil(.210, growth=.46, turns=2.6, girth=.425, depth=.52, dome=0, start=np.radians(248), hand=-1, keep=.42, tuck=.06, flare=0, sink=.80); SHELL_AT, SHELL_R = V(-.004, .140, .318), turn(0, 0, -41) @ turn(0, 17, 0) @ turn(0, 0, 90)
EYE_R, EYE_X, EYE_Z = .074, .080, HC[2] + .008
JOINTS_F = [('Root', None, (0, 0, 0)), ('Body', 'Root', (0, .06, .10)), ('Belly', 'Body', (0, .06, .0)), ('Neck', 'Body', (0, -.085, .14)), ('Head', 'Neck', (0, -.190, .195)), ('Shell', 'Body', (0, .10, .15)), ('Tail0', 'Body', (0, .22, .075)), ('Tail1', 'Tail0', (0, .325, .060)),
            ('Curl0', 'Head', (-.004, -.290, .378)), ('Curl1', 'Curl0', (-.020, -.300, .445))]
HORN_D = {s: unit(V(s * .50, -.13, .86)) for s in (1, -1)}; HORN_AT = {s: V(s * .092, -.225, .368) for s in (1, -1)}; HORN_L = .185
FRILLS = 10
def head(p):
    return smin(ellipsoid(p, HC, HR), ellipsoid(p, HC + V(0, -.040, -.052), (.150, .108, .086)), .06)
def opening(p):
    """Below zero inside the face opening, seen from the front."""
    x, z = p[..., 0], p[..., 2] - HC[2]; return ((((np.abs(x) / .142) ** 2.8 + (np.abs(z + .012) / .124) ** 2.8) ** (1 / 2.8)) - 1) * .125
def on_head(x, z, level=0.):
    """Point of the head surface seen from the front at x, z. Beyond the outline it goes round to the top."""
    d = unit(V(x, -np.sqrt(max(.03 - x * x - z * z, .0004)), z)[None]); return project(head, HC[None], d, level, .3)[0]
LOCKS = (((-.030, .160), (-.104, .098), (-.120, .040)), ((-.016, .164), (-.056, .128), (-.064, .078)), ((.004, .166), (.010, .132), (.014, .090)), ((.026, .162), (.070, .118), (.082, .064)), ((.060, .150), (.128, .084), (.144, .016)), ((-.062, .148), (-.144, .050), (-.156, -.034)))
def make_locks():
    out = []
    for a, b, c in LOCKS: k = spline([on_head(*a, -.026), on_head(*b, -.020), on_head(*c, -.014)], 5); out.append((k, np.interp(np.linspace(0, 1, len(k)), [0, .45, .8, 1], [.034, .040, .033, .019])))
    return out
def locks(p):
    d = np.full(p.shape[:-1], 9, F)
    for k, r in LOCK_PATHS: d = smin(d, tube(p, k, r), .007)
    return d
def lock_tip(p):
    """1 at the end of a lock, 0 from the middle up."""
    best = np.full(len(p), 9, F); t = np.zeros(len(p), F)
    for k, r in LOCK_PATHS[:5]:
        q = norm(p[:, None] - k[None]) - r; i = q.argmin(1); d = q[np.arange(len(p)), i]; hit = d < best; best = np.where(hit, d, best); t = np.where(hit, i / (len(k) - 1), t)
    return step(.58, 1., t) * step(.010, .001, best)
TAIL = spline([(0, .08, .100), (0, .18, .096), (0, .27, .076), (0, .35, .060), (0, .415, .070), (0, .440, .098)], 6); TAIL_R = np.interp(np.linspace(0, 1, len(TAIL)), [0, .3, .6, .85, 1], [.135, .110, .072, .042, .026])
def soft(p):
    d = smin(ellipsoid(p, (0, .04, .095), (.158, .235, .125)), tube(p, TAIL, TAIL_R), .05); d = smin(d, ellipsoid(p, (0, .05, .060), (.190, .285, .044)), .045)
    d = smin(d, cone(p, (0, 0, .125), (0, -.18, .200), .125, .112), .04); h = head(p); d = smin(d, h, .030); carve = np.maximum.reduce([opening(p), -(h + .030), p[..., 1] - (HC[1] - .015)]); d = smax(d, -carve, .014); return smax(smin(d, locks(p), .008), .012 - p[..., 2], .022)
def project(f, o, d, level=0., far=.5):
    """Distance from o along d to the surface f = level, from the outside in."""
    t = np.full(len(o), far, F)
    for _ in range(40): t = t - np.maximum(f(o + d * t[:, None]) - level, -.02) * .8
    return o + d * t[:, None]

LOCK_PATHS = make_locks()

# ---------------------------------------------------------------- skirt
def skirt(n=110, nt=5):
    a = np.linspace(0, TAU, n, endpoint=False); c = V(0, .06, .070); d = unit(np.stack([np.sin(a) * .62, -np.cos(a) * 1., 0 * a], 1)); r = project(soft, np.tile(c, (n, 1)), d, -.016, .75)
    back = step(.14, .42, r[:, 1]); r[:, 2] = .066 - .012 * back; r = np.stack([np.convolve(np.r_[r[-6:, i], r[:, i], r[:6, i]], np.hanning(9)[1:-1] / np.hanning(9).sum(), 'same')[6:-6] for i in range(3)], 1).astype(F)
    g = np.roll(r, -1, 0) - np.roll(r, 1, 0); out = unit(np.stack([-g[:, 1], g[:, 0], 0 * g[:, 0]], 1)); out *= np.sign((out * d).sum(1))[:, None]; front = step(-.10, -.20, r[:, 1])
    s = np.r_[0, np.cumsum(norm(np.diff(np.vstack([r, r[:1]]), axis=0)))]; wide = .122 * (1 - .45 * front) * (1 - .20 * back); lift = np.tile(V(0, 0, 1), (n, 1)); out = unit(out + V(0, 0, -.30))
    even = np.interp(np.linspace(0, s[-1], n, endpoint=False), s, np.arange(n + 1)); pick = lambda x: np.stack([np.interp(even, np.arange(n + 1), np.r_[x[:, i], x[:1, i]]) for i in range(x.shape[1])], 1).astype(F)
    r, out, wide = pick(r), unit(pick(out)), pick(wide[:, None])[:, 0]; m = ruffle(r, out, lift, wide, 10, .030, .017, FRILL, nt=nt, closed=True, curl=.55); m.root = np.repeat(r, 2 * nt, 0); m.turn = np.repeat(np.arctan2(r[:, 0] - c[0], -(r[:, 1] - c[1]) * .70), 2 * nt); return m, r, out
def ring_weights(turn_, n):
    """Neighbouring frill bones share every vertex, evenly round the loop."""
    x = (turn_ / TAU * n) % n; i = np.floor(x).astype(int); f = x - i; f = f * f * (3 - 2 * f); w = np.zeros((len(x), n), F); k = np.arange(len(x)); w[k, i % n] += 1 - f; w[k, (i + 1) % n] += f; return w

# ---------------------------------------------------------------- parts on the head
def horn(s):
    n = 25; u = np.linspace(0, 1, n); L = HORN_L; p = HORN_AT[s] + HORN_D[s] * (-.045 + (L + .045) * u)[:, None] + V(s * .020, 0, 0) * (u ** 2)[:, None]; x = (u * (L + .045) - .045) / L
    r = mix(.0405, .0265, np.clip(x, 0, 1)); bead = np.abs(np.sin(np.pi * np.clip(x, 0, .86) / .86 * 4)) ** .7; r = r * (.87 + .16 * bead); m = sweep(p, r, r, HORN, 9, cap=False); m.uvw[:, 0] = np.repeat(x, 9); d = unit(p[-1] - p[-2]); R = .0375
    q = np.linspace(-1.05, np.pi / 2, 8); b = turned([(R * np.cos(a), R * np.sin(a)) for a in q], 14, HORN, p[-1] + d * R * .72, d); b.uvw[:, 0] = 1.1; return Mesh.join([m, b]), p
CURL_P = spline([(.004, -.268, .352), (-.014, -.290, .398), (-.026, -.304, .440), (-.012, -.314, .484), (.030, -.316, .504), (.066, -.313, .484), (.066, -.311, .452), (.042, -.311, .445)], 4)
def curl():
    u = np.linspace(0, 1, len(CURL_P)); r = np.interp(u, [0, .2, .45, .7, .9, 1], [.046, .041, .033, .024, .017, .011]); m = sweep(CURL_P + V(0, .006, .012), r, r, CURL, 8, up=(0, 1, 0)); m.uvw[:, 0] = np.r_[np.repeat(u, 8), 0, 1]; return m
RHO, TILT, SHUT = np.radians(48.5), .10, np.radians(17)
def eye_frame(s):
    d = V(0, -1, 0)[None]; at = project(lambda p: head(p) + .0075, V(s * EYE_X, HC[1], EYE_Z)[None], d, 0, .4)[0]; n = unit(gradient(head, at[None]))[0]; n = unit(n * V(.80, 1, .35)); x = unit(np.cross(V(0, 0, 1), -n)); x = x * np.sign(x[0]); x = unit(x - V(0, 0, s * TILT)); x = unit(x - n * (x @ n)); z = np.cross(x, -n); z = z * np.sign(z[2]); return at - n * (EYE_R - .024), x, n, z
def arch(b):
    """Elevation of the lid edge at angle b along the lid axis. Open, it follows the rim of the visible eye."""
    return np.arccos(np.clip(np.cos(RHO) / np.maximum(np.cos(b), 1e-3), -1, 1))
def lune(c, x, y, z, R, rows, turn_, part, n=13, down=False):
    b = RHO * 1.06 * np.sin(np.linspace(-1, 1, n) * np.pi / 2 * .94) / np.sin(np.pi / 2 * .94); e = arch(b)[None] + np.where(down, -1, 1) * np.radians(rows)[:, None] + turn_; B = np.broadcast_to(b, e.shape); P = c + R * ((np.cos(B) * np.cos(e))[..., None] * y + (np.cos(B) * np.sin(e))[..., None] * z + np.sin(B)[..., None] * x); m = orient(sheet(P, part), (P - c).reshape(-1, 3)); m.n = unit(m.v - c); return m
LOW_OPEN = np.radians(44)
def eye(s):
    c, x, y, z = eye_frame(s); a = np.linspace(0, TAU, 18, endpoint=False); b = np.radians(np.linspace(0, 64, 6)); A, B = np.meshgrid(b, a, indexing='ij'); P = c + EYE_R * (np.cos(A)[..., None] * y + (np.sin(A) * np.cos(B))[..., None] * x + (np.sin(A) * np.sin(B))[..., None] * z); e = strip_dead(orient(sheet(P, EYE, closed_v=True), (P - c).reshape(-1, 3))); e.n = unit(e.v - c); e.face[:, 0], e.face[:, 1] = (e.v - c) @ x / EYE_R, (e.v - c) @ z / EYE_R
    lid = lune(c, x, y, z, EYE_R + .0034, (0, 9, 20, 34, 50, 68, 88), 0, LID); low = lune(c, x, y, z, EYE_R + .0018, (-3, 5, 14, 26, 42), -RHO - SHUT - LOW_OPEN, LOW, down=True)
    k = np.linspace(-1, 1, 17); b = RHO * 1.02 * np.sin(k * np.pi / 2); at = arch(b); R = EYE_R + .0045; path = c + R * ((np.cos(b) * np.cos(at))[:, None] * y + (np.cos(b) * np.sin(at))[:, None] * z + np.sin(b)[:, None] * x); w = .0078 * np.sqrt(np.clip(1 - np.abs(k) ** 3, 0, 1)) * (1 + .20 * k * s) + .0010; lash = sweep(path, w, .0036, LASH, 5, normals=unit(path - c)); return e, Mesh.join([lid, lash]), low, c, x
def face(n=18, k=16):
    A, B = np.meshgrid(np.radians(np.linspace(-72, 72, n)), np.radians(np.linspace(-62, 62, k)), indexing='ij'); d = np.stack([np.sin(A) * np.cos(B), -np.cos(A) * np.cos(B), np.sin(B)], -1).reshape(-1, 3).astype(F); f = lambda p: head(p) + .0085; p = project(f, np.tile(HC, (len(d), 1)), d, 0, .3); m = sheet(p.reshape(n, k, 3), FACE); m = orient(m, d); m.n = unit(gradient(f, m.v)); m.face[:] = np.stack([A.ravel() / np.radians(72), B.ravel() / np.radians(62)], 1); keep = (opening(m.v) < .020)[m.f].any(1); return subset(m, keep)

# ---------------------------------------------------------------- weights
def spine(p, h=None):
    y = p[:, 1]; w = hats(-y, [(-.38, 'Tail1'), (-.27, 'Tail0'), (-.16, 'Belly'), (.025, 'Belly'), (.130, 'Neck'), (.240, 'Head')]); low = step(.13, .075, p[:, 2]) * step(-.02, -.12, y); hd = step(.09, .06, p[:, 2]); return blend(w, {'Belly': np.ones(len(p), F)}, low * step(-.05, -.10, y) * hd)
AXIS, HINGE = {}, {}      # the lids turn about the length of their bones
def solo(m, bone): m.w = {bone: np.ones(len(m.v), F)}; return m
def assemble():
    skin, coil, small, faces, eyes = [], [], [], [], []; b = solid(soft, (-.24, -.50, -.03), (.24, .52, .47), .0055, 3860, SOFT, snap=5); inside = (head(b.v) < -.016) & (opening(b.v) < -.004) & (locks(b.v) > .003) & (b.v[:, 1] < HC[1] - .02); b = subset(b, ~inside[b.f].all(1)); b.w = spine(b.v); skin.append(b)
    s, r, out = skirt(); w = spine(s.root); f = ring_weights(s.turn, FRILLS); t = step(.05, .85, s.uvw[:, 1]); s.w = {k: x * (1 - t) for k, x in w.items()}; s.w.update({f'Frill{i}': f[:, i] * t for i in range(FRILLS)}); skin.append(s)
    c = SHELL.tube(per=25, sides=14, part=COIL); items = [c]
    for side in (1, -1):
        t, p = SHELL.groove(side, 36); w = SHELL.g ** (t / TAU * .45) * np.sin(np.clip(t / .7, .06, 1) * np.pi / 2); n = np.tile(V(0, side, 0), (len(p), 1)); items.append(sweep(p + n * (.004 * w)[:, None], .0400 * w, .0195 * w, RIDGE, 5, normals=n)); e = SHELL.section(V(SHELL.T - .9)); items.append(turned([(.037, -.030), (.037, -.006), (.033, .005), (.022, .012), (0, .015)], 14, BOSS, (0, side * float(e[3][0]) * 1.0, 0), (0, side, 0)))
    t = np.linspace(.15, TAU * .985, 30); w = np.sin(np.clip((t - t[0]) / .5, .05, 1) * np.pi / 2) * np.sin(np.clip((t[-1] - t) / .5, .05, 1) * np.pi / 2); items.append(sweep(SHELL.at(t, 0 * t), .021 * w * SHELL.g ** (t / TAU * .5), .0105 * w, RIDGE, 5, normals=SHELL.frame(t)))      # keel along the outer whorl
    coil.append(solo(moved(Mesh.join(items), SHELL_R, SHELL_AT), 'Shell')); joints = list(JOINTS_F)
    faces.append(solo(face(), 'Head')); q = curl(); g = q.uvw[:, 0]; q.w = hats(g, [(.06, 'Head'), (.34, 'Curl0'), (.40, 'Curl0'), (.76, 'Curl1')]); small.append(q)
    for s_, tag in ((1, 'L'), (-1, 'R')):
        h, p = horn(s_); x = h.uvw[:, 0]; h.w = hats(x, [(-.12, 'Head'), (.18, 'Horn0' + tag), (.52, 'Horn1' + tag), (.86, 'Horn2' + tag)]); small.append(h); at = lambda v: tuple(float(a) for a in p[int(np.argmin(np.abs(np.linspace(-.045, HORN_L, len(p)) / HORN_L - v)))])
        joints += [('Horn0' + tag, 'Head', at(.02)), ('Horn1' + tag, 'Horn0' + tag, at(.36)), ('Horn2' + tag, 'Horn1' + tag, at(.68))]; e, l, o, c, x = eye(s_); e.on[:] = s_; eyes.append(solo(e, 'Eye' + tag)); small += [solo(l, 'Lid' + tag), solo(o, 'Low' + tag)]; joints += [(k + tag, 'Head', tuple(map(float, c))) for k in ('Eye', 'Lid', 'Low')]; AXIS[tag] = x; HINGE.update({k + tag: c + x * .05 for k in ('Lid', 'Low')})
    a = np.arange(FRILLS) / FRILLS * TAU; k = [int(np.argmin(np.abs((np.arctan2(r[:, 0], -(r[:, 1] - .06) * .70) - x + np.pi) % TAU - np.pi))) for x in a]
    for i, j in enumerate(k): y = float(r[j, 1]); joints.append((f'Frill{i}', 'Tail1' if y > .34 else 'Tail0' if y > .21 else 'Body', tuple(map(float, r[j]))))
    return [Mesh.join(x) for x in (skin, coil, small, faces, eyes)], joints, {**{f'Frill{i}': r[j] + out[j] * .08 for i, j in enumerate(k)}, **HINGE}

# ---------------------------------------------------------------- finish
SIZE = 1024
LASH_C, MAROON, TONGUE, BLUSH, AMBER, GOLD, UMBER = rgb('45241c'), rgb('8c2230'), rgb('ff7f78'), rgb('ff9079'), rgb('d9851a'), rgb('ffc44a'), rgb('3a160c')
def over(a, b, t): return a + (b - a) * np.asarray(t, F)[:, None]
def flags(m):
    """Team dye and gloss per vertex."""
    p, u, k = m.v, m.uvw, m.part; f = np.zeros((len(p), 2), F); tail = step(.405, .455, p[:, 1]) * step(.05, .085, p[:, 2]); sole = step(.034, .018, p[:, 2]) * step(-.3, -.75, m.n[:, 2])
    cream = {SOFT: np.maximum.reduce([lock_tip(p), sole, tail]), FRILL: step(.42, .92, u[:, 1]), HORN: step(.66, .86, u[:, 0]), CURL: step(.50, .80, u[:, 0]), COIL: np.zeros(len(p), F)}; gloss = {SOFT: .42, FRILL: .40, COIL: .95, RIDGE: .45, BOSS: .45, HORN: .50, CURL: .50, LASH: .12}
    for i, c in cream.items(): f[:, 0] = np.where(k == i, 1 - c, f[:, 0])
    f[:, 0] = np.where(np.isin(k, (FACE, LID, LOW)), -1, f[:, 0])
    for i, g in gloss.items(): f[:, 1] = np.where(k == i, g, f[:, 1])
    f[:, 1] = np.where(k == EYE, -2, f[:, 1]); return f
def eye_paint(q, s):
    """Popo's own eye: white, amber ring, dark pupil, two highlights. q in eye radii, s = side."""
    x, y = q[:, 0], q[:, 1]; px = .012; c = over(np.tile(V(1, .995, .97), (len(q), 1)), V(.80, .74, .80), step(.10, .66, y) * .75); ix, iy = x + s * .115, y + .035; d = np.sqrt((ix / .555) ** 2 + (iy / .625) ** 2); on = step(1 + px * 2, 1 - px * 2, d)
    a = over(np.tile(AMBER, (len(q), 1)), GOLD, step(.05, -.42, iy)); a = over(a, rgb('6e2c0c'), step(-.05, .40, iy) * .92); a = over(a, UMBER, step(.84, .99, d) * .80); pup = np.sqrt((ix / .27) ** 2 + ((iy - .015) / .33) ** 2); a = over(a, UMBER * .8, step(1.07, .93, pup)); c = over(c, a, on)
    h1 = np.sqrt(((ix - .175) / .135) ** 2 + ((iy - .235) / .150) ** 2); h2 = np.sqrt(((ix + .205) / .070) ** 2 + ((iy + .250) / .070) ** 2); c = over(c, V(1, 1, 1), step(1.08, .92, h1)); return over(c, V(1, .97, .88), step(1.15, .85, h2) * .92)
def face_paint(p, ao):
    x, z = p[:, 0], p[:, 2] - HC[2]; px = .0009; c = np.tile(SKIN, (len(p), 1)); b = np.sqrt(((np.abs(x) - .102) / .034) ** 2 + ((z + .066) / .021) ** 2); c = over(c, BLUSH, step(1.25, .05, b) * .72)
    w = .027; u = x / w; top = -.0605 + .0075 * u * u; deep = .021 * np.sqrt(np.clip(1 - u * u, 0, 1)); on = step(1.02, .98, np.abs(u)); hole = on * step(-px, px, top - z) * step(-px, px, z - top + deep); c = over(c, MAROON, hole); t = np.sqrt((x / (w * .62)) ** 2 + ((z - top + .021) / .0115) ** 2); c = over(c, TONGUE, hole * step(1.07, .93, t)); c = over(c, rgb('7a2f22'), step(1.10, 1.02, np.abs(u)) * step(.0019 + px, .0019 - px, np.abs(z - top)))
    return c * (V(.86, .66, .62) + (1 - V(.86, .66, .62)) * step(.30, .92, ao)[:, None])
def paint(T, ao):
    k, u, p = T['part'], T['uvw'], T['p']; a = step(.20, .96, ao)[:, None]; c = np.tile(CREAM, (len(p), 1)) * (V(.70, .56, .58) + V(.30, .44, .42) * a); shell = V(.90, .86, .87) * (.88 + .12 * u[:, 1:2]) * (V(.58, .54, .62) + (1 - V(.58, .54, .62)) * a); c = np.where((k == COIL)[:, None], shell, c)
    c = np.where((k == FACE)[:, None], face_paint(p, ao), c); c = np.where((k == EYE)[:, None], eye_paint(T['face'], np.sign(T['on'])), c); lid = SKIN * V(1, .955, .93); c = np.where(np.isin(k, (LID, LOW))[:, None], lid, c); return np.where((k == LASH)[:, None], LASH_C, c).astype(F)
def atlas(groups):
    uv = [unwrap(groups[0], int(SIZE * .66), 5) * .66 + V(0, .34), coil_uv(groups[1], groups[1].part == COIL, int(SIZE * .335)) * .335 + V(.664, .664), unwrap(groups[2], int(SIZE * .325), 4) * .325 + V(.668, .334)]
    f = groups[3]; uv.append(((f.face * V(.5, .5) + .5) * .325 + V(.004, .004))[f.f]); e = groups[4]; q = (e.face * .5 + .5) * .160; uv.append((q + np.where(e.on > 0, .340, .505)[:, None] * V(1, 0) + V(0, .006))[e.f]); return np.concatenate(uv).astype(F)
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); groups, joints, tails = assemble(); m = Mesh.join(groups); audit(m, 'form'); names = 'SOFT FRILL COIL RIDGE LOW BOSS FACE EYE LID LASH HORN CURL'.split(); print({names[p]: int((m.part[m.f[:, 0]] == p).sum()) for p in range(12)})
    uv = atlas(groups); fl = flags(m); hide = Mesh.join(groups[:4]); side = m.on.copy(); ao = relax(m.f, ambient(m.v, m.n, [tree(hide)], .11), 2); ao[m.part == EYE] = 1; tri, bary = raster(m, uv, SIZE); T = texels(m, tri, bary); m.on = ao; open_ = texels(m, tri, bary)['on']; m.on = side
    img = np.zeros((SIZE, SIZE, 3), F); img[T['y'], T['x']] = paint(T, open_); save_png(CAST / 'popo-ripple.png', fill(img, tri >= 0, 14)); used = (tri >= 0).mean(); print('ATLAS', used.round(3))
    rig = armature(joints, 'Rig', tails); ob = write('popo-ripple', m, uv, fl, np.ones((len(m.v), 3), F), rig, title='popo-rippleSkin'); export(CAST / 'popo-ripple.fbx', [ob, rig], False)
    b = sorted(m.w); np.savez(WORK / 'form.npz', v=m.v, f=m.f, n=m.n, part=m.part, uvw=m.uvw, face=m.face, uv=uv, flags=fl, b=np.array(b), w=np.stack([m.w[k] for k in b], 1), axis=np.stack([AXIS['L'], AXIS['R']]), jn=np.array([j[0] for j in joints]), jp=np.array([j[1] or '' for j in joints]), ja=np.array([j[2] for j in joints]))
    for j in joints: print(j[0], j[1], np.round(j[2], 3))
