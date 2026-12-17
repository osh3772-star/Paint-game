"""SEA_Wreck_A v2 — split bow of a half-submerged research vessel, rebuild.
Blender 4.2.16 headless. Origin: waterline centre. Hull z -0.70 .. ~2.5,
3 deg list to port baked into the geometry (object rotation stays 0).
Dark inner cross-section: inner loft + floor + ribs + dark cut rim.
Long axis is X (6.60): the hull is lofted along Y then rotated -90 deg
about Z into the mesh data (bow points -X). PBR textures baked.
Target ~10x the old 2100-tri budget (~21k tris).
Groups: hull (outer + inner + cut rim, subdiv 2) /
fit (floor, ribs, deck, details, Team plate, bevel), joined into Body.
Usage: blender -b --factory-startup -noaudio --python build_SEA_Wreck_A.py
"""
import bpy
import os
import sys
import json
import math
from mathutils import Vector, Euler, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jd2_lib as J

ID = 'SEA_Wreck_A'
TARGET = (6.60, 3.80, 3.20)
TRI_TARGET = 21000
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXPORT = os.path.join(ROOT, 'export')
TEXTURES = os.path.join(EXPORT, 'textures')
PREVIEW = os.path.join(ROOT, 'preview')
for d in (EXPORT, TEXTURES, PREVIEW):
    os.makedirs(d, exist_ok=True)

KEEL = -0.70
ROLL = math.radians(-3.0)   # list to port, baked into vertices
ROLL_C = (0.0, 0.5)         # (x, z) centre of the roll


def roll_pt(x, z):
    v = Vector((x - ROLL_C[0], 0.0, z - ROLL_C[1]))
    v = Euler((0.0, ROLL, 0.0)).to_matrix() @ v
    return (v.x + ROLL_C[0], v.z + ROLL_C[1])


def ring(hw, deck_z):
    pts = [(0.0, KEEL),
           (hw * 0.55, KEEL + 0.05),
           (hw * 0.95, -0.25),
           (hw * 0.99, 0.0),
           (hw, 0.60),
           (hw * 0.98, 1.40),
           (hw * 0.92, deck_z),
           (0.0, deck_z),
           (-hw * 0.92, deck_z),
           (-hw * 0.98, 1.40),
           (-hw, 0.60),
           (-hw * 0.99, 0.0),
           (-hw * 0.95, -0.25),
           (-hw * 0.55, KEEL + 0.05)]
    return [roll_pt(x, z) for (x, z) in pts]


def inner_ring(hw, deck_z):
    pts = [(0.0, KEEL + 0.15),
           (hw * 0.50, KEEL + 0.18),
           (hw * 0.86, -0.15),
           (hw * 0.90, 0.05),
           (hw * 0.91, 0.60),
           (hw * 0.89, 1.30),
           (hw * 0.84, deck_z - 0.28),
           (0.0, deck_z - 0.28),
           (-hw * 0.84, deck_z - 0.28),
           (-hw * 0.89, 1.30),
           (-hw * 0.91, 0.60),
           (-hw * 0.90, 0.05),
           (-hw * 0.86, -0.15),
           (-hw * 0.50, KEEL + 0.18)]
    return [roll_pt(x, z) for (x, z) in pts]


def hull_color(y, z, span):
    if z < -0.05:
        return 'corroded'
    if 0.85 < z < 1.05:
        return 'signal'
    return 'shell' if span % 2 == 0 else 'shell_dark'


SECS = [(-3.3, 0.06, 2.35), (-2.5, 1.20, 2.30), (-1.8, 1.55, 2.25),
        (-1.0, 1.80, 2.20), (0.2, 1.88, 2.18), (1.8, 1.88, 2.12),
        (3.3, 1.88, 2.10)]


def build():
    J.new_scene()
    proc = J.make_proc_materials()
    groups = []

    # ---------- hull group (outer + inner + cut rim, subdiv 2) ----------
    mb = J.MB()
    mb.loft([(y, ring(hw, dz)) for (y, hw, dz) in SECS], hull_color,
            cap_start='shell', cap_end=None)
    isecs = [(y, inner_ring(hw, dz)) for (y, hw, dz) in SECS]
    mb.loft([(y, r) for (y, r) in isecs if y > -3.2],
            lambda y, z, s: 'rubber', flip=True)
    y = 3.3
    outer = ring(1.88, 2.10)
    inner = inner_ring(1.88, 2.10)
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        a = (outer[i][0], y, outer[i][1])
        b = (outer[j][0], y, outer[j][1])
        c = (inner[j][0], y, inner[j][1])
        d = (inner[i][0], y, inner[i][1])
        mb.quad(a, b, c, d, 'rubber')
    hull_obj, n = mb.build('hull', proc)
    t = J.finish(hull_obj, subdiv=2)
    print('GROUP hull base=%d finished=%d' % (n, t))
    groups.append(hull_obj)

    # ---------- fit group (interior, deck, details, Team plate; bevel) ----------
    mb = J.MB()
    fx, fz = roll_pt(0.0, -0.45)
    mb.box_rot((fx, 0.0, fz), (3.20, 6.0, 0.12), (0.0, ROLL, 0.0), 'rubber')
    for ry in (0.2, 1.0, 1.8, 2.5, 3.0):
        rx, rz = roll_pt(0.0, 0.20)
        mb.box_rot((rx, ry, rz), (3.30, 0.18, 1.10), (0.0, ROLL, 0.0),
                   'corroded')
    for sx in (-1, 1):
        dx, dz = roll_pt(sx * 0.88, 2.18)
        mb.box_rot((dx, -1.60, dz), (1.65, 3.40, 0.12), (0.0, ROLL, 0.0),
                   'shell_dark')
    for tx in (-1.5, -0.9, -0.3, 0.3, 0.9, 1.5):
        dx, dz = roll_pt(tx, 2.22)
        mb.box_rot((dx, 0.15, dz), (0.30, 0.25, 0.30),
                   (0.3, ROLL, 0.4), 'shell_dark')
    mb.strut((0.2, -2.0, 2.15), (0.55, -2.15, 2.40), 0.09, 8, 'corroded')
    mb.box_rot((0.58, -2.16, 2.42), (0.16, 0.16, 0.12), (0.4, 0.3, 0.2),
               'rubber')
    mb.strut((0.58, -2.16, 2.46), (0.75, -2.20, 2.50), 0.02, 4, 'corroded')
    for ry in (-2.5, -1.5, -0.5):
        rx, rz = roll_pt(1.62, 2.30)
        mb.strut((rx, ry, rz), (rx + 0.22, ry, rz + 0.12), 0.04, 4,
                 'corroded')
    rx, rz = roll_pt(1.62, 2.30)
    mb.strut((rx + 0.22, -2.5, rz + 0.12), (rx + 0.22, -0.5, rz + 0.12),
             0.03, 4, 'corroded')
    for (py, phw) in ((-2.0, 1.40), (-0.5, 1.81), (1.0, 1.88),
                      (2.2, 1.88)):
        for sx in (-1, 1):
            px, pz = roll_pt(sx * phw * 0.985, 1.20)
            mb.cyl_axis((px, py, pz), (1, 0, 0), 0.16, 0.06, 6, 'corroded')
            mb.cyl_axis((px + sx * 0.01, py, pz), (1, 0, 0), 0.11, 0.07,
                        6, 'rubber')
    for (px, py, pz) in ((1.86, -0.2, 0.80), (-1.86, -0.2, 0.80),
                         (1.82, 2.0, 1.50), (-1.82, 2.0, 1.50)):
        qx, qz = roll_pt(px, pz)
        mb.box_rot((qx, py, qz), (0.06, 0.70, 0.50), (0.0, ROLL, 0.0),
                   'corroded')
    mb.strut((0.8, 0.5, 0.3), (1.2, 2.5, 0.9), 0.07, 6, 'corroded')
    mb.strut((-1.0, -1.0, 0.5), (-0.6, 1.5, 1.1), 0.06, 6, 'corroded')
    mb.strut((1.2, -2.8, 2.30), (1.5, -2.2, 2.45), 0.05, 6, 'corroded')
    for fx in (-1.0, 0.2, 1.2):
        mb.box_rot((fx, 3.25, 1.60), (0.40, 0.08, 0.70),
                   (0.4, 0.2, 0.6), 'shell_dark')
    mb.box_rot((0.6, 1.5, 0.0), (0.90, 0.90, 0.90), (0.1, 0.2, 0.3),
               'shell_dark')
    mb.box_rot((-0.7, 2.2, -0.1), (0.70, 0.70, 0.70), (0.2, 0.1, 0.4),
               'corroded')
    mb.box_rot((0.2, 0.2, -0.2), (0.80, 0.80, 0.60), (0.0, 0.15, 0.2),
               'shell_dark')
    mb.box_rot((-0.2, 2.8, 0.1), (0.60, 0.60, 0.60), (0.3, 0.0, 0.1),
               'corroded')
    mb.cyl(-0.9, 0.8, -0.1, 0.28, 0.28, 0.60, 8, 'corroded')
    mb.strut((1.5, -0.5, 2.10), (1.2, -0.3, 1.20), 0.02, 4, 'rubber')
    mb.strut((-1.4, 0.8, 2.10), (-1.1, 0.6, 1.30), 0.02, 4, 'rubber')
    mb.box(0.30, -3.10, 1.20, 0.30, 0.10, 0.50, 'corroded')
    mb.strut((0.30, -3.05, 1.20), (0.10, -2.60, 1.60), 0.04, 4, 'corroded')
    for (sx, sy) in ((1, -1.0), (-1, -1.0), (1, 1.5), (-1, 1.5)):
        qx, qz = roll_pt(sx * 1.86, 0.10)
        mb.box_rot((qx, sy, qz), (0.06, 0.30, 0.50), (0.0, ROLL, 0.0),
                   'signal')
    mb.strut((1.58, 2.8, 2.10), (1.8, 3.1, 2.40), 0.06, 6, 'corroded')
    mb.box(-1.20, -2.60, 2.33, 0.20, 0.20, 0.18, 'rubber')
    mb.cyl_axis((-0.50, -2.60, 2.35), (1, 0, 0), 0.12, 0.50, 8, 'corroded')
    mb.cyl(-0.90, -2.20, 2.34, 0.16, 0.16, 0.20, 8, 'corroded')
    mb.torus_arc(1.00, -2.40, 2.30, 0.25, 0.06, 360, 10, 5, 'rubber')
    mb.torus_arc(-0.20, -2.90, 2.30, 0.20, 0.05, 360, 8, 5, 'rubber')
    mb.box(-0.90, -1.80, 2.30, 1.20, 1.00, 0.15, 'shell_dark')
    tx, tz = roll_pt(0.90, 2.26)
    mb.box_rot((tx, -1.60, tz), (0.80, 1.20, 0.04), (0.0, ROLL, 0.0),
               'team')
    fit_obj, n = mb.build('fit', proc)
    t = J.finish(fit_obj, bevel_width=0.02, bevel_segments=2)
    print('GROUP fit base=%d finished=%d' % (n, t))
    groups.append(fit_obj)

    body = J.join_objects(groups, 'Body')
    # bake a -90 deg Z rotation into the mesh data (object rotation stays 0);
    # the bow then points -X and the baked 3 deg list stays a list.
    body.data.transform(Matrix.Rotation(math.radians(-90), 4, 'Z'))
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
    views = J.eevee_views(PREVIEW, objs, ID, ground_z=-0.70)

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
