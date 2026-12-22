import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fit import *
for key in ('cap-snapback', 'helmet-horn', 'headphones-pink', 'headphones-dj', 'glasses-round', 'glasses-star', 'locks-gold', 'Inkling', 'Ripple'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=str(root / f'Assets/Resources/Cast/{key}.fbx'))
    for o in bpy.context.scene.objects:
        if o.type != 'MESH': continue
        n = len(o.data.vertices); v = np.empty(3 * n, 'f'); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)
        print('WEAR', key, o.name, n, v.min(0).round(3), v.max(0).round(3), [m.name for m in o.data.materials if m])
        if key in ('cap-snapback', 'helmet-horn'): np.save(DATA / f'{key}.npy', v)
        if key == 'Inkling': h = v[v[:, 2] > 1.05]; [print('  INK', round(z, 2), h[abs(h[:, 2] - z) < .01].min(0).round(3), h[abs(h[:, 2] - z) < .01].max(0).round(3)) for z in np.arange(1.06, 1.57, .05)]
