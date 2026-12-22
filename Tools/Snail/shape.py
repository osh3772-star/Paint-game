"""Shared pieces of Popo's snail parts: spiral shell, swept tubes, atlas, FBX. Blender axes, metres, facing -Y."""
import sys; from pathlib import Path
root = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(root / 'Tools/Neoul')]
from kit import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
CAST = root / 'Assets/Resources/Cast'; WORK = root / 'QA/Snail'; WORK.mkdir(parents=True, exist_ok=True)
TAU = 2 * np.pi
def rgb(h): return V(*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
CREAM, NAVY, SKIN, IVORY = rgb('fff0d6'), rgb('24366f'), rgb('fbdfc6'), rgb('fff8ea')

class Coil:
    """Log spiral tube around an axis. t is the angle from the opening inward. Sections lie in half planes through the axis."""
    def __init__(s, size, growth=.40, turns=2.35, girth=.47, depth=.60, dome=.0, start=-np.pi / 2, hand=1, keep=.62, flare=.10, tuck=.0, sink=.0):
        s.sink = sink; s.R, s.g, s.T, s.k, s.d, s.h, s.a0, s.hand, s.keep, s.flare, s.tuck = size, growth, turns * TAU, girth, depth, dome, start, hand, keep, flare, tuck
    def section(s, t):
        """Centre radius, centre height on the axis, radial and axial half widths."""
        e = s.g ** (np.asarray(t, F) / TAU); q = 1 - s.tuck * step(1.5, 0, t); f = 1 + s.flare * step(.55, 0, t); end = np.sqrt(np.clip(1 - np.clip((t - s.T + .9) / .9, 0, 1) ** 2, .0004, 1)) * (np.sqrt(np.clip(1 - np.clip((.25 - t) / (s.sink + .25), 0, 1) ** 2, .0004, 1)) if s.sink else 1)
        return s.R * e * q, s.h * (1 - e), s.R * s.k * e * f * q * end, s.R * s.d * e ** s.keep * f * end
    def frame(s, t): a = s.a0 + s.hand * np.asarray(t, F); return np.stack([np.cos(a), 0 * a, np.sin(a)], -1)
    def at(s, t, psi, grow=0.):
        r, y, a, b = s.section(t); c, n = np.cos(psi), np.sin(psi); p = s.frame(t) * (r + (a + grow) * c)[..., None]; p[..., 1] += y + (b + grow) * n; return p.astype(F)
    def tube(s, per=28, sides=18, part=0):
        n = int(per * (s.T + s.sink) / TAU); t = np.linspace(-s.sink, s.T, n + 1); psi = np.linspace(0, TAU, sides, endpoint=False) + np.pi / sides
        T, P = np.meshgrid(t, psi, indexing='ij'); m = sheet(s.at(T, P), part, closed_v=True); m.uvw[:, 0] = T.ravel() / TAU; m.uvw[:, 1] = np.cos(P).ravel(); m.uvw[:, 2] = np.sin(P).ravel(); return face_out(m, s, T, P)
    def groove(s, side, n):
        """Line where each whorl meets the next one inward, on one side of the shell."""
        t = np.linspace(.0, s.T - TAU, n); out = []
        for x in t:
            r1, y1, a1, b1 = s.section(x); r2, y2, a2, b2 = s.section(x + TAU); psi = np.linspace(0, np.pi, 400) * side; q = np.stack([r1 + a1 * np.cos(psi), y1 + b1 * np.sin(psi)], -1); f = ((q[:, 0] - r2) / a2) ** 2 + ((q[:, 1] - y2) / b2) ** 2 - 1; i = np.flatnonzero(f < 0); i = i[0] if len(i) else 399; out.append(q[i])
        q = np.array(out, F); p = s.frame(t) * q[:, :1]; p[:, 1] = q[:, 1]; return t, p.astype(F)
def face_out(m, coil, T, P):
    r, y, a, b = coil.section(T); n = coil.frame(T) * (np.cos(P) / a)[..., None]; n[..., 1] += np.sin(P) / b; n = n.reshape(-1, 3); return orient(m, n)
def orient(m, out):
    if (m.n * out).sum() < 0: m.f = m.f[:, ::-1]; m.n = -m.n
    return m
def frames(p, up=(0, 0, 1)):
    """Rotation-minimising side vectors along a path."""
    p = np.asarray(p, F); d = unit(np.gradient(p, axis=0)); u = np.empty_like(p); x = V(*up); x = unit(x - d[0] * (x @ d[0]))
    for i in range(len(p)): x = unit(x - d[i] * (x @ d[i])); u[i] = x
    return d, u, np.cross(d, u)
def sweep(path, width, thick, part, sides=8, up=(0, 0, 1), cap=True, normals=None, power=1.):
    """Closed tube along a path with an elliptic section. normals fixes the thin direction."""
    path = np.asarray(path, F); d, u, w = frames(path, up)
    if normals is not None: u = unit(normals - d * (normals * d).sum(1, keepdims=True)); w = np.cross(d, u)
    n = len(path); width, thick = (np.broadcast_to(np.asarray(x, F), (n,)) for x in (width, thick)); a = np.linspace(0, TAU, sides, endpoint=False) + np.pi / sides
    c, s = np.cos(a), np.sin(a); c, s = np.sign(c) * np.abs(c) ** power, np.sign(s) * np.abs(s) ** power
    P = path[:, None] + w[:, None] * (width[:, None] * c)[..., None] + u[:, None] * (thick[:, None] * s)[..., None]; m = sheet(P, part, closed_v=True)
    m = orient(m, (P - path[:, None]).reshape(-1, 3)); m.uvw[:, 0] = np.repeat(np.linspace(0, 1, n), sides); m.uvw[:, 1] = np.tile(c, n); m.uvw[:, 2] = np.tile(s, n)
    return closed(m, n, sides, path) if cap else m
def closed(m, n, sides, path):
    k = len(m.v); m2 = Mesh(np.vstack([m.v, path[:1], path[-1:]]), m.f, np.vstack([m.n, unit(path[:1] - path[1:2]), unit(path[-1:] - path[-2:-1])]), 0)
    for x in ('part', 'uvw', 'loose', 'on', 'face'): a = getattr(m, x); setattr(m2, x, np.concatenate([a, a[:1], a[-1:]]))
    i = np.arange(sides); j = (i + 1) % sides; a = np.stack([np.full(sides, k), j, i], 1); b = np.stack([np.full(sides, k + 1), (n - 1) * sides + i, (n - 1) * sides + j], 1)
    for f, q in ((a, m2.n[k]), (b, m2.n[k + 1])):
        c = np.cross(m2.v[f[:, 1]] - m2.v[f[:, 0]], m2.v[f[:, 2]] - m2.v[f[:, 0]]).sum(0); m2.f = np.vstack([m2.f, f if c @ q > 0 else f[:, ::-1]])
    m2.n[:] = smooth_normals(m2.v, m2.f); return m2
def turned(profile, sides, part, at=(0, 0, 0), axis=(0, 0, 1)):
    """Surface of revolution. profile = (radius, height) rows from the base to the top."""
    q = np.asarray(profile, F); z = unit(V(*axis)); x = unit(np.cross(z, V(1, 0, 0) if abs(z[0]) < .9 else V(0, 1, 0))); y = np.cross(z, x); a = np.linspace(0, TAU, sides, endpoint=False); ring = np.cos(a)[:, None] * x + np.sin(a)[:, None] * y
    P = V(*at) + ring[None] * np.maximum(q[:, 0], 1e-4)[:, None, None] + (q[:, 1:] * z)[:, None]; m = sheet(P, part, closed_v=True); d = np.gradient(q, axis=0); n = (ring[None] * d[:, 1][:, None, None] - (d[:, :1] * z)[:, None]).reshape(-1, 3)
    m = orient(m, n); m.uvw[:, 0] = np.repeat(np.linspace(0, 1, len(q)), sides); return m
def moved(m, r=None, at=(0, 0, 0)):
    if r is not None: r = np.asarray(r, F); m.v = m.v @ r.T; m.n = m.n @ r.T
    m.v = m.v + V(*at); return m
def turn(x=0, y=0, z=0):
    x, y, z = np.radians([x, y, z]); X = np.array([[1, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]]); Y = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]]); Z = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]]); return (Z @ Y @ X).astype(F)
def rays(n=40):
    i = np.arange(n) + .5; z = np.sqrt(i / n); a = i * 2.399963; r = np.sqrt(1 - z * z); return np.column_stack([r * np.cos(a), r * np.sin(a), z])
def ambient(p, n, trees, reach=.10, lift=.004):
    """Cosine weighted openness per vertex, soft falloff."""
    d = rays(); up = np.where(np.abs(n[:, 2:3]) > .9, V(1, 0, 0), V(0, 0, 1)); x = unit(np.cross(up, n)); y = np.cross(n, x); out = np.zeros(len(p), F)
    for i in range(len(p)):
        o = Vector((p[i] + n[i] * lift).tolist()); s = 0.
        for r in (d @ np.stack([x[i], y[i], n[i]])).tolist():
            for t in trees:
                h = t.ray_cast(o, Vector(r), reach)
                if h[0] is not None: s += 1 - h[3] / reach; break
        out[i] = 1 - s / len(d)
    return out
def relax(f, x, rounds):
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.unique(np.vstack([e, e[:, ::-1]]), axis=0); k = np.maximum(np.bincount(e[:, 0], minlength=len(x)), 1); x = x.astype(float)
    for _ in range(rounds): x = .5 * x + .5 * np.bincount(e[:, 0], x[e[:, 1]], len(x)) / k
    return x.astype(F)
def tree(m): return BVHTree.FromPolygons(m.v.tolist(), m.f.tolist())
def strip_dead(m, area=1e-10):
    a = norm(np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])); return subset(m, a > area)
def subset(m, keep):
    f = m.f[keep]; u, i = np.unique(f, return_inverse=True); o = Mesh(m.v[u], i.reshape(-1, 3), m.n[u], 0)
    for k in ('part', 'face', 'on', 'loose', 'uvw'): setattr(o, k, getattr(m, k)[u])
    o.w = {b: x[u] for b, x in m.w.items()}
    if hasattr(m, 'flag'): o.flag = m.flag[u]
    return o

def coil_uv(m, tube, size):
    """Spiral tube cut into one strip per whorl, everything else unwrapped into the free corner. Unit square."""
    k = tube[m.f].all(1); out = np.zeros((len(m.f), 3, 2), F); t = m.uvw[m.f[k], 0]; a = np.arctan2(m.uvw[m.f[k], 2], m.uvw[m.f[k], 1]) % TAU; a = np.where(a.max(1, keepdims=True) - a > np.pi, a + TAU, a); a = (a - a.min()) / TAU; x = np.empty((k.sum(), 3, 2), F); rows = np.unique(m.uvw[tube, 0]); lo = rows[0]
    cut = [lo, rows[np.argmin(np.abs(rows - (lo + (rows[-1] - lo) * .40)))], rows[np.argmin(np.abs(rows - (lo + (rows[-1] - lo) * .72)))], rows[-1]]
    for i, (u, v, w, h) in enumerate(((0, .53, 1, .47), (0, .25, .46, .25), (0, .06, .27, .16))): f = t.mean(1); f = (f > cut[i]) & (f < cut[i + 1]); x[f] = np.stack([u + w * (.012 + .976 * (t[f] - cut[i]) / (cut[i + 1] - cut[i])), v + h * (.012 + .976 * a[f] / max(a.max(), 1))], -1)
    out[k] = x; out[~k] = unwrap(subset(m, ~k), int(size * .5), 4) * .5 + V(.5, 0); return out
def pack(meshes, rects, size):
    """Unwraps every group into its own rectangle (u, v, width) of one atlas."""
    return np.concatenate([unwrap(m, int(size * w), 5) * w + V(u, v) for m, (u, v, w) in zip(meshes, rects)])
def write(path, m, uv, flags, pigment, rig=None, title=None):
    """One mesh with the channels CastPaint and Reservoir read: atlas, flags in the second UV set, vertex pigment."""
    name = title or Path(path).stem; me = bpy.data.meshes.new(name); me.from_pydata(m.v.tolist(), [], m.f.tolist()); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    for layer, x in (('Project', uv.reshape(-1, 2)), ('Influence', flags[m.f].reshape(-1, 2))): me.uv_layers.new(name=layer).data.foreach_set('uv', np.ascontiguousarray(x.ravel(), F))
    c = me.color_attributes.new(name='Pigment', type='FLOAT_COLOR', domain='CORNER'); c.data.foreach_set('color', np.column_stack([pigment, np.ones(len(m.v))]).astype(F)[m.f].ravel()); me.color_attributes.active_color = c
    me.shade_smooth(); me.normals_split_custom_set_from_vertices(m.n.tolist())
    if rig is not None: bind(ob, m, rig)
    return ob
def bind(ob, m, rig):
    names = [b.name for b in rig.data.bones]; W = np.zeros((len(m.v), len(names)), F)
    for k, w in m.w.items(): W[:, names.index(k)] += w
    order = np.argsort(-W, 1)[:, :4]; keep = np.take_along_axis(W, order, 1); lost = 1 - keep.sum(1) / W.sum(1); print('WEIGHTS', ob.name, 'largest cut', lost.max().round(3)); keep[keep < .004] = 0; keep /= keep.sum(1, keepdims=True); assert np.isfinite(keep).all(), ob.name
    groups = [ob.vertex_groups.new(name=k) for k in names]
    for i in range(len(m.v)):
        for g, w in zip(order[i].tolist(), keep[i].tolist()):
            if w > 0: groups[g].add([i], w, 'REPLACE')
    ob.modifiers.new('Pose', 'ARMATURE').object = rig; ob.parent = rig
def export(path, objects, baked):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL', bake_space_transform=baked, bake_anim=False, add_leaf_bones=False, colors_type='LINEAR', prioritize_active_color=True, mesh_smooth_type='OFF', use_mesh_modifiers=False)
def audit(m, name):
    """Edges used by more than two faces, holes, thin faces, faces turned against their normals."""
    e = np.sort(np.vstack([m.f[:, [0, 1]], m.f[:, [1, 2]], m.f[:, [2, 0]]]), 1); _, k = np.unique(e, axis=0, return_counts=True); c = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]]); a = norm(c); flip = ((c * m.n[m.f].mean(1)).sum(1) < 0).sum()
    print(f'MESH {name}: {len(m.v)} vertices {len(m.f)} triangles, open edges {(k == 1).sum()}, shared by 3+ {(k > 2).sum()}, zero area {(a < 1e-10).sum()}, against normal {flip}, box {m.v.min(0).round(3)} {m.v.max(0).round(3)}')

