"""OBJ_Exit_A v2 HQ rebuild — escape-dock footplate ornament.

Body (base slab + 3 horseshoe rings + crown tubes + joints + ribs +
bolts + gussets) and Rotor (disc + 3 tapered blades + hub + dome) are
SEPARATE meshes; Signal is an Empty. Rigging-friendly: named collection
OBJ_Exit_A, mesh datablocks named after their objects, no junk objects.

Rotor disc floats 3mm above the base top (bearing gap) so the 360-degree
spin has zero BVH overlap with the Body. Ring gaps: all 60 deg wide,
centered 150 / 30 / 270 deg (front). Inner clear diameter 1.92 m.
"""
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jd_hq import *  # noqa

ASSET = "OBJ_Exit_A"
BASE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(BASE)  # IncomingArt/OBJ_Exit_A
ROTOR_ORIGIN = (0, 0, 0.155)
SIGNAL_POS = (0, 0, 0.48)

# bake-material slot order
IDX = {"Shell": 0, "Metal": 1, "Rubber": 2, "Signal": 3, "Team": 4}

# ring specs: (r_in, r_out, z_top, a0_deg, a1_deg, seg)
RINGS = [
    (0.96, 1.11, 0.30, 180, 480, 96),
    (1.15, 1.27, 0.40, 60, 360, 96),
    (1.31, 1.40, 0.48, 300, 600, 120),
]


def torus_arc(name, R, r, z, a0_deg, a1_deg, major_seg=40, minor_seg=6):
    """Tube of minor radius r swept along a circular arc (major radius R)
    at height z, angles deg from +X, CCW in XY. Ends capped."""
    verts, faces = [], []
    for i in range(major_seg + 1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * i / major_seg)
        ca, sa = math.cos(a), math.sin(a)
        for j in range(minor_seg):
            t = 2 * math.pi * j / minor_seg
            rr = r * math.cos(t)
            zz = r * math.sin(t)
            verts.append((R * ca + rr * ca, R * sa + rr * sa, z + zz))
    for i in range(major_seg):
        for j in range(minor_seg):
            j1 = (j + 1) % minor_seg
            a0 = i * minor_seg + j
            a1 = i * minor_seg + j1
            b0 = (i + 1) * minor_seg + j
            b1 = (i + 1) * minor_seg + j1
            faces.append((a0, b0, b1, a1))
    # end caps (fan around the tube centre at each end)
    for i, a_deg in ((0, a0_deg), (major_seg, a1_deg)):
        a = math.radians(a_deg)
        ca, sa = math.cos(a), math.sin(a)
        ci = len(verts)
        verts.append((R * ca, R * sa, z))
        base = i * minor_seg
        for j in range(minor_seg):
            j1 = (j + 1) % minor_seg
            if i == 0:
                faces.append((ci, base + j1, base + j))
            else:
                faces.append((ci, base + j, base + j1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    recalc_normals(obj)
    return obj


def base_mat_fn(c, n):
    if n.z > 0.5:
        return IDX["Shell"]
    if n.z < -0.5:
        return IDX["Rubber"]
    return IDX["Metal"]


def make_ring_mat_fn(is_team):
    def fn(c, n):
        if n.z > 0.5:
            return IDX["Team"] if is_team else IDX["Shell"]
        if n.z < -0.5:
            return IDX["Rubber"]
        return IDX["Team"] if is_team else IDX["Metal"]
    return fn


def build_body(bake_mats):
    parts = []
    # base slab: bevel + subsurf 1 (smooth rounded slab)
    base = box_mesh("Body", (0, 0, 0.06), (2.80, 2.80, 0.12))
    add_bevel(base, 0.04, 3)
    add_subsurf(base, 1)
    bake_modifiers(base)
    assign_materials(base, bake_mats, base_mat_fn)

    # horseshoe rings: high segment count + bevel (no subsurf: flat tops
    # must stay flat), embedded 0.005 into the base top
    for k, (r_in, r_out, z_top, a0, a1, seg) in enumerate(RINGS):
        ring = annular_sector("Ring%d" % (k + 1), r_in, r_out, 0.115, z_top,
                              a0, a1, seg)
        add_bevel(ring, 0.02, 2)
        bake_modifiers(ring)
        assign_materials(ring, bake_mats, make_ring_mat_fn(k == 2))
        parts.append(ring)
        # crown tube on the ring top centreline (proud 0.016)
        r_mid = (r_in + r_out) / 2
        crown = torus_arc("Crown%d" % (k + 1), r_mid, 0.016, z_top, a0, a1,
                          major_seg=40, minor_seg=6)
        paint(crown, bake_mats, IDX["Team"] if k == 2 else IDX["Metal"])
        parts.append(crown)

    # radial joint strips on the ring tops (dark seam lines)
    for (r_mid, length, top, ang) in (
            (1.035, 0.17, 0.30, 240), (1.035, 0.17, 0.30, 60),
            (1.21, 0.14, 0.40, 150), (1.21, 0.14, 0.40, 330),
            (1.355, 0.11, 0.48, 60), (1.355, 0.11, 0.48, 180)):
        a = math.radians(ang)
        j = oriented_box("Joint", (r_mid * math.cos(a), r_mid * math.sin(a),
                                   top + 0.004), (length, 0.04, 0.012), ang)
        add_bevel(j, 0.002, 1)
        bake_modifiers(j)
        paint(j, bake_mats, IDX["Rubber"])
        parts.append(j)

    # skirt ribs on the base sides (4) + diagonal corner ribs (4)
    for (x, y, dx, dy) in ((1.405, 0, 0.025, 0.08), (-1.405, 0, 0.025, 0.08),
                           (0, 1.405, 0.08, 0.025), (0, -1.405, 0.08, 0.025)):
        rib = box_mesh("Rib", (x, y, 0.06), (dx, dy, 0.11))
        add_bevel(rib, 0.005, 1)
        bake_modifiers(rib)
        paint(rib, bake_mats, IDX["Metal"])
        parts.append(rib)
    for sx in (-1, 1):
        for sy in (-1, 1):
            rib = oriented_box("RibCorner", (sx * 1.395, sy * 1.395, 0.06),
                               (0.025, 0.08, 0.11), 45 if sx * sy > 0 else -45)
            add_bevel(rib, 0.005, 1)
            bake_modifiers(rib)
            paint(rib, bake_mats, IDX["Metal"])
            parts.append(rib)

    # hex corner bolts + washers on the base top
    for sx in (-1, 1):
        for sy in (-1, 1):
            w = add_cylinder("Washer", (sx * 1.25, sy * 1.25, 0.122),
                             0.055, 0.006, 12, axis='Z')
            paint(w, bake_mats, IDX["Metal"])
            parts.append(w)
            b = add_cylinder("Bolt", (sx * 1.25, sy * 1.25, 0.1225),
                             0.04, 0.015, 6, axis='Z')
            paint(b, bake_mats, IDX["Rubber"])
            parts.append(b)

    # gussets: vertical brackets from ring1 outer wall down to the base
    for ang in (210, 250, 290, 330, 10, 50):
        a = math.radians(ang)
        g = oriented_box("Gusset", (1.10 * math.cos(a), 1.10 * math.sin(a),
                                    0.1775), (0.06, 0.03, 0.125), ang)
        add_bevel(g, 0.004, 1)
        bake_modifiers(g)
        paint(g, bake_mats, IDX["Metal"])
        parts.append(g)

    join_objects(base, parts)
    return base


def disc_mat_fn(c, n):
    if n.z < -0.5:
        return IDX["Rubber"]
    return IDX["Metal"]


def hub_mat_fn(c, n):
    if n.z > 0.5:
        return IDX["Signal"]
    return IDX["Rubber"]


def build_rotor(bake_mats):
    # disc: floats 3mm above the base top (bearing gap, zero spin overlap)
    disc = add_cylinder("Rotor", (0, 0, 0.163), 0.88, 0.08, 64, axis='Z')
    add_bevel(disc, 0.012, 2)
    bake_modifiers(disc)
    assign_materials(disc, bake_mats, disc_mat_fn)

    # tapered blades: wide at the hub, narrow at the tip
    blade0 = box_mesh("Blade", (0.45, 0, 0.228), (0.70, 0.14, 0.06))
    for v in blade0.data.vertices:
        if v.co.x > 0.45:
            t = (v.co.x - 0.45) / 0.35
            v.co.y *= (1 - 0.35 * t)
            v.co.z = 0.228 + (v.co.z - 0.228) * (1 - 0.25 * t)
    add_bevel(blade0, 0.015, 2)
    bake_modifiers(blade0)
    paint(blade0, bake_mats, IDX["Signal"])
    blades = [blade0]
    for deg in (120, 240):
        dup = blade0.copy()
        dup.data = blade0.data.copy()
        bpy.context.collection.objects.link(dup)
        dup.rotation_euler = (0, 0, math.radians(deg))
        blades.append(dup)

    hub = add_cylinder("Hub", (0, 0, 0.2405), 0.12, 0.08, 24, axis='Z')
    add_bevel(hub, 0.01, 2)
    bake_modifiers(hub)
    assign_materials(hub, bake_mats, hub_mat_fn)

    dome = add_cone("Dome", (0, 0, 0.303), 0.08, 0.0, 0.06, 24)
    add_bevel(dome, 0.008, 2)
    bake_modifiers(dome)
    paint(dome, bake_mats, IDX["Signal"])

    join_objects(disc, blades + [hub, dome])
    return disc


def build():
    clear_scene()
    bake_mats = [make_bake_material("Shell", MAT_SPECS["Shell"]),
                 make_bake_material("Metal", MAT_SPECS["Metal"]),
                 make_bake_material("Rubber", MAT_SPECS["Rubber"]),
                 make_bake_material("Signal", MAT_SPECS["Signal"]),
                 make_bake_material("Team", MAT_SPECS["Team"])]
    body = build_body(bake_mats)
    rotor = build_rotor(bake_mats)
    signal = add_empty("Signal", SIGNAL_POS)

    smooth_by_angle(body, 40)
    smooth_by_angle(rotor, 40)
    smart_uv(body)
    smart_uv(rotor)
    # Rotor origin -> spin pivot (0, 0, 0.155); mesh verts become pivot-local
    set_origin_to(rotor, ROTOR_ORIGIN)
    print("EXIT ground snap body:", snap_to_ground_z(body))
    return [body, rotor, signal], bake_mats


def main():
    objs, bake_mats = build()
    export_dir = os.path.join(BASE, "export")
    os.makedirs(export_dir, exist_ok=True)
    images = bake_textures(objs, bake_mats, export_dir)
    swap_to_final_materials(objs, bake_mats, images)
    collect_asset(ASSET, objs)
    blend = os.path.join(BASE, "source", ASSET + ".blend")
    fbx = os.path.join(BASE, "export", ASSET + ".fbx")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    print("SAVED", blend)
    export_fbx(fbx, objs)
    report(ASSET, objs)


main()
