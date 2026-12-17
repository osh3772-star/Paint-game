# Reimport verification for JellyDrift FBX deliverables.
# Usage: blender -b --python verify_jelly.py -- <ID> <FBX_PATH>
# Checks: dims, root/neutral pose, tri counts, vertex colours, materials,
# UV0, zero-area/duplicate faces, manifold, volume sign (flipped normals),
# negative scale, duplicate names, floating parts, Team recolour scope,
# 96px palette presence, Dish yaw interference (KIT only).
import sys, os, math, json
import bpy, bmesh
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
MID, FBX, BLEND = argv[0], argv[1], argv[2]
OUT = '/tmp/verify_%s.json' % MID

PAL = {
    'rubber': (0x18, 0x25, 0x3B), 'shell': (0xF4, 0xF8, 0xE8),
    'signal': (0xD1, 0xFF, 0x48), 'metal': (0x35, 0x77, 0x84),
    'gold': (0xFF, 0xCE, 0x47), 'white': (255, 255, 255),
}
DECAL = {'Glint', 'HubDot'}  # intentional single-sided glint discs
EXPECT = {
    'OBJ_Cell_A': {'meshes': ['Body', 'BodyBase', 'BandDark', 'BandSignal',
                              'LeafHandle', 'Diamond', 'Glint', 'LeafVein'],
                  'empties': [], 'team_meshes': {'LeafHandle'},
                  'budget': 620, 'dims': (0.66, 0.66, 0.84)},
    'KIT_Sonar_A': {'meshes': ['Body', 'Housing', 'Arm', 'Dish', 'DishHub',
                               'HubDot', 'DotL', 'DotR', 'Grip', 'GripMountL',
                               'GripMountR', 'HingeL', 'HingeR', 'NeckCollar',
                               'PanelLineTop', 'PanelLineBot',
                               'VentL0', 'VentL1', 'VentR0', 'VentR1'],
                    'empties': ['Signal'], 'team_meshes': {'DotL', 'DotR'},
                    'budget': 850, 'dims': (0.62, 0.40, 0.54)},
}[MID]
res = {'id': MID, 'checks': {}, 'fail': []}

def check(name, ok, detail=''):
    res['checks'][name] = {'ok': bool(ok), 'detail': str(detail)}
    if not ok:
        res['fail'].append(name)
    print('CHECK', name, 'OK' if ok else 'FAIL', detail)

def lin_to_srgb_byte(c):
    # proper piecewise sRGB encode of a linear value
    if c <= 0.0031308:
        s = 12.92 * c
    else:
        s = 1.055 * (c ** (1.0 / 2.4)) - 0.055
    return int(round(max(0.0, min(1.0, s)) * 255))

def srgb_to_byte(c):
    # reimported FBX colours are linear; convert back to sRGB bytes
    return tuple(lin_to_srgb_byte(v) for v in c[:3])

# ---- source .blend: Paint must be POINT / BYTE_COLOR ----
bpy.ops.wm.open_mainfile(filepath=BLEND)
for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        a = o.data.color_attributes.get('Paint')
        check('src_paint_point_%s' % o.name,
              a is not None and a.domain == 'POINT' and a.data_type == 'BYTE_COLOR',
              '%s/%s' % (a.domain, a.data_type) if a else 'missing')
        if a is not None:
            alphas = {d.color[3] for d in a.data}
            check('src_paint_alpha1_%s' % o.name, alphas == {1.0}, str(alphas))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=FBX)
sc = bpy.context.scene
objs = list(sc.objects)
meshes = [o for o in objs if o.type == 'MESH']
empties = [o for o in objs if o.type == 'EMPTY']
names = [o.name for o in objs]
check('names_unique', len(names) == len(set(names)), names)
check('objects_expected',
      sorted([o.name for o in meshes]) == sorted(EXPECT['meshes']) and
      sorted([o.name for o in empties]) == sorted(EXPECT['empties']),
      'meshes=%s empties=%s' % (sorted(o.name for o in meshes),
                                sorted(o.name for o in empties)))
check('all_at_root', all(o.parent is None for o in objs), '')
check('scale_positive_1',
      all(all(s > 0 for s in o.scale) for o in objs), '')

# bounds (world)
mn = [1e9] * 3; mx = [-1e9] * 3
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        for i in range(3):
            mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
dims = [round(mx[i] - mn[i], 3) for i in range(3)]
res['dims_meas'] = dims
res['bounds_min'] = [round(v, 3) for v in mn]
res['bounds_max'] = [round(v, 3) for v in mx]
spec = EXPECT['dims']
dim_ok = all(abs(dims[i] - spec[i]) / spec[i] <= 0.05 for i in range(3))
check('dims_within_5pct', dim_ok, 'meas=%s spec=%s' % (dims, spec))

# tri counts (FBX is already triangulated on import)
total_tris = 0
per_mesh = {}
for o in meshes:
    o.data.calc_loop_triangles()
    per_mesh[o.name] = len(o.data.loop_triangles)
    total_tris += per_mesh[o.name]
res['tris'] = total_tris
res['tris_per_mesh'] = per_mesh
check('tris_under_budget', total_tris <= EXPECT['budget'],
      '%d <= %d' % (total_tris, EXPECT['budget']))

# per-mesh geometry checks
for o in meshes:
    me = o.data
    tag = o.name
    tris = me.loop_triangles
    zero = sum(1 for t in tris if t.area < 1e-10)
    check('zero_area_%s' % tag, zero == 0, str(zero))
    seen, dup = set(), 0
    for p in me.polygons:
        k = frozenset(p.vertices)
        if k in seen:
            dup += 1
        seen.add(k)
    check('dup_faces_%s' % tag, dup == 0, str(dup))
    has_paint = 'Paint' in me.color_attributes
    check('paint_attr_%s' % tag, has_paint, '')
    if has_paint:
        a = me.color_attributes['Paint']
        # FBX stores vertex colours per loop, so reimport is CORNER; the
        # source .blend (checked above) must be POINT.
        check('paint_domain_%s' % tag,
              a.domain in ('POINT', 'CORNER') and a.data_type == 'BYTE_COLOR',
              '%s/%s' % (a.domain, a.data_type))
        alphas = {d.color[3] for d in a.data}
        check('paint_alpha1_%s' % tag, alphas == {1.0}, str(alphas))
        cols = {srgb_to_byte(d.color) for d in a.data}
        pal = set(PAL.values())
        bad = {c for c in cols
               if not any(all(abs(c[i] - p[i]) <= 2 for i in range(3)) for p in pal)}
        check('paint_palette_%s' % tag, not bad,
              'colours=%s bad=%s' % (sorted(cols), sorted(bad)))
    check('uv0_%s' % tag, len(me.uv_layers) >= 1 and
          all(all(math.isfinite(v) for v in uv.uv) for uv in me.uv_layers[0].data),
          'layers=%d' % len(me.uv_layers))
    mats = [m.name if m else None for m in me.materials]
    check('mats_le2_%s' % tag, len(mats) <= 2 and all(m in ('Enamel', 'Team') for m in mats),
          str(mats))
    if o.name not in DECAL:
        bm = bmesh.new(); bm.from_mesh(me)
        bad = sum(1 for e in bm.edges if len(e.link_faces) != 2)
        vol = bm.calc_volume()
        bm.free()
        check('manifold_%s' % tag, bad == 0, 'bad_edges=%d' % bad)
        check('volume_positive_%s' % tag, vol > 1e-9, 'vol=%.6f' % vol)
    # floating check: bbox must touch/overlap another mesh bbox (2mm tolerance)
    def bbox(o2):
        bmn = [1e9] * 3; bmx = [-1e9] * 3
        for c in o2.bound_box:
            w = o2.matrix_world @ Vector(c)
            for i in range(3):
                bmn[i] = min(bmn[i], w[i]); bmx[i] = max(bmx[i], w[i])
        return bmn, bmx
    omn, omx = bbox(o)
    touches = False
    for o2 in meshes:
        if o2 is o:
            continue
        tmn, tmx = bbox(o2)
        if all(omn[i] - 0.002 <= tmx[i] and tmn[i] <= omx[i] + 0.002 for i in range(3)):
            touches = True
            break
    check('attached_%s' % tag, touches, '')

# Team scope: Team material only on expected meshes; their colour data all white.
# (Reimported FBX colour attributes are CORNER domain: index by loop.)
team_meshes = set()
team_white_ok = True
for o in meshes:
    for si, m in enumerate(o.data.materials):
        if m and m.name == 'Team':
            team_meshes.add(o.name)
            a = o.data.color_attributes['Paint']
            for p in o.data.polygons:
                if p.material_index == si:
                    if a.domain == 'CORNER':
                        idxs = p.loop_indices
                    else:
                        idxs = p.vertices
                    for ii in idxs:
                        if srgb_to_byte(a.data[ii].color) != (255, 255, 255):
                            team_white_ok = False
check('team_meshes', team_meshes == EXPECT['team_meshes'], str(sorted(team_meshes)))
check('team_verts_white', team_white_ok, '')

# origin / ground / socket specifics
if MID == 'OBJ_Cell_A':
    check('ground_contact', abs(mn[2]) <= 0.001, 'minZ=%.4f' % mn[2])
    check('centred_xy', abs((mn[0] + mx[0]) / 2) <= 0.01 and
          abs((mn[1] + mx[1]) / 2) <= 0.01,
          'cx=%.3f cy=%.3f' % ((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2))
else:
    check('back_face_at_origin', abs(mx[1]) <= 0.001, 'maxY=%.4f' % mx[1])
    check('centred_xz', abs((mn[0] + mx[0]) / 2) <= 0.01 and
          abs((mn[2] + mx[2]) / 2) <= 0.01, '')
    dish = sc.objects.get('Dish')
    sig = sc.objects.get('Signal')
    check('dish_origin_neck', dish is not None and
          all(abs(dish.location[i] - v) <= 0.002 for i, v in
              enumerate((0, -0.27, 0.05))),
          str(tuple(round(v, 3) for v in dish.location)) if dish else 'missing')
    check('signal_at_focus', sig is not None and
          all(abs(sig.location[i] - v) <= 0.002 for i, v in
              enumerate((0, -0.348, 0.05))),
          str(tuple(round(v, 3) for v in sig.location)) if sig else 'missing')
    sig_zdir = None
    if sig is not None:
        sig_zdir = sig.matrix_world.to_3x3() @ Vector((0, 0, 1))
    check('signal_forward_rot', sig is not None and sig_zdir is not None and
          all(abs(sig_zdir[i] - v) <= 0.01 for i, v in enumerate((0, -1, 0))),
          'Zdir=%s euler=%s' % (tuple(round(v, 2) for v in sig_zdir) if sig_zdir is not None else None,
          tuple(round(math.degrees(v), 1) for v in sig.rotation_euler) if sig else ''))
    res['socket_unity'] = {'Signal': (0, 0.05, 0.348)}
    # Dish yaw interference via bbox overlap at +40deg (must clear) and +60deg (must hit).
    # Tight AABB from mesh vertices (bound_box corners overestimate a
    # rotated object and false-positive on the dish rim).
    def bbox_of(o):
        bmn = [1e9] * 3; bmx = [-1e9] * 3
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            for i in range(3):
                bmn[i] = min(bmn[i], w[i]); bmx[i] = max(bmx[i], w[i])
        return bmn, bmx
    housing = sc.objects.get('Housing')
    body = sc.objects.get('Body')
    # Yaw about the vertical (Unity Y = Blender Z) axis through the neck.
    # NOTE: do NOT set rotation_euler here -- the reimported scene carries
    # the file->Blender axis conversion in every object's rotation, so the
    # yaw must be composed onto matrix_world about the neck point.
    from mathutils import Matrix
    neck = Vector(dish.location)
    base_mat = dish.matrix_world.copy()
    for deg in (40, 60):
        rot = (Matrix.Translation(neck) @
               Matrix.Rotation(math.radians(deg), 4, 'Z') @
               Matrix.Translation(-neck))
        dish.matrix_world = rot @ base_mat
        bpy.context.view_layer.update()
        dmn, dmx = bbox_of(dish)
        hit = False
        for other in (housing, body):
            omn, omx = bbox_of(other)
            if all(dmn[i] <= omx[i] and omn[i] <= dmx[i] for i in range(3)):
                hit = True
        res['checks']['dish_yaw_%d_overlap' % deg] = {
            'ok': (not hit) if deg == 40 else hit,
            'detail': 'dishY=[%.3f, %.3f] overlap=%s' % (dmn[1], dmx[1], hit)}
        if deg == 40 and hit:
            res['fail'].append('dish_yaw_40_overlap')
        if deg == 60 and not hit:
            res['fail'].append('dish_yaw_60_overlap')
        print('CHECK dish_yaw_%d_overlap' % deg, 'overlap=%s' % hit)
    dish.matrix_world = base_mat
    bpy.context.view_layer.update()

# ---- render-based checks: Team orange recolour + 96px readability ----
# Orthographic front view fitted to the model. Colour assertions are
# change-based (base vs orange render) so they do not depend on the exact
# view-transform of the Workbench output; background is sampled from the
# render corners instead of assumed.
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'VERTEX'
sc.display.shading.show_cavity = False
sc.world = bpy.data.worlds.new('World')
# dark bg for the verify renders only (robust bg mask: white Team parts
# are near-identical in brightness to the mid-grey preview bg).
sc.world.color = (0.12, 0.15, 0.20)
tgt = Vector((0, -0.19 if MID == 'KIT_Sonar_A' else 0.0,
              0.42 if MID == 'OBJ_Cell_A' else 0.0))
cam_loc = tgt + Vector((0, -3.0, 0.0))
bpy.ops.object.camera_add(location=cam_loc)
cam = bpy.context.active_object
cam.rotation_euler = (tgt - cam_loc).to_track_quat('-Z', 'Y').to_euler()
cam.data.type = 'ORTHO'
bpy.context.view_layer.update()
inv = cam.matrix_world.inverted()
hx = hy = 0.0
for o in meshes:
    for c in o.bound_box:
        p = inv @ (o.matrix_world @ Vector(c))
        hx = max(hx, abs(p.x)); hy = max(hy, abs(p.y))
cam.data.ortho_scale = max(hx * 2 * 1.15, hy * 2 * 1.15 * 1.5)
sc.camera = cam

def render_pixels(resx, resy, tag='base'):
    # unique filepath per call: a shared /tmp name races with other agents'
    # files and with Blender's image cache across repeated loads.
    fp = '/tmp/_verify_%s_%s_%dx%d.png' % (MID, tag, resx, resy)
    sc.render.resolution_x, sc.render.resolution_y = resx, resy
    sc.render.filepath = fp
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(fp)
    px = np.array(img.pixels[:], dtype=np.float32).reshape(resy, resx, 4)
    bpy.data.images.remove(img)
    return px[:, :, :3]

def bg_ref(px):
    corners = np.concatenate([px[:4, :4].reshape(-1, 3), px[:4, -4:].reshape(-1, 3),
                              px[-4:, :4].reshape(-1, 3), px[-4:, -4:].reshape(-1, 3)])
    return np.median(corners, axis=0)

base = render_pixels(300, 200, 'base')
bg = bg_ref(base)
nonbg0 = np.sqrt(np.sum((base - bg) ** 2, axis=2)) > 0.12
# 96px: distinct quantised colours + dark band + bright shell present
small = render_pixels(96, 64, 'small')
sbg = bg_ref(small)
smask = np.sqrt(np.sum((small - sbg) ** 2, axis=2)) > 0.12
q = (small * 8).astype(np.int32)
distinct = len(np.unique(q[smask].reshape(-1, 3), axis=0)) if np.any(smask) else 0
dark_px = int(np.sum(smask & np.all(small < 0.12, axis=2)))
bright_px = int(np.sum(smask & np.all(small > 0.25, axis=2)))
res['palette_96px'] = {'distinct_colours': distinct, 'dark_px': dark_px,
                       'bright_px': bright_px, 'nonbg_px': int(np.sum(smask))}
check('palette_96px', distinct >= 4 and dark_px > 5 and bright_px > 50,
      'distinct=%d dark=%d bright=%d nonbg=%d' % (distinct, dark_px, bright_px,
                                                  int(np.sum(smask))))

# Team -> orange, re-render: changed pixels must move towards orange
# (white Team verts (1,1,1) -> (1,0.38,0.16): G and B drop sharply).
for o in meshes:
    for si, m in enumerate(o.data.materials):
        if m and m.name == 'Team':
            a = o.data.color_attributes['Paint']
            for p in o.data.polygons:
                if p.material_index == si:
                    idxs = p.loop_indices if a.domain == 'CORNER' else p.vertices
                    for ii in idxs:
                        a.data[ii].color = (1.0, 0.38, 0.16, 1.0)
            o.data.update()
bpy.context.view_layer.update()
orange = render_pixels(300, 200, 'orange')
delta = orange - base
towards_orange = (delta[:, :, 1] < -0.08) & (delta[:, :, 2] < -0.08)
n_orange = int(np.sum(towards_orange))
check('team_turns_orange', n_orange > 20, 'orange_px=%d' % n_orange)
nonbg1 = np.sqrt(np.sum((orange - bg) ** 2, axis=2)) > 0.12
nb0, nb1 = int(np.sum(nonbg0)), int(np.sum(nonbg1))
check('silhouette_unchanged_team', abs(nb0 - nb1) <= max(20, 0.02 * nb0),
      'nonbg base=%d orange=%d' % (nb0, nb1))
# other areas unchanged: pixels outside the Team region must stay identical
changed = np.any(np.abs(delta) > 0.02, axis=2) & ~towards_orange
n_changed = int(np.sum(changed))
check('nonteam_unchanged', n_changed <= max(20, 0.01 * int(np.sum(~towards_orange))),
      'changed_nonteam_px=%d' % n_changed)

res['ok'] = len(res['fail']) == 0
with open(OUT, 'w') as f:
    json.dump(res, f, indent=2, ensure_ascii=False)
print('VERIFY', MID, 'OK' if res['ok'] else 'FAIL', 'fails=', res['fail'])
print(json.dumps({'id': MID, 'dims': dims, 'tris': total_tris,
                  'palette_96px': res['palette_96px'], 'orange_px': n_orange,
                  'ok': res['ok']}, ensure_ascii=False))
