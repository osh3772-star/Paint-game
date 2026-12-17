# PRP_Barrel_A v3 — waste oil drum. 0.80 x 0.80 x 1.04 m.
# Origin = lowest bottom centre (Z 0 .. ~1.04). Dented +X side, slanted handle
# bar on the lid. Low saturation (desaturated blue-grey + rust) so it reads
# apart from the recovery capsule; no gold/yellow. PBR textures (jd2_tex.py),
# smooth shading, bevels.
#
# v3 changes over v2 (quality + rigging pass, 2026-12-17):
# - Dent rust: the v2 per-face material switch read as one flat brown
#   rectangle. Replaced with a curved decal shell (Barrel_RustPatch) that
#   hugs the dented surface 4 mm proud, with a noise-ragged outline, plus
#   a smaller satellite patch and 3 rust drip streaks below the dent. The
#   body texture rust blotches were also varied (jd2_tex.py). No per-face
#   rust assignment remains on the body.
# - Body lathe 40 -> 56 segments + extra profile rings in the dent zone, so
#   the dent silhouette is smooth instead of faceted.
# - Detail: bottom chime ring, vertical weld seam (back, -X), 6 lid bolts,
#   handle mounting plates.
# - Rigging: Lid assembly (Lid, BungA/B, Bolt0-5, Handle plates) shares the
#   hinge pivot (-0.395, 0, 1.005), axis Y, opens 0..-110 deg (negative Y
#   rotation lifts the +X edge). Handle has its own pivot (0, 0, 1.012),
#   axis X, swings +/-80 deg. No parenting in the file — parts move together
#   by rotating about the shared pivot; see README.
# - Collections: Rig_Movable / Static. FBX export keeps v2 behaviour
#   (bake_space_transform=True): pivots live in the .blend + README, not
#   in the FBX (bake=False was tried and rejected — it writes a -90 deg X
#   rotation on every node).
#   Deterministic: no randomness here (noise is fixed-seed math in jd2_lib).
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '/home/hatch/jellydrift/scripts')
import bpy, bmesh
import jelly as J
from jd2_lib import (lathe, bevel, smooth, apply_all, cyl_uv, box_uv,
                     make_material, finish_and_export, PAL, displace, noise3,
                     tube_curve)

ASSET_ID = 'PRP_Barrel_A'
TRI_GOAL = 5200
TARGET_DIMS = (0.80, 0.80, 1.04)
TEXDIR = '/home/hatch/jellydrift/IncomingArt/%s/export/textures' % ASSET_ID

# Lid hinge pivot (Blender coords): rim edge at -X, lid-top height.
# Rotation about Y; 0 = closed, -110 deg = fully open (+X edge lifts up).
LID_PIVOT = (-0.395, 0, 1.005)
HANDLE_PIVOT = (0, 0, 1.012)

sc = J.new_scene()
M_body = make_material('Barrel_Body', TEXDIR)
M_rust = make_material('Barrel_Rust', TEXDIR)
M_metal = make_material('Barrel_Metal', TEXDIR)
meshes = []
static_names = []
movable_names = []
PIVOTS = {}

def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

def dent_amount(co):
    """0..1 dent depth factor at a point: centred on +X, z=0.55, depth 0.09 m."""
    if co.x <= 0.05:
        return 0.0
    ang = math.atan2(co.y, co.x)                 # 0 at +X
    fa = 1.0 - sstep(0.45, 1.05, abs(ang))
    fz = 1.0 - sstep(0.16, 0.27, abs(co.z - 0.55))
    return fa * fz

def dent_displace(co):
    from mathutils import Vector
    d = dent_amount(co)
    return Vector((co.x - 0.09 * d, co.y, co.z))

def dent_surface_radius(a, z):
    """Radius of the dented body surface at angle a (from +X) and height z."""
    from mathutils import Vector
    x, y = 0.40 * math.cos(a), 0.40 * math.sin(a)
    return 0.40 - 0.09 * dent_amount(Vector((x, y, z)))

def rust_patch(name, a0, a1, z0, z1, na, nz, mat, seed):
    """Curved rust decal shell hugging the dented body surface, 4 mm proud.
    Angles from +X; the outline is ragged: boundary grid verts are jittered
    in angle / height with fixed-seed noise, so the patch reads as a stain,
    not a rectangle. Open shell — its boundary edges are intentional."""
    bm = bmesh.new()
    grid = []
    for j in range(nz + 1):
        row = []
        for i in range(na + 1):
            a = a0 + (a1 - a0) * i / na
            z = z0 + (z1 - z0) * j / nz
            if i in (0, na):  # ragged left/right edge: jitter angle
                n = noise3(math.cos(a) * 5 + seed, math.sin(a) * 5, z * 6, seed)
                a += 0.05 * max(-1.0, min(1.0, n)) * (1 if i == 0 else -1)
            if j in (0, nz):  # ragged top/bottom edge: jitter height
                n = noise3(a * 6, z * 6 + seed, seed * 1.7, seed)
                z += 0.02 * max(-1.0, min(1.0, n)) * (1 if j == 0 else -1)
            r = dent_surface_radius(a, z) + 0.004
            row.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        grid.append(row)
    bm.verts.ensure_lookup_table()
    for j in range(nz):
        for i in range(na):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    box_uv(obj)
    return obj

# 1. Body: straight drum, r 0.40, z 0..1.00, capped bottom, open top (lid covers).
#    56 segments + extra rings in the dent zone (v2: 40 segments, faceted dent).
o = lathe('Barrel_Body', [(0.0, 0.38), (0.05, 0.40), (0.28, 0.40), (0.35, 0.40),
                          (0.38, 0.40), (0.45, 0.40), (0.55, 0.40), (0.65, 0.40),
                          (0.72, 0.40), (0.75, 0.40),
                          (0.82, 0.40), (0.95, 0.40), (1.00, 0.395)],
          56, M_body, cap_bottom=True, cap_top=False)
displace(o, dent_displace)
cyl_uv(o); meshes.append(o); static_names.append(o.name)

# 1b. Rust decal shells (replace the v2 per-face rust rectangle).
o = rust_patch('Barrel_RustPatch', math.radians(-55), math.radians(55),
               0.34, 0.76, 24, 12, M_rust, 3.1)
meshes.append(o); static_names.append(o.name)
o = rust_patch('Barrel_RustPatch2', math.radians(190), math.radians(230),
               0.55, 0.80, 10, 6, M_rust, 7.7)
meshes.append(o); static_names.append(o.name)

# 1c. Rust drips hanging below the dent (thin vertical streaks on the surface).
for k, (ang_deg, zc, h) in enumerate(((8, 0.40, 0.14), (-12, 0.36, 0.10), (0, 0.44, 0.08))):
    a = math.radians(ang_deg)
    r = dent_surface_radius(a, zc) - 0.002
    o = J.cyl('Barrel_Drip%d' % k, (r * math.cos(a), r * math.sin(a), zc),
              0.008, h, M_rust, PAL['metal_d'], verts=8)
    smooth(o); cyl_uv(o); meshes.append(o); static_names.append(o.name)

# 1d. Vertical weld seam on the back (-X) side, slightly proud of the shell.
o = J.box('Barrel_Seam', (-0.398, 0, 0.50), (0.008, 0.025, 0.95), M_metal,
          PAL['metal_d'])
box_uv(o); meshes.append(o); static_names.append(o.name)

# 2. Rolling hoops (2x torus) + bottom chime ring, dented along with the body.
for name, z in (('Barrel_HoopLo', 0.25), ('Barrel_HoopHi', 0.78)):
    o = J.torus(name, (0, 0, z), 0.40, 0.016, M_metal, PAL['metal_d'], 28, 5)
    displace(o, dent_displace)
    smooth(o); box_uv(o); meshes.append(o); static_names.append(o.name)
o = J.torus('Barrel_Chime', (0, 0, 0.05), 0.40, 0.012, M_metal, PAL['metal_d'], 28, 5)
displace(o, dent_displace)
smooth(o); box_uv(o); meshes.append(o); static_names.append(o.name)

# 3. Domed lid, z 1.00..1.015. MOVABLE (lid assembly): hinge pivot LID_PIVOT.
o = lathe('Barrel_Lid', [(1.00, 0.395), (1.008, 0.39), (1.013, 0.34),
                         (1.015, 0.20), (1.015, 0.02)], 32, M_body,
          cap_bottom=False, cap_top=True)
cyl_uv(o); meshes.append(o)
PIVOTS[o.name] = LID_PIVOT; movable_names.append(o.name)

# 3b. Lid rim ring (drum top edge — static, part of the body, not the lid).
o = J.torus('Barrel_Rim', (0, 0, 1.00), 0.398, 0.012, M_metal, PAL['metal_d'], 32, 5)
smooth(o); box_uv(o); meshes.append(o); static_names.append(o.name)

# 3c. Lid bolts (6x, part of the lid assembly — same hinge pivot).
for k in range(6):
    a = math.radians(60 * k)
    o = J.cyl('Barrel_Bolt%d' % k, (0.30 * math.cos(a), 0.30 * math.sin(a), 1.016),
              0.012, 0.014, M_metal, PAL['metal_d'], verts=10)
    smooth(o); cyl_uv(o); meshes.append(o)
    PIVOTS[o.name] = LID_PIVOT; movable_names.append(o.name)

# 4. Bung caps on the lid (part of the lid assembly — same hinge pivot).
for name, loc in (('Barrel_BungA', (0.22, 0.0, 1.018)),
                  ('Barrel_BungB', (-0.22, 0.0, 1.018))):
    o = J.cyl(name, loc, 0.035, 0.02, M_metal, PAL['metal_d'], verts=12)
    smooth(o); cyl_uv(o); meshes.append(o)
    PIVOTS[name] = LID_PIVOT; movable_names.append(name)

# 5. Slanted grab handle on the lid: bent tube arch, top bar slanted
#    (left end higher than right), max z ~1.054 incl. tube radius.
#    MOVABLE: own pivot HANDLE_PIVOT, swings about X (+/-80 deg).
o = tube_curve('Barrel_Handle', [(-0.14, 0.0, 1.012), (-0.10, 0.0, 1.038),
                                 (0.10, 0.0, 1.030), (0.14, 0.0, 1.012)],
               0.016, M_metal, res=10, bev_seg=5)
box_uv(o); meshes.append(o)
PIVOTS[o.name] = HANDLE_PIVOT; movable_names.append(o.name)

# 5b. Handle mounting plates (part of the lid assembly — same hinge pivot).
for name, x in (('Barrel_HandlePlateL', -0.14), ('Barrel_HandlePlateR', 0.14)):
    o = J.box(name, (x, 0, 1.014), (0.07, 0.05, 0.012), M_metal, PAL['metal_d'])
    box_uv(o); meshes.append(o)
    PIVOTS[name] = LID_PIVOT; movable_names.append(name)

GROUPS = {'Rig_Movable': movable_names, 'Static': static_names}
rep = finish_and_export(ASSET_ID, meshes, TARGET_DIMS, TRI_GOAL,
                        extra={'materials': ['Barrel_Body', 'Barrel_Rust', 'Barrel_Metal']},
                        pivots=PIVOTS, groups=GROUPS, bake_transform=True)
print('DONE', rep)
