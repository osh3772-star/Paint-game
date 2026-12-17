"""COL_Star_A v2 — collectible golden route shard, HQ rebuild.
Asymmetric 5-point star, one horn longer, one round hole.
0.46 x 0.32 x 0.54 m. PBR gold (metallic, low roughness) + navy back +
signal gem/rim. Bevel + subsurf, smooth shading, baked textures.
Floater: origin = bottom-center (z=0), visual COM on the Z spin axis.
All-new geometry, no extracted files.
Run: ~/blender/blender -b --python make_COL_Star_A_v2.py
"""
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jd_hq import *  # noqa

ASSET = "COL_Star_A"
BASE = os.path.expanduser("~/jellydrift/IncomingArt/%s" % ASSET)

# --- asymmetric star outline in (x, z), pre-scale ---
OUTER = [(90, 0.270), (18, 0.200), (-54, 0.210), (-126, 0.190), (162, 0.220)]
INNER = [(54, 0.100), (-18, 0.105), (-90, 0.095), (-162, 0.100), (126, 0.110)]
raw = []
for i in range(5):
    a, r = OUTER[i]
    raw.append((r*math.cos(math.radians(a)), r*math.sin(math.radians(a))))
    a, r = INNER[i]
    raw.append((r*math.cos(math.radians(a)), r*math.sin(math.radians(a))))

xs = [p[0] for p in raw]; zs = [p[1] for p in raw]
sx = 0.47 / (max(xs) - min(xs))
sz = 0.55 / (max(zs) - min(zs))
cx = (max(xs) + min(xs)) / 2
cz = (max(zs) + min(zs)) / 2
outline = [((x - cx) * sx, (z - cz) * sz + 0.275) for (x, z) in raw]

HOLE = (-0.01, 0.275)   # hole center (x, z), radius 0.032
HOLE_R = 0.032
GEM = (0.03, 0.18)      # signal gem center (x, z) on front boss
MINI_C = (0.03, 0.18)   # mini-star inlay center (x, z)
mini = [((x - 0.0) * 0.30 + MINI_C[0], (z - 0.275) * 0.30 + MINI_C[1])
        for (x, z) in outline]


def star_prism(name, pts, y0, y1):
    n = len(pts)
    verts = [(x, y0, z) for (x, z) in pts] + [(x, y1, z) for (x, z) in pts]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    recalc_normals(obj)
    return obj


def build():
    clear_scene()
    # main prism: front cap y=-0.145, back cap y=+0.145 (depth 0.29)
    star = star_prism("Body", outline, -0.145, 0.145)
    add_bevel(star, 0.012, 3)
    add_subsurf(star, 1)
    bake_modifiers(star)
    # hole: 24-sided cylinder along Y, exact solver
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=HOLE_R, depth=0.6,
                                        location=(HOLE[0], 0, HOLE[1]),
                                        rotation=(math.radians(90), 0, 0))
    cutter = bpy.context.active_object
    cutter.name = "HoleCutter"
    boolean_difference(star, cutter)
    bake_modifiers(star)
    bpy.data.objects.remove(cutter, do_unlink=True)

    # signal rim torus around the hole (front/back flush, sticks out 0.004)
    rim = add_torus("Rim", (HOLE[0], 0, HOLE[1]), HOLE_R + 0.002, 0.0075,
                    major_seg=48, minor_seg=12, rot=(math.radians(90), 0, 0))
    # front boss dome (gold, shallow) + faceted signal gem on it.
    # Boss r=0.055 stays inside the mini-star so the navy star points
    # peek out around the medallion.
    boss = add_sphere("Boss", (GEM[0], -0.145, GEM[1]), 0.055, seg=32, rings=16)
    boss.scale = (1.0, 0.28, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    gem = add_sphere("Gem", (GEM[0], -0.157, GEM[1]), 0.021, seg=16, rings=8)
    gem.scale = (1.0, 0.55, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    # gold bezel ring around the gem, sitting on the boss dome surface
    bezel = add_torus("Bezel", (GEM[0], -0.159, GEM[1]), 0.024, 0.004,
                      major_seg=32, minor_seg=8, rot=(math.radians(90), 0, 0))
    # mini-star inlays (front navy, back gold), thin prisms with bevel
    inlay_f = star_prism("InlayF", mini, -0.149, -0.141)
    add_bevel(inlay_f, 0.002, 2)
    bake_modifiers(inlay_f)
    inlay_b = star_prism("InlayB", mini, 0.141, 0.149)
    add_bevel(inlay_b, 0.002, 2)
    bake_modifiers(inlay_b)
    # small signal rivet on the back inlay center
    rivet = add_cylinder("Rivet", (MINI_C[0], 0.152, MINI_C[1]), 0.012, 0.006,
                         16, axis='Y')
    join_objects(star, [rim, boss, gem, bezel, inlay_f, inlay_b, rivet])

    # exact-fit X/Z to target (compensates bevel/subsurf tip loss)
    bb = world_bbox(star)
    w = bb[0][1] - bb[0][0]
    h = bb[2][1] - bb[2][0]
    star.scale = (0.46 / w, 1.0, 0.54 / h)
    bpy.context.view_layer.objects.active = star
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    smooth_by_angle(star, 40)
    smart_uv(star)

    bake_mats = [make_bake_material("Gold", MAT_SPECS["Gold"]),
                 make_bake_material("GoldDeep", MAT_SPECS["GoldDeep"]),
                 make_bake_material("Navy", MAT_SPECS["Navy"]),
                 make_bake_material("Signal", MAT_SPECS["Signal"])]

    def mat_fn(c, n):
        # gem (front, on boss)
        if math.hypot(c.x - GEM[0], c.z - GEM[1]) < 0.0215 and c.y < -0.15:
            return 3  # Signal
        # bezel ring around the gem (gold)
        if math.hypot(c.x - GEM[0], c.z - GEM[1]) < 0.030 and c.y < -0.16:
            return 0  # Gold
        # hole rim torus + hole wall (any normal, inside the body depth)
        if math.hypot(c.x - HOLE[0], c.z - HOLE[1]) < 0.043 and abs(c.y) < 0.144:
            return 3  # Signal
        # back rivet
        if math.hypot(c.x - MINI_C[0], c.z - MINI_C[1]) < 0.014 and c.y > 0.148:
            return 3  # Signal
        # front inlay cap (navy): flat cap at y=-0.149, normal -Y.
        # (The boss dome is curved, so a tight y band + flat normal
        # separates the inlay from the dome.)
        if abs(c.y + 0.149) < 0.0008 and n.y < -0.9:
            return 2  # Navy
        # back inlay cap (gold): flat cap at y=+0.149, normal +Y
        if abs(c.y - 0.149) < 0.0008 and n.y > 0.9:
            return 0  # Gold
        # back face
        if n.y > 0.5:
            return 2  # Navy
        # front face
        if n.y < -0.5:
            return 0  # Gold
        return 1      # GoldDeep sides / bevels

    assign_materials(star, bake_mats, mat_fn)
    print("STAR ground snap:", snap_to_ground_z(star))
    return [star], bake_mats


def main():
    objs, bake_mats = build()
    export_dir = os.path.join(BASE, "export")
    os.makedirs(export_dir, exist_ok=True)
    images = bake_textures(objs, bake_mats, export_dir)
    swap_to_final_materials(objs, bake_mats, images)
    blend = os.path.join(BASE, "source", ASSET + ".blend")
    fbx = os.path.join(BASE, "export", ASSET + ".fbx")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    print("SAVED", blend)
    export_fbx(fbx, objs)
    report(ASSET, objs)


main()
