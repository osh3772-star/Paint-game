"""Weld the supplied GLBs and store plain arrays. run.ps1 read.py [folder name...]"""
import bpy, sys, numpy as np
from pathlib import Path
root = Path(__file__).resolve().parents[2]; args = sys.argv[sys.argv.index('--') + 1:]; src = Path(args[0]) if args else root / 'IncomingCrew/Popo'; out = root / 'QA/Popo'
for folder in args[1:] or ('CHR_Popo_Body', 'CRS_Popo', 'TOP_Hoodie'):
    for seed in (1, 2, 3):
        f = src / folder / f'seed{seed}.glb'
        if not f.exists(): continue
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(f))
        o = next(o for o in bpy.context.scene.objects if o.type == 'MESH'); me = o.data; me.transform(o.matrix_world); me.calc_loop_triangles()
        v = np.empty(3 * len(me.vertices), 'f'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
        t = np.empty(3 * len(me.loop_triangles), 'i'); me.loop_triangles.foreach_get('loops', t); lv = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', lv)
        uv = np.empty(2 * len(me.loops), 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)[t].reshape(-1, 3, 2)
        key, idx, inv = np.unique(np.round(v * 40000).astype('i8'), axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
        tri = inv[lv[t]].reshape(-1, 3); ok = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])
        img = [i for i in bpy.data.images if i.size[0]]; base = None
        for m in bpy.data.materials:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED' and n.inputs['Base Color'].links: base = n.inputs['Base Color'].links[0].from_node.image
        w, h = base.size; px = np.empty(w * h * 4, 'f'); base.pixels.foreach_get(px); px = (px.reshape(h, w, 4)[..., :3] * 255 + .5).astype('u1')
        np.savez(out / f'{folder}_{seed}.npz', v=v[idx], f=tri[ok], uv=uv[ok], tex=px)
        print('READ', folder, seed, len(idx), ok.sum(), base.name, w, h, v.min(0).round(3), v.max(0).round(3), flush=True)
