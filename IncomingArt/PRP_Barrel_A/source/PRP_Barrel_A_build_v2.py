# PRP_Barrel_A v2 — waste oil drum. 0.80 x 0.80 x 1.04 m.
# Origin = lowest bottom centre (Z 0 .. ~1.04). Dented +X side, slanted handle
# bar on the lid. Low saturation (desaturated blue-grey + rust) so it reads
# apart from the recovery capsule; no gold/yellow. PBR textures (jd2_tex.py),
# smooth shading, bevels. Rebuilt from scratch to the new final rules
# (tri budget abolished, ~2400 target).
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '/home/hatch/jellydrift/scripts')
import bpy
import jelly as J
from jd2_lib import (lathe, bevel, smooth, apply_all, cyl_uv, box_uv,
                     make_material, finish_and_export, PAL)

ASSET_ID = 'PRP_Barrel_A'
TRI_GOAL = 2400
TARGET_DIMS = (0.80, 0.80, 1.04)
TEXDIR = '/home/hatch/jellydrift/IncomingArt/%s/export/textures' % ASSET_ID

sc = J.new_scene()
M_body = make_material('Barrel_Body', TEXDIR)
M_rust = make_material('Barrel_Rust', TEXDIR)
M_metal = make_material('Barrel_Metal', TEXDIR)
meshes = []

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

# 1. Body: straight drum, r 0.40, z 0..1.00, capped bottom, open top (lid covers).
o = lathe('Barrel_Body', [(0.0, 0.38), (0.05, 0.40), (0.28, 0.40), (0.35, 0.40),
                         (0.45, 0.40), (0.55, 0.40), (0.65, 0.40), (0.75, 0.40),
                         (0.82, 0.40), (0.95, 0.40), (1.00, 0.395)],
          40, M_body, cap_bottom=True, cap_top=False)
from jd2_lib import displace
displace(o, dent_displace)
# rust material on the faces inside the dent (second slot on the same mesh)
me = o.data
me.materials.append(M_rust)
rust_idx = len(me.materials) - 1
from jd2_lib import noise3
for poly in me.polygons:
    c = poly.center
    # ragged edge: per-face noise breaks the hard rectangle into a rust stain
    ragged = dent_amount(c) * (0.8 + 0.4 * abs(noise3(c.x * 8, c.y * 8, c.z * 8, 3.1)))
    if ragged > 0.62:
        poly.material_index = rust_idx
cyl_uv(o); meshes.append(o)

# 2. Rolling hoops (2x torus), dented along with the body.
for name, z in (('Barrel_HoopLo', 0.25), ('Barrel_HoopHi', 0.78)):
    o = J.torus(name, (0, 0, z), 0.40, 0.016, M_metal, PAL['metal_d'], 28, 5)
    displace(o, dent_displace)
    smooth(o); box_uv(o); meshes.append(o)

# 3. Domed lid, z 1.00..1.015.
o = lathe('Barrel_Lid', [(1.00, 0.395), (1.008, 0.39), (1.013, 0.34),
                         (1.015, 0.20), (1.015, 0.02)], 32, M_body,
          cap_bottom=False, cap_top=True)
cyl_uv(o); meshes.append(o)

# 3b. Lid rim ring.
o = J.torus('Barrel_Rim', (0, 0, 1.00), 0.398, 0.012, M_metal, PAL['metal_d'], 32, 5)
smooth(o); box_uv(o); meshes.append(o)

# 4. Bung caps on the lid.
for name, loc in (('Barrel_BungA', (0.22, 0.0, 1.018)),
                  ('Barrel_BungB', (-0.22, 0.0, 1.018))):
    o = J.cyl(name, loc, 0.035, 0.02, M_metal, PAL['metal_d'], verts=12)
    smooth(o); cyl_uv(o); meshes.append(o)

# 5. Slanted grab handle on the lid: bent tube arch, top bar slanted
#    (left end higher than right), max z ~1.054 incl. tube radius.
from jd2_lib import tube_curve
o = tube_curve('Barrel_Handle', [(-0.14, 0.0, 1.012), (-0.10, 0.0, 1.038),
                                 (0.10, 0.0, 1.030), (0.14, 0.0, 1.012)],
               0.016, M_metal, res=10, bev_seg=5)
box_uv(o); meshes.append(o)

rep = finish_and_export(ASSET_ID, meshes, TARGET_DIMS, TRI_GOAL,
                        extra={'materials': ['Barrel_Body', 'Barrel_Rust', 'Barrel_Metal']})
print('DONE', rep)
