import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fit import *
bpy.ops.wm.read_factory_settings(use_empty=True); cam = studio()
M = np.load(DATA / 'crest_mask.npz'); v, f, uv, tex, raw_ = crest()
A = mix(V(.96, .36, .24), V(1., .90, .74), M['cream'][:, None].astype(F)); B = np.column_stack([M['loose'], M['feel'], M['curl']]).astype(F)
for i, c in enumerate((A, B)):
    o = show(v, f, c, 'c')
    for j, d in enumerate(((0, -1, .05), (.8, -1, .5), (0, -.35, 1), (0, 1, .2))): shoot(cam, DATA / f'crest{i * 4 + j}.png', (0, .04, 1.32), d, 1.05, (500, 500))
    bpy.data.objects.remove(o)
