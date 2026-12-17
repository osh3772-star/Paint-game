"""SEA_Beacon_A v2 — lighthouse on the final island, high-quality rebuild.
Blender 4.2.16 headless. Origin: ground centre. Twisted ceramic tower
(continuous loft, 11 deg per layer), broken-circle gallery railing (300 deg
arc), lens-room Rotor at z=10.65. PBR textures baked per object.
Target ~10x the old 4600-tri budget (~40-46k tris).
Groups: rock (loft_z, subdiv 2) / tower (loft_z + Team band, subdiv 2) /
fittings (bevel) / thin (sharp only), joined into one Body mesh.
HQ2A pass (2026-12-17): twist 7 -> 11 deg/layer (was too subtle), door
with frame/panels/handle/porthole + wall lamp, tower base skirt, Rotor
mid-band + roof ribs + signal floor ring, ground-contact fix: the two step
boxes + landing sat 0.035 m below ground (bevel pushed them under z=0),
raised so the finished Body rests exactly on z=0.
Usage: blender -b --factory-startup -noaudio --python build_SEA_Beacon_A.py
"""
import bpy
import os
import sys
import json
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jd2_lib as J

ID = 'SEA_Beacon_A'
TARGET = (5.00, 5.00, 12.00)
TRI_TARGET = 46000
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXPORT = os.path.join(ROOT, 'export')
TEXTURES = os.path.join(EXPORT, 'textures')
PREVIEW = os.path.join(ROOT, 'preview')
for d in (EXPORT, TEXTURES, PREVIEW):
    os.makedirs(d, exist_ok=True)

LENS_Z = 10.65
LAYERS = 6
Z0, Z1 = 1.6, 9.6
LH = (Z1 - Z0) / LAYERS
NPTS = 24


def tower_radius(z):
    return 1.60 - (z - Z0) / (Z1 - Z0) * 0.50


def tower_rot(z):
    # HQ2A: 11 deg/layer (was 7) — the twist was too subtle to read
    return math.radians(11.0 * (z - Z0) / LH)


def ring_pts(r, rot, n=NPTS, lump=0.0, z=0.0):
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n + rot
        rr = r
        if lump:
            rr = r * (1 + 0.04 * math.sin(3 * a + 1.7 * z)
                      + 0.02 * math.sin(5 * a - 0.9 * z))
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    return pts


def build():
    J.new_scene()
    proc = J.make_proc_materials()
    groups = []

    # ---------- rock group (lumpy loft, subdiv 2) ----------
    mb = J.MB()
    rock_secs = []
    for k in range(9):
        z = 0.0 + 1.0 * k / 8
        r = 2.40 - (2.40 - 1.95) * (z / 1.0)
        rock_secs.append((z, ring_pts(r, 0.15 * z, lump=1.0, z=z)))
    mb.loft_z(rock_secs, lambda z, x, s: 'corroded', cap_end='corroded')
    rock_obj, n = mb.build('rock', proc)
    t = J.finish(rock_obj, subdiv=2)
    print('GROUP rock base=%d finished=%d' % (n, t))
    groups.append(rock_obj)

    # ---------- tower group (twisted loft + Team band, subdiv 2) ----------
    mb = J.MB()

    def tower_mat(z, x, s):
        layer = int((z - Z0) / LH)
        layer = max(0, min(LAYERS - 1, layer))
        return 'shell' if layer % 2 == 0 else 'shell_dark'

    tower_secs = []
    for k in range(19):
        z = Z0 + (Z1 - Z0) * k / 18
        tower_secs.append((z, ring_pts(tower_radius(z), tower_rot(z))))
    mb.loft_z(tower_secs, tower_mat, cap_start='shell', cap_end='shell')
    mb.cyl(0, 0, 5.6, 1.39, 1.40, 0.50, 24, 'team')  # Team band
    # HQ2A: band thickened 0.35 -> 0.50 m (v2 IoU was 0.868, marginal at
    # 320 px; a wider band reads better in-game and stabilises the check)
    tower_obj, n = mb.build('tower', proc)
    t = J.finish(tower_obj, subdiv=2)
    print('GROUP tower base=%d finished=%d' % (n, t))
    groups.append(tower_obj)

    # ---------- fittings group (chunky, bevel) ----------
    mb = J.MB()
    mb.cyl(0, 0, 1.3, 1.90, 1.95, 0.6, 24, 'shell_dark')  # plinth
    mb.cyl(0, 0, 1.02, 2.00, 2.02, 0.10, 24, 'corroded')  # plinth foot
    for i in range(1, LAYERS):
        z = Z0 + LH * i
        r = tower_radius(z)
        mb.cyl(0, 0, z, r + 0.04, r + 0.04, 0.14, 24, 'signal')
    mb.cyl(0, 0, 9.72, 1.55, 1.55, 0.25, 24, 'shell_dark')  # gallery
    mb.cyl(0, 0, 9.55, 1.62, 1.62, 0.12, 24, 'corroded')
    for k in range(8):  # gallery brackets
        a = math.radians(22.5 + k * 45)
        dx, dy = math.cos(a), math.sin(a)
        mb.strut((1.10 * dx, 1.10 * dy, 9.30),
                 (1.52 * dx, 1.52 * dy, 9.60), 0.06, 6, 'corroded')
    for k in range(8):  # railing posts
        a = math.radians(30 + k * 40)
        mb.box(1.45 * math.cos(a), 1.45 * math.sin(a), 10.15,
               0.08, 0.08, 0.60, 'corroded')
    # door (front, -Y) + solid stoop steps
    mb.box(0.0, -1.60, 2.55, 0.90, 0.10, 1.60, 'rubber')
    mb.box(0.0, -1.62, 3.42, 1.10, 0.12, 0.15, 'shell_dark')
    # HQ2A: steps/landing raised +0.03/+0.035 — the 0.03 bevel pushed
    # their bottoms to z=-0.035 (rock sunk 3.5 cm below ground)
    mb.box(0.0, -1.95, 0.92, 1.20, 0.70, 1.78, 'shell_dark')  # landing
    mb.box(0.0, -2.30, 0.83, 1.00, 0.45, 1.60, 'corroded')    # steps
    mb.box(0.0, -2.55, 0.655, 0.90, 0.40, 1.25, 'corroded')
    # HQ2A: door frame + panels + handle + porthole + wall lamp
    for fx in (-0.52, 0.52):
        mb.box(fx, -1.63, 2.55, 0.10, 0.08, 1.70, 'shell_dark')
    mb.box(0.0, -1.63, 3.44, 1.14, 0.08, 0.10, 'shell_dark')
    for px in (-0.22, 0.22):
        mb.box(px, -1.66, 2.55, 0.34, 0.03, 1.50, 'rubber')
    mb.handle(0.32, -1.68, 2.50, 0.22, 'corroded')
    mb.cyl_axis((0.0, -1.47, 3.75), (0, 1, 0), 0.18, 0.06, 12, 'corroded')
    mb.cyl_axis((0.0, -1.47, 3.75), (0, 1, 0), 0.12, 0.07, 12, 'lens')
    mb.strut((0.85, -1.30, 3.10), (0.85, -1.72, 3.10), 0.03, 4, 'corroded')
    mb.box(0.85, -1.74, 3.10, 0.14, 0.06, 0.18, 'corroded')
    mb.box(0.85, -1.77, 3.10, 0.10, 0.03, 0.12, 'lens')
    # HQ2A: tower base skirt hiding the rock/plinth joint
    mb.cyl(0, 0, 1.05, 2.05, 2.15, 0.18, 24, 'shell_dark')
    fit_obj, n = mb.build('fittings', proc)
    t = J.finish(fit_obj, bevel_width=0.03, bevel_segments=2)
    print('GROUP fittings base=%d finished=%d' % (n, t))
    groups.append(fit_obj)

    # ---------- thin group (seams, windows, arcs; sharp only) ----------
    mb = J.MB()
    for i in range(LAYERS):  # twist seam strips, 3 per layer
        zm = Z0 + LH * (i + 0.5)
        r = tower_radius(zm)
        for k in range(3):
            a = math.radians(20 + k * 120) + tower_rot(zm)
            cx, cy = (r + 0.01) * math.cos(a), (r + 0.01) * math.sin(a)
            mb.box_rot((cx, cy, zm), (0.04, 0.10, LH - 0.30),
                       (0, 0, a), 'shell_dark')
    for i in range(LAYERS):  # windows, spiralling up
        zm = Z0 + LH * (i + 0.5)
        r = tower_radius(zm)
        a = math.radians(75 + i * 60) + tower_rot(zm)
        cx, cy = (r + 0.01) * math.cos(a), (r + 0.01) * math.sin(a)
        mb.box_rot((cx, cy, zm), (0.08, 0.55, 0.75), (0, 0, a), 'corroded')
        mb.box_rot((cx, cy, zm), (0.05, 0.45, 0.65), (0, 0, a), 'rubber')
    # broken-circle gallery railing: two 300 deg arcs + end caps
    mb.torus_arc(0, 0, 10.45, 1.45, 0.05, 300, 24, 8, 'signal', start_deg=30.0)
    mb.torus_arc(0, 0, 10.28, 1.45, 0.04, 300, 24, 8, 'corroded', start_deg=30.0)
    for a_deg in (30.0, 330.0):
        a = math.radians(a_deg)
        mb.cyl(1.45 * math.cos(a), 1.45 * math.sin(a), 10.45,
               0.06, 0.06, 0.06, 8, 'signal')
    # decorative broken ring below the lens room (sits on the gallery)
    mb.torus_arc(0, 0, 9.88, 1.20, 0.04, 300, 24, 8, 'signal', start_deg=210.0)
    thin_obj, n = mb.build('thin', proc)
    t = J.finish(thin_obj)
    print('GROUP thin base=%d finished=%d' % (n, t))
    groups.append(thin_obj)

    body = J.join_objects(groups, 'Body')
    objs = [body]

    # ---------- Rotor: lens room, origin at lens centre ----------
    mb = J.MB()
    mb.cyl(0, 0, -0.80, 1.05, 1.05, 0.15, 24, 'corroded')
    mb.cyl(0, 0, 0.75, 1.05, 1.05, 0.15, 24, 'corroded')
    mb.cyl(0, 0, -0.60, 0.95, 0.95, 0.10, 24, 'signal')
    npan = 8
    for k in range(npan):
        a = math.radians(360.0 * k / npan)
        dx, dy = math.cos(a), math.sin(a)
        mb.box_rot((0.85 * dx, 0.85 * dy, 0.0), (0.78, 0.06, 1.30),
                   (0, 0, a - math.pi / 2), 'collect')
        mb.box_rot((0.90 * dx, 0.90 * dy, 0.25), (0.14, 0.04, 0.14),
                   (0, 0, a - math.pi / 2), 'lens')
        am = math.radians(360.0 * (k + 0.5) / npan)
        mx, my = math.cos(am), math.sin(am)
        mb.box_rot((0.98 * mx, 0.98 * my, 0.0), (0.07, 0.07, 1.30),
                   (0, 0, am - math.pi / 2), 'corroded')
    mb.cyl(0, 0, 0.925, 0.10, 1.12, 0.35, 16, 'corroded')  # roof cone
    mb.cyl(0, 0, 1.16, 0.09, 0.09, 0.12, 12, 'lens')       # beacon lamp
    mb.cyl(0, 0, 1.25, 0.06, 0.06, 0.06, 8, 'signal')       # finial
    # HQ2A: signal mid-band on each lens panel + roof ribs + floor ring
    for k in range(npan):
        a = math.radians(360.0 * k / npan)
        dx, dy = math.cos(a), math.sin(a)
        mb.box_rot((0.88 * dx, 0.88 * dy, 0.45), (0.50, 0.05, 0.07),
                   (0, 0, a - math.pi / 2), 'signal')
        mb.strut((0.0, 0.0, 1.02), (0.95 * dx, 0.95 * dy, 0.82),
                 0.03, 4, 'corroded')
    mb.cyl(0, 0, -0.72, 1.00, 1.00, 0.06, 24, 'signal')
    rotor, n1 = mb.build('Rotor', proc)
    t1 = J.finish(rotor, bevel_width=0.02, bevel_segments=2)
    print('Rotor base=%d finished=%d' % (n1, t1))
    rotor.location = (0.0, 0.0, LENS_Z)
    objs.append(rotor)

    signal = J.add_empty('Signal', (0.0, 0.0, LENS_Z))
    objs.append(signal)
    # HQ2A: collection + rig stamps
    J.organize_asset(ID, objs, {
        'Rotor': {'rig_pivot_blender': [0.0, 0.0, 10.65],
                  'rig_pivot_unity': [0.0, 10.65, 0.0],
                  'rig_axis_unity': 'Y', 'rig_range_deg': 360.0,
                  'rig_clearance_m': 1.12},
        'Body': {'hq_pass': '2A'}})
    sockets = {'Signal': (0.0, 0.0, LENS_Z),
               'Rotor_axis': (0.0, 0.0, LENS_Z)}
    return objs, sockets, proc


def finish_and_bake(objs, proc):
    body, rotor = objs[0], objs[1]
    J.smart_uv(body)
    J.smart_uv(rotor)
    tex_body = J.bake_object(body, TEXTURES, ID + '_Body', 2048, samples=16)
    tex_rotor = J.bake_object(rotor, TEXTURES, ID + '_Rotor', 1024, samples=16)
    pbr_body = J.make_pbr_material('PBR_' + ID + '_Body', tex_body)
    pbr_rotor = J.make_pbr_material('PBR_' + ID + '_Rotor', tex_rotor)
    J.finalize_materials(body, pbr_body, proc)
    J.finalize_materials(rotor, pbr_rotor, proc)
    body.data.calc_loop_triangles()
    rotor.data.calc_loop_triangles()
    return {'Body': len(body.data.loop_triangles),
            'Rotor': len(rotor.data.loop_triangles),
            'textures': {'Body': tex_body, 'Rotor': tex_rotor}}


def lod1_from(objs, ratio=0.35):
    out = []
    for o in objs:
        if o.type != 'MESH':
            out.append(o)
            continue
        name = o.name
        dup = o.copy()
        dup.data = o.data.copy()
        bpy.context.collection.objects.link(dup)
        mod = dup.modifiers.new('dec', 'DECIMATE')
        mod.decimate_type = 'COLLAPSE'
        mod.ratio = ratio
        bpy.context.view_layer.objects.active = dup
        bpy.ops.object.modifier_apply(modifier=mod.name)
        dup.data.update()
        dup.data.calc_loop_triangles()
        bpy.data.objects.remove(o, do_unlink=True)
        dup.name = name
        dup.data.name = name
        out.append(dup)
    return out


def main():
    objs, sockets, proc = build()
    res = finish_and_bake(objs, proc)
    mn, mx = J.bbox_of(objs)
    dims = [round(mx[i] - mn[i], 3) for i in range(3)]
    tris0 = res['Body'] + res['Rotor']
    print('LOD0 tris=%d dims=%s z=[%.2f, %.2f]' % (tris0, dims, mn[2], mx[2]))
    blend = os.path.join(HERE, ID + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    fbx0 = os.path.join(EXPORT, ID + '.fbx')
    J.export_fbx(fbx0, objs)
    views = J.eevee_views(PREVIEW, objs, ID, ground_z=0.0)

    bpy.ops.object.select_all(action='DESELECT')
    lod1_objs = lod1_from(objs)
    t1 = sum(len(o.data.loop_triangles) for o in lod1_objs if o.type == 'MESH')
    mn1, mx1 = J.bbox_of(lod1_objs)
    dims1 = [round(mx1[i] - mn1[i], 3) for i in range(3)]
    print('LOD1 tris=%d dims=%s (%.1f%% of LOD0)' % (t1, dims1, 100.0 * t1 / tris0))
    assert t1 <= 0.40 * tris0, 'LOD1 over 40% of LOD0'
    fbx1 = os.path.join(EXPORT, ID + '_LOD1.fbx')
    J.export_fbx(fbx1, lod1_objs)

    spec = {
        'id': ID, 'target_dims': TARGET, 'tri_target': TRI_TARGET,
        'lod0': {'tris': tris0, 'dims': dims, 'z_range': [round(mn[2], 3), round(mx[2], 3)],
                 'fbx': fbx0, 'per_part': res},
        'lod1': {'tris': t1, 'dims': dims1, 'fbx': fbx1},
        'sockets_blender': sockets,
        'sockets_unity': {k: list(J.unity_pos(v)) for k, v in sockets.items()},
        'materials': ['PBR_' + ID + '_Body', 'PBR_' + ID + '_Rotor', 'Team'],
        'textures': res['textures'],
        'parts': ['Body', 'Rotor', 'Signal'],
        'hq_pass': '2A',
        'rig': {'moving_parts': [
            {'part': 'Rotor', 'pivot_blender': [0.0, 0.0, 10.65],
             'pivot_unity': [0.0, 10.65, 0.0], 'axis_unity': 'Y',
             'range_deg': 360.0, 'clearance_m': 1.12,
             'note': 'lens room + roof rotate together; gallery railing '
                     'radius 1.45 m stays clear'}],
                'note': 'Body is static; Rotor rotates about Unity +Y'},
        'preview_views': views,
        'tool': 'Blender 4.2.16 LTS (headless, bpy) + Cycles bake + Eevee',
    }
    with open(os.path.join(ROOT, 'spec.json'), 'w') as f:
        json.dump(spec, f, indent=2)
    print('SPEC written')


main()
