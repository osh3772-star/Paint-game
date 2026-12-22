"""Share of triangles whose back can be seen from outside more easily than their front.
blender -b --factory-startup -P Tools/Tide/flip.py -- <folder with fbx> <out.json>
"""
import bpy, sys, json, math
import numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
folder, out = Path(sys.argv[sys.argv.index('--') + 1]), Path(sys.argv[sys.argv.index('--') + 2])
N = 14; dirs = []
for i in range(N):
    z = 1 - (i + .5) / N * .92; a = i * 2.399963; r = math.sqrt(1 - z * z); dirs.append((r * math.cos(a), r * math.sin(a), z))
rows = {}
for f in sorted(folder.glob('???_*_A*.fbx')):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=str(f), use_image_search=False, use_anim=False)
    P = []
    for o in bpy.context.scene.objects:
        if o.type != 'MESH': continue
        m = o.data; m.calc_loop_triangles(); v = np.array([(o.matrix_world @ x.co)[:] for x in m.vertices]); P.append(v[np.array([t.vertices[:] for t in m.loop_triangles])])
    P = np.concatenate(P); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); L = np.linalg.norm(n, axis=1); ok = L > 1e-10; P, n, L = P[ok], n[ok], L[ok]; n /= L[:, None]
    tree = BVHTree.FromPolygons(P.reshape(-1, 3).tolist(), np.arange(3 * len(P)).reshape(-1, 3).tolist(), all_triangles=True)
    size = np.ptp(P.reshape(-1, 3), axis=0).max(); eps = size * 1e-5; pick = np.arange(len(P)) if len(P) < 9000 else np.random.default_rng(1).choice(len(P), 9000, replace=False)
    seen = flipped = both = 0; area = bad = 0.
    for i in pick:
        c = Vector(P[i].mean(0)); q = Vector(n[i]); t = q.orthogonal().normalized(); u = q.cross(t); hit = [0, 0]
        for k, s in enumerate((1, -1)):
            for x, y, z in dirs: hit[k] += tree.ray_cast(c + q * s * eps, t * x + u * y + q * (s * z), size * 4)[0] is None
        if max(hit) == 0: continue
        seen += 1; area += L[i]
        if min(hit) >= N * .3: both += 1
        if hit[1] > hit[0]: flipped += 1; bad += L[i]
    rows[f.stem] = dict(tris=len(P), flipped=round(100 * flipped / max(1, seen), 1), area=round(100 * bad / max(1e-9, area), 1), sheet=round(100 * both / max(1, seen), 1)); print('FLIP', f.stem, rows[f.stem], flush=True)
out.write_text(json.dumps(rows, indent=1))
