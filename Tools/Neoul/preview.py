"""blender -b --factory-startup -P Tools/Neoul/preview.py -- <outdir> <crew> [size]
Quick look at one crew member with a neutral studio. Writes front/side/back/face/rear PNGs."""
import os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paint import *

def material(name, albedo, extra, dye=None):
    mat = bpy.data.materials.new(name); nt = mat.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    def tex(path, space):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(path)); t.image.colorspace_settings.name = space; t.image.alpha_mode = 'CHANNEL_PACKED'; return t
    a, e = tex(albedo, 'sRGB'), tex(extra, 'Non-Color'); sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(e.outputs[0], sep.inputs[0])
    out = a.outputs[0]
    if dye is not None:
        mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
        nt.links.new(sep.outputs[0], mul.inputs[0]); nt.links.new(a.outputs[0], mul.inputs[6]); mul.inputs[7].default_value = (*dye, 1); out = mul.outputs[2]
    nt.links.new(out, b.inputs['Base Color'])
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .78; r.inputs['To Max'].default_value = .22
    nt.links.new(sep.outputs[1], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Roughness'])
    b.inputs['Subsurface Weight'].default_value = .12; b.inputs['Subsurface Radius'].default_value = (.05, .02, .015)
    return mat

def studio(strength=1.):
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.42, .60, .72, 1); bg.inputs[1].default_value = .75
    for rot, e, col in (((.85, .12, -.55), 2.9, (1, .95, .88)), ((1.1, -.2, 1.0), .9, (.75, .85, 1)), ((-1.0, .3, .3), 1.3, (.8, .95, 1))):
        l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = e * strength; l.data.color = col; l.data.angle = .2; l.rotation_euler = rot; sc.collection.objects.link(l)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 85
    return cam

def shoot(cam, path, target, direction, height, res):
    sc = bpy.context.scene; d = unit(V(*direction)); dist = height / 2 / np.tan(np.arctan(36 / 2 / 85) * (res[1] / max(res)))
    cam.location = V(*target) + d * dist; from mathutils import Vector
    cam.rotation_euler = Vector((-d).tolist()).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = str(path); bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    assert os.environ.get('BLENDER_USER_RESOURCES'), 'set BLENDER_USER_RESOURCES to a scratch folder, see run.ps1'
    a = sys.argv[sys.argv.index('--') + 1:]; out = Path(a[0]); name = a[1]; size = int(a[2]) if len(a) > 2 else 1024; out.mkdir(parents=True, exist_ok=True)
    clock = time.time(); tick = lambda s: print(f'NEOUL {name} {s} {time.time() - clock:.1f}s', flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m, keys, field = body(name); tick(f'body {len(m.f)}'); uv = unwrap(m, size); tick('unwrap')
    r = bake(m, uv, size, lambda T: body_paint(name, T, m, field)); tick('paint')
    T = r['T']; fc, cov = face_layer(name, T['face'][:, 0], T['face'][:, 1], T['on'] * (T['part'] == HEAD), smile=.75)
    img = r['albedo'].copy(); img[T['y'], T['x']] = img[T['y'], T['x']] * (1 - cov[:, None]) + fc * cov[:, None]
    save_png(out / f'{name}_a.png', img); save_png(out / f'{name}_e.png', r['extra'])
    ob = build_object(m, uv, name); dye = tuple(np.array([1., .30, .09]) if name != 'Duru' else np.array([.08, .30, 1.]))
    ob.data.materials.append(material(name, out / f'{name}_a.png', out / f'{name}_e.png', dye))
    cr = crest(name.lower(), name); tick(f'crest {len(cr.f)}'); cuv = unwrap(cr, size); r = bake(cr, cuv, size, lambda T: crest_paint(name.lower(), T)); tick('crest paint')
    save_png(out / f'{name}c_a.png', r['albedo']); save_png(out / f'{name}c_e.png', r['extra'])
    co = build_object(cr, cuv, 'crest'); co.location = J['Head']; co.data.materials.append(material('crest', out / f'{name}c_a.png', out / f'{name}c_e.png', dye))
    try:
        from tops import top, top_paint
        ids = {'Popo': 'shirt-coral', 'Duru': 'shirt-reef', 'Miru': 'shirt-dune'}[name] if len(a) < 4 else a[3]
        t, tf = top(ids); tick(f'top {len(t.f)}'); tuv = unwrap(t, size); r = bake(t, tuv, size, lambda T: top_paint(ids, T, tf)); save_png(out / f'{name}t_a.png', r['albedo']); save_png(out / f'{name}t_e.png', r['extra'])
        to = build_object(t, tuv, 'top'); to.data.materials.append(material('top', out / f'{name}t_a.png', out / f'{name}t_e.png', dye)); tick('top paint')
    except ImportError: pass
    cam = studio(); full, rs = (0, 0, .90), (520, 760)
    shoot(cam, out / f'{name}_front.png', full, (0, -1, .06), 2.0, rs); shoot(cam, out / f'{name}_quarter.png', full, (.62, -1, .10), 2.0, rs)
    shoot(cam, out / f'{name}_side.png', full, (1, -.02, .04), 2.0, rs); shoot(cam, out / f'{name}_back.png', full, (-.45, 1, .28), 2.0, rs)
    shoot(cam, out / f'{name}_face.png', (0, 0, 1.38), (.28, -1, .02), .86, (760, 760)); tick('render')
