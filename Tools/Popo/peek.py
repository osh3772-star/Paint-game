import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bake import *
import pickle
bpy.ops.wm.read_factory_settings(use_empty=True); cam = studio(); keys, out = pickle.loads((DATA / 'baked.pkl').read_bytes()); m = out['outfit-popo'][0]; b = body(); h = hoodie(); i = 0
print('ARMPIT', J['ArmL'], J['Neck'], J['Head'], J['Chest'])
for v, f, c in ((h[0], h[1], (.95, .85, .7)), (b[0], b[1], (.9, .6, .5))):
    o = show(v, f, np.tile(V(*c), (len(v), 1)), 'x')
    for d, t in (((0, -1, .1), (0, 0, .88)), ((0, -1, 1.2), (0, 0, .88)), ((1, -.3, .3), (0, 0, .88))): shoot(cam, DATA / f'peek{i}.png', t, d, .75, (600, 600)); i += 1
    if i == 3: pass
