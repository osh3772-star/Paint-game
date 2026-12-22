"""Closed, evenly wound versions of the torn supplied meshes, written in the supplier format for Dock.py.
Tools/Tide/mend.ps1 [ID ...]   ->  IncomingRemade/<ID>/export
"""
import bpy, bmesh, sys, math, time
import numpy as np
import openvdb as vdb
from pathlib import Path
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
root = Path(__file__).resolve().parents[2]
source = root / 'IncomingArt'
dest = root / 'IncomingRemade'
SIZE = 1024
# res: voxels along the longest side. close: widest gap to bridge and puff: added skin, both in voxels.
DEFAULT = dict(res=300, close=2.6, puff=.45, tris=14000)
PLAN = {'SEA_Rock_A': dict(tris=5000, close=1.6, puff=.2, smooth=1)}

def soup(o):
    m = o.data; m.calc_loop_triangles(); n = len(m.loop_triangles)
    v = np.empty((len(m.vertices), 3), 'f'); m.vertices.foreach_get('co', v.ravel())
    M = np.array(o.matrix_world, 'f'); v = v @ M[:3, :3].T + M[:3, 3]
    t = np.empty((n, 3), 'i'); m.loop_triangles.foreach_get('vertices', t.ravel())
    l = np.empty((n, 3), 'i'); m.loop_triangles.foreach_get('loops', l.ravel())
    k = np.empty(n, 'i'); m.loop_triangles.foreach_get('material_index', k)
    uv = np.empty((len(m.loops), 2), 'f'); m.uv_layers.active.data.foreach_get('uv', uv.ravel())
    p = v[t]; area = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)
    keep = area > 1e-12
    return p[keep], uv[l][keep], k[keep], [s.material for s in o.material_slots]

def shells(v, f):
    """Component number per face."""
    lab = np.arange(len(v))
    while True:
        low = lab[f].min(1); new = lab.copy()
        for i in range(3): np.minimum.at(new, f[:, i], low)
        new = new[new]
        if (new == lab).all(): break
        lab = new
    return lab[f[:, 0]]

def volume(v, f):
    a, b, c = v[f].astype('d').transpose(1, 0, 2); return np.einsum('ij,ij->i', a, np.cross(b, c)) / 6

def polygons(grid, iso):
    v, t, q = grid.convertToPolygons(isovalue=iso, adaptivity=0.)
    f = np.concatenate([t.astype('i8').reshape(-1, 3), q[:, [0, 1, 2]].astype('i8'), q[:, [0, 2, 3]].astype('i8')]) if len(q) else t.astype('i8')
    if volume(v, f).sum() < 0: f = f[:, ::-1]
    return v, f

def compact(v, f):
    used, inv = np.unique(f, return_inverse=True); return v[used], inv.reshape(-1, 3)

def close(p, h, r, puff, crumbs):
    xf = vdb.createLinearTransform(voxelSize=h)
    n = len(p); flat = p.reshape(-1, 3).astype('f'); tri = np.arange(3 * n, dtype='u4').reshape(-1, 3)
    # The sign is meaningless on torn input, so only the distance is used.
    g = vdb.FloatGrid.createLevelSetFromPolygons(flat, triangles=tri, transform=xf, halfWidth=r + 2)
    lo, hi = g.evalActiveVoxelBoundingBox(); lo = np.array(lo) - 3; dim = np.array(hi) - lo + 4
    a = np.empty(dim, 'f'); g.copyToArray(a, ijk=tuple(int(x) for x in lo)); np.abs(a, out=a)
    u = vdb.FloatGrid(float((r + 2) * h)); u.copyFromArray(a, ijk=tuple(int(x) for x in lo)); u.transform = xf
    v, f = polygons(u, r * h)
    c = shells(v, f); vol = volume(v, f); ids, inv = np.unique(c, return_inverse=True); total = np.bincount(inv, vol)
    good = total > 0
    order = [i for i in np.argsort(-total) if good[i]]; keep = []
    for i in order:
        s = v[f[inv == i]]
        x = Vector(s[0, 0])
        if any(inside(b, x) for b in keep): good[i] = False; continue
        if len(keep) < 40: keep.append(BVHTree.FromPolygons(s.reshape(-1, 3).tolist(), np.arange(3 * len(s)).reshape(-1, 3).tolist()))
    v, f = compact(v, f[good[inv]])
    s = vdb.FloatGrid.createLevelSetFromPolygons(v.astype('f'), triangles=f.astype('u4'), transform=xf, halfWidth=r + 3)
    v, f = polygons(s, -(r - puff) * h)
    c = shells(v, f); ids, inv = np.unique(c, return_inverse=True); vol = np.bincount(inv, volume(v, f))
    size = np.array([np.ptp(v[f[inv == i]].reshape(-1, 3), axis=0).max() for i in range(len(ids))])
    return compact(v, f[((size > crumbs) & (vol > 0))[inv]])

def inside(tree, x):
    d = Vector((.3713, .5571, .7429)).normalized(); n = 0; at = x.copy()
    for _ in range(200):
        hit, _, i, _ = tree.ray_cast(at, d)
        if hit is None: break
        n += 1; at = hit + d * 1e-5
    return n % 2 == 1

def mesh(name, v, f):
    m = bpy.data.meshes.new(name); m.from_pydata(v.tolist(), [], f.tolist()); m.update()
    o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o)
    return o

def apply(o, kind, **kw):
    mod = o.modifiers.new('m', kind)
    for k, x in kw.items(): setattr(mod, k, x)
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]): bpy.ops.object.modifier_apply(modifier='m')

def pixels(path):
    im = bpy.data.images.load(str(path)); im.colorspace_settings.name = 'Non-Color'
    w, h = im.size; a = np.empty(w * h * 4, 'f'); im.pixels.foreach_get(a); return a.reshape(h, w, 4)[..., :3].copy()

def sample(a, uv):
    h, w = a.shape[:2]; x = (uv[:, 0] % 1) * w - .5; y = (uv[:, 1] % 1) * h - .5
    i, j = np.floor(x).astype(int), np.floor(y).astype(int); s, t = (x - i)[:, None], (y - j)[:, None]
    g = lambda a_, b_: a[b_ % h, a_ % w]
    return (g(i, j) * (1 - s) + g(i + 1, j) * s) * (1 - t) + (g(i, j + 1) * (1 - s) + g(i + 1, j + 1) * s) * t

def raster(uv, xyz, size):
    """World position for every covered texel."""
    out = np.full((size, size, 3), np.nan, 'f'); T = uv * size - .5
    lo = np.maximum(np.floor(T.min(1)).astype(int), 0); hi = np.minimum(np.ceil(T.max(1)).astype(int), size - 1)
    for k in range(len(T)):
        (x0, y0), (x1, y1) = lo[k], hi[k]
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); a, b, c = T[k]
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9: continue
        w1 = ((gx - a[0]) * (c[1] - a[1]) - (gy - a[1]) * (c[0] - a[0])) / d; w2 = ((b[0] - a[0]) * (gy - a[1]) - (b[1] - a[1]) * (gx - a[0])) / d; w0 = 1 - w1 - w2
        e = -.6 / max(1, math.sqrt(abs(d))); ok = (w0 > e) & (w1 > e) & (w2 > e)
        if not ok.any(): continue
        w = np.stack([w0[ok], w1[ok], w2[ok]], 1); w = np.clip(w, 0, 1); w /= w.sum(1, keepdims=True)
        out[gy[ok], gx[ok]] = w @ xyz[k]
    return out

def spread(a, known):
    """Fill the texels between islands from their neighbours."""
    a = a.copy(); known = known.copy()
    for _ in range(24):
        if known.all(): break
        s = np.zeros_like(a); n = np.zeros(known.shape, 'f')
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = np.roll(known, (dy, dx), (0, 1)); s += np.roll(a, (dy, dx), (0, 1)) * k[..., None]; n += k
        new = ~known & (n > 0); a[new] = s[new] / n[new][:, None]; known |= new
    a[~known] = a[known].mean(0) if known.any() else 0
    return a

def material_maps(folder, mats):
    """Base, rough and metal pictures of every material slot."""
    tex = {p.name.lower(): p for d in ('textures', 'export', 'export/textures') for p in (folder / d).glob('*.png')}; out = []; cache = {}
    for m in mats:
        e = {}
        for n in m.node_tree.nodes if m.node_tree else []:
            if n.type != 'TEX_IMAGE' or not n.image: continue
            name = Path(n.image.filepath).name.lower(); s = name.rsplit('_', 1)[-1].split('.')[0]
            kind = {'basecolor': 'base', 'alb': 'base', 'albedo': 'base', 'roughness': 'rough', 'rgh': 'rough', 'metallic': 'metal', 'met': 'metal'}.get(s, s)
            if name not in cache: cache[name] = pixels(tex[name])
            e[kind] = cache[name]
        out.append((e, 'team' in m.name.lower()))
    return out

def mend(folder, plan):
    t0 = time.time(); key = folder.name
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(folder / 'export' / (key + '.fbx')), use_image_search=False, use_anim=False)
    sc = bpy.context.scene; sockets = {}; parts = {}; pivots = {}
    for o in list(sc.objects):
        n = o.name.split('.')[0]
        if o.type == 'EMPTY': sockets[n] = o.matrix_world.translation.copy(); continue
        pivots[n] = o.matrix_world.translation.copy(); parts[n] = soup(o)
    mats = [m for m in bpy.data.materials if m.users]; maps = {}
    for p, uv, k, slots in parts.values():
        for m in slots:
            if m.name not in maps: maps[m.name] = material_maps(folder, [m])[0]
    for o in list(sc.objects): bpy.data.objects.remove(o)
    every = np.concatenate([p.reshape(-1, 3) for p, *_ in parts.values()]); size = np.ptp(every, axis=0).max()
    total = plan['tris']; made = {}; weight = {}
    for n, (p, uv, k, slots) in parts.items():
        own = np.ptp(p.reshape(-1, 3), axis=0).max(); h = max(size / plan['res'], own / 420); h = min(h, own / 60)
        v, f = close(p, h, plan['close'], plan['puff'], min(plan.get('crumbs', .03) * size, own * .5))
        assert len(f), (key, n)
        o = mesh(n, v, f); apply(o, 'SMOOTH', factor=.5, iterations=plan.get('smooth', 2))
        made[n] = o; weight[n] = sum(q.area for q in o.data.polygons)
        print('CLOSED', key, n, len(p), '->', len(f), 'voxel', round(h, 4), flush=True)
    s = sum(math.sqrt(w) for w in weight.values()); final = []
    for n, o in made.items():
        fine = o.data.copy(); goal = max(120, total * (.5 * math.sqrt(weight[n]) / s + .5 * weight[n] / sum(weight.values())))
        apply(o, 'DECIMATE', ratio=min(1, goal / len(o.data.polygons)), use_collapse_triangulate=True)
        fv = np.empty((len(fine.vertices), 3), 'f'); fine.vertices.foreach_get('co', fv.ravel())
        fn = np.empty((len(fine.vertices), 3), 'f'); fine.vertices.foreach_get('normal', fn.ravel())
        tree = BVHTree.FromPolygons(fv.tolist(), [tuple(q.vertices) for q in fine.polygons], all_triangles=True)
        tri = np.array([q.vertices[:] for q in fine.polygons]); normals = []
        flat = np.array([q.normal[:] for q in o.data.polygons]); corner = np.array([l.vertex_index for l in o.data.loops]); owner = np.repeat(np.arange(len(flat)), 3)
        near = []
        for vert in o.data.vertices:
            x, nn, i, _ = tree.find_nearest(vert.co); t = tri[i]; w = np.array([1 / (np.linalg.norm(fv[a] - np.array(x)) + 1e-6) for a in t]); near.append((fn[t] * w[:, None]).sum(0))
        near = np.array(near); near /= np.linalg.norm(near, axis=1, keepdims=True) + 1e-9
        c = near[corner]; bad = np.einsum('ij,ij->i', c, flat[owner]) < .3; c[bad] = flat[owner][bad]
        final.append(o); made[n] = (o, c); bpy.data.meshes.remove(fine)
    bpy.ops.object.select_all(action='DESELECT')
    for o in final: o.data.uv_layers.new(name='Coordinates'); o.select_set(True)
    bpy.context.view_layer.objects.active = final[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.004, area_weight=.2, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    base = np.zeros((SIZE, SIZE, 3), 'f'); known = np.zeros((SIZE, SIZE), bool); extra = np.zeros((SIZE, SIZE, 3), 'f')
    teams = {}
    for n, (o, c) in made.items():
        p, suv, k, slots = parts[n]; m = o.data; nt = len(m.polygons)
        uv = np.empty((len(m.loops), 2), 'f'); m.uv_layers[0].data.foreach_get('uv', uv.ravel()); uv = .004 + .992 * uv; m.uv_layers[0].data.foreach_set('uv', uv.ravel())
        v = np.array([x.co[:] for x in m.vertices], 'f'); t = np.array([q.vertices[:] for q in m.polygons])
        pos = raster(uv.reshape(-1, 3, 2), v[t], SIZE); yy, xx = np.nonzero(~np.isnan(pos[..., 0])); at = pos[yy, xx]
        tree = BVHTree.FromPolygons(p.reshape(-1, 3).tolist(), np.arange(3 * len(p)).reshape(-1, 3).tolist(), all_triangles=True)
        hit = np.empty((len(at), 3)); idx = np.empty(len(at), int)
        for i, x in enumerate(at.tolist()): q, _, j, _ = tree.find_nearest(x); hit[i] = q; idx[i] = j
        A, B, C = p[idx].astype('d').transpose(1, 0, 2); u, w, r = B - A, C - A, hit - A
        d00, d01, d11, d20, d21 = [np.einsum('ij,ij->i', a, b) for a, b in ((u, u), (u, w), (w, w), (r, u), (r, w))]; den = d00 * d11 - d01 * d01 + 1e-30
        b1 = (d11 * d20 - d01 * d21) / den; b2 = (d00 * d21 - d01 * d20) / den; bary = np.clip(np.stack([1 - b1 - b2, b1, b2], 1), .04, 1); bary /= bary.sum(1, keepdims=True)
        tc = np.einsum('ij,ijk->ik', bary, suv[idx]); col = np.ones((len(at), 3), 'f'); ex = np.tile(np.array([.55, .05, 0], 'f'), (len(at), 1))
        for s, mat in enumerate(slots):
            e, team = maps[mat.name]; w = k[idx] == s
            if not w.any(): continue
            if 'base' in e: col[w] = sample(e['base'], tc[w])
            if 'rough' in e: ex[w, 0] = sample(e['rough'], tc[w])[:, 0]
            if 'metal' in e: ex[w, 1] = sample(e['metal'], tc[w])[:, 0]
        base[yy, xx] = col; extra[yy, xx] = ex; known[yy, xx] = True
        mid = v[t].mean(1); vote = np.array([maps[slots[k[tree.find_nearest(x)[2]]].name][1] for x in mid.tolist()], float); teams[n] = vote > .5
    out = dest / key / 'export'; (out / 'textures').mkdir(parents=True, exist_ok=True)
    img = {}
    for kind, a in (('BaseColor', spread(base, known)), ('Roughness', spread(extra, known)[..., [0, 0, 0]]), ('Metallic', spread(extra, known)[..., [1, 1, 1]])):
        im = bpy.data.images.new(kind, SIZE, SIZE, alpha=False); im.colorspace_settings.name = 'Non-Color'; full = np.ones((SIZE, SIZE, 4), 'f'); full[..., :3] = np.clip(a, 0, 1)
        im.pixels.foreach_set(full.ravel()); im.filepath_raw = str(out / 'textures' / f'{key}_Sheet_{kind}.png'); im.file_format = 'PNG'; im.save(); img[kind] = im
    kinds = []
    for name in ('Sheet', 'Sheet_team'):
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; q = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED')
        for kind, slot in (('BaseColor', 'Base Color'), ('Roughness', 'Roughness'), ('Metallic', 'Metallic')):
            x = t.nodes.new('ShaderNodeTexImage'); x.image = img[kind]; t.links.new(x.outputs[0], q.inputs[slot])
        kinds.append(m)
    for n, (o, c) in made.items():
        m = o.data
        for x in kinds: m.materials.append(x)
        m.polygons.foreach_set('material_index', teams[n].astype('i')); m.polygons.foreach_set('use_smooth', np.ones(len(m.polygons), bool))
        m.normals_split_custom_set(c.tolist()); at = pivots[n] if n != 'Body' else Vector(); m.transform(Matrix.Translation(-at)); o.location = at
        print('PART', key, n, len(m.polygons), 'team', int(teams[n].sum()))
    objects = [o for o, _ in made.values()]
    for n, at in sockets.items():
        e = bpy.data.objects.new(n, None); e.location = at; sc.collection.objects.link(e); objects.append(e)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(out / (key + '.fbx')), use_selection=True, axis_forward='-Z', axis_up='Y', bake_anim=False, path_mode='RELATIVE', mesh_smooth_type='FACE', object_types={'MESH', 'EMPTY'})
    print('MEND', key, sum(len(o.data.polygons) for o in objects if o.type == 'MESH'), round(time.time() - t0, 1), 's', flush=True)

if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for folder in sorted(source.glob('???_*_A')):
        if folder.name in want or (not want and folder.name in PLAN): mend(folder, {**DEFAULT, **PLAN.get(folder.name, {})})
