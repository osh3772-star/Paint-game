"""Bounds of the existing wearables in head space, to fit them on Popo."""
import bpy, sys, numpy as np; from pathlib import Path
root = Path(__file__).resolve().parents[2]
for n in ('cap-snapback', 'helmet-horn', 'headphones-pink', 'headphones-dj', 'glasses-round', 'glasses-star', 'locks-gold'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=str(root / f'Assets/Resources/Cast/{n}.fbx'))
    for o in bpy.data.objects:
        if o.type == 'MESH': v = np.array([o.matrix_world @ x.co for x in o.data.vertices]); print('W', n, o.name, len(o.data.polygons), v.min(0).round(3), v.max(0).round(3), [round(float(x), 3) for x in o.matrix_world.to_euler()], [round(x, 3) for x in o.scale])
