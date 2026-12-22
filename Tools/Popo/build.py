"""Builds Popo from the supplied meshes: reduced parts, weights, hand keys, atlas, FBX. run.ps1 build.py [preview]"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fit import *
from species import grip_keys
OUT = root / 'Assets/Resources/Cast'

def new_object(v, f, name='tmp'):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v, float).tolist(), [], np.asarray(f).tolist()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def arrays(me):
    me.calc_loop_triangles(); v = np.empty(3 * len(me.vertices), F); me.vertices.foreach_get('co', v); t = np.empty(3 * len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('vertices', t); return v.reshape(-1, 3), t.reshape(-1, 3)
def remesh(v, f, quads, sym=True):
    """Even quads bend better at the joints than collapsed triangles. Quadriflow refuses edges below 1 mm, hence the scale."""
    o = new_object(v * 100, f); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    r = bpy.ops.object.quadriflow_remesh(mode='FACES', target_faces=quads, use_mesh_symmetry=sym, use_preserve_sharp=False, use_preserve_boundary=False, smooth_normals=False, seed=1)
    assert r == {'FINISHED'}, r; out = arrays(o.data); bpy.data.objects.remove(o); return out[0] / 100, out[1]
def reduce(v, f, tris, weight=None, factor=0.):
    o = new_object(v, f); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / len(f); m.use_collapse_triangulate = True
    if weight is not None:
        g = o.vertex_groups.new(name='w')
        for k in range(0, 11): i = np.flatnonzero(np.round(weight * 10) == k); g.add(i.tolist(), k / 10, 'REPLACE')
        m.vertex_group = 'w'; m.vertex_group_factor = factor
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); out = arrays(me); e.to_mesh_clear(); bpy.data.objects.remove(o); return out
class Source:
    """Closest point lookups on a full-resolution part."""
    def __init__(s, v, f): s.v, s.f = v, f; s.tree = BVHTree.FromPolygons(v.tolist(), f.tolist()); s.n = smooth_normals(v, f)
    def near(s, p):
        t = np.empty(len(p), np.int32); q = np.empty_like(p)
        for i, x in enumerate(p.tolist()): h = s.tree.find_nearest(x); q[i] = h[0]; t[i] = h[2]
        a, b, c = (s.v[s.f[t, k]] for k in range(3)); u, w, d = b - a, c - a, q - a; uu, uw, ww, du, dw = (u * u).sum(1), (u * w).sum(1), (w * w).sum(1), (d * u).sum(1), (d * w).sum(1)
        k = np.maximum(uu * ww - uw * uw, 1e-20); y = (ww * du - uw * dw) / k; z = (uu * dw - uw * du) / k; b = np.clip(np.column_stack([1 - y - z, y, z]), 0, 1); return t, (b / b.sum(1, keepdims=True)).astype(F)
    def pick(s, a, hit): t, b = hit; a = np.asarray(a); x = a[s.f[t]]; return (x * (b[..., None] if x.ndim == 3 else b)).sum(1)
def sample(tex, uv, hit):
    t, b = hit; q = (uv[t] * b[..., None]).sum(1); h, w = tex.shape[:2]; return tex[np.clip((q[:, 1] * h).astype(int), 0, h - 1), np.clip((q[:, 0] * w).astype(int), 0, w - 1)].astype(F) / 255
def rays(n=48):
    i = np.arange(n) + .5; z = i / n; a = i * 2.399963; r = np.sqrt(1 - z * z); return np.column_stack([r * np.cos(a), r * np.sin(a), z])
def ambient(p, n, trees, reach=.22):
    """Cosine-free hemisphere visibility, soft falloff."""
    d = rays(40); up = np.where(np.abs(n[:, 2:3]) > .9, V(1, 0, 0), V(0, 0, 1)); x = unit(np.cross(up, n)); y = np.cross(n, x); out = np.zeros(len(p))
    for i in range(len(p)):
        o = p[i] + n[i] * .004; R = d @ np.stack([x[i], y[i], n[i]]); s = 0.
        for r in R:
            hit = 0.
            for t in trees:
                h = t.ray_cast(Vector(o.tolist()), Vector(r.tolist()), reach)
                if h[0] is not None: hit = max(hit, 1 - h[3] / reach)
            s += hit
        out[i] = s / len(R)
    return 1 - out
def outer(v, f, cell=.0012, hidden=None, looks=46):
    """Faces that rays from outside reach first, wound outward. The supplied meshes have a dark second wall behind the visible one and mixed winding."""
    tree = BVHTree.FromPolygons(v.tolist(), f.tolist()); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); seen = np.zeros(len(f), np.int32); side = np.zeros(len(f), F); rng = np.random.default_rng(1); i = np.arange(looks) + .5; z = 1 - 2 * i / looks; a = i * 2.399963; q = np.sqrt(1 - z * z)
    for d in np.column_stack([q * np.cos(a), q * np.sin(a), z]).astype(F):
        x = unit(np.cross(d, V(0, 0, 1) if abs(d[2]) < .9 else V(1, 0, 0))); y = np.cross(d, x); s, t = v @ x, v @ y; g = np.stack(np.meshgrid(np.arange(s.min(), s.max(), cell), np.arange(t.min(), t.max(), cell)), -1).reshape(-1, 2); g += rng.random(g.shape) * cell; o = g[:, :1] * x + g[:, 1:] * y + d * ((v @ d).max() + .01); r = Vector((-d).tolist()); hit = [tree.ray_cast(p, r)[2] for p in o.tolist()]; hit = np.array([h for h in hit if h is not None]); np.add.at(seen, hit, 1); np.add.at(side, hit, n[hit] @ d)
    keep = seen > 0
    if hidden is not None: keep &= ~hidden(v[f].mean(1))
    for _ in range(4): k = np.zeros(len(v)); m = np.zeros(len(v)); [(np.add.at(k, f[:, j], keep), np.add.at(m, f[:, j], 1)) for j in range(3)]; s = (k / np.maximum(m, 1))[f].mean(1); keep = np.where(s > .55, True, np.where(s < .25, False, keep))
    t = f[keep]; u, t = np.unique(t, return_inverse=True); t = t.reshape(-1, 3).astype(np.int32); w = v[u]; print('OUTER', len(f), '->', int(keep.sum()), 'missed', round(float((keep & (seen == 0)).sum() / keep.sum()), 3)); s = side[keep]
    flip = s < 0; loose = s == 0; good = np.zeros((len(w), 3), F); fn = np.cross(w[t[:, 1]] - w[t[:, 0]], w[t[:, 2]] - w[t[:, 0]]) * np.where(flip, -1, 1)[:, None]; [np.add.at(good, t[~loose, j], fn[~loose]) for j in range(3)]; flip = np.where(loose, (fn * good[t].sum(1)).sum(1) < 0, flip); return w, np.where(flip[:, None], t[:, ::-1], t).astype(np.int32), keep
def mean_normals(m): m.n = smooth_normals(m.v, m.f); return m
def take(m, keep):
    """Subset of triangles."""
    f = m.f[keep]; u, i = np.unique(f, return_inverse=True); o = Mesh(m.v[u], i.reshape(-1, 3), m.n[u], 0)
    for k in ('part', 'face', 'on', 'loose', 'uvw'): setattr(o, k, getattr(m, k)[u])
    o.w = {b: x[u] for b, x in m.w.items()}; return o

# ---------------------------------------------------------------- shoes
SKIN, SHORT, TANK, SHOE, SOCK = range(5)
PLAN = dict(tilt=12, size=V(.332, .315, .315), at=V(.115, .004, 0))      # the supplied shoe stands on its toes, is slim and has no place yet
def supplied_shoe():
    """Left sneaker at the ankle, sole on the floor."""
    d = np.load(DATA / 'SHO_Popo_1.npz'); v = d['v'].astype(F); a = np.radians(PLAN['tilt']); c, s = np.cos(a), np.sin(a); y, z = v[:, 1].copy(), v[:, 2].copy(); v[:, 1] = y * c + z * s; v[:, 2] = z * c - y * s; v *= PLAN['size']
    v[:, 2] -= np.percentile(v[:, 2], .3); lip = v[(v[:, 2] > .135) & (v[:, 1] > v[:, 1].max() - .16)]; v[:, :2] += PLAN['at'][:2] - (lip[:, :2].min(0) + lip[:, :2].max(0)) / 2; return v.astype(F), d['f'], d['uv'], d['tex']
def shoe(tris):
    v, f, uv, tex = supplied_shoe(); leg = lambda c: (norm(c[:, :2] - V(.114, -.0025)) < .046) & (c[:, 2] > .02) & (c[:, 2] < .165)
    v, f, k = outer(v, f, hidden=leg); uv = uv[k]; hi = Source(v, f); hi.n = unit(relax(f, hi.n, 6)); lv, lf = reduce(v, f, tris); hit = hi.near(lv); m = Mesh(hi.pick(v, hit), lf, unit(hi.pick(hi.n, hit)), SHOE); y, z = m.v[:, 1], m.v[:, 2]
    toe = step(-.075, -.150, y) * step(.17, .11, z); up = step(.125, .225, z); m.w = {'ToeL': toe * (1 - up), 'FootL': (1 - toe) * (1 - up), 'ShinL': up}; return m, hi, (uv, tex)
def sock(hb, w, n=26):
    """Short cuff between leg and shoe, a little wider than the leg."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); rows = ((.100, -.004), (.135, .002), (.165, .0035), (.195, .0045), (.212, .0050), (.222, .0085), (.232, .0085), (.238, .0040), (.236, -.004)); P = np.empty((len(rows), n, 3), F)
    for r, (z, grow) in enumerate(rows): c = V(.114 - .07 * max(z - .17, 0), -.0025 - .10 * max(z - .17, 0)); P[r] = np.column_stack([c[0] + (.0490 + .09 * max(z - .17, 0) + grow) * np.sin(a), c[1] + (.0500 + .10 * max(z - .17, 0) + grow) * np.cos(a), np.full(n, z)])
    m = sheet(P, SOCK, closed_v=True); out = np.stack([np.sin(a), np.cos(a), 0 * a], 1); m.f = m.f if (m.n[n:2 * n] * out).sum() > 0 else m.f[:, ::-1]; m.n = smooth_normals(m.v, m.f); hit = hb.near(m.v); m.w = {k: hb.pick(x, hit).astype(F) for k, x in w.items()}; return m
def rgb(h): return V(*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
def over(a, b, t): return a + (b - a) * np.asarray(t)[:, None]

# ---------------------------------------------------------------- body
SKIN_C, NAVY = rgb('fbdfc6'), rgb('24366f')
def neck(seg=28):
    """Short column that fills the collar when the head tips back."""
    rows = [(.835, .070, 0), (.875, .064, .2), (.915, .064, .5), (.950, .082, .85), (.985, .125, 1)]; a = np.arange(seg) / seg * 2 * np.pi; v = np.array([(r * np.cos(t), .012 + r * np.sin(t), z) for z, r, _ in rows for t in a], F); f = []
    for i in range(len(rows) - 1):
        for k in range(seg): p, q = i * seg + k, i * seg + (k + 1) % seg; f += [(p, q, q + seg), (p, q + seg, p + seg)]
    f = np.array(f, np.int32); m = Mesh(v, f, smooth_normals(v, f), SKIN); h = np.repeat([r[2] for r in rows], seg).astype(F); m.w = {'Neck': 1 - h, 'Head': h}; return m
def make_body(quads):
    v, f, uv, tex, w, rawv = body(); hi = Source(v, f); lv, lf = remesh(v, f, quads); print('REMESH', len(lv), len(lf), flush=True)
    hit = hi.near(lv); near = hi.pick(v, hit); lv = near + (lv - near) * 0; m = Mesh(lv, lf, unit(hi.pick(hi.n, hit)), SKIN)
    m.w = {k: hi.pick(x, hit).astype(F) for k, x in w.items()}
    # hidden under the hoodie: chest and arms down to the cuff. The feet sit inside the shoes.
    a, b = J['ArmL'], J['ForeL']; q = mirror(lv); s = (q - a) @ unit(b - a); ar = sum(m.w[k] for k in m.w if k[:-1] in ('Arm', 'Fore', 'Hand', 'Deltoid', 'Elbow', 'Twist', 'Wrist'))[lf].mean(1); c = q[lf].mean(1)
    chest = (c[:, 2] > .665) & (ar < .5) & (m.w['Head'][lf].mean(1) < .5); shoulder = (ar >= .5) & (((q - a) @ unit(J['HandL'] - a))[lf].max(1) < .318); m = take(m, ~(chest | shoulder | (c[:, 2] < .150))); m = Mesh.join([m, neck()])
    return m, hi, (uv, tex)

# ---------------------------------------------------------------- hands
FA, FN, FS = unit(V(.068, 0, -.087)), unit(V(-.087, 0, -.068)), V(0, 1, 0)
def to_palm(p): h = J['HandL']; return np.stack([(p - h) @ FA, (p - h) @ FS, (p - h) @ FN], -1)
def from_palm(q): return J['HandL'] + q[:, :1] * FA + q[:, 1:2] * FS + q[:, 2:] * FN
def bend(q, turn, start, tip, mid, fan=0.):
    """Rolls a finger along an arc. Lengths stay true on the neutral line near the palm."""
    x = np.clip(q[:, 0] - start, 0, None); u = np.linspace(0, 1, 65); L = tip * 1.05 - start; t = np.clip(u * L / ((tip - start) * .92), 0, 1); th = turn * (.35 * step(0, 1, t) + .65 * t); ds = L / 64; m = (th[1:] + th[:-1]) / 2
    cx = np.concatenate([[0], np.cumsum(np.cos(m) * ds)]); cn = np.concatenate([[0], np.cumsum(np.sin(m) * ds)]); g = lambda a: np.interp(x / L, u, a); t = g(th); d = q[:, 2] - mid
    r = q.copy(); on = q[:, 0] > start; r[:, 0] = np.where(on, start + g(cx) - d * np.sin(t), q[:, 0]); r[:, 2] = np.where(on, mid + g(cn) + d * np.cos(t), q[:, 2]); r[:, 1] += fan * np.where(on, x, 0); return r.astype(F)
def relax(f, x, rounds):
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.unique(np.vstack([e, e[:, ::-1]]), axis=0); k = np.maximum(np.bincount(e[:, 0], minlength=len(x)), 1)[:, None]
    for _ in range(rounds): x = .5 * x + .5 * np.stack([np.bincount(e[:, 0], x[e[:, 1], i], len(x)) for i in range(x.shape[1])], 1) / k
    return x.astype(F)
def rot(p, c, ax, a): k = unit(np.asarray(ax, F)); a = np.asarray(a)[:, None]; d = p - c; return c + d * np.cos(a) + np.cross(np.broadcast_to(k, d.shape), d) * np.sin(a) + k * (d @ k)[:, None] * (1 - np.cos(a))
def spread_from(v, f, seeds, limit):
    """Surface distance from each seed."""
    import heapq
    e = np.unique(np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0); L = norm(v[e[:, 0]] - v[e[:, 1]]); N = [[] for _ in range(len(v))]
    for (a, b), l in zip(e.tolist(), L.tolist()): N[a].append((b, l)); N[b].append((a, l))
    out = []
    for s in seeds:
        d = np.full(len(v), limit * 1.0); d[s] = 0; q = [(0., s)]
        while q:
            x, i = heapq.heappop(q)
            if x > d[i]: continue
            for j, l in N[i]:
                if x + l < d[j]: d[j] = x + l; heapq.heappush(q, (x + l, j))
        out.append(d)
    return np.stack(out, 1)
def fingers(v, f, side):
    """Soft ownership of every hand vertex: index, middle, ring, thumb. Also each finger's length and depth."""
    q = to_palm(v * V(side, 1, 1)); m = (v[:, 0] * side > .3) & (q[:, 0] > 0); e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.vstack([e, e[:, ::-1]]); top = q[:, 0].copy()
    for _ in range(2): np.maximum.at(top, e[:, 0], top[e[:, 1]].copy())
    peak = np.flatnonzero(m & (q[:, 0] >= top - 1e-7) & (q[:, 0] > .11)); peak = peak[np.argsort(-q[peak, 0])]; tips = []
    for i in peak.tolist():
        if all(norm(q[i] - q[k]) > .022 for k in tips): tips.append(i)
    tips = sorted(tips[:3], key=lambda i: q[i, 1]); tips.append(int(np.argmin(np.where(m & (q[:, 0] > .04), q[:, 1], 9)))); assert len(tips) == 4, tips
    d = spread_from(v, f, tips, .40); w = np.exp(-(d - d.min(1, keepdims=True)) / .0045); w /= w.sum(1, keepdims=True); info = []
    for i in range(3): k = (w[:, i] > .9) & (q[:, 0] > q[tips[i], 0] - .06); n = q[k, 2]; info.append((q[tips[i], 0], (n.min() + n.max()) / 2 + .30 * (n.max() - n.min()) / 2, q[k, 1].mean(), (n.max() - n.min()) / 2))
    return q, w, d, info, q[tips[3]]
ROOT0 = .088
def grip_point(info): tip = info[1][0]; arc = (tip - ROOT0) * .92 / 2.70; mid = np.mean([i[1] for i in info]); return V(ROOT0 + .013, info[1][2] - .004, mid + arc)
def hand_keys(v, f, side):
    q, w, d, info, tt = fingers(v, f, side); hand = (q[:, 0] > -.02) & (v[:, 0] * side > .3)
    plans = {'Grip': ((2.62, 2.72, 2.72), (0, 0, 0), (.95, .42)), 'Peace': ((-.10, -.10, 2.75), (-.20, .12, 0), (1.0, .50)), 'Spread': ((-.16, -.18, -.16), (-.26, 0, .26), (-.30, -.10))}; out = {}
    root_ = V(.030, -.030, tt[2] - .012); axis = unit(tt - root_); s = (q - root_) @ axis; tw = step(-.004, .058, s) * (w[:, 3] / np.maximum(w[:, 3] + w[:, 0], 1e-6)) * step(.14, .085, d[:, 3]); fw = w[:, :3] / np.maximum(w[:, :3].sum(1, keepdims=True), 1e-9)
    firm = np.maximum(step(ROOT0 + .004, ROOT0 + .034, q[:, 0]) * (1 - tw), step(.020, .044, s) * tw); knuckle = root_ + axis * .040; curl = step(.026, .062, s) * tw
    for name, (turns, fans, th) in plans.items():
        r = sum(bend(q, turns[i], ROOT0, info[i][0], info[i][1], fans[i]) * fw[:, i:i + 1] for i in range(3)); r = q + (r - q) * (1 - tw)[:, None]
        t = rot(q, knuckle, (.75, .65, 0), .75 * curl) if name == 'Grip' else q; t = rot(t, root_, (1, 0, 0), -th[0] * tw); t = rot(t, root_, (0, 0, 1), th[1] * tw); r = r + (t - q)
        d0 = np.where(hand[:, None], from_palm(r.astype(F)) * V(side, 1, 1) - v, 0); soft = relax(f, d0, 5); out[name] = v + soft + (d0 - soft) * firm[:, None]
    return out

# ---------------------------------------------------------------- hoodie and crest
def low_part(v, f, w, lv, lf, part):
    hi = Source(v, f); hit = hi.near(lv); m = Mesh(hi.pick(v, hit), lf, unit(hi.pick(hi.n, hit)), part); m.w = {k: hi.pick(x, hit).astype(F) for k, x in w.items()} if w else {}; return m, hi, hit
def make_hoodie(quads):
    v, f, uv, tex, w, _ = hoodie(); w = {k: relax(f, x[:, None], 12)[:, 0] for k, x in w.items()}; lv, lf = remesh(v, f, quads); m, hi, _ = low_part(v, f, w, lv, lf, 0); m.w = {k: relax(lf, x[:, None], 6)[:, 0] for k, x in m.w.items()}; return m, hi, (uv, tex)
def tuck(m):
    """Sinks the inner wall of the crest into the skull, so that only its rim meets the skin."""
    v, f, *_ = body(); head = v[:, 2] > .93; k = head[f].all(1); S = Source(v, f[k]); hit = S.near(m.v); p, n = S.pick(v, hit), unit(S.pick(S.n, hit)); d = ((m.v - p) * n).sum(1); face_ = -(m.n * n).sum(1); hit_ = ((face_ > .05) & (d < .045)) | (d < .012); goal = np.where(hit_, -.016, d); move = relax(m.f, (goal - d)[:, None], 2)[:, 0] * step(.05, .02, d); move = np.where(hit_, np.where(d > -.016, np.minimum(move, goal - d), 0), move); m.v = (m.v + n * move[:, None]).astype(F); m.n = np.where((np.abs(move) > .004)[:, None], smooth_normals(m.v, m.f), m.n)
def make_crest(tris):
    v, f, uv, tex, _ = crest(); lv, lf = reduce(v, f, tris); m, hi, hit = low_part(v, f, None, lv, lf, 0); tuck(m); M = np.load(DATA / 'crest_mask.npz'); m.mask = {k: hi.pick(M[k].astype(F), hit).astype(F) for k in ('cream', 'feel', 'curl', 'loose')}; return m, hi, M
def make_shoes(tris):
    v, f, _, _, w, _ = body(); s = sock(Source(v, f), w); m, hi, look = shoe(tris); m = Mesh.join([m, s]); return Mesh.join([m, m.mirrored()]), hi, look
def assemble(cache=True):
    """All reduced parts, cached because the lookups take a while."""
    import pickle; p = DATA / 'parts.pkl'
    if cache and p.exists(): return pickle.loads(p.read_bytes())
    b, hb, _ = make_body(17000); h, hh, _ = make_hoodie(9000); c, hc, _ = make_crest(26000); keys = {n + t: k for t, sd in (('L', 1), ('R', -1)) for n, k in hand_keys(b.v, b.f, sd).items()}; info = grip_point(fingers(b.v, b.f, 1)[3])
    out = dict(body=b, hoodie=h, crest=c, keys=keys, grip=from_palm(info[None])[0] - J['HandL']); p.write_bytes(pickle.dumps(out)); return out
