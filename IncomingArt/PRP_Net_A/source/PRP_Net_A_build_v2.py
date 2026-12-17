# PRP_Net_A v2 — rubber net + fish-trap pile. 1.80 x 1.40 x 1.10 m.
# Origin = lowest bottom centre (Z 0 .. 1.10). Net weave is a real woven
# texture; the 4 thick dark crossing straps are geometry. PBR textures
# (jd2_tex.py), smooth shading, bevels. Rebuilt from scratch to the new
# final rules (tri budget abolished, ~5700 target).
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '/home/hatch/jellydrift/scripts')
import bpy
import jelly as J
from jd2_lib import (lathe, bevel, smooth, apply_all, cyl_uv, box_uv,
                     make_material, finish_and_export, displace, noise3, PAL)
from mathutils import Matrix, Vector

ASSET_ID = 'PRP_Net_A'
TRI_GOAL = 5700
TARGET_DIMS = (1.80, 1.40, 1.10)
TEXDIR = '/home/hatch/jellydrift/IncomingArt/%s/export/textures' % ASSET_ID

sc = J.new_scene()
M_net = make_material('Net_Rubber', TEXDIR)
M_strap = make_material('Net_Strap', TEXDIR)
M_trap = make_material('Net_Trap', TEXDIR)
M_rope = make_material('Net_Rope', TEXDIR)
M_shell = make_material('Net_Shell', TEXDIR)
M_signal = make_material('Net_Signal', TEXDIR,
                         emission=(0.82, 1.0, 0.28, 1.0), emission_strength=0.5)
meshes = []

# 1. Net mound: displaced, flattened-bottom ellipsoid (the piled net itself).
o = J.sphere('Net_Mound', (0, 0, 0.30), 1.0, M_net, PAL['rubber'], seg=36, rings=18)
o.dimensions = (1.76, 1.36, 0.60)
apply_all(o)
def _mound(v):
    from mathutils import Vector
    c = Vector(v)
    n = noise3(c.x * 2.5, c.y * 2.5, c.z * 3.0, 1.7)
    c = c + Vector((0, 0, 1)) * 0.0
    # push along the ellipsoid normal approx: radial in XY, vertical in Z
    d = Vector((c.x * 0.35, c.y * 0.35, c.z * 0.9))
    if d.length > 1e-6:
        d.normalize()
        c = c + d * (0.045 * n)
    if c.z < 0.0:
        c.z = 0.0
    return c
displace(o, _mound)
smooth(o); cyl_uv(o); meshes.append(o)

# 2. Four thick dark crossing straps over the mound: near-horizontal elliptical
#    rings hugging the mound flank (steep tilts dug below the ground before).
strap_defs = [
    ('Net_Strap0', 0.40, (0.21, 0.0, 0.0), (1.06, 0.82, 1.0)),
    ('Net_Strap1', 0.42, (-0.21, 0.0, 0.0), (1.06, 0.82, 1.0)),
    ('Net_Strap2', 0.38, (0.0, 0.21, 0.0), (1.06, 0.82, 1.0)),
    ('Net_Strap3', 0.44, (0.0, -0.21, 0.0), (1.04, 0.82, 1.0)),
]
for name, zc, rot, scl in strap_defs:
    o = J.torus(name, (0, 0, zc), 0.75, 0.055, M_strap, PAL['rubber'], 32, 5, rot=rot)
    o.scale = scl
    smooth(o); box_uv(o); meshes.append(o)

# 3. Fish traps (tongbal): lathed body + dark mouth disc + 3 ribs + 6 rods.
def build_trap(tag):
    parts = []
    body = lathe(tag + '_Body', [(-0.375, 0.26), (-0.30, 0.28), (0.25, 0.28),
                                 (0.32, 0.24), (0.375, 0.16)], 24, M_trap,
                 cap_bottom=True, cap_top=False)
    cyl_uv(body); parts.append(body)
    # dark interior disc just inside the mouth
    bpy.ops.mesh.primitive_circle_add(vertices=24, radius=0.15, fill_type='NGON',
                                      location=(0, 0, 0.30))
    disc = bpy.context.active_object
    disc.name = tag + '_Mouth'
    disc.data.materials.append(M_net)
    smooth(disc); box_uv(disc); parts.append(disc)
    for k, z in enumerate((-0.20, 0.05, 0.25)):
        r = J.torus('%s_Rib%d' % (tag, k), (0, 0, z), 0.285, 0.014, M_trap, PAL['metal'], 20, 4)
        smooth(r); box_uv(r); parts.append(r)
    for k in range(6):
        a = math.radians(60 * k)
        rod = J.cyl('%s_Rod%d' % (tag, k), (0.29 * math.cos(a), 0.29 * math.sin(a), 0.0),
                    0.012, 0.62, M_trap, PAL['metal'], verts=8)
        smooth(rod); cyl_uv(rod); parts.append(rod)
    return parts

def place(parts, rot, trans):
    R = Matrix(Euler(rot, 'XYZ').to_matrix())
    T = Vector(trans)
    for o in parts:
        o.location = R @ Vector(o.location) + T
        o.rotation_euler = rot

from mathutils import Euler
trap1 = build_trap('Net_TrapA')
place(trap1, (0, math.pi / 2, 0), (0.1, 0, 0.78))   # axis Z -> X (lying along X)
meshes.extend(trap1)

trap2 = build_trap('Net_TrapB')
place(trap2, (math.radians(50), 0, math.radians(30)), (-0.45, -0.1, 0.52))
meshes.extend(trap2)

# 4. Rope coils.
for name, loc, rot in (('Net_RopeA', (0.55, -0.35, 0.50), (0.2, 0.0, 0.4)),
                       ('Net_RopeB', (-0.62, -0.28, 0.49), (-0.3, 0.2, 0.0))):
    o = J.torus(name, loc, 0.16, 0.045, M_rope, PAL['shell'], 28, 6, rot=rot)
    smooth(o); box_uv(o); meshes.append(o)

# 5. Float balls tucked into the net.
for name, loc, mat in (('Net_BallA', (0.62, 0.28, 0.55), M_shell),
                       ('Net_BallB', (-0.15, 0.45, 0.60), M_signal),
                       ('Net_BallC', (-0.68, 0.12, 0.50), M_shell)):
    o = J.sphere(name, loc, 0.09, mat, PAL['shell'], seg=16, rings=10)
    smooth(o); box_uv(o); meshes.append(o)

rep = finish_and_export(ASSET_ID, meshes, TARGET_DIMS, TRI_GOAL,
                        extra={'materials': ['Net_Rubber', 'Net_Strap', 'Net_Trap',
                                             'Net_Rope', 'Net_Shell', 'Net_Signal']})
print('DONE', rep)
