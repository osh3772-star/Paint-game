"""Geometry kit for the Neoul crew. Runs inside Blender 5.3 (numpy + openvdb).

Shapes are signed distance fields, so every joint is a smooth blend and normals
come from the field itself. Texture detail is evaluated per texel in bind space.
Blender axes: Z up, -Y forward, the character's right hand is at -X.
"""
import bpy, bmesh
import numpy as np
import openvdb

F = np.float32
def V(*a): return np.array(a, dtype=F)
def norm(v): return np.sqrt((v * v).sum(-1))
def unit(v): return v / np.maximum(norm(v)[..., None], 1e-9)
def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t

# ---------------------------------------------------------------- fields
def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def ball(p, c, r): return norm(p - V(*c)) - r
def ellipsoid(p, c, r):
    q = p - V(*c); r = V(*r)
    a = norm(q / r); b = norm(q / (r * r))
    return a * (a - 1) / np.maximum(b, 1e-6)
def cone(p, a, b, ra, rb):
    a, b = V(*a), V(*b); d = b - a
    t = np.clip(((p - a) @ d) / (d @ d), 0, 1)
    return norm(p - a - t[..., None] * d) - mix(ra, rb, t)
def box(p, c, h, r=.0):
    q = np.abs(p - V(*c)) - V(*h) + r
    return norm(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
def spline(points, n=24):
    """Centripetal-free Catmull-Rom, clamped ends. Works for any column count."""
    q = np.asarray(points, dtype=float)
    q = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]])
    out = []
    for i in range(1, len(q) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        a, b, c, d = q[i - 1:i + 3]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(q[-2][None])
    return np.vstack(out).astype(F)
def tube(p, path, radii, squash=None):
    """Tapered sweep along a dense path. squash=(axis,scale) flattens the section."""
    path = np.asarray(path, F); radii = np.asarray(radii, F)
    if squash is not None:
        ax = unit(V(*squash[0])); k = squash[1]
        p = p + ((p @ ax)[..., None] * ax) * (1 / k - 1)
        path = path + ((path @ ax)[..., None] * ax) * (1 / k - 1)
    best = np.full(p.shape[:-1], 9, F)
    for a, b, ra, rb in zip(path[:-1], path[1:], radii[:-1], radii[1:]):
        d = b - a; L = float(d @ d)
        if L < 1e-10: continue
        t = np.clip(((p - a) @ d) / L, 0, 1)
        np.minimum(best, norm(p - a - t[..., None] * d) - mix(ra, rb, t), out=best)
    return best * (squash[1] if squash is not None else 1)
def mirror(p):
    q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q

def gradient(f, p, e=.0012):
    g = np.empty_like(p)
    for i in range(3):
        d = np.zeros(3, F); d[i] = e
        g[:, i] = f(p + d) - f(p - d)
    return g / (2 * e)

class Mesh:
    """Triangles with per-vertex channels. face=face coordinates, loose=sway, part=label."""
    def __init__(self, v, f, n, part):
        self.v = np.asarray(v, F); self.f = np.asarray(f, np.int32); self.n = np.asarray(n, F)
        self.part = np.full(len(self.v), part, np.int32)
        self.face = np.zeros((len(self.v), 2), F)
        self.on = np.zeros(len(self.v), F); self.loose = np.zeros(len(self.v), F)
        self.uvw = np.zeros((len(self.v), 3), F)   # free per-part parameters for painting
        self.w = {}
    @staticmethod
    def join(items):
        items = [m for m in items if m is not None]
        out = Mesh(np.vstack([m.v for m in items]), np.zeros((0, 3), int), np.vstack([m.n for m in items]), 0)
        off, tri = 0, []
        for m in items: tri.append(m.f + off); off += len(m.v)
        out.f = np.vstack(tri)
        for k in ('part', 'face', 'on', 'loose', 'uvw'): setattr(out, k, np.concatenate([getattr(m, k) for m in items]))
        names = sorted({b for m in items for b in m.w})
        for b in names:
            out.w[b] = np.concatenate([m.w.get(b, np.zeros(len(m.v), F)) for m in items])
        return out
    def mirrored(self, part=None):
        m = Mesh(self.v * V(-1, 1, 1), self.f[:, ::-1], self.n * V(-1, 1, 1), 0)
        m.part = self.part.copy() if part is None else np.full(len(self.v), part, np.int32)
        m.face = self.face * V(-1, 1); m.on = self.on.copy(); m.loose = self.loose.copy(); m.uvw = self.uvw.copy()
        swap = lambda b: b[:-1] + {'L': 'R', 'R': 'L'}[b[-1]] if b[-1] in 'LR' else b
        m.w = {swap(b): w.copy() for b, w in self.w.items()}
        return m

def _decimate(v, f, target):
    if len(f) <= target: return v, f
    me = bpy.data.meshes.new('tmp'); me.from_pydata(v.tolist(), [], f.tolist())
    ob = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.new('d', 'DECIMATE'); mod.ratio = target / len(f); mod.use_collapse_triangulate = True
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = ev.to_mesh(); m.calc_loop_triangles()
    nv = np.empty(len(m.vertices) * 3, F); m.vertices.foreach_get('co', nv)
    nf = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', nf)
    ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return nv.reshape(-1, 3), nf.reshape(-1, 3)

def solid(f, lo, hi, voxel, tris, part, snap=3):
    """Polygonise a field, reduce it, then slide every vertex back onto the true surface."""
    lo, hi = V(*lo), V(*hi)
    n = np.ceil((hi - lo) / voxel).astype(int) + 1
    ax = [lo[i] + voxel * np.arange(n[i], dtype=F) for i in range(3)]
    grid = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
    d = np.concatenate([f(c) for c in np.array_split(grid, max(1, len(grid) // 400000))]).reshape(n).astype(F)
    band = 3 * voxel
    vdb = openvdb.FloatGrid(band); vdb.copyFromArray(np.clip(d, -band, band));
    p, q = vdb.convertToQuads(0.0)
    p = p * voxel + lo
    t = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    p, t = _decimate(p, t, tris)
    for _ in range(snap):
        g = gradient(f, p); p = p - np.clip(f(p), -voxel, voxel)[:, None] * g / np.maximum((g * g).sum(-1), .25)[:, None]
    nrm = unit(gradient(f, p))
    a = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    if (a * nrm[t].mean(1)).sum() < 0: t = t[:, ::-1]
    return Mesh(p, t, nrm, part)

def smooth_normals(v, f):
    a = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    n = np.zeros_like(v)
    for i in range(3): np.add.at(n, f[:, i], a)
    return unit(n)

def sheet(P, part, closed_u=False, closed_v=False):
    """Grid of points (nu,nv,3) to a mesh with averaged normals."""
    nu, nv = P.shape[:2]
    i = np.arange(nu if closed_u else nu - 1); j = np.arange(nv if closed_v else nv - 1)
    I, J = np.meshgrid(i, j, indexing='ij'); I1 = (I + 1) % nu; J1 = (J + 1) % nv
    q = np.stack([I * nv + J, I1 * nv + J, I1 * nv + J1, I * nv + J1], -1).reshape(-1, 4)
    f = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    v = P.reshape(-1, 3).astype(F)
    return Mesh(v, f, smooth_normals(v, f), part)

def ruffle(root, out, lift, width, waves, amp, thick, part, nt=7, phase=0., closed=False, taper=0., curl=0.):
    """Thick frilled strip. root (n,3) attachment line, out/lift unit directions per point.

    The wave amplitude grows toward the lip, where the section closes in a round bead.
    """
    n = len(root); s = np.linspace(0, 1, n, endpoint=not closed)
    width = np.broadcast_to(np.asarray(width, F), (n,)).copy()
    if taper: width *= (step(0, taper, s) * step(0, taper, 1 - s)) ** .6
    wave = np.sin(2 * np.pi * (waves * s) + phase); wave2 = np.sin(4 * np.pi * waves * s + phase * 1.7 + .8)
    amp = np.broadcast_to(np.asarray(amp, F), (n,)) * (width / max(width.max(), 1e-6))
    # profile: top side out to the bead, then back along the underside
    t = np.concatenate([np.linspace(0, 1, nt), np.linspace(1, 0, nt)])
    side = np.concatenate([np.ones(nt), -np.ones(nt)])
    bead = 1 + .75 * step(.72, .95, t)
    height = thick * bead * np.where(t > .985, .42, 1.)
    P = np.empty((n, 2 * nt, 3), F)
    for j in range(2 * nt):
        u = t[j]
        bend = curl * u * u
        reach = width * (np.sin(bend) / bend if bend > 1e-4 else 1) * u
        rise = width * ((1 - np.cos(bend)) / bend if bend > 1e-4 else 0) * u
        r = root + out * reach[:, None] + lift * (rise + amp * (u ** 1.6) * (wave + .22 * wave2) + side[j] * height[j] * .5)[:, None]
        P[:, j] = r
    m = sheet(P, part, closed_u=closed)
    m.uvw[:, 0] = np.repeat(s, 2 * nt); m.uvw[:, 1] = np.tile(t, n)
    m.uvw[:, 2] = np.repeat(wave, 2 * nt)
    m.loose = (np.tile(t, n) ** 1.4).astype(F)
    a = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    up = np.repeat(lift, 2 * nt, 0) * np.tile(side, n)[:, None]
    if (m.n * up).sum() < 0: m.f = m.f[:, ::-1]; m.n = -m.n
    return m

# ---------------------------------------------------------------- texture
def unwrap(m, size, margin=6, angle=1.15):
    me = bpy.data.meshes.new('uv'); me.from_pydata(m.v.tolist(), [], m.f.tolist())
    ob = bpy.data.objects.new('uv', me); bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    me.uv_layers.new(name='a')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=angle, island_margin=margin / size, area_weight=.4, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.empty(len(me.loops) * 2, F); me.uv_layers[0].data.foreach_get('uv', uv)
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return uv.reshape(-1, 3, 2)

def raster(m, uv, size):
    """Texel -> (triangle, barycentric). Bucketed by bounding box, fully vectorised."""
    P = uv * size - .5
    lo = np.floor(P.min(1)).astype(int); hi = np.ceil(P.max(1)).astype(int)
    span = (hi - lo).max(1) + 1
    tri = np.full((size, size), -1, np.int32); bary = np.zeros((size, size, 2), F)
    d = (P[:, 1, 0] - P[:, 0, 0]) * (P[:, 2, 1] - P[:, 0, 1]) - (P[:, 2, 0] - P[:, 0, 0]) * (P[:, 1, 1] - P[:, 0, 1])
    prev = 0
    for w in (4, 8, 16, 32, 64, 128, 256, size):
        ids = np.flatnonzero((span > prev) & (span <= w) & (np.abs(d) > 1e-9)); prev = w
        if not len(ids): continue
        gy, gx = np.mgrid[0:w, 0:w]; g = np.stack([gx.ravel(), gy.ravel()], -1)
        for part in np.array_split(ids, max(1, len(ids) * w * w // 3000000)):
            q = lo[part][:, None] + g[None]
            r = q - P[part, 0][:, None]
            e1 = (P[part, 1] - P[part, 0])[:, None]; e2 = (P[part, 2] - P[part, 0])[:, None]; D = d[part][:, None]
            b = (r[..., 0] * e2[..., 1] - r[..., 1] * e2[..., 0]) / D
            c = (e1[..., 0] * r[..., 1] - e1[..., 1] * r[..., 0]) / D
            ok = (b >= -.02) & (c >= -.02) & (b + c <= 1.02) & (q >= 0).all(-1) & (q < size).all(-1)
            i, j = np.nonzero(ok); x, y = q[i, j].T
            tri[y, x] = part[i]; bary[y, x, 0] = b[i, j]; bary[y, x, 1] = c[i, j]
    return tri, bary

def texels(m, tri, bary):
    ys, xs = np.nonzero(tri >= 0); t = m.f[tri[ys, xs]]
    b = np.clip(bary[ys, xs], 0, 1); w = np.column_stack([1 - b.sum(1), b])[..., None]
    pick = lambda a: (a[t] * (w if a.ndim > 1 else w[..., 0])).sum(1)
    return dict(y=ys, x=xs, p=pick(m.v), n=unit(pick(m.n)), part=m.part[t[:, 0]], face=pick(m.face),
                on=pick(m.on), loose=pick(m.loose), uvw=pick(m.uvw))

def fill(img, known, rounds=10):
    """Bleed colour outward so mips never pick up the background."""
    img = img.copy(); known = known.copy()
    for _ in range(rounds):
        acc = np.zeros_like(img); cnt = np.zeros(known.shape, F)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            k = np.roll(known, (dy, dx), (0, 1)); acc += np.roll(img, (dy, dx), (0, 1)) * k[..., None]; cnt += k
        new = (~known) & (cnt > 0); img[new] = acc[new] / cnt[new][:, None]; known |= new
    img[~known] = img[known].mean(0)
    return img

def occlusion(f, p, n, reach=.075):
    out = np.zeros(len(p), F); total = 0
    for i, h in enumerate((.12, .3, .6, 1.)):
        d = h * reach; w = .8 ** i
        out += w * np.clip((d - f(p + n * d)) / d, 0, 1); total += w
    return np.clip(1 - out / total, 0, 1)

def save_png(path, rgb, alpha=None):
    a = np.ones(rgb.shape[:2], F) if alpha is None else alpha
    px = np.dstack([np.clip(rgb, 0, 1), np.clip(a, 0, 1)]).astype(F)
    im = bpy.data.images.new('out', px.shape[1], px.shape[0], alpha=True, float_buffer=False)
    im.alpha_mode = 'CHANNEL_PACKED'; im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(px.ravel()); im.filepath_raw = str(path); im.file_format = 'PNG'; im.save()
    bpy.data.images.remove(im)

# ---------------------------------------------------------------- skeleton
JOINTS = [('Root', None, (0, 0, 0)), ('Hips', 'Root', (0, 0, .665)), ('Spine', 'Hips', (0, 0, .785)),
          ('Chest', 'Spine', (0, 0, .932)), ('Neck', 'Chest', (0, 0, 1.045)), ('Head', 'Neck', (0, 0, 1.175))]
for s, x in (('R', -1), ('L', 1)):
    JOINTS += [('Collar' + s, 'Chest', (.052 * x, 0, 1.002)), ('Arm' + s, 'Collar' + s, (.163 * x, 0, .996)),
               ('Fore' + s, 'Arm' + s, (.33 * x, .012, .845)), ('Hand' + s, 'Fore' + s, (.481 * x, -.009, .691)),
               ('Thigh' + s, 'Hips', (.094 * x, 0, .665)), ('Shin' + s, 'Thigh' + s, (.104 * x, -.028, .391)),
               ('Foot' + s, 'Shin' + s, (.116 * x, 0, .112)), ('Toe' + s, 'Foot' + s, (.116 * x, -.126, .05)),
               ('Deltoid' + s, 'Collar' + s, (.163 * x, 0, .996)), ('Elbow' + s, 'Arm' + s, (.33 * x, .012, .845)),
               ('Twist' + s, 'Fore' + s, (.33 * x, .012, .845)), ('Wrist' + s, 'Fore' + s, (.481 * x, -.009, .691)),
               ('Knee' + s, 'Thigh' + s, (.104 * x, -.028, .391))]
J = {k: V(*p) for k, _, p in JOINTS}

def chain(p, joints, nodes):
    """Partition-of-unity weights along a limb. nodes=[(distance along limb, bone)]"""
    pts = [J[j] for j in joints]; best = np.full(len(p), 9., F); s = np.zeros(len(p), F); run = 0.
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        d = b - a; L = float(np.sqrt(d @ d)); t = ((p - a) @ d) / (L * L)
        lo = -9 if i == 0 else 0; hi = 9 if i == len(pts) - 2 else 1
        t = np.clip(t, lo, hi); q = norm(p - a - t[:, None] * d); hit = q < best
        best = np.where(hit, q, best); s = np.where(hit, run + t * L, s); run += L
    return s, hats(s, nodes)
def hats(s, nodes):
    w = {}
    for i, (at, bone) in enumerate(nodes):
        up = np.ones(len(s), F) if i == 0 else step(nodes[i - 1][0], at, s)
        dn = np.ones(len(s), F) if i == len(nodes) - 1 else 1 - step(at, nodes[i + 1][0], s)
        w[bone] = w.get(bone, 0) + (np.minimum(up, dn)).astype(F)
    return w
def blend(a, b, t):
    out = {}
    for k in set(a) | set(b): out[k] = a.get(k, 0) * (1 - t) + b.get(k, 0) * t
    return out

def armature(joints=JOINTS, name='Rig', tails=None):
    a = bpy.data.armatures.new(name); rig = bpy.data.objects.new(name, a)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig; rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); pos = {k: np.array(p, float) for k, _, p in joints}
    aim = {'Hips': 'Spine', 'Spine': 'Chest', 'Chest': 'Neck', 'Neck': 'Head'}
    for s in 'RL':
        aim.update({'Collar' + s: 'Arm' + s, 'Arm' + s: 'Fore' + s, 'Fore' + s: 'Hand' + s, 'Thigh' + s: 'Shin' + s,
                    'Shin' + s: 'Foot' + s, 'Foot' + s: 'Toe' + s, 'Deltoid' + s: 'Fore' + s, 'Elbow' + s: 'Hand' + s,
                    'Twist' + s: 'Hand' + s, 'Knee' + s: 'Foot' + s})
    for k, parent, p in joints:
        b = a.edit_bones.new(k); p = np.array(p, float); side = 1 if k[-1] == 'L' else -1
        if tails and k in tails: end = np.array(tails[k], float)
        elif k in aim and aim[k] in pos:
            full = k[:-1] not in ('Deltoid', 'Elbow', 'Knee')
            end = p + (pos[aim[k]] - p) * (1 if full else .32)
        elif k == 'Root': end = p + [0, -.144, 0]
        elif k == 'Head': end = p + [0, 0, .25]
        elif k[:-1] in ('Hand', 'Wrist'): end = p + np.array([.068 * side, 0, -.087]) * (1 if k[:-1] == 'Hand' else .5)
        elif k[:-1] == 'Toe': end = p + [0, -.076, 0]
        else: end = p + [0, 0, .066]
        b.head = p; b.tail = end; b.use_deform = k != 'Root'
        if parent: b.parent = a.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for bone in a.bones:
        g = 'Right' if bone.name[-1] == 'R' else 'Left' if bone.name[-1] == 'L' else 'Spine'
        (a.collections.get(g) or a.collections.new(g)).assign(bone)
        bone.color.palette = {'Right': 'THEME03', 'Left': 'THEME04', 'Spine': 'THEME09'}[g]
    return rig

def build_object(m, uv, title, rig=None, keys=None):
    me = bpy.data.meshes.new(title); me.from_pydata(m.v.tolist(), [], m.f.tolist())
    ob = bpy.data.objects.new(title, me); bpy.context.scene.collection.objects.link(ob)
    a = me.uv_layers.new(name='Atlas'); a.data.foreach_set('uv', np.ascontiguousarray(uv.ravel(), F))
    b = me.uv_layers.new(name='Face'); b.data.foreach_set('uv', np.ascontiguousarray(m.face[m.f].ravel(), F))
    c = me.color_attributes.new(name='Sway', type='FLOAT_COLOR', domain='CORNER')
    rgba = np.column_stack([m.on, m.loose, np.zeros(len(m.v)), np.ones(len(m.v))]).astype(F)
    c.data.foreach_set('color', rgba[m.f].ravel()); me.color_attributes.active_color = c
    me.shade_smooth(); me.normals_split_custom_set_from_vertices(m.n.tolist())
    if rig is not None:
        names = [b.name for b in rig.data.bones]; W = np.zeros((len(m.v), len(names)), F)
        for k, w in m.w.items(): W[:, names.index(k)] += w
        order = np.argsort(-W, 1)[:, :4]; keep = np.take_along_axis(W, order, 1)
        keep[keep < .004] = 0; keep /= keep.sum(1, keepdims=True)
        assert np.isfinite(keep).all(), title
        groups = [ob.vertex_groups.new(name=k) for k in names]
        for i in range(len(m.v)):
            for g, w in zip(order[i], keep[i]):
                if w > 0: groups[g].add([i], float(w), 'REPLACE')
        ob.modifiers.new('Pose', 'ARMATURE').object = rig; ob.parent = rig
    if keys:
        ob.shape_key_add(name='Basis', from_mix=False)
        for name, co in keys.items():
            k = ob.shape_key_add(name=name, from_mix=False); k.data.foreach_set('co', np.ascontiguousarray(co.ravel(), F)); k.value = 0
    return ob

def export_fbx(path, objects, baked):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True, axis_forward='-Z', axis_up='Y',
        apply_scale_options='FBX_SCALE_ALL', bake_space_transform=baked, bake_anim=False, add_leaf_bones=False,
        colors_type='LINEAR', prioritize_active_color=True, mesh_smooth_type='OFF', use_mesh_modifiers=False)
