# Reimport + validation + Team recolour check for ENM_Skater_A / OBJ_Relay_A
import sys, os, json, math
sys.path.insert(0, '/home/hatch/jellydrift/scripts')
import jelly as J
import bpy
from mathutils import Vector

ROOT = '/home/hatch/jellydrift/IncomingArt'
SPECS = {
    'ENM_Skater_A': {
        'dims': (1.20, 1.10, 1.05), 'budget': 2400,
        'parts': ['Body', 'WheelL', 'WheelR'], 'empties': {'Muzzle': (0, -0.50, 0.095)},
        'pivots': {'WheelL': (-0.50, 0, 0.22), 'WheelR': (0.50, 0, 0.22)},
    },
    'OBJ_Relay_A': {
        'dims': (1.30, 1.30, 2.40), 'budget': 1400,
        'parts': ['Body', 'Rotor'], 'empties': {'Signal': (0, 0, 2.2)},
        'pivots': {'Rotor': (0, 0, 2.28)},
    },
}

def mesh_world_verts(o):
    return [o.matrix_world @ v.co for v in o.data.vertices]

def check_fbx(mid):
    spec = SPECS[mid]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=ROOT + '/' + mid + '/export/' + mid + '.fbx')
    sc = bpy.context.scene
    rep = {'id': mid, 'objects': [], 'issues': [], 'warnings': []}
    names = [o.name for o in sc.objects]
    rep['objects'] = [(o.name, o.type) for o in sc.objects]
    if len(names) != len(set(names)):
        rep['issues'].append('duplicate names')
    for p in spec['parts']:
        if names.count(p) != 1:
            rep['issues'].append('part %s count=%d' % (p, names.count(p)))
    for e in spec['empties']:
        if names.count(e) != 1:
            rep['issues'].append('empty %s count=%d' % (e, names.count(e)))
    mn = [1e9]*3; mx = [-1e9]*3
    total_tris = 0
    bboxes = {}
    for o in sc.objects:
        if o.type == 'MESH':
            me = o.data
            me.calc_loop_triangles()
            ntri = len(me.loop_triangles)
            total_tris += ntri
            # degenerate tris
            deg = sum(1 for t in me.loop_triangles if t.area < 1e-9)
            if deg:
                rep['issues'].append('%s degenerate tris: %d' % (o.name, deg))
            # signed volume (world)
            vw = [o.matrix_world @ v.co for v in me.vertices]
            vol = 0.0
            for t in me.loop_triangles:
                a, b, c = vw[t.vertices[0]], vw[t.vertices[1]], vw[t.vertices[2]]
                vol += a.dot((b - a).cross(c - a)) / 6.0
            if vol <= 0:
                rep['issues'].append('%s signed volume <= 0 (flipped winding?): %.4f' % (o.name, vol))
            rep.setdefault('volumes', {})[o.name] = round(vol, 4)
            rep.setdefault('tris', {})[o.name] = ntri
            # scale / rotation (Blender FBX import stores the axis conversion as
            # an X+90deg object rotation; world-space geometry is what is verified)
            if any(abs(s - 1.0) > 1e-4 for s in o.scale) or any(s < 0 for s in o.scale):
                rep['issues'].append('%s bad scale %s' % (o.name, tuple(round(s, 3) for s in o.scale)))
            rot = tuple(round(r, 3) for r in o.rotation_euler)
            if rot not in [(0.0, 0.0, 0.0), (1.571, 0.0, 0.0), (1.571, -0.0, 0.0)]:
                rep['warnings'].append('%s rotation not identity/axis-comp: %s' % (o.name, rot))
            # Paint + UV + materials (FBX stores vertex colours per-corner, so a
            # reimport legitimately shows CORNER; POINT is verified on the .blend)
            if 'Paint' not in me.color_attributes:
                rep['issues'].append('%s missing Paint' % o.name)
            else:
                ca = me.color_attributes['Paint']
                if ca.data_type != 'BYTE_COLOR' or ca.domain not in ('POINT', 'CORNER'):
                    rep['issues'].append('%s Paint %s/%s' % (o.name, ca.data_type, ca.domain))
                rep.setdefault('paint_domain', {})[o.name] = ca.domain
                bad_alpha = sum(1 for d in ca.data if abs(d.color[3] - 1.0) > 0.01)
                if bad_alpha:
                    rep['issues'].append('%s alpha!=1 verts: %d' % (o.name, bad_alpha))
            if not me.uv_layers:
                rep['issues'].append('%s missing UV0' % o.name)
            else:
                uv = me.uv_layers[0].data
                if len(uv) != len(me.loops):
                    rep['issues'].append('%s UV loop mismatch' % o.name)
            mats = [m.name if m else None for m in me.materials]
            if any(m not in ('Enamel', 'Team') for m in mats):
                rep['issues'].append('%s unexpected materials %s' % (o.name, mats))
            rep.setdefault('materials', {})[o.name] = mats
            # Team faces must be white vertices (CORNER domain: read per loop)
            for si, mname in enumerate(mats):
                if mname == 'Team':
                    ca = me.color_attributes['Paint']
                    nonwhite = 0
                    for poly in me.polygons:
                        if poly.material_index == si:
                            for li in poly.loop_indices:
                                c = ca.data[li].color
                                if abs(c[0]-1) > 0.02 or abs(c[1]-1) > 0.02 or abs(c[2]-1) > 0.02:
                                    nonwhite += 1
                    if nonwhite:
                        rep['issues'].append('%s Team faces non-white verts: %d' % (o.name, nonwhite))
            # world bbox
            omin = [1e9]*3; omax = [-1e9]*3
            for w in vw:
                for i in range(3):
                    omin[i] = min(omin[i], w[i]); omax[i] = max(omax[i], w[i])
                    mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
            bboxes[o.name] = (omin, omax)
        elif o.type == 'EMPTY':
            exp = spec['empties'].get(o.name)
            if exp:
                got = tuple(o.location)
                if max(abs(got[i]-exp[i]) for i in range(3)) > 0.01:
                    rep['issues'].append('empty %s at %s expected %s' % (o.name, got, exp))
            if any(abs(r) > 1e-3 for r in o.rotation_euler):
                rot = tuple(round(r, 3) for r in o.rotation_euler)
                if rot not in [(1.571, 0.0, 0.0), (1.571, -0.0, 0.0)]:
                    rep['warnings'].append('empty %s rotation %s' % (o.name, rot))
    # pivots
    for p, exp in spec['pivots'].items():
        o = sc.objects.get(p)
        if o is not None:
            got = tuple(o.location)
            if max(abs(got[i]-exp[i]) for i in range(3)) > 0.01:
                rep['issues'].append('pivot %s at %s expected %s' % (p, got, exp))
    # dims
    dims = [mx[i]-mn[i] for i in range(3)]
    rep['dims_meas'] = [round(v, 3) for v in dims]
    rep['min'] = [round(v, 3) for v in mn]
    rep['max'] = [round(v, 3) for v in mx]
    for i, ax in enumerate('XYZ'):
        want = spec['dims'][i]
        if abs(dims[i]-want)/want > 0.05:
            rep['issues'].append('dim %s %.3f vs spec %.2f (>5%%)' % (ax, dims[i], want))
    if abs(mn[2]) > 0.005:
        rep['issues'].append('ground contact min z = %.3f' % mn[2])
    rep['tris_total'] = total_tris
    if total_tris > spec['budget']:
        rep['issues'].append('tris %d over budget %d' % (total_tris, spec['budget']))
    # floating parts: each mesh bbox must touch another mesh bbox (tol 0.02)
    for name, (omin, omax) in bboxes.items():
        touches = False
        for other, (omin2, omax2) in bboxes.items():
            if other == name:
                continue
            overlap = all(omin[i] - 0.02 <= omax2[i] and omax[i] + 0.02 >= omin2[i] for i in range(3))
            if overlap:
                touches = True
        if not touches:
            rep['issues'].append('%s floating (no bbox contact)' % name)
    rep['ok'] = not rep['issues']
    with open('/tmp/check_%s.json' % mid, 'w') as f:
        json.dump(rep, f, indent=2, ensure_ascii=False)
    print('CHECK', mid, json.dumps(rep, ensure_ascii=False))
    return rep

def check_blend(mid):
    # source .blend must carry Paint as BYTE_COLOR / POINT, UV0, Enamel+Team only
    bpy.ops.wm.open_mainfile(filepath=ROOT + '/' + mid + '/source/' + mid + '.blend')
    rep = {'id': mid, 'issues': []}
    for o in bpy.context.scene.objects:
        if o.type != 'MESH':
            continue
        me = o.data
        if 'Paint' not in me.color_attributes:
            rep['issues'].append('%s no Paint in blend' % o.name)
            continue
        ca = me.color_attributes['Paint']
        if ca.data_type != 'BYTE_COLOR' or ca.domain != 'POINT':
            rep['issues'].append('%s blend Paint %s/%s' % (o.name, ca.data_type, ca.domain))
        if not me.uv_layers:
            rep['issues'].append('%s no UV in blend' % o.name)
        mats = [m.name if m else None for m in me.materials]
        if any(m not in ('Enamel', 'Team') for m in mats):
            rep['issues'].append('%s blend mats %s' % (o.name, mats))
        # Team faces white (POINT domain: vertex-indexed)
        for si, mname in enumerate(mats):
            if mname == 'Team':
                nw = 0
                for poly in me.polygons:
                    if poly.material_index == si:
                        for vi in poly.vertices:
                            c = ca.data[vi].color
                            if abs(c[0]-1) > 0.02 or abs(c[1]-1) > 0.02 or abs(c[2]-1) > 0.02:
                                nw += 1
                if nw:
                    rep['issues'].append('%s blend Team non-white verts: %d' % (o.name, nw))
        # no lights/cameras/bones in source
    bad = [o.name for o in bpy.context.scene.objects if o.type not in ('MESH', 'EMPTY')]
    if bad:
        rep['issues'].append('non mesh/empty in blend: %s' % bad)
    rep['ok'] = not rep['issues']
    print('BLENDCHECK', mid, json.dumps(rep, ensure_ascii=False))
    return rep

def team_renders(mid):
    # load source blend, recolour Team faces orange/blue, render 96x96 front
    bpy.ops.wm.open_mainfile(filepath=ROOT + '/' + mid + '/source/' + mid + '.blend')
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 96, 96
    b, mn, mx = J.bounds()
    cx, cy, cz = (mn[0]+mx[0])/2, (mn[1]+mx[1])/2, (mn[2]+mx[2])/2
    size = max(b[0], b[1], b[2]); d = size * 2.0
    team_polys = []
    for o in sc.objects:
        if o.type != 'MESH':
            continue
        me = o.data
        for si, m in enumerate(me.materials):
            if m and m.name == 'Team':
                for poly in me.polygons:
                    if poly.material_index == si:
                        team_polys.append((me, poly))
    print('TEAM', mid, 'team polygons:', len(team_polys))
    for tag, col in (('orange', J.TEAM_ORANGE), ('blue', J.TEAM_BLUE)):
        for me, poly in team_polys:
            ca = me.color_attributes['Paint']
            for vi in poly.vertices:
                ca.data[vi].color = col
        J.render_view('/tmp/%s_team_%s.png' % (mid, tag), (cx, cy - d, cz), (cx, cy, cz), res=(96, 96))
    print('TEAM RENDERS DONE', mid)

for mid in ('ENM_Skater_A', 'OBJ_Relay_A'):
    check_fbx(mid)
    check_blend(mid)
    team_renders(mid)
print('ALL CHECKS DONE')
