import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import *
import time
bpy.ops.wm.read_factory_settings(use_empty=True); cam = studio(); t0 = time.time(); what = sys.argv[sys.argv.index('--') + 1:]
if 'mesh' in what:
    m, hi, _ = make_body(10500); o = show(m.v, m.f, np.tile(V(.8, .7, .6), (len(m.v), 1)), 'b'); w = o.modifiers.new('w', 'WIREFRAME'); w.thickness = .0012; w.use_replace = False; o.data.materials.append(bpy.data.materials.new('k')); w.material_offset = 1
    n = next(x for x in o.data.materials[1].node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); n.inputs['Base Color'].default_value = (.02, .02, .05, 1); print('BODY', len(m.v), len(m.f), time.time() - t0)
    for i, (t, d, h) in enumerate((((0, 0, .83), (.3, -1, .05), 1.7), ((.40, 0, .66), (.2, -1, .1), .42), ((.46, 0, .58), (1, -.2, .3), .34), ((.12, 0, .33), (.4, -1, .1), .5))): shoot(cam, DATA / f'mesh{i}.png', t, d, h, (700, 700))

if 'hand' in what:
    m, hi, _ = make_body(17000); print('BODY', len(m.v), len(m.f)); np.savez(DATA / 'body_low.npz', v=m.v, f=m.f, n=m.n, **{'w_' + k: x for k, x in m.w.items()})
    sel = (m.v[m.f].mean(1)[:, 0] > .36); K = hand_keys(m.v, m.f, 1); OWN = fingers(m.v, m.f, 1)[1] @ np.array([[1, .5, .4], [.5, .9, .5], [.5, .6, 1], [1, .9, .4]]); i = 0; ax = unit(V(-.328, -.839, .435)); I = fingers(m.v, m.f, 1)[3]; c0 = from_palm(grip_point(I)[None])[0]; print('GRIPAT', c0 - J['HandL'], I, fingers(m.v, m.f, 1)[4])
    for name in ('Rest', 'Grip', 'Peace', 'Spread'):
        o = show(K[name] if name != 'Rest' else m.v, m.f[sel], OWN.astype(F), name); hs = []
        if name == 'Grip':
            bpy.ops.mesh.primitive_cylinder_add(radius=.0165, depth=.17, location=c0.tolist(), rotation=Vector(ax.tolist()).to_track_quat('Z', 'Y').to_euler()); hs = [bpy.context.object]
        t = J['HandL'] + V(.05, 0, -.06)
        for d in ((0, -1, .02), (1, 0, .3), (-1, -.1, -.4), (.3, -1, 1)): shoot(cam, DATA / f'keys{i}.png', tuple(t), d, .30, (420, 420)); i += 1
        for x in [o] + hs: bpy.data.objects.remove(x)
