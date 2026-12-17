"""OBJ_Exit_A — escape dock platform decoration.
2.80 x 2.80 x 0.48 m, <=1000 tri. Facility: origin = ground-center (z=0).
Three concentric horseshoe (C-shaped) rings with empty centers; inner clear
diameter 1.92 m; outer ring is the Team border. Details: radial joint strips
on the ring tops, skirt ribs on the base sides, corner bolts, rotor dome.
Parts: Body (base slab + 3 rings + joints + ribs + bolts),
Rotor (center disc + 3 blades + hub + dome; origin (0,0,0.155), rotates
about Blender Z = Unity Y), Signal (Empty, center (0,0,0.48), forward +Z).
Rings sit 0.005 sunk into the base top so no coplanar contact faces.
All-new geometry, no extracted files.
Run: ~/blender/blender -b --python make_OBJ_Exit_A.py
"""
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jd_common import *  # noqa

ASSET = "OBJ_Exit_A"
BASE = os.path.expanduser("~/jellydrift/IncomingArt/%s" % ASSET)


def oriented_box(name, center, dims, rot_z_deg):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center)
    b = bpy.context.active_object
    b.name = name
    b.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b.rotation_euler = (0, 0, math.radians(rot_z_deg))
    return b


def build():
    clear_scene()
    mats = make_materials(want_team=True)

    # ---- Body: base slab + 3 horseshoe rings ----
    base = box_mesh("Body", (0, 0, 0.06), (2.80, 2.80, 0.12))
    add_bevel(base, 0.04, 1)
    bake_modifiers(base)
    # gaps: ring1 gap centered 150deg, ring2 gap 30deg, ring3 gap 270deg (front)
    ring1 = annular_sector("Ring1", 0.96, 1.11, 0.115, 0.30, 180, 480, 20)
    ring2 = annular_sector("Ring2", 1.15, 1.27, 0.115, 0.40, 60, 360, 20)
    ring3 = annular_sector("Ring3", 1.31, 1.40, 0.115, 0.48, 300, 600, 24)
    # radial joint strips on the ring tops (dark seam lines)
    joints = []
    for (r_mid, length, top, ang) in (
            (1.035, 0.17, 0.30, 240), (1.035, 0.17, 0.30, 60),
            (1.21, 0.14, 0.40, 150), (1.21, 0.14, 0.40, 330),
            (1.355, 0.11, 0.48, 60), (1.355, 0.11, 0.48, 180)):
        a = math.radians(ang)
        joints.append(oriented_box("Joint", (r_mid*math.cos(a), r_mid*math.sin(a), top + 0.004),
                                   (length, 0.04, 0.012), ang))
    # skirt ribs on the base sides (1 per side)
    ribs = [
        box_mesh("Rib", (1.405, 0, 0.06), (0.02, 0.06, 0.10)),
        box_mesh("Rib", (-1.405, 0, 0.06), (0.02, 0.06, 0.10)),
        box_mesh("Rib", (0, 1.405, 0.06), (0.06, 0.02, 0.10)),
        box_mesh("Rib", (0, -1.405, 0.06), (0.06, 0.02, 0.10)),
    ]
    # corner bolts on the base top (6-sided, sunk 0.005)
    bolts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            bolts.append(add_cylinder("Bolt", (sx*1.25, sy*1.25, 0.1225), 0.04, 0.015, 6, axis='Z'))
    join_objects(base, [ring1, ring2, ring3] + joints + ribs + bolts)

    def body_color(c, n, vs):
        r = math.hypot(c.x, c.y)
        # joint strips on ring tops (dark)
        if (c.z > 0.302 and 0.94 < r < 1.13) or \
           (c.z > 0.402 and 1.13 < r < 1.29) or \
           (c.z > 0.482 and 1.29 < r < 1.42):
            return C_RUBBER
        # corner bolts on base top (dark)
        if c.z > 0.122 and r > 1.6:
            return C_RUBBER
        # outer ring = Team border (white vertex color)
        if r > 1.28 and c.z > 0.12:
            return C_WHITE
        if n.z > 0.5:
            return C_SHELL    # tops
        if n.z < -0.5:
            return C_RUBBER   # bottoms (hidden)
        return C_METAL        # walls / end caps

    def body_mat(c, n, vs):
        r = math.hypot(c.x, c.y)
        if r > 1.28 and 0.12 < c.z < 0.481:
            return 1  # Team (ring3 itself; joints above 0.482 stay Enamel)
        return 0      # Enamel

    # ---- Rotor: disc + 3 blades + hub + dome; origin (0,0,0.155) ----
    # disc bottom sunk 0.005 into base top (0.12) to avoid coplanar faces
    disc = add_cylinder("Rotor", (0, 0, 0.155), 0.88, 0.08, 24, axis='Z')
    blades = []
    for k, ang in enumerate((0, 120, 240)):
        a = math.radians(ang)
        bx, by = 0.45 * math.cos(a), 0.45 * math.sin(a)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bx, by, 0.22))
        b = bpy.context.active_object
        b.name = "Blade%d" % k
        b.dimensions = (0.70, 0.14, 0.06)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        b.rotation_euler = (0, 0, a)
        blades.append(b)
    hub = add_cylinder("Hub", (0, 0, 0.2325), 0.12, 0.08, 12, axis='Z')
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.08, radius2=0.0,
                                    depth=0.06, location=(0, 0, 0.295))
    dome = bpy.context.active_object
    dome.name = "Dome"
    join_objects(disc, blades + [hub, dome])

    # Rotor local coords: origin (0,0,0.155); disc z -0.04..0.04,
    # blades z 0.035..0.095 (sunk 0.005 into disc), hub z 0.0375..0.1175,
    # dome z 0.11..0.17 (sunk 0.005 into hub top)
    def rotor_color(c, n, vs):
        r = math.hypot(c.x, c.y)
        if c.z > 0.10 and r < 0.13 and n.z > 0.5:
            return C_SIGNAL   # hub top + dome
        if r < 0.13 and c.z > 0.035:
            return C_RUBBER   # hub walls (disc-top tris under hub: hidden)
        if c.z > 0.045 and r <= 0.82:
            return C_SIGNAL   # blades
        if n.z < -0.5:
            return C_RUBBER   # disc bottom
        return C_METAL        # disc top/walls

    signal = add_empty("Signal", (0, 0, 0.48))
    t_body = finalize_mesh(base, body_color, body_mat, mats)
    t_rotor = finalize_mesh(disc, rotor_color, None, mats[:1])
    print("EXIT tris body=%d rotor=%d total=%d" % (t_body, t_rotor, t_body + t_rotor),
          "ground snap:", snap_to_ground_z(base))
    return [base, disc, signal]


def main():
    objs = build()
    blend = os.path.join(BASE, "source", ASSET + ".blend")
    fbx = os.path.join(BASE, "export", ASSET + ".fbx")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    print("SAVED", blend)
    export_fbx(fbx, objs)
    report(ASSET, objs)


main()
