"""SEA_Palm_A v2 — wind-blown fan palm, high-quality rebuild.
Blender 4.2.16 headless. Origin: trunk base (ground centre). Three thick
fronds (parametric grids: fan profile + pleat + droop + wind lean toward +X),
flat fruit under the crown, Team band on the trunk. No moving parts/sockets.
PBR textures baked. Target ~10x the old 1050-tri budget (~10-11k tris).
Groups: trunk (loft_z, subdiv 2) / fronds (grids, subdiv 1) /
fit (bevel), joined into one Body mesh.
HQ2A pass (2026-12-17): 6 wide fronds (was 3 narrow) in deep-green 'leaf'
with yellow-green 'leaf_tip' new growth (was pale lime 'signal'), rounder
tips, thicker bark-coloured midribs, warm 'bark' trunk (was grey-white),
bigger fruit cluster, grass tufts + rocks at the mound. No moving parts.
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
# HQ2A: fronds shortened 1.98 -> 1.78 so the wider 6-frond crown still
# fits the +/-5% size box (first HQ2A build ran 14% over on Y)
FROND_LEN = 1.78
WIND = 0.35


def frond_pos(azimuth_deg, length_scale=1.0, peak=1.50, droop=1.00):
    a = math.radians(azimuth_deg)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    L = FROND_LEN * length_scale

    def pos(u, v):
        along = v * L
        # HQ2A fix: narrower fan (was 1.45 — the 6 fronds merged into one
        # solid umbrella, and Y ran 7% over the v2 box); rounder tip
        w = 0.08 + 1.15 * math.sin(math.pi * min(v * 1.12, 1.0)) ** 0.6
        across = (u - 0.5) * w
        # HQ2A fix: per-frond arch — alternating high/low layers so the
        # fronds read as separate leaves, not one flat canopy
        z = peak * math.sin(v * math.pi * 0.72) - droop * v * v
        z += 0.06 * abs(u - 0.5) * 2.0 * (0.3 + 0.7 * v)
        x = CROWN[0] + dx * along + px * across + WIND * v * v
        y = CROWN[1] + dy * along + py * across
        return (x, y, CROWN[2] + z)

    return pos


def frond_mat(u, v):
    # HQ2A: deep green + yellow-green tip (was pale lime 'signal' / grey tip)
    return 'leaf' if v < 0.78 else 'leaf_tip'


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
    mb.loft_z(trunk_secs, lambda z, x, s: 'bark',
              cap_start='bark', cap_end='bark')
    trunk_obj, n = mb.build('trunk', proc)
    t = J.finish(trunk_obj, subdiv=1)
    print('GROUP trunk base=%d finished=%d' % (n, t))
    groups.append(trunk_obj)

    # ---------- fronds group (grids, subdiv 1) ----------
    mb = J.MB()
    # HQ2A: 6 fronds (was 3) + 2 small under-fronds, alternating high/low
    # arch so the crown reads as separate leaves (was one flat umbrella)
    for i, az in enumerate((10.0, 70.0, 130.0, 200.0, 265.0, 330.0)):
        peak, droop, ls = (1.50, 1.00, 1.0) if i % 2 == 0 else (1.18, 1.35, 0.95)
        mb.grid(8, 11, frond_pos(az, ls, peak, droop), frond_mat, thick=0.02)
    for az in (175.0, 300.0):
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
    for i, az in enumerate((10.0, 70.0, 130.0, 200.0, 265.0, 330.0)):
        # midribs under each frond — follow that frond's own arch
        # (HQ2A fix: the inline formula tracked only the high arch, so
        # midribs poked above the low fronds)
        peak, droop, ls = (1.50, 1.00, 1.0) if i % 2 == 0 else (1.18, 1.35, 0.95)
        fp = frond_pos(az, ls, peak, droop)
        prev = None
        for v in (0.0, 0.33, 0.66, 1.0):
            x, y, z = fp(0.5, v)
            p = (x, y, z - 0.03)
            if prev is not None:
                mb.strut(prev, p, 0.035, 6, 'bark')
            prev = p
    # HQ2A: bigger fruit cluster (7) + flower buds on stalks
    for (fx, fy, fz) in ((0.62, 0.16, 3.12), (0.66, -0.14, 3.10),
                         (0.48, 0.02, 3.14), (0.58, -0.02, 3.06),
                         (0.70, 0.08, 3.08), (0.44, -0.18, 3.09),
                         (0.74, -0.06, 3.13)):
        mb.cyl(fx, fy, fz, 0.15, 0.15, 0.07, 12, 'collect')  # fruit
        mb.strut((0.55, 0, 3.28), (fx, fy, fz + 0.03), 0.025, 6, 'rubber')
    for (bx, by, bz) in ((0.80, 0.22, 3.18), (0.40, -0.24, 3.16)):
        mb.strut((0.55, 0, 3.28), (bx, by, bz), 0.02, 6, 'rubber')
        mb.cyl(bx, by, bz, 0.07, 0.07, 0.05, 8, 'leaf_tip')  # buds
    mb.cyl(0, 0, 0.17, 0.55, 0.95, 0.30, 16, 'corroded')  # ground mound
    mb.box(0.32, 0.25, 0.12, 0.30, 0.24, 0.20, 'shell_dark')  # rocks
    mb.box(-0.28, -0.20, 0.10, 0.26, 0.22, 0.16, 'shell_dark')
    mb.box(0.10, -0.38, 0.09, 0.22, 0.18, 0.14, 'corroded')
    mb.box(0.85, -0.30, 0.08, 0.24, 0.20, 0.12, 'shell_dark')
    # HQ2A: grass tufts around the mound + 2 more rocks
    # (cz raised: the tilted boxes + 0.02 bevel dipped to z=-0.03)
    for (gx, gy, tilt, cz) in ((-0.55, 0.35, 0.3, 0.26), (0.60, 0.42, -0.25, 0.26),
                               (-0.15, 0.62, 0.15, 0.26), (0.95, 0.10, -0.4, 0.18),
                               (-0.70, -0.25, 0.35, 0.26), (0.30, -0.62, -0.2, 0.26)):
        mb.box_rot((gx, gy, cz), (0.05, 0.34, 0.14), (tilt, 0, 0.3), 'leaf')
        mb.box_rot((gx + 0.08, gy, cz - 0.02), (0.05, 0.30, 0.12),
                   (-tilt, 0, -0.3), 'leaf_tip')
    mb.box(-0.62, 0.05, 0.10, 0.24, 0.20, 0.14, 'corroded')
    mb.box(0.55, -0.55, 0.09, 0.20, 0.18, 0.12, 'shell_dark')
    fit_obj, n = mb.build('fit', proc)
    t = J.finish(fit_obj, bevel_width=0.02, bevel_segments=2)
    print('GROUP fit base=%d finished=%d' % (n, t))
    groups.append(fit_obj)

    body = J.join_objects(groups, 'Body')
    objs = [body]
    # HQ2A: collection + rig stamps (static asset: no moving parts/sockets)
    J.organize_asset(ID, objs, {'Body': {'hq_pass': '2A',
                                         'rig': 'static: no moving parts'}})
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
        'hq_pass': '2A',
        'rig': {'moving_parts': [],
                'note': 'static: no moving parts or sockets; origin = trunk base'},
        'preview_views': views,
        'tool': 'Blender 4.2.16 LTS (headless, bpy) + Cycles bake + Eevee',
    }
    with open(os.path.join(ROOT, 'spec.json'), 'w') as f:
        json.dump(spec, f, indent=2)
    print('SPEC written')


main()
