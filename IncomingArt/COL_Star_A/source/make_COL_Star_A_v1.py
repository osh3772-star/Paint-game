"""COL_Star_A — collectible golden route shard.
Asymmetric 5-point star, one horn longer, one round hole.
0.46 x 0.32 x 0.54 m, <=320 tri. Floater: origin = bottom-center (z=0),
visual COM on the Z spin axis. Details: mini-star inlay motif on both
faces, signal gem, green hole rim. All-new geometry, no extracted files.
Run: ~/blender/blender -b --python make_COL_Star_A.py
"""
import bpy
import bmesh
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jd_common import *  # noqa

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
sx = 0.46 / (max(xs) - min(xs))
sz = 0.54 / (max(zs) - min(zs))
cx = (max(xs) + min(xs)) / 2
cz = (max(zs) + min(zs)) / 2
outline = [((x - cx) * sx, (z - cz) * sz + 0.27) for (x, z) in raw]

HOLE = (-0.01, 0.27)   # hole center (x, z), radius 0.032
HOLE_R = 0.032
GEM = (0.03, 0.18)     # signal gem disc center (x, z), sits on front inlay
GEM_R = 0.02
MINI_C = (0.03, 0.18)  # mini-star inlay center (x, z), fits fully on the face
mini = [((x - 0.0) * 0.28 + MINI_C[0], (z - 0.27) * 0.28 + MINI_C[1])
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
    mats = make_materials(want_team=False)
    # main prism: front cap y=-0.16, back cap y=+0.16 (depth 0.32)
    star = star_prism("Body", outline, -0.16, 0.16)
    # tiny bevel: sharp horn tips lose ~1x width, so keep it minimal
    add_bevel(star, 0.006, 1)
    bake_modifiers(star)
    # hole: 12-sided cylinder along Y, exact solver
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=HOLE_R, depth=0.6,
                                        location=(HOLE[0], 0, HOLE[1]),
                                        rotation=(math.radians(90), 0, 0))
    cutter = bpy.context.active_object
    cutter.name = "HoleCutter"
    mod = star.modifiers.new("hole", 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.solver = 'EXACT'
    mod.object = cutter
    bake_modifiers(star)
    bpy.data.objects.remove(cutter, do_unlink=True)
    # mini-star inlay motifs (front navy on gold, back gold on navy)
    # protrusions kept small: total depth budget 0.32 +5% = 0.336
    inlay_f = star_prism("InlayF", mini, -0.164, -0.158)
    inlay_b = star_prism("InlayB", mini, 0.158, 0.162)
    # signal gem disc on the front inlay (back sunk into it, front -0.171)
    gem = add_cylinder("Gem", (GEM[0], -0.167, GEM[1]), GEM_R, 0.008, 8, axis='Y')
    join_objects(star, [inlay_f, inlay_b, gem])

    def color_fn(c, n, vs):
        # gem disc (on front inlay)
        dxz = math.hypot(c.x - GEM[0], c.z - GEM[1])
        if dxz < 0.023 and abs(c.y + 0.167) < 0.005:
            return C_SIGNAL if n.y < -0.5 else C_RUBBER
        # mini-star inlays: the inlay caps sit at their own y planes
        # (front -0.164, back +0.158) while the main faces are at y=+-0.16,
        # so a plain y test separates them; a radius test cannot (the mini
        # is a star, its outline radius varies 0.04..0.12)
        def on_inlay(y0):
            # tolerance 0.0015: the back cap (0.158) is only 0.002 from the
            # main back face (0.16), so a loose tolerance eats the whole face
            return all(abs(v.y - y0) < 0.0015 for v in vs)
        if on_inlay(-0.164):
            return C_RUBBER
        if on_inlay(0.158):
            return C_GOLD
        # hole wall (cylindrical, near HOLE axis, horizontal normal)
        dh = math.hypot(c.x - HOLE[0], c.z - HOLE[1])
        if dh < 0.05 and abs(n.y) < 0.5:
            return C_SIGNAL
        if n.y < -0.5:
            return C_GOLD    # front face
        if n.y > 0.5:
            return C_RUBBER  # back face
        return C_GOLD        # sides + bevel

    tris = finalize_mesh(star, color_fn, None, mats)
    print("STAR tris:", tris, "ground snap:", snap_to_ground_z(star))
    return [star]


def main():
    objs = build()
    blend = os.path.join(BASE, "source", ASSET + ".blend")
    fbx = os.path.join(BASE, "export", ASSET + ".fbx")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    print("SAVED", blend)
    export_fbx(fbx, objs)
    report(ASSET, objs)


main()
