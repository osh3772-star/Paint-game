"""Hand keys from the cached parts, close up, with the weapon handle as the game holds it."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); cam = studio(); P = assemble(); b = P['body']; keys = {n + 'L': k for n, k in hand_keys(b.v, b.f, 1).items()}; g = P['grip'] + J['HandL']; i = 0; k = b.v[b.f].min(1)[:, 0] > .33
for n in ('GripL',):
    o = show(keys[n], b.f[k], np.tile(SKIN_C, (len(b.v), 1)), n); h = None; c = J['HandL'] + (FA * .07)
    if n == 'GripL': bpy.ops.mesh.primitive_cylinder_add(radius=.0165, depth=.2, location=g.tolist()); h = bpy.context.object; h.rotation_mode = 'QUATERNION'; h.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(FS.tolist()))
    for d in (-FN, FN, FS * -1, FS, FA): shoot(cam, DATA / f'grab{i}.png', tuple(float(x) for x in c), tuple(float(x) for x in d + V(.02, .03, .02)), .30, (520, 520)); i += 1
    bpy.data.objects.remove(o)
    if h: bpy.data.objects.remove(h)
