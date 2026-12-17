"""SEA_Palm_A v2 — wind-blown fan palm, high-quality rebuild.
Blender 4.2.16 headless. Origin: trunk base (ground centre). Three thick
fronds (parametric grids: fan profile + pleat + droop + wind lean toward +X),
flat fruit under the crown, Team band on the trunk. No moving parts/sockets.
PBR textures baked. Target ~10x the old 1050-tri budget (~10-11k tris).
Groups: trunk (loft_z, subdiv 2) / fronds (grids, subdiv 1) /
fit (bevel), joined into one Body mesh.
Usage: blender -b --factory-startup -noaudio --python build_SEA_Palm_A.py
"""
import bpy
import os
import sys
import json
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jd2_lib as J

ID = 'SEA_Palm_A'
TARGET = (3.60, 3.40, 4.40)
TRI_TARGET = 10500
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXPORT = os.path.join(ROOT, 'export')
TEXTURES = os.path.join(EXPORT, 'textures')
PREVIEW = os.path.join(ROOT, 'preview')
for d in (EXPORT, TEXTURES, PREVIEW):
    os.makedirs(d, exist_ok=True)

CROWN = (0.55, 0.0, 3.30)
FROND_LEN = 1.98
WIND = 0.35


def frond_pos(azimuth_deg, length_scale=1.0):
    a = math.radians(azimuth_deg)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    L = FROND_LEN * length_scale

    def pos(u, v):
        along = v * L
        w = 0.06 + 1.12 * math.sin(math.pi * min(v * 1.12, 1.0)) ** 0.7
        across = (u - 0.5) * w
        z = 1.50 * math.sin(v * math.pi * 0.72) - 1.00 * v * v
        z += 0.10 * abs(u - 0.5) * 2.0 * (0.3 + 0.7 * v)
        x = CROWN[0] + dx * along + px * across + WIND * v * v
        y = CROWN[1] + dy * along + py * across
        return (x, y, CROWN[2] + z)

    return pos


def frond_mat(u, v):
    return 'signal' if v < 0.75 else 'shell_dark'


def build():
    J.new_scene()
    proc = J.make_proc_materials()
    groups = []

    # ---------- trunk group (leaning loft, subdiv 2) ----------
    mb = J.MB()
    trunk_secs = []
    prof = [(0.00, 0.35, 0.00), (0.30, 0.26, 0.05), (0.70, 0.24, 0.10),
            (1.10, 0.22, 0.16), (1.50, 0.20, 0.22), (1.90, 0.18, 0.28),
            (2.30, 0.17, 0.35), (2.70, 0.15, 0.42), (3.00, 0.14, 0.49),
            (3.30, 0.13, 0.55)]
    for (z, r, cx) in prof:
        pts = []
        for k in range(16):
            a = 2 * math.pi * k / 16
            pts.append((cx + r * math.cos(a), r * math.sin(a)))
        trunk_secs.append((z, pts))
    mb.loft_z(trunk_secs, lambda z, x, s: 'shell_dark',
              cap_start='shell_dark', cap_end='shell_dark')
    trunk_obj, n = mb.build('trunk', proc)
    t = J.finish(trunk_obj, subdiv=1)
    print('GROUP trunk base=%d finished=%d' % (n, t))
    groups.append(trunk_obj)

    # ---------- fronds group (grids, subdiv 1) ----------
    mb = J.MB()
    for az in (20.0, 140.0, 260.0):
        mb.grid(8, 11, frond_pos(az), frond_mat, thick=0.02)
    for az in (80.0, 320.0):
        mb.grid(5, 7, frond_pos(az, 0.45), frond_mat, thick=0.02)
    frond_obj, n = mb.build('fronds', proc)
    t = J.finish(frond_obj, subdiv=1)
    print('GROUP fronds base=%d finished=%d' % (n, t))
    groups.append(frond_obj)

    # ---------- fit group (rings, fruit, midribs, rocks, mound; bevel) ----------
    mb = J.MB()
    for (z, r, cx) in [(0.55, 0.255, 0.075), (1.10, 0.225, 0.16),
                       (1.65, 0.205, 0.245), (2.20, 0.185, 0.325),
                       (2.75, 0.165, 0.43)]:
        mb.cyl(cx, 0, z, r, r, 0.07, 12, 'rubber')  # trunk ring bands
    mb.cyl(0.175, 0, 1.20, 0.23, 0.23, 0.30, 12, 'team')  # Team band
    for az in (20.0, 140.0, 260.0):  # midribs under each frond
        a = math.radians(az)
        dx, dy = math.cos(a), math.sin(a)
        prev = None
        for v in (0.0, 0.33, 0.66, 1.0):
            along = v * FROND_LEN
            z = 1.50 * math.sin(v * math.pi * 0.72) - 1.00 * v * v - 0.03
            p = (CROWN[0] + dx * along + WIND * v * v,
                 CROWN[1] + dy * along, CROWN[2] + z)
            if prev is not None:
                mb.strut(prev, p, 0.03, 6, 'shell_dark')
            prev = p
    for (fx, fy, fz) in ((0.62, 0.16, 3.12), (0.66, -0.14, 3.10),
                         (0.48, 0.02, 3.14), (0.58, -0.02, 3.06),
                         (0.70, 0.08, 3.08)):
        mb.cyl(fx, fy, fz, 0.13, 0.13, 0.06, 12, 'collect')  # fruit
        mb.strut((0.55, 0, 3.28), (fx, fy, fz + 0.03), 0.025, 6, 'rubber')
    mb.cyl(0, 0, 0.17, 0.55, 0.95, 0.30, 16, 'corroded')  # ground mound
    mb.box(0.32, 0.25, 0.12, 0.30, 0.24, 0.20, 'shell_dark')  # rocks
    mb.box(-0.28, -0.20, 0.10, 0.26, 0.22, 0.16, 'shell_dark')
    mb.box(0.10, -0.38, 0.09, 0.22, 0.18, 0.14, 'corroded')
    mb.box(0.85, -0.30, 0.08, 0.24, 0.20, 0.12, 'shell_dark')
    fit_obj, n = mb.build('fit', proc)
    t = J.finish(fit_obj, bevel_width=0.02, bevel_segments=2)
    print('GROUP fit base=%d finished=%d' % (n, t))
    groups.append(fit_obj)

    body = J.join_objects(groups, 'Body')
    objs = [body]
    return objs, {}, proc


def finish_and_bake(objs, proc):
    body = objs[0]
    J.smart_uv(body)
    tex_body = J.bake_object(body, TEXTURES, ID + '_Body', 2048, samples=16)
    pbr_body = J.make_pbr_material('PBR_' + ID + '_Body', tex_body)
    J.finalize_materials(body, pbr_body, proc)
    body.data.calc_loop_triangles()
    return {'Body': len(body.data.loop_triangles),
            'textures': {'Body': tex_body}}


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
    tris0 = res['Body']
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
        'sockets_unity': {},
        'materials': ['PBR_' + ID + '_Body', 'Team'],
        'textures': res['textures'],
        'parts': ['Body'],
        'preview_views': views,
        'tool': 'Blender 4.2.16 LTS (headless, bpy) + Cycles bake + Eevee',
    }
    with open(os.path.join(ROOT, 'spec.json'), 'w') as f:
        json.dump(spec, f, indent=2)
    print('SPEC written')


main()
