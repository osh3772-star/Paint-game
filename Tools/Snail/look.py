"""Quick clay sheets. run.ps1 look.py tank|form"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from shape import *
from preview import studio, shoot
def show(v, f, c, name, rough=.35):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v, float).tolist(), [], f.tolist()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); c = np.broadcast_to(np.asarray(c, float), (len(v), 3))
    a = me.color_attributes.new(name='c', type='FLOAT_COLOR', domain='POINT'); a.data.foreach_set('color', np.column_stack([np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), np.ones(len(c))]).astype(F).ravel()); me.shade_smooth()
    m = bpy.data.materials.new(name); t = m.node_tree; n = t.nodes.new('ShaderNodeVertexColor'); n.layer_name = 'c'; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); t.links.new(n.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; me.materials.append(m); return o
def sheet_of(files, out, cols):
    ims = [bpy.data.images.load(str(f)) for f in files]; w, h = ims[0].size; rows = -(-len(ims) // cols); a = np.ones((rows * h, cols * w, 4), F)
    for i, im in enumerate(ims):
        x = np.empty(w * h * 4, F); im.pixels.foreach_get(x); r, c = divmod(i, cols); r = rows - 1 - r; a[r * h:(r + 1) * h, c * w:(c + 1) * w] = x.reshape(h, w, 4); bpy.data.images.remove(im)
    im = bpy.data.images.new('s', cols * w, rows * h); im.pixels.foreach_set(a.ravel()); im.filepath_raw = str(out); im.file_format = 'JPEG'; im.save()
    for f in files: Path(f).unlink()
TEAM = rgb('ff5a26')
def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def dyed(v, f, uv, flags, png, team, name):
    """The colour rule of CastPaint: atlas, or team times brightness where the dye flag is set."""
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v, float).tolist(), [], f.tolist()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.uv_layers.new(name='a').data.foreach_set('uv', np.ascontiguousarray(uv.reshape(-1), F)); at = me.attributes.new('dye', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.clip(flags[:, 0], 0, 1).astype(F)); eye = me.attributes.new('eye', 'FLOAT', 'POINT'); eye.data.foreach_set('value', (flags[:, 1] < -1).astype(F)); me.shade_smooth()
    m = bpy.data.materials.new(name); t = m.node_tree; N = t.nodes.new; L = t.links.new; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); im = N('ShaderNodeTexImage'); im.image = bpy.data.images.load(str(png), check_existing=True); d = N('ShaderNodeAttribute'); d.attribute_name = 'dye'; e = N('ShaderNodeAttribute'); e.attribute_name = 'eye'
    dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = (.28, .53, .19); add = N('ShaderNodeMath'); add.inputs[1].default_value = .19; mul = N('ShaderNodeVectorMath'); mul.operation = 'SCALE'; mul.inputs[0].default_value = tuple(lin(team)); mix_ = N('ShaderNodeMix'); mix_.data_type = 'RGBA'
    L(im.outputs[0], dot.inputs[0]); L(dot.outputs['Value'], add.inputs[0]); L(add.outputs[0], mul.inputs['Scale']); L(d.outputs['Fac'], mix_.inputs[0]); L(im.outputs[0], mix_.inputs[6]); L(mul.outputs[0], mix_.inputs[7]); L(mix_.outputs[2], b.inputs['Base Color']); L(im.outputs[0], b.inputs['Emission Color']); k = N('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = .55; L(e.outputs['Fac'], k.inputs[0]); L(k.outputs[0], b.inputs['Emission Strength']); b.inputs['Roughness'].default_value = .34; me.materials.append(m); return o
VIEWS = (((0, .05, .27), (.75, -1, .35), 1.0), ((0, -.1, .30), (0, -1, .08), .68), ((0, .05, .27), (1, 0, .05), 1.0), ((0, .05, .27), (-1, 0, .05), 1.0), ((0, .05, .27), (0, 1, .55), 1.0), ((0, .05, .27), (.6, 1, .5), 1.0), ((0, .05, .27), (0, .01, 1), 1.1), ((0, .05, .1), (.3, -.3, -1), 1.1))
if __name__ == '__main__':
    what = sys.argv[sys.argv.index('--') + 1]; bpy.ops.wm.read_factory_settings(use_empty=True); cam = studio()
    if what == 'tank':
        P = np.load(WORK / 'popo.npz'); d = np.load(WORK / 'tank_raw.npz')
        show(P['body_v'], P['body_f'], np.where((P['body_v'][:, 2:] > .42) & (np.abs(P['body_v'][:, :1]) < .22) & (P['body_v'][:, 2:] < .8), NAVY, SKIN), 'body', .6); show(P['hoodie_v'], P['hoodie_f'], np.where(np.abs(P['hoodie_v'][:, :1]) > .17, TEAM, CREAM), 'hood', .7); hair = show(P['crest_v'], P['crest_f'], TEAM, 'hair', .5); show(P['shoes_v'], P['shoes_f'], CREAM, 'shoes', .6)
        part = d['part']; col = np.array([TEAM * V(.9, .8, .8), CREAM, CREAM, NAVY, IVORY, NAVY, CREAM, rgb('c8ff30'), NAVY])[part]; top = AT_Z = None; v = d['v']; col = np.where(((part == 0) & (v[:, 2] > .72))[:, None], rgb('2b3350'), col); show(v, d['f'], col, 'shell', .2); show(d['hv'], d['hf'], np.array([NAVY, CREAM, TEAM])[d['hpart'] - 20], 'harness', .55); files = []
        for i, (t, dr, h) in enumerate((((0, 0, .85), (0, 1, .12), 1.75), ((0, 0, .85), (.7, 1, .25), 1.75), ((0, 0, .85), (1, 0, .05), 1.75), ((0, 0, .85), (.35, -1, .08), 1.75), ((0, .1, .72), (0, 1, .15), .62), ((0, .1, .72), (-.8, 1, .3), .62), ((0, .1, .72), (1, .15, .0), .62), ((0, 0, .82), (.45, -1, .2), .62))):
            files.append(WORK / f'k{i}.png'); shoot(cam, files[-1], t, dr, h, (520, 640))
        sheet_of(files, WORK / 'tank_clay.jpg', 4)
    if what == 'form':
        d = np.load(WORK / 'form.npz'); dyed(d['v'], d['f'], d['uv'], d['flags'], CAST / 'popo-ripple.png', TEAM, 'form'); files = []
        for i, (t, dr, h) in enumerate(VIEWS): files.append(WORK / f'k{i}.png'); shoot(cam, files[-1], t, dr, h, (620, 560))
        sheet_of(files, WORK / 'form_look.jpg', 4)
