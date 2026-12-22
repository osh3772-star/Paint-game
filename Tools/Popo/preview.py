"""Renders the baked parts with the game's shading idea and the drawn face. run.ps1 preview.py [pose names]"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bake import *
from pose import poses
import pickle
def material(name, img, team, face_img=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = lambda k, **a: (lambda n: ([setattr(n, x, y) for x, y in a.items()], n)[1])(t.nodes.new(k)); L = t.links.new
    h, w = img.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(img.astype(F).ravel()); tex = N('ShaderNodeTexImage', image=im); u = N('ShaderNodeUVMap', uv_map='Atlas'); L(u.outputs[0], tex.inputs[0])
    out = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = .55; L(b.outputs[0], out.inputs[0]); L(tex.outputs[0], b.inputs['Base Color']); return m
def bake_colour(name, img, team):
    o = img.copy(); c = lin(img[..., :3])
    if name != 'Popo': c = c + (np.asarray(team, F) * (.19 + (c @ LUM))[..., None] - c) * img[..., 3:4]
    o[..., :3] = c; o[..., 3] = 1; return o
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] or ['rest', 'aim', 'cheer', 'run']; bpy.ops.wm.read_factory_settings(use_empty=True); cam = studio(); keys, out = pickle.loads((DATA / 'baked.pkl').read_bytes()); team = lin(rgb('ff5a3c')); i = 0; Q = poses()
    for name in [x for x in a if x not in ('close', 'hand')]:
        r, g = Q[name]; objs = []; hr = np.array(r.r['Head'].to_matrix(), F)
        for n, (m, uv, img, ao) in out.items():
            v = m.v + ((keys['GripL'] - m.v) + (keys['GripR'] - m.v)) * g if n == 'Popo' else m.v; p = r.skin(v, m.w) if m.w else (v - J['Head']) @ hr.T + r.pos('Head')
            img2 = bake_colour(n, img, team)
            if n == 'Popo':     # shoes carry dye instead of skin
                shoe_ = (m.part >= SHOE)[m.f[:, 0]]; tri, _ = raster(m, uv, img.shape[0]); s = (tri >= 0) & shoe_[np.maximum(tri, 0)]; c = lin(img[..., :3]); c2 = c + (team * (.19 + (c @ LUM))[..., None] - c) * img[..., 3:4]; img2[..., :3] = np.where(s[..., None], c2, c)
                T = texels(m, tri, raster(m, uv, img.shape[0])[1]); f = face_uv(m)
            ob = show(p, m.f, np.ones((len(p), 3), F), n); me = ob.data; l = me.uv_layers.new(name='Atlas'); l.data.foreach_set('uv', np.ascontiguousarray(uv.ravel(), F)); me.materials.clear(); mt = material(n, img2, team); me.materials.append(mt)
            t = mt.node_tree; bs = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); tx = next(x for x in t.nodes if x.type == 'TEX_IMAGE'); col = me.color_attributes.new(name='AO', type='FLOAT_COLOR', domain='POINT'); col.data.foreach_set('color', np.column_stack([lin(tint(ao)), np.ones(len(ao))]).astype(F).ravel()); vc = t.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'AO'; mul = t.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1; base = tx.outputs[0]
            if n == 'Popo':
                S = 1024; g_ = np.linspace(-.24, .24, S); X, Y = np.meshgrid(g_, g_); import face as FM; FM.PIX = .48 / S; fc = draw_face(X, Y, SKIN_C, smile=.9, jaw=.35 if name != 'cheer' else 1., cheer=1. if name == 'cheer' else 0., lid=(1, 1) if name == 'cheer' else (0, 0), resolve=.9 if name == 'aim' else 0.); fi = bpy.data.images.new('face', S, S, alpha=False, float_buffer=True); fi.colorspace_settings.name = 'Non-Color'; fi.pixels.foreach_set(np.dstack([lin(fc), np.ones((S, S))]).astype(F).ravel())
                fl = me.uv_layers.new(name='FaceUV'); fl.data.foreach_set('uv', np.ascontiguousarray(((f + .24) / .48).reshape(-1), F)); un = t.nodes.new('ShaderNodeUVMap'); un.uv_map = 'FaceUV'; ti = t.nodes.new('ShaderNodeTexImage'); ti.image = fi; ti.extension = 'CLIP'; t.links.new(un.outputs[0], ti.inputs[0]); mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; t.links.new(ti.outputs[1], mx.inputs[0]); t.links.new(base, mx.inputs[6]); t.links.new(ti.outputs[0], mx.inputs[7]); base = mx.outputs[2]
            t.links.new(base, mul.inputs[6]); t.links.new(vc.outputs[0], mul.inputs[7]); t.links.new(mul.outputs[2], bs.inputs['Base Color']); objs.append(ob)
        for d in () if 'hand' in a else ((0, -1, .05), (.75, -1, .12), (-.3, 1, .15)) if 'close' not in a else ((0, -1, .02), (.8, -1, -.1), (0, -1, -.6)): shoot(cam, DATA / f'look{i}.png', (0, 0, .88) if 'close' not in a else (0, 0, 1.08), d, 1.95 if 'close' not in a else .95, (640, 760) if 'close' not in a else (800, 800)); i += 1
        if 'hand' in a:
            for o in objs: o.hide_render = o.name.startswith('locks')
            for t_ in 'LR':
                c_ = r.pos('Hand' + t_)
                for d in ((0, -1, .1), (1 if t_ == 'L' else -1, -.2, -.2), (0, 1, .2)): shoot(cam, DATA / f'grab{i}.png', tuple(float(x) for x in c_), d, .5, (500, 500)); i += 1
        for o in objs: bpy.data.objects.remove(o)
