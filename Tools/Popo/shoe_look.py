"""Sneaker as the game gets it. run.ps1 shoe_look.py"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bake import *
bpy.ops.wm.read_factory_settings(use_empty=True); cam = studio(); m, hi, look = make_shoes(5200); print('TRIS', len(m.f)); k = m.v[:, 0] > 0; m = take(m, k[m.f].all(1)); size = 1024; uv = unwrap(m, size, angle=1.38)
f = shoe_paint(hi, *look)
def paint(T):
    c = np.zeros((len(T['p']), 3), F); a = np.zeros(len(c), F)
    for s, g in ((T['part'] == SHOE, f), (T['part'] == SOCK, sock_paint)): x, d = g(T['p'][s]); c[s] = over(x, rgb('ff5a3c'), d); a[s] = d
    return c, a
img, _ = texture(m, uv, size, paint); save_png(DATA / 'shoe_a.png', img[..., :3]); ob = build_object(m, uv, 'shoe'); mt = bpy.data.materials.new('s'); t = mt.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); x = t.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(str(DATA / 'shoe_a.png')); t.links.new(x.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .5; ob.data.materials.clear(); ob.data.materials.append(mt)
for i, dr in enumerate(((1, 0, .1), (-1, 0, .1), (0, -1, .1), (0, 1, .1), (0, .01, 1), (0, .01, -1), (.7, -1, .8), (.6, 1, 1.))): shoot(cam, DATA / f'sh{i}.png', (.116, -.05, .11), dr, .40, (500, 500))
print('DONE')
