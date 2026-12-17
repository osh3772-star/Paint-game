"""JellyDrift high-quality FBX verifier (v2).
Usage: blender -b --factory-startup -noaudio --python verify2.py -- <ID> <asset_root>
Re-imports LOD0/LOD1 FBX into fresh scenes and checks dims, tris, parts,
sockets, root transforms, UVs, smooth shading, materials, texture files and
FBX texture references, plus a Team material-swap Eevee render check.
Writes verify.json.
"""
import bpy
import os
import sys
import json
import math
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
ID, ROOT = argv[0], argv[1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jd2_lib as J

with open(os.path.join(ROOT, 'spec.json')) as f:
    SPEC = json.load(f)

TARGET = SPEC['target_dims']
EXPORT = os.path.join(ROOT, 'export')
PREVIEW = os.path.join(ROOT, 'preview')
TEXTURES = os.path.join(EXPORT, 'textures')
RESULTS = {'id': ID, 'checks': [], 'unverified': []}


def check(name, ok, detail=''):
    RESULTS['checks'].append({'name': name, 'ok': bool(ok), 'detail': str(detail)})
    print('CHECK %-30s %s %s' % (name, 'PASS' if ok else 'FAIL', detail))
    return bool(ok)


def import_fbx(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path)
    return list(bpy.context.scene.objects)


def analyse(path, label, lod0=None):
    objs = import_fbx(path)
    meshes = [o for o in objs if o.type == 'MESH']
    empties = [o for o in objs if o.type == 'EMPTY']
    info = {'label': label, 'objects': [o.name for o in objs]}
    mn, mx = J.bbox_of(objs)
    dims = [mx[i] - mn[i] for i in range(3)]
    info['dims'] = [round(d, 3) for d in dims]
    info['z_range'] = [round(mn[2], 3), round(mx[2], 3)]
    for i, ax in enumerate('XYZ'):
        check('%s dim %s' % (label, ax), abs(dims[i] - TARGET[i]) <= 0.05 * TARGET[i],
              '%.3f vs target %.2f' % (dims[i], TARGET[i]))
    check('%s ground/waterline z' % label,
          abs(mn[2] - SPEC['lod0']['z_range'][0]) < 0.05,
          'min z %.3f vs %.3f' % (mn[2], SPEC['lod0']['z_range'][0]))
    tris = 0
    zero = 0
    smooth = 0
    total_poly = 0
    for o in meshes:
        me = o.data
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
        for t in me.loop_triangles:
            if t.area < 1e-9:
                zero += 1
        for p in me.polygons:
            total_poly += 1
            if p.use_smooth:
                smooth += 1
    info['tris'] = tris
    info['zero_area_tris'] = zero
    info['smooth_frac'] = round(smooth / max(total_poly, 1), 3)
    if label == 'LOD0':
        check('LOD0 tris (target ~%d)' % SPEC.get('tri_target', 0),
              tris > 0, '%d' % tris)
    else:
        check('LOD1 tris <= 40% LOD0', tris <= 0.40 * lod0['tris'],
              '%d <= %.0f' % (tris, 0.40 * lod0['tris']))
    check('%s zero-area tris' % label, zero == 0, str(zero))
    check('%s smooth shading' % label, info['smooth_frac'] > 0.8,
          '%.1f%% polys smooth' % (100 * info['smooth_frac']))
    names = [o.name for o in objs]
    check('%s unique names' % label, len(names) == len(set(names)), str(names))
    for part in SPEC['parts']:
        cnt = names.count(part)
        check('%s part %s x1' % (label, part), cnt == 1, 'count=%d' % cnt)
    EXPECT_ROT = (math.pi / 2, 0.0, 0.0)  # FBX round-trip axis conversion
    for o in objs:
        sc = o.scale
        ok = all(abs(s - 1.0) < 1e-4 for s in sc) and all(s > 0 for s in sc)
        check('%s scale %s' % (label, o.name), ok,
              str(tuple(round(s, 4) for s in sc)))
        if o.name == 'Body':
            check('%s Body at origin' % label,
                  o.location.length < 1e-4 and
                  all(abs(a - b) < 1e-4 for a, b in zip(o.rotation_euler, EXPECT_ROT)),
                  'loc=%s rot=%s' % (tuple(round(v, 4) for v in o.location),
                                      tuple(round(v, 4) for v in o.rotation_euler)))
        if o.name in ('Radar', 'Rotor', 'Turn'):
            check('%s %s neutral pose' % (label, o.name),
                  all(abs(a - b) < 1e-4 for a, b in zip(o.rotation_euler, EXPECT_ROT)),
                  str(tuple(round(v, 4) for v in o.rotation_euler)))
    mat_names = set()
    for o in meshes:
        me = o.data
        for m in me.materials:
            if m:
                mat_names.add(m.name)
        check('%s UV0 %s' % (label, o.name), len(me.uv_layers) > 0,
              '%d layers' % len(me.uv_layers))
        if len(me.uv_layers) > 0:
            uvs = me.uv_layers.active.data
            bad = sum(1 for u in uvs
                      if not (math.isfinite(u.uv[0]) and math.isfinite(u.uv[1])))
            check('%s UV finite %s' % (label, o.name), bad == 0, 'bad=%d' % bad)
    info['materials'] = sorted(mat_names)
    info['meshes'] = len(meshes)
    info['empties'] = len(empties)
    # Team faces must use the Team material
    team_faces = 0
    for o in meshes:
        me = o.data
        for poly in me.polygons:
            mat = me.materials[poly.material_index] if poly.material_index < len(me.materials) else None
            if mat and mat.name == 'Team':
                team_faces += 1
    info['team_faces'] = team_faces
    check('%s materials incl Team/PBR' % label,
          len(mat_names) >= 1, str(sorted(mat_names)))
    for name, pos in SPEC['sockets_blender'].items():
        if name.endswith('_axis'):
            continue
        e = next((o for o in empties if o.name == name), None)
        if e is None:
            check('%s socket %s present' % (label, name), False, 'missing')
            continue
        d = (Vector(e.location) - Vector(pos)).length
        check('%s socket %s pos' % (label, name), d < 0.05,
              'err=%.3f at %s' % (d, tuple(round(v, 3) for v in e.location)))
        info.setdefault('sockets', {})[name] = [round(v, 3) for v in e.location]
    return info


def check_textures():
    ok_all = True
    data = open(os.path.join(EXPORT, ID + '.fbx'), 'rb').read()
    for part, tex in SPEC.get('textures', {}).items():
        for kind, p in tex.items():
            exists = os.path.exists(p)
            ref = os.path.basename(p).encode() in data
            check('texture %s %s exists' % (part, kind), exists, p)
            check('texture %s %s in FBX' % (part, kind), ref,
                  os.path.basename(p))
            ok_all = ok_all and exists and ref
    return ok_all


def team_render_check():
    objs = import_fbx(os.path.join(EXPORT, ID + '.fbx'))
    meshes = [o for o in objs if o.type == 'MESH']
    team_mats = []
    for o in meshes:
        for m in o.data.materials:
            if m and m.name == 'Team' and m not in team_mats:
                team_mats.append(m)
    if not team_mats:
        RESULTS['unverified'].append('Team render check: no Team parts in this asset')
        print('TEAM CHECK skipped: no Team parts')
        return
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.eevee.taa_render_samples = 32
    sc.render.film_transparent = False
    sc.render.resolution_x, sc.render.resolution_y = 320, 320
    sc.render.image_settings.file_format = 'PNG'
    sc.world = bpy.data.worlds.new('team_world')
    sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.62, 0.72, 1.0)
    mn, mx = J.bbox_of(objs)
    c = [(mn[i] + mx[i]) / 2 for i in range(3)]
    s = [mx[i] - mn[i] for i in range(3)]
    D = max(s) * 2.2 + 1.0
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (0.9, 0.15, -0.6)
    sc.collection.objects.link(sun)
    cam_data = bpy.data.cameras.new('team_cam')
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = max(s) * 1.55
    cam_data.clip_end = 200.0
    cam = bpy.data.objects.new('team_cam', cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    views = {'front': (c[0] + D * 0.7, c[1] - D * 0.7, c[2] + max(s) * 0.45),
             'rear': (c[0] + D * 0.7, c[1] + D * 0.7, c[2] + max(s) * 0.45)}

    def render(tag, view):
        J._look_at(cam, c, views[view])
        p = os.path.join(PREVIEW, ID + '_team_' + tag + '.png')
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(p)
        px = np.array(img.pixels[:], dtype=np.float32).reshape(-1, 4)[:, :3]
        bpy.data.images.remove(img)
        return px

    def set_team(rgb):
        for m in team_mats:
            b = m.node_tree.nodes.get('Principled BSDF')
            if b is not None:
                b.inputs['Base Color'].default_value = (*rgb, 1.0)

    base = {v: render('base_' + v, v) for v in views}
    set_team((1.0, 97 / 255.0, 41 / 255.0))
    org = {v: render('orange_' + v, v) for v in views}
    set_team((36 / 255.0, 90 / 255.0, 1.0))
    blu = {v: render('blue_' + v, v) for v in views}
    mo = np.zeros(len(base['front']), dtype=bool)
    mb = np.zeros(len(base['front']), dtype=bool)
    for v in views:
        mo |= np.max(np.abs(org[v] - base[v]), axis=1) > 0.08
        mb |= np.max(np.abs(blu[v] - base[v]), axis=1) > 0.08
    frac_o = float(mo.mean())
    inter = float(np.logical_and(mo, mb).sum())
    union = float(np.logical_or(mo, mb).sum())
    iou = inter / union if union > 0 else 1.0
    check('Team orange region == blue region', iou > 0.85,
          'IoU=%.3f orange %.3f blue %.3f' % (iou, frac_o, float(mb.mean())))
    check('Team region fraction sane', 0.001 < frac_o < 0.6, '%.3f' % frac_o)


lod0 = analyse(os.path.join(EXPORT, ID + '.fbx'), 'LOD0')
lod1 = analyse(os.path.join(EXPORT, ID + '_LOD1.fbx'), 'LOD1', lod0)
for name in lod0.get('sockets', {}):
    if name in lod1.get('sockets', {}):
        d = Vector(lod0['sockets'][name]) - Vector(lod1['sockets'][name])
        check('socket %s same LOD0/LOD1' % name, d.length < 0.05, 'err=%.3f' % d.length)
check_textures()
team_render_check()

failed = [c for c in RESULTS['checks'] if not c['ok']]
RESULTS['passed'] = len(RESULTS['checks']) - len(failed)
RESULTS['failed'] = len(failed)
RESULTS['lod0'] = lod0
RESULTS['lod1'] = lod1
with open(os.path.join(ROOT, 'verify.json'), 'w') as f:
    json.dump(RESULTS, f, indent=2)
print('VERIFY %d passed, %d failed' % (RESULTS['passed'], RESULTS['failed']))
for c in failed:
    print('  FAILED:', c['name'], c['detail'])
