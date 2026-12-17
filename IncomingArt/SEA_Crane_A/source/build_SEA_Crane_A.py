"""SEA_Crane_A v2 — scrap salvage crane, high-quality rebuild.
Blender 4.2.16 headless. Origin: ground centre. Turn = rotating upper
structure (cab + mast + jib + hook), origin Blender (0, 0.20, 1.10).
Jib fixed at ~30 deg elevation; hook is short. PBR textures baked.
Target ~10x the old 2300-tri budget (~20-23k tris).
Groups per object: hard (bevel + subdiv 1) / fit (bevel), joined per object.
HQ2A pass (2026-12-17): tracks in muted 'steel' (was strong blue 'rubber'),
track bolts + mudguards, cab window frames + door + roof rails,
counterweight warning stripes, slew-ring bolts, hydraulic hoses, hook
safety latch + tip light, fuel cap. Turn pivot / Dock unchanged.
Usage: blender -b --factory-startup -noaudio --python build_SEA_Crane_A.py
"""
import bpy
import os
import sys
import json
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jd2_lib as J

ID = 'SEA_Crane_A'
TARGET = (3.20, 6.40, 6.80)
TRI_TARGET = 23000
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXPORT = os.path.join(ROOT, 'export')
TEXTURES = os.path.join(EXPORT, 'textures')
PREVIEW = os.path.join(ROOT, 'preview')
for d in (EXPORT, TEXTURES, PREVIEW):
    os.makedirs(d, exist_ok=True)

TURN_ORIGIN = (0.0, 0.20, 1.10)
HOOK_LOCAL = (0.0, -3.4, 1.35)


def build():
    J.new_scene()
    proc = J.make_proc_materials()

    # ================= Body =================
    # ---------- bodyHard (chunky, bevel + subdiv 1) ----------
    mb = J.MB()
    mb.box(0.0, 0.2, 0.85, 3.20, 4.80, 0.50, 'corroded')  # platform
    mb.box(0.0, 0.2, 1.13, 3.16, 4.76, 0.06, 'shell_dark')  # deck plate
    mb.box(0.0, 2.70, 1.55, 2.20, 1.00, 0.90, 'corroded')  # counterweight
    mb.box(0.0, 2.70, 1.55, 2.24, 0.20, 0.30, 'signal')
    for bx in (-0.8, 0.8):
        for bz in (1.30, 1.80):
            mb.box(bx, 3.22, bz, 0.12, 0.06, 0.12, 'rubber')  # bolts
    mb.box(-1.0, 1.8, 1.35, 0.80, 1.00, 0.50, 'corroded')  # fuel tank
    mb.cyl(-1.0, 1.8, 1.65, 0.08, 0.08, 0.10, 8, 'rubber')
    mb.box(1.0, -2.32, 0.45, 0.60, 0.25, 0.12, 'shell_dark')  # steps
    mb.box(1.0, -2.32, 0.85, 0.60, 0.25, 0.12, 'shell_dark')
    bodyHard, n = mb.build('bodyHard', proc)
    t = J.finish(bodyHard, bevel_width=0.03, bevel_segments=2, subdiv=1)
    print('GROUP bodyHard base=%d finished=%d' % (n, t))

    # ---------- bodyFit (tracks etc, bevel) ----------
    mb = J.MB()
    # HQ2A: counterweight warning stripes + fuel cap/gauge live here, not
    # in bodyHard: small boxes cost ~35x under bevel+subdiv, ~1x here
    for i, cx in enumerate((-0.75, -0.25, 0.25, 0.75)):
        mb.box(cx, 3.21, 1.55, 0.42, 0.04, 0.34,
               'signal' if i % 2 == 0 else 'collect')
    mb.cyl(-0.75, 1.8, 1.62, 0.06, 0.06, 0.08, 8, 'signal')  # fuel cap
    mb.box(-1.0, 1.28, 1.35, 0.10, 0.04, 0.30, 'lens')  # gauge glass
    for sx in (-1, 1):
        # HQ2A: track hull in muted 'steel' (was strong blue 'rubber')
        mb.box(sx * 1.25, 0.0, 0.30, 0.70, 5.20, 0.60, 'steel')  # track
        mb.box(sx * 1.25, 0.0, 0.68, 0.50, 4.6, 0.16, 'corroded')
        for k in range(14):  # track pads + grousers
            y = -2.34 + k * 0.36
            mb.box(sx * 1.25, y, 0.04, 0.70, 0.32, 0.08, 'rubber')
            mb.box(sx * 1.25, y, 0.10, 0.72, 0.06, 0.06, 'corroded')
        # HQ2A: track side bolts (outer face) + mudguard over the track
        for y in (-2.0, -1.2, -0.4, 0.4, 1.2, 2.0):
            mb.cyl_axis((sx * 1.61, y, 0.30), (1, 0, 0), 0.06, 0.05,
                        8, 'rubber')
        mb.box(sx * 1.25, 0.0, 0.78, 0.74, 5.0, 0.04, 'shell_dark')
        for ey in (-2.45, 2.45):  # drive sprockets + hubs
            mb.cyl_axis((sx * 1.25, ey, 0.30), (1, 0, 0), 0.28, 0.68,
                        12, 'corroded')
            mb.cyl_axis((sx * 1.25, ey, 0.30), (1, 0, 0), 0.12, 0.74,
                        8, 'rubber')
        mb.box(sx * 1.25, 0.0, 0.66, 0.70, 4.80, 0.06, 'shell_dark')
        for ey in (-2.2, 2.2):  # outrigger leg + ram + pad
            mb.strut((sx * 1.35, ey, 0.85), (sx * 1.35, ey, 0.10),
                     0.10, 6, 'corroded')
            mb.cyl(sx * 1.35, ey, 0.55, 0.08, 0.08, 0.50, 8, 'rubber')
            mb.cyl(sx * 1.35, ey, 0.22, 0.05, 0.05, 0.30, 8, 'corroded')
            mb.box(sx * 1.35, ey, 0.05, 0.45, 0.45, 0.10, 'corroded')
    for (bx, by, bsx, bsy) in ((1.56, 0.2, 0.08, 4.8), (-1.56, 0.2, 0.08, 4.8),
                               (0.0, -2.16, 3.2, 0.08), (0.0, 2.56, 3.2, 0.08)):
        mb.box(bx, by, 1.18, bsx, bsy, 0.14, 'shell_dark')  # toe boards
    mb.box(0.8, -1.5, 1.18, 0.80, 0.80, 0.06, 'rubber')  # oil stains
    mb.box(-0.9, 1.5, 1.18, 0.70, 0.70, 0.06, 'rubber')
    for sx in (-1, 1):  # platform handrail
        for py in (-2.0, -1.0, 0.0, 1.0, 2.0):
            mb.box(sx * 1.56, 0.2 + py, 1.35, 0.05, 0.05, 0.45, 'corroded')
        mb.box(sx * 1.56, 0.2, 1.58, 0.05, 4.10, 0.05, 'signal')
    bodyFit, n = mb.build('bodyFit', proc)
    t = J.finish(bodyFit)
    print('GROUP bodyFit base=%d finished=%d' % (n, t))
    body = J.join_objects([bodyHard, bodyFit], 'Body')
    objs = [body]

    # ================= Turn (local origin at slew ring) =================
    # ---------- turnHard (cab + housing, bevel + subdiv 1) ----------
    mb = J.MB()
    mb.cyl(0, 0, 0.06, 1.15, 1.15, 0.12, 16, 'corroded')  # slew ring
    mb.cyl(0, 0, 0.18, 1.05, 1.05, 0.12, 16, 'rubber')
    for k in range(12):  # slew gear teeth
        a = math.radians(k * 30)
        mb.box(1.12 * math.cos(a), 1.12 * math.sin(a), 0.06,
               0.10, 0.10, 0.12, 'corroded')
    mb.box(-0.80, -0.60, 1.00, 1.20, 1.40, 1.30, 'shell')  # cab
    mb.box(-0.80, -0.60, 1.20, 1.26, 1.46, 0.50, 'rubber')  # window band
    mb.box(0.50, 0.80, 0.85, 1.60, 1.80, 1.00, 'corroded')  # housing
    mb.box(0.50, 0.80, 1.40, 1.66, 1.86, 0.08, 'shell_dark')  # housing lid
    turnHard, n = mb.build('turnHard', proc)
    t = J.finish(turnHard, bevel_width=0.03, bevel_segments=2, subdiv=1)
    print('GROUP turnHard base=%d finished=%d' % (n, t))

    # ---------- turnFit (mast, jib, fittings; bevel) ----------
    mb = J.MB()
    # HQ2A: slew-ring bolts live here, not in turnHard (same 35x reason)
    for k in range(12):
        a = math.radians(k * 30)
        mb.cyl(1.05 * math.cos(a), 1.05 * math.sin(a), 0.06,
               0.05, 0.05, 0.14, 6, 'rubber')
    mb.box(-0.15, -1.32, 1.00, 0.30, 0.05, 0.05, 'corroded')  # cab handle
    mb.strut((-1.42, -0.90, 1.50), (-1.56, -0.90, 1.50), 0.03, 4, 'corroded')
    mb.box(-1.59, -0.90, 1.50, 0.05, 0.18, 0.25, 'rubber')  # mirror
    # HQ2A: cab window frames (front face y=-1.33) + side door + roof rails
    for fx in (-1.42, -0.18):
        mb.box(fx, -1.34, 1.20, 0.06, 0.04, 0.56, 'corroded')
    mb.box(-0.80, -1.34, 1.48, 1.30, 0.04, 0.06, 'corroded')
    mb.box(-0.80, -1.34, 0.92, 1.30, 0.04, 0.06, 'corroded')
    mb.box(-1.43, -0.60, 1.00, 0.04, 0.90, 1.10, 'rubber')  # door outline
    mb.handle(-1.46, -0.60, 1.00, 0.30, 'corroded')
    mb.strut((-1.30, -1.10, 1.68), (-1.30, -0.10, 1.68), 0.03, 4, 'corroded')
    mb.strut((-0.30, -1.10, 1.68), (-0.30, -0.10, 1.68), 0.03, 4, 'corroded')
    # HQ2A: hydraulic hoses along the A-frame mast
    mb.strut((0.18, 0.95, 0.50), (0.18, 0.25, 5.45), 0.025, 4, 'rubber')
    mb.strut((-0.18, 0.95, 0.50), (-0.18, 0.25, 5.45), 0.025, 4, 'rubber')
    mb.cyl(-0.80, -0.60, 1.71, 0.09, 0.09, 0.12, 8, 'signal')  # beacon
    mb.box(-0.80, -1.36, 1.60, 0.20, 0.12, 0.15, 'rubber')  # floodlight
    mb.box(-0.80, -1.43, 1.60, 0.16, 0.02, 0.11, 'lens')
    mb.box(-0.80, -1.32, 1.05, 0.04, 0.02, 0.30, 'rubber')  # wipers
    mb.box(-0.50, -1.32, 1.05, 0.04, 0.02, 0.30, 'rubber')
    mb.grill(-0.32, 0.80, 0.90, 1.20, 0.60, 8, 'rubber', facing='x')
    mb.box(0.50, 0.80, 1.37, 1.40, 0.06, 0.03, 'rubber')  # panel lines
    mb.box(0.50, 0.80, 1.37, 0.06, 1.60, 0.03, 'rubber')
    mb.cyl(0.90, 1.30, 1.60, 0.10, 0.10, 0.45, 8, 'rubber')  # exhaust
    mb.box(0.90, 1.30, 1.86, 0.22, 0.22, 0.06, 'corroded')
    mb.box(-0.20, 1.50, 1.50, 0.30, 0.30, 0.40, 'shell_dark')  # vent
    mb.box(1.32, 0.80, 0.85, 0.05, 1.00, 0.60, 'team')  # Team panel
    mb.cyl_axis((0.0, 0.70, 1.90), (1, 0, 0), 0.32, 0.50, 10, 'rubber')
    mb.cyl_axis((-0.28, 0.70, 1.90), (1, 0, 0), 0.45, 0.06, 10, 'corroded')
    mb.cyl_axis((0.28, 0.70, 1.90), (1, 0, 0), 0.45, 0.06, 10, 'corroded')
    mb.strut((0.0, 0.90, 0.60), (0.0, -0.60, 3.20), 0.09, 8, 'corroded')
    mb.strut((0.0, -0.60, 3.20), (0.0, -1.20, 4.00), 0.06, 8, 'corroded')
    mb.cyl(0.0, -0.60, 3.20, 0.12, 0.12, 0.20, 8, 'rubber')  # hyd joint
    for sx in (-1, 1):  # A-frame mast
        mb.strut((sx * 0.80, 1.00, 0.30), (sx * 0.20, 0.20, 5.60),
                 0.12, 8, 'corroded')
    mb.strut((-0.55, 0.72, 2.60), (0.55, 0.72, 2.60), 0.07, 6, 'corroded')
    mb.strut((-0.38, 0.50, 4.10), (0.38, 0.50, 4.10), 0.07, 6, 'corroded')
    mb.strut((-0.68, 0.86, 1.40), (0.68, 0.86, 1.40), 0.07, 6, 'corroded')
    mb.box(0.0, 0.20, 5.62, 0.55, 0.30, 0.16, 'signal')  # mast top
    mb.cyl_axis((0.0, 0.20, 5.55), (1, 0, 0), 0.14, 0.40, 8, 'rubber')
    mb.strut((0.0, 0.50, 4.50), (0.0, 1.60, 3.40), 0.08, 6, 'corroded')
    mb.strut((0.0, 0.50, 4.30), (0.0, 1.60, 3.55), 0.06, 6, 'corroded')
    mb.strut((0.0, 1.05, 3.95), (0.0, 1.60, 3.40), 0.05, 4, 'corroded')
    # HQ2A fix: counter block hangs from the mast braces — was 0.105
    # below them; taller block (top 3.55) swallows both brace ends
    mb.box(0.0, 1.70, 3.15, 0.40, 0.40, 0.80, 'corroded')  # counter block
    mb.cyl_axis((0.0, 0.0, 4.60), (1, 0, 0), 0.12, 1.00, 8, 'rubber')
    for sx in (-1, 1):
        mb.box(sx * 0.45, 0.0, 4.60, 0.06, 0.50, 0.60, 'corroded')
    # jib: triangular truss, root (0,0,4.60) -> tip (0,-3.40,2.60)
    mb.strut((0.0, 0.0, 4.75), (0.0, -3.40, 2.85), 0.09, 8, 'corroded')
    for sx in (-1, 1):
        mb.strut((sx * 0.35, 0.0, 4.45), (sx * 0.35, -3.40, 2.45),
                 0.09, 8, 'corroded')
    ndiag = 12
    for i in range(1, ndiag + 1):
        t = i / (ndiag + 1)
        y = -3.40 * t
        zt = 4.75 + (2.85 - 4.75) * t
        zb = 4.45 + (2.45 - 4.45) * t
        for sx in (-1, 1):
            mb.strut((0.0, y, zt), (sx * 0.35, y, zb), 0.05, 4, 'corroded')
        if i % 2 == 0:
            mb.strut((-0.35, y, zb), (0.35, y, zb), 0.04, 4, 'corroded')
    mb.box_rot((0.0, -1.70, 3.60), (0.70, 3.90, 0.05), (0.53, 0, 0),
               'shell_dark')  # walkway
    for py in (-0.6, -1.7, -2.8):  # walkway railing posts on the slope
        pz = 3.60 + 0.588 * (py + 1.70) + 0.25
        mb.box(0.35, py, pz, 0.04, 0.04, 0.50, 'signal')
        mb.box(-0.35, py, pz, 0.04, 0.04, 0.50, 'signal')
    mb.strut((0.0, 0.70, 2.10), (0.0, -3.40, 2.70), 0.02, 4, 'rubber')
    mb.strut((0.15, 0.70, 2.10), (0.15, -3.40, 2.70), 0.02, 4, 'rubber')
    mb.box(0.0, -3.40, 2.55, 0.30, 0.24, 0.30, 'rubber')  # tip block
    mb.box(0.0, -3.40, 2.55, 0.34, 0.28, 0.06, 'signal')
    mb.strut((0.0, -3.40, 2.40), (0.0, -3.40, 1.85), 0.035, 6, 'rubber')
    mb.box(0.0, -3.40, 1.70, 0.30, 0.20, 0.32, 'signal')  # hook block
    mb.cyl_axis((0.0, -3.40, 1.70), (0, 1, 0), 0.12, 0.22, 8, 'rubber')
    # HQ2A: hook-block side plates + safety latch + jib tip light
    for sx in (-1, 1):
        mb.box(sx * 0.17, -3.40, 1.70, 0.04, 0.22, 0.34, 'corroded')
    mb.box_rot((0.0, -3.40, 1.48), (0.08, 0.08, 0.30), (0.5, 0, 0),
               'corroded')  # hook tip
    mb.box_rot((0.0, -3.40, 1.32), (0.08, 0.08, 0.18), (-0.4, 0, 0),
               'corroded')
    mb.box(0.06, -3.40, 1.42, 0.03, 0.05, 0.14, 'signal')  # latch
    mb.box(0.0, -3.40, 2.95, 0.10, 0.10, 0.06, 'lens')  # tip light
    turnFit, n = mb.build('turnFit', proc)
    t = J.finish(turnFit, bevel_width=0.015, bevel_segments=2)
    print('GROUP turnFit base=%d finished=%d' % (n, t))
    turn = J.join_objects([turnHard, turnFit], 'Turn')
    turn.location = TURN_ORIGIN
    objs.append(turn)

    dock_world = (HOOK_LOCAL[0], TURN_ORIGIN[1] + HOOK_LOCAL[1],
                  TURN_ORIGIN[2] + HOOK_LOCAL[2])
    dock = J.add_empty('Dock', dock_world)
    objs.append(dock)
    # HQ2A: collection + rig stamps. Dock is NOT parented to Turn in the
    # file (keeps LOD1 decimation safe); at runtime Dock follows Turn yaw:
    # Dock_world = Turn_pivot + R_y(yaw) * HOOK_LOCAL.
    J.organize_asset(ID, objs, {
        'Turn': {'rig_pivot_blender': list(TURN_ORIGIN),
                 'rig_pivot_unity': [0.0, 1.1, -0.2],
                 'rig_axis_unity': 'Y', 'rig_range_deg': 360.0,
                 'rig_dock_local': list(HOOK_LOCAL),
                 'rig_jib_fixed_deg': 30.0},
        'Body': {'hq_pass': '2A'}})
    sockets = {'Dock': dock_world, 'Turn_axis': TURN_ORIGIN}
    return objs, sockets, proc


def finish_and_bake(objs, proc):
    body, turn = objs[0], objs[1]
    J.smart_uv(body)
    J.smart_uv(turn)
    tex_body = J.bake_object(body, TEXTURES, ID + '_Body', 2048, samples=16)
    tex_turn = J.bake_object(turn, TEXTURES, ID + '_Turn', 2048, samples=16)
    pbr_body = J.make_pbr_material('PBR_' + ID + '_Body', tex_body)
    pbr_turn = J.make_pbr_material('PBR_' + ID + '_Turn', tex_turn)
    J.finalize_materials(body, pbr_body, proc)
    J.finalize_materials(turn, pbr_turn, proc)
    body.data.calc_loop_triangles()
    turn.data.calc_loop_triangles()
    return {'Body': len(body.data.loop_triangles),
            'Turn': len(turn.data.loop_triangles),
            'textures': {'Body': tex_body, 'Turn': tex_turn}}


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
    tris0 = res['Body'] + res['Turn']
    print('LOD0 tris=%d dims=%s z=[%.2f, %.2f]' % (tris0, dims, mn[2], mx[2]))
    blend = os.path.join(HERE, ID + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    fbx0 = os.path.join(EXPORT, ID + '.fbx')
    J.export_fbx(fbx0, objs)
    views = J.eevee_views(PREVIEW, objs, ID, ground_z=0.0)

    bpy.ops.object.select_all(action='DESELECT')
    lod1_objs = lod1_from(objs, ratio=0.22)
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
        'materials': ['PBR_' + ID + '_Body', 'PBR_' + ID + '_Turn', 'Team'],
        'textures': res['textures'],
        'parts': ['Body', 'Turn', 'Dock'],
        'hq_pass': '2A',
        'rig': {'moving_parts': [
            {'part': 'Turn', 'pivot_blender': list(TURN_ORIGIN),
             'pivot_unity': [0.0, 1.1, -0.2], 'axis_unity': 'Y',
             'range_deg': 360.0, 'jib_fixed_deg': 30.0,
             'dock_local_turn': list(HOOK_LOCAL),
             'note': 'Dock empty is stored at neutral pose; at runtime '
                     'Dock = pivot + R_y(yaw) * dock_local_turn'}],
                'note': 'Body is static; Turn rotates about Unity +Y'},
        'preview_views': views,
        'tool': 'Blender 4.2.16 LTS (headless, bpy) + Cycles bake + Eevee',
    }
    with open(os.path.join(ROOT, 'spec.json'), 'w') as f:
        json.dump(spec, f, indent=2)
    print('SPEC written')


main()
