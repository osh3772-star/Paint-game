import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fit import *
bpy.ops.wm.read_factory_settings(use_empty=True)
v, f, uv, tex, w, _ = body(); a = show(v, f, colour(f, uv, tex, len(v)), 'body')
bpy.ops.import_scene.fbx(filepath=str(root / 'Assets/Resources/Cast/Inkling.fbx')); o = next(o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name != 'body')
cam = studio(); h = J['HandL']; k = np.array([.481, -.009, .691])
i = 0
for ob, other, c in ((o, a, k), (a, o, h)):
    ob.hide_render = False; other.hide_render = True
    for d in ((0, -1, .02), (1, 0, .2), (.7, 0, -.9)): shoot(cam, DATA / f'hand{i}.png', tuple(c + np.array([.05, 0, -.06])), d, .36, (480, 480)); i += 1
