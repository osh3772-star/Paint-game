"""OBJ_Coffer_A — diver's sealed storage box.
1.16 x 0.82 x 0.90 m, <=1300 tri. Facility: origin = ground-center (z=0).
Parts: Body (box + rim + latches + seam band + corner guards + front grille
+ hinge knuckles + side handles), Lid (hinge origin at rear-top
(0, 0.40, 0.90), X-axis hinge, opens -105 deg about X; signal band, strap
handle, catches, hinge knuckles, panel strips, pressure valve),
Dock (Empty, interior center (0,0,0.31), forward Unity +Z). Contents empty.
Seam planes are staggered (body top 0.615 / rim top 0.618 / lid bottom 0.62)
so no coplanar contact faces. All-new geometry, no extracted files.
Run: ~/blender/blender -b --python make_OBJ_Coffer_A.py
"""
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jd_common import *  # noqa

ASSET = "OBJ_Coffer_A"
BASE = os.path.expanduser("~/jellydrift/IncomingArt/%s" % ASSET)
HINGE = (0.0, 0.40, 0.90)


def build():
    clear_scene()
    mats = make_materials(want_team=False)

    # ---- Body ----
    body = box_mesh("Body", (0, 0, 0.3075), (1.14, 0.80, 0.615))
    add_bevel(body, 0.03, 2)
    bake_modifiers(body)
    rim = box_mesh("Rim", (0, 0, 0.5955), (1.16, 0.82, 0.045))
    add_bevel(rim, 0.01, 1)
    bake_modifiers(rim)
    latch_l = box_mesh("LatchL", (-0.35, -0.4125, 0.55), (0.10, 0.03, 0.16))
    latch_r = box_mesh("LatchR", (0.35, -0.4125, 0.55), (0.10, 0.03, 0.16))
    # seam band around the body at z ~0.30 (4 thin bars)
    band_f = box_mesh("BandF", (0, -0.4025, 0.30), (1.15, 0.025, 0.025))
    band_b = box_mesh("BandB", (0, 0.4025, 0.30), (1.15, 0.025, 0.025))
    band_l = box_mesh("BandL", (-0.5725, 0, 0.30), (0.025, 0.77, 0.025))
    band_r = box_mesh("BandR", (0.5725, 0, 0.30), (0.025, 0.77, 0.025))
    # corner guards (teal, 1-level bevel)
    guards = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            g = box_mesh("Guard", (sx*0.545, sy*0.375, 0.30), (0.09, 0.09, 0.50))
            add_bevel(g, 0.02, 1)
            bake_modifiers(g)
            guards.append(g)
    # front vent grille: dark panel + 4 teal slats
    grille = box_mesh("Grille", (0, -0.405, 0.35), (0.36, 0.015, 0.22))
    slats = []
    for zc in (0.29, 0.34, 0.39, 0.44):
        slats.append(box_mesh("Slat", (0, -0.4125, zc), (0.32, 0.012, 0.025)))
    # body hinge knuckles (rear, low so the lid edge clears them)
    kn_b = []
    for sx in (-1, 1):
        kn_b.append(add_cylinder("KnuckleB", (sx*0.15, 0.408, 0.59), 0.02, 0.12, 10, axis='X'))
    # side grab handles: dark recess panel + teal bar (staggered x-planes:
    # bar inner -0.5675 vs panel inner -0.565, no coplanar faces)
    handles = []
    for sx in (-1, 1):
        handles.append(box_mesh("HandleRec", (sx*0.5725, 0, 0.45), (0.015, 0.34, 0.10)))
        handles.append(box_mesh("HandleBar", (sx*0.5775, 0, 0.45), (0.02, 0.30, 0.03)))
    join_objects(body, [rim, latch_l, latch_r, band_f, band_b, band_l, band_r]
                 + guards + [grille] + slats + kn_b + handles)

    def body_color(c, n, vs):
        # rim lip: sticks out beyond body footprint, z 0.573..0.618
        if 0.57 < c.z < 0.62 and (abs(c.x) > 0.571 or abs(c.y) > 0.401):
            return C_METAL
        # latches: in front of body front face, z 0.47..0.63
        if c.y < -0.401 and 0.46 < c.z < 0.64:
            return C_METAL
        # grille slat fronts (teal bars on dark panel)
        if c.y < -0.414 and 0.23 < c.z < 0.47 and abs(c.x) < 0.17 and (
                abs(c.z - 0.29) < 0.014 or abs(c.z - 0.34) < 0.014 or
                abs(c.z - 0.39) < 0.014 or abs(c.z - 0.44) < 0.014):
            return C_METAL
        # grille panel (dark)
        if c.y < -0.401 and 0.23 < c.z < 0.47 and abs(c.x) < 0.19:
            return C_RUBBER
        # seam band (dark line around body)
        if 0.28 < c.z < 0.32 and (abs(c.x) > 0.571 or abs(c.y) > 0.401):
            return C_RUBBER
        # body hinge knuckles (teal)
        if 0.085 < abs(c.x) < 0.215 and 0.388 < c.y < 0.428 and 0.56 < c.z < 0.62:
            return C_METAL
        # side handles: bar face teal, recess dark
        if 0.40 < c.z < 0.50 and abs(c.y) < 0.18 and abs(c.x) > 0.571:
            return C_METAL if abs(c.x) > 0.582 else C_RUBBER
        # corner guards (teal)
        if 0.04 < c.z < 0.56 and (abs(c.x) > 0.571 or abs(c.y) > 0.401):
            return C_METAL
        if n.z > 0.5:
            return C_RUBBER   # top (hidden under lid)
        if n.z < -0.5:
            return C_RUBBER   # bottom
        return C_SHELL        # side walls

    # ---- Lid ----
    lid = box_mesh("Lid", (0, 0, 0.76), (1.14, 0.80, 0.28))
    add_bevel(lid, 0.03, 2)
    bake_modifiers(lid)
    # move Lid origin to hinge (rear-top edge)
    bpy.context.scene.cursor.location = HINGE
    bpy.ops.object.select_all(action='DESELECT')
    lid.select_set(True)
    bpy.context.view_layer.objects.active = lid
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    band = box_mesh("LidBand", (0, 0, 0.725), (1.15, 0.81, 0.05))
    add_bevel(band, 0.01, 1)
    bake_modifiers(band)
    strap = box_mesh("LidStrap", (0, 0, 0.9075), (0.34, 0.10, 0.025))
    # mounts narrowed (0.05 x 0.08) so no face aligns with the strap's faces
    mount_l = box_mesh("MountL", (-0.14, 0, 0.9025), (0.05, 0.08, 0.025))
    mount_r = box_mesh("MountR", (0.14, 0, 0.9025), (0.05, 0.08, 0.025))
    # catches embedded 0.002 into the lid front (back face not coplanar)
    catch_l = box_mesh("CatchL", (-0.35, -0.408, 0.6575), (0.10, 0.02, 0.045))
    catch_r = box_mesh("CatchR", (0.35, -0.408, 0.6575), (0.10, 0.02, 0.045))
    # lid hinge knuckles (rotate with the lid; bottom clears rim by 0.002)
    kn_l = []
    for sx in (-1, 1):
        kn_l.append(add_cylinder("KnuckleL", (sx*0.35, 0.40, 0.645), 0.025, 0.12, 10, axis='X'))
    # panel strips across the lid top (dark seam lines)
    strip1 = box_mesh("Strip1", (0, -0.15, 0.904), (0.80, 0.025, 0.012))
    strip2 = box_mesh("Strip2", (0, 0.15, 0.904), (0.80, 0.025, 0.012))
    # pressure valve on the lid top (sunk 0.005 to avoid coplanar base)
    valve = add_cylinder("Valve", (0.42, 0.28, 0.905), 0.045, 0.02, 12, axis='Z')
    join_objects(lid, [band, strap, mount_l, mount_r, catch_l, catch_r]
                 + kn_l + [strip1, strip2, valve])

    # Lid local coords: origin = hinge, so local = world - HINGE
    def lid_color(c, n, vs):
        # strap + mounts (teal)
        if c.z > -0.004 and abs(c.x) < 0.20 and abs(c.y + 0.40) < 0.06:
            return C_METAL
        # pressure valve (teal): local center (0.42, -0.12, ~0.01)
        if c.z > -0.005 and abs(c.x - 0.42) < 0.05 and abs(c.y + 0.12) < 0.05:
            return C_METAL
        # lid hinge knuckles (teal): local y~0, z~-0.255, |x| 0.29..0.41
        if abs(c.y) < 0.03 and -0.285 < c.z < -0.225 and 0.28 < abs(c.x) < 0.42:
            return C_METAL
        # signal band: local z -0.20..-0.15, outside lid footprint
        if -0.205 < c.z < -0.145 and (abs(c.x) > 0.571 or c.y < -0.801 or c.y > 0.001):
            return C_SIGNAL
        # catches: local y -0.82..-0.80, local z -0.265..-0.22
        if c.y < -0.801 and -0.27 < c.z < -0.215:
            return C_METAL
        # lid-top panel strips (dark): local z > -0.002, y -0.55/-0.25
        if c.z > -0.002 and (abs(c.y + 0.55) < 0.02 or abs(c.y + 0.25) < 0.02) and abs(c.x) < 0.41:
            return C_RUBBER
        if n.z > 0.5:
            return C_SHELL    # top
        if n.z < -0.9:
            return C_SHELL    # flat underside: inner liner, seen when open
        if n.z < -0.5:
            return C_RUBBER   # bottom bevel ring = dark seal edge
        return C_SHELL        # side walls

    dock = add_empty("Dock", (0, 0, 0.31))
    t_body = finalize_mesh(body, body_color, None, mats)
    t_lid = finalize_mesh(lid, lid_color, None, mats)
    print("COFFER tris body=%d lid=%d total=%d" % (t_body, t_lid, t_body + t_lid),
          "ground snap:", snap_to_ground_z(body))
    return [body, lid, dock]


def main():
    objs = build()
    blend = os.path.join(BASE, "source", ASSET + ".blend")
    fbx = os.path.join(BASE, "export", ASSET + ".fbx")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    print("SAVED", blend)
    export_fbx(fbx, objs)
    report(ASSET, objs)


main()
