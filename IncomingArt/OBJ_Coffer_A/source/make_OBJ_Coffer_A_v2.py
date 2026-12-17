"""OBJ_Coffer_A v2 — diver's sealed storage box, HQ rebuild.
1.16 x 0.82 x 0.90 m. Real interior cavity with liner, rubber seal,
gasketed lid. PBR metal + rubber + shell + signal, bevel + subsurf,
smooth shading, baked textures.
Parts: Body (shell + rim + cavity + guards + grille + latches + hinges +
handles + feet + drain), Lid (hinge origin at rear-top (0, 0.40, 0.90),
X-axis hinge, opens -105 deg about X; liner + gasket on the underside,
signal stripe, strap, valve, catches), Dock (Empty, interior center
(0,0,0.31), forward Unity +Z). Contents empty.
All-new geometry, no extracted files.
Run: ~/blender/blender -b --python make_OBJ_Coffer_A_v2.py
"""
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jd_hq import *  # noqa

ASSET = "OBJ_Coffer_A"
BASE = os.path.expanduser("~/jellydrift/IncomingArt/%s" % ASSET)
HINGE = (0.0, 0.40, 0.90)


def rect_ring(name, ow, od, iw, id_, z0, z1, corner_r, corner_seg=6):
    """Flat rounded-rectangle ring (gasket/seal), closed solid."""
    def outline(w, d, r):
        pts = []
        cx, cy = w / 2 - r, d / 2 - r
        for (sx, sy, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for i in range(corner_seg + 1):
                a = math.radians(a0 + 90 * i / corner_seg)
                pts.append((sx * cx + r * math.cos(a), sy * cy + r * math.sin(a)))
        return pts
    outer = outline(ow, od, corner_r)
    inner = outline(iw, id_, corner_r)
    n = len(outer)
    verts = []
    for (x, y) in outer:
        verts.append((x, y, z0))
    for (x, y) in outer:
        verts.append((x, y, z1))
    for (x, y) in inner:
        verts.append((x, y, z0))
    for (x, y) in inner:
        verts.append((x, y, z1))
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))              # outer wall
        faces.append((2 * n + j, 2 * n + i, 3 * n + i, 3 * n + j))  # inner wall
        faces.append((n + i, n + j, 3 * n + j, 3 * n + i))  # top
        faces.append((2 * n + i, 2 * n + j, j, i))      # bottom
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    recalc_normals(obj)
    return obj


def rounded_box(name, center, dims, bevel_w, bevel_seg):
    b = box_mesh(name, center, dims)
    add_bevel(b, bevel_w, bevel_seg)
    bake_modifiers(b)
    return b


def build_body():
    # shell: rounded box, bevel + subsurf 2 (smooth, high-poly)
    shell = box_mesh("Body", (0, 0, 0.31), (1.14, 0.80, 0.58))
    add_bevel(shell, 0.05, 4)
    add_subsurf(shell, 2)
    bake_modifiers(shell)
    # rim lip (widest part 1.16 x 0.82)
    rim = box_mesh("Rim", (0, 0, 0.595), (1.16, 0.82, 0.04))
    add_bevel(rim, 0.012, 2)
    bake_modifiers(rim)
    join_objects(shell, [rim])
    # interior cavity: rounded cutter, pokes above the rim top
    cutter = rounded_box("CavityCutter", (0, 0, 0.46), (1.02, 0.68, 0.32), 0.03, 2)
    boolean_difference(shell, cutter)
    bake_modifiers(shell)
    bpy.data.objects.remove(cutter, do_unlink=True)
    # rubber seal ring on the rim top
    seal = rect_ring("Seal", 1.10, 0.76, 1.02, 0.68, 0.610, 0.618, 0.08, 10)
    # NOTE: seal top 0.618 must stay BELOW the Lid underside (0.62) — the
    # earlier 0.622 top pierced the closed Lid by 2mm (144 BVH pairs).
    add_bevel(seal, 0.003, 2)
    bake_modifiers(seal)
    # corner guards (teal metal)
    guards = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            guards.append(rounded_box("Guard", (sx * 0.545, sy * 0.375, 0.31),
                                      (0.09, 0.09, 0.50), 0.02, 3))
    # front latches: plate + pin
    latches = []
    for sx in (-1, 1):
        latches.append(rounded_box("Latch", (sx * 0.35, -0.405, 0.52),
                                   (0.10, 0.025, 0.16), 0.008, 2))
        latches.append(add_cylinder("LatchPin", (sx * 0.35, -0.415, 0.56),
                                    0.014, 0.11, 12, axis='X'))
    # seam band (rubber) around the body at z 0.30
    band = [
        rounded_box("BandF", (0, -0.4025, 0.30), (1.15, 0.02, 0.03), 0.005, 1),
        rounded_box("BandB", (0, 0.4025, 0.30), (1.15, 0.02, 0.03), 0.005, 1),
        rounded_box("BandL", (-0.5725, 0, 0.30), (0.02, 0.77, 0.03), 0.005, 1),
        rounded_box("BandR", (0.5725, 0, 0.30), (0.02, 0.77, 0.03), 0.005, 1),
    ]
    # front grille: dark recess panel + 7 metal slats
    grille = rounded_box("Grille", (0, -0.402, 0.35), (0.36, 0.015, 0.22), 0.005, 1)
    slats = []
    for zc in (0.26, 0.29, 0.32, 0.35, 0.38, 0.41, 0.44):
        slats.append(rounded_box("Slat", (0, -0.412, zc),
                                 (0.32, 0.012, 0.025), 0.004, 1))
    # rear grille: mirror of the front (the back wall was bare)
    grille_b = rounded_box("GrilleRear", (0, 0.402, 0.35), (0.36, 0.015, 0.22), 0.005, 1)
    slats_b = []
    for zc in (0.26, 0.29, 0.32, 0.35, 0.38, 0.41, 0.44):
        slats_b.append(rounded_box("SlatRear", (0, 0.412, zc),
                                   (0.32, 0.012, 0.025), 0.004, 1))
    # body hinge knuckles (rear)
    kn_b = []
    for sx in (-1, 1):
        kn_b.append(add_cylinder("KnuckleB", (sx * 0.15, 0.408, 0.59),
                                 0.02, 0.12, 16, axis='X'))
    # side grab handles: mount plates + bar + connectors
    handles = []
    for sx in (-1, 1):
        handles.append(rounded_box("HandleMount", (sx * 0.5725, 0.13, 0.45),
                                   (0.015, 0.10, 0.06), 0.004, 1))
        handles.append(rounded_box("HandleMount", (sx * 0.5725, -0.13, 0.45),
                                   (0.015, 0.10, 0.06), 0.004, 1))
        handles.append(add_cylinder("HandleBar", (sx * 0.58, 0, 0.45),
                                    0.018, 0.30, 24, axis='Y'))
        for sy in (-1, 1):
            handles.append(add_cylinder("HandleConn", (sx * 0.578, sy * 0.13, 0.45),
                                        0.014, 0.025, 12, axis='X'))
    # rubber feet
    feet = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            f = add_cylinder("Foot", (sx * 0.45, sy * 0.30, 0.011),
                             0.055, 0.022, 20, axis='Z')  # top 2mm embedded in shell
            add_bevel(f, 0.005, 2)
            bake_modifiers(f)
            feet.append(f)
    # drain plug on the left side
    drain = add_cylinder("Drain", (-0.578, 0.20, 0.15), 0.03, 0.02, 16, axis='X')
    drain_cap = add_cylinder("DrainCap", (-0.59, 0.20, 0.15), 0.015, 0.008, 12, axis='X')
    # rim studs (8 bolts around the rim top)
    studs = []
    for sx, sy in [(0.565, 0.395), (-0.565, 0.395), (0.565, -0.395), (-0.565, -0.395),
                   (0.565, 0), (-0.565, 0), (0, 0.395), (0, -0.395)]:
        st = add_sphere("RimStud", (sx, sy, 0.617), 0.014, seg=16, rings=8)
        st.scale = (1, 1, 0.5)
        bpy.context.view_layer.update()
        studs.append(st)
    join_objects(shell, [seal] + guards + latches + band + [grille, grille_b] + slats
                 + slats_b + kn_b + handles + feet + [drain, drain_cap] + studs)
    return shell


def body_mat_fn(c, n):
    # feet + shell bottom (hidden, rubber)
    if c.z < 0.021:
        return 2  # Rubber
    # interior cavity liner (walls + floor)
    if abs(c.x) < 0.51 and abs(c.y) < 0.34 and c.z > 0.29:
        return 0  # Shell
    # seal ring on the rim top
    if c.z > 0.611 and (abs(c.x) < 0.55 and abs(c.y) < 0.38):
        return 2  # Rubber
    # rim lip sticking out beyond the body (sides + top annulus outside the seal)
    if c.z > 0.57 and (abs(c.x) > 0.55 or abs(c.y) > 0.38):
        return 1  # Metal
    # front latches
    if c.y < -0.401 and 0.44 < c.z < 0.60 and 0.29 < abs(c.x) < 0.41:
        return 1  # Metal
    # grille slats (proud of the panel), front + rear
    if abs(c.y) > 0.410 and 0.24 < c.z < 0.46 and abs(c.x) < 0.17:
        return 1  # Metal
    # grille recess panels, front + rear
    if abs(c.y) > 0.401 and 0.24 < c.z < 0.46 and abs(c.x) < 0.19:
        return 2  # Rubber
    # seam band
    if 0.285 < c.z < 0.315 and (abs(c.x) > 0.571 or abs(c.y) > 0.401):
        return 2  # Rubber
    # body hinge knuckles
    if 0.085 < abs(c.x) < 0.215 and 0.388 < c.y < 0.428 and 0.56 < c.z < 0.62:
        return 1  # Metal
    # side handles: bar proud, mounts recessed
    if 0.40 < c.z < 0.50 and abs(c.y) < 0.18 and abs(c.x) > 0.571:
        return 1 if abs(c.x) > 0.578 else 2
    # corner guards (only faces proud of the shell walls, not the shell corners)
    if 0.06 < c.z < 0.56 and abs(c.x) > 0.50 and abs(c.y) > 0.33 and \
            (abs(c.x) > 0.571 or abs(c.y) > 0.401):
        return 1  # Metal
    # drain plug
    if c.x < -0.571 and 0.10 < c.z < 0.20 and 0.15 < c.y < 0.25:
        return 1  # Metal
    # body top face under the lid (hidden)
    if n.z > 0.5 and c.z > 0.59:
        return 2  # Rubber
    return 0  # Shell walls


def build_lid():
    # lid shell: rounded box, bevel + subsurf 1
    lid = box_mesh("Lid", (0, 0, 0.7575), (1.14, 0.80, 0.275))
    add_bevel(lid, 0.04, 3)
    add_subsurf(lid, 2)
    bake_modifiers(lid)
    # signal stripe ring around the lid (proud of the walls)
    stripe = [
        rounded_box("StripeF", (0, -0.405, 0.735), (1.15, 0.02, 0.03), 0.005, 1),
        rounded_box("StripeB", (0, 0.405, 0.735), (1.15, 0.02, 0.03), 0.005, 1),
        rounded_box("StripeL", (-0.575, 0, 0.735), (0.02, 0.81, 0.03), 0.005, 1),
        rounded_box("StripeR", (0.575, 0, 0.735), (0.02, 0.81, 0.03), 0.005, 1),
    ]
    # liner panel + gasket ring on the underside (protrude 0.014 below the lid)
    liner = rounded_box("Liner", (0, 0, 0.622), (0.90, 0.56, 0.032), 0.006, 2)
    # NOTE: gasket outer 0.96x0.62 — the earlier 1.00x0.66 outer wall (y=0.33)
    # pierced the rim top face: bevel+subsurf pulls the rim/seal inner edge
    # inward to ~0.322, past the gasket wall. 0.03 nominal clearance leaves
    # a 0.012 net gap after the ~0.018 bulge. Liner shrunk to match the
    # gasket inner hole (0.89x0.55) with a 5mm embed into its wall.
    gasket = rect_ring("Gasket", 0.96, 0.62, 0.89, 0.55, 0.606, 0.622, 0.06, 10)
    add_bevel(gasket, 0.003, 2)
    bake_modifiers(gasket)
    # top signal inlay panel
    inlay = rounded_box("TopInlay", (0, 0, 0.899), (0.70, 0.30, 0.012), 0.004, 1)
    # strap handle on top: flat bar + 2 mounts
    strap = rounded_box("Strap", (0, 0, 0.913), (0.34, 0.10, 0.018), 0.005, 1)
    mounts = [
        rounded_box("StrapMount", (-0.14, 0, 0.909), (0.05, 0.08, 0.018), 0.004, 1),
        rounded_box("StrapMount", (0.14, 0, 0.909), (0.05, 0.08, 0.018), 0.004, 1),
    ]
    # top ribs across the lid (outside the signal inlay)
    ribs = [
        rounded_box("Rib", (0, -0.22, 0.897), (0.80, 0.025, 0.012), 0.004, 1),
        rounded_box("Rib", (0, 0.22, 0.897), (0.80, 0.025, 0.012), 0.004, 1),
    ]
    # pressure valve on the lid top
    valve_b = add_cylinder("Valve", (0.42, 0.28, 0.90), 0.045, 0.02, 20, axis='Z')
    valve_c = add_cylinder("ValveCap", (0.42, 0.28, 0.915), 0.032, 0.012, 16, axis='Z')
    # front catches + pins
    catches = []
    for sx in (-1, 1):
        catches.append(rounded_box("Catch", (sx * 0.35, -0.408, 0.66),
                                   (0.10, 0.02, 0.06), 0.005, 1))
        catches.append(add_cylinder("CatchPin", (sx * 0.35, -0.415, 0.685),
                                    0.012, 0.10, 10, axis='X'))
    # lid hinge knuckles (rotate with the lid)
    kn_l = []
    for sx in (-1, 1):
        kn_l.append(add_cylinder("KnuckleL", (sx * 0.35, 0.40, 0.645),
                                 0.025, 0.12, 16, axis='X'))
    # top dome rivets (4 small studs)
    rivets = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            r = add_sphere("Rivet", (sx * 0.48, sy * 0.32, 0.893), 0.018, seg=16, rings=8)
            r.scale = (1.0, 1.0, 0.5)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            rivets.append(r)
    join_objects(lid, stripe + [liner, gasket, inlay, strap] + mounts + ribs
                 + [valve_b, valve_c] + catches + kn_l + rivets)
    return lid


def lid_mat_fn(c, n):
    # liner panel on the underside (shell color)
    if c.z < 0.64 and abs(c.x) < 0.455 and abs(c.y) < 0.285:
        return 0  # Shell
    # gasket ring on the underside
    if c.z < 0.625 and (abs(c.x) < 0.49 and abs(c.y) < 0.32):
        return 2  # Rubber
    # lid underside (seal edge)
    if n.z < -0.5:
        return 2  # Rubber
    # signal stripe ring around the lid
    if 0.72 < c.z < 0.75 and (abs(c.x) > 0.571 or abs(c.y) > 0.401):
        return 3  # Signal
    # strap + mounts on top (checked before the inlay: they sit on it).
    # Split by normal: the inlay's big top face (n.z=1, z=0.905) sits in the
    # same x/y box, so a plain box test would paint it Metal.
    if abs(c.x) < 0.20 and abs(c.y) < 0.06 and \
            ((n.z > 0.5 and c.z > 0.91) or (abs(n.z) < 0.5 and c.z > 0.90)):
        return 1  # Metal
    # pressure valve
    if c.z > 0.89 and abs(c.x - 0.42) < 0.05 and abs(c.y - 0.28) < 0.05:
        return 1  # Metal
    # lid hinge knuckles
    if abs(c.y - 0.40) < 0.03 and 0.62 < c.z < 0.67 and 0.28 < abs(c.x) < 0.42:
        return 1  # Metal
    # front catches
    if c.y < -0.401 and 0.63 < c.z < 0.70 and 0.29 < abs(c.x) < 0.41:
        return 1  # Metal
    # top rivets (radial test around the 4 studs)
    if c.z > 0.89 and math.hypot(abs(c.x) - 0.48, abs(c.y) - 0.32) < 0.025:
        return 1  # Metal
    # top signal inlay
    if c.z > 0.897 and abs(c.x) < 0.36 and abs(c.y) < 0.15:
        return 3  # Signal
    # top face
    if n.z > 0.5:
        return 0  # Shell
    return 0  # Shell side walls


def build():
    clear_scene()
    body = build_body()
    lid = build_lid()
    dock = add_empty("Dock", (0, 0, 0.31))

    smooth_by_angle(body, 40)
    smooth_by_angle(lid, 40)
    smart_uv(body)
    smart_uv(lid)

    bake_mats = [make_bake_material("Shell", MAT_SPECS["Shell"]),
                 make_bake_material("Metal", MAT_SPECS["Metal"]),
                 make_bake_material("Rubber", MAT_SPECS["Rubber"]),
                 make_bake_material("Signal", MAT_SPECS["Signal"])]
    assign_materials(body, bake_mats, body_mat_fn)
    assign_materials(lid, bake_mats, lid_mat_fn)
    # Lid origin -> hinge (rear-top edge); mesh verts become hinge-local
    set_origin_to(lid, HINGE)
    print("COFFER ground snap body:", snap_to_ground_z(body))
    return [body, lid, dock], bake_mats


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
