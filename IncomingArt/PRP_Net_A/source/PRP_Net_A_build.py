# PRP_Net_A v3 — rubber net + fish-trap pile. 1.80 x 1.40 x 1.10 m.
# Origin = lowest bottom centre (Z 0 .. 1.10). Net weave is a real woven
# texture; the 4 thick dark crossing straps are geometry. PBR textures
# (jd2_tex.py), smooth shading, bevels.
#
# v3 changes over v2 (quality + rigging pass, 2026-12-17):
# - Mound reads dark at distance: Net_Rubber texture lightened (#283952 ->
#   #3E5878, stronger weave contrast, stronger normal) in jd2_tex.py, plus
#   bright rope work on top (drape rope across the mound, 3rd coil, 6 rope
#   knots sitting on the mound surface, 4th float ball, balls enlarged
#   r 0.09 -> 0.11) so the pile keeps a light/dark rhythm from far away.
# - Traps: funnel cone inside each mouth (visible through the mouth disc);
#   funnel + all trap parts share the trap-centre pivot.
# - Rigging: each trap's parts share one pivot at the trap centre (roll the
#   whole trap about its long axis); rope coils + float balls pivot at their
#   own centres. Static parts (mound, straps) keep identity transforms.
# - Collections: Rig_Movable / Static. FBX export keeps v2 behaviour
#   (bake_space_transform=True): pivots live in the .blend + README, not
#   in the FBX (bake=False was tried and rejected — it breaks the Signal
#   axis mapping).
#   Deterministic: no randomness here (noise is fixed-seed math in jd2_lib).
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '/home/hatch/jellydrift/scripts')
import bpy
import jelly as J
from jd2_lib import (lathe, bevel, smooth, apply_all, cyl_uv, box_uv,
                     make_material, finish_and_export, displace, noise3, PAL,
                     tube_curve)
from mathutils import Matrix, Vector

ASSET_ID = 'PRP_Net_A'
TRI_GOAL = 8500
TARGET_DIMS = (1.80, 1.40, 1.10)
TEXDIR = '/home/hatch/jellydrift/IncomingArt/%s/export/textures' % ASSET_ID

# Trap pivots (Blender coords): every part of a trap shares its centre pivot.
TRAP_A_PIVOT = (0.1, 0, 0.78)
TRAP_B_PIVOT = (-0.45, -0.1, 0.52)

sc = J.new_scene()
M_net = make_material('Net_Rubber', TEXDIR)
M_strap = make_material('Net_Strap', TEXDIR)
M_trap = make_material('Net_Trap', TEXDIR)
M_rope = make_material('Net_Rope', TEXDIR)
M_shell = make_material('Net_Shell', TEXDIR)
M_signal = make_material('Net_Signal', TEXDIR,
                         emission=(0.82, 1.0, 0.28, 1.0), emission_strength=0.5)
meshes = []
static_names = []
movable_names = []
PIVOTS = {}

def mound_z(x, y):
    """Z of the mound ellipsoid surface at (x, y); mound centre (0,0,0.30),
    radii (0.88, 0.68, 0.30). Used to sit knots / drape ends on the surface."""
    q = 1.0 - (x / 0.88) ** 2 - (y / 0.68) ** 2
    return 0.30 + 0.30 * math.sqrt(max(0.0, q))

# 1. Net mound: displaced, flattened-bottom ellipsoid (the piled net itself).
o = J.sphere('Net_Mound', (0, 0, 0.30), 1.0, M_net, PAL['rubber'], seg=36, rings=18)
o.dimensions = (1.76, 1.36, 0.60)
apply_all(o)
def _mound(v):
    from mathutils import Vector
    c = Vector(v)
    n = noise3(c.x * 2.5, c.y * 2.5, c.z * 3.0, 1.7)
    # push along the ellipsoid normal approx: radial in XY, vertical in Z
    d = Vector((c.x * 0.35, c.y * 0.35, c.z * 0.9))
    if d.length > 1e-6:
        d.normalize()
        c = c + d * (0.045 * n)
    if c.z < 0.0:
        c.z = 0.0
    return c
displace(o, _mound)
smooth(o); cyl_uv(o); meshes.append(o); static_names.append(o.name)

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
    smooth(o); box_uv(o); meshes.append(o); static_names.append(o.name)

# 3. Fish traps (tongbal): lathed body + dark mouth disc + funnel + 3 ribs + 6 rods.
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
    # funnel cone behind the mouth: narrow throat the fish pass through.
    # Open lathe, mouth rim (z=0.30, r=0.15) -> throat (z=0.05, r=0.015).
    funnel = lathe(tag + '_Funnel', [(0.30, 0.15), (0.20, 0.09), (0.10, 0.04),
                                     (0.05, 0.015)], 24, M_trap,
                   cap_bottom=False, cap_top=False)
    cyl_uv(funnel); parts.append(funnel)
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
place(trap1, (0, math.pi / 2, 0), TRAP_A_PIVOT)   # axis Z -> X (lying along X)
meshes.extend(trap1)
trap2 = build_trap('Net_TrapB')
place(trap2, (math.radians(50), 0, math.radians(30)), TRAP_B_PIVOT)
meshes.extend(trap2)
for o in trap1:
    PIVOTS[o.name] = TRAP_A_PIVOT
    movable_names.append(o.name)
for o in trap2:
    PIVOTS[o.name] = TRAP_B_PIVOT
    movable_names.append(o.name)

# 4. Rope coils. MOVABLE: pivot at own centre (spin flat about Z).
for name, loc, rot in (('Net_RopeA', (0.55, -0.35, 0.50), (0.2, 0.0, 0.4)),
                       ('Net_RopeB', (-0.62, -0.28, 0.49), (-0.3, 0.2, 0.0)),
                       ('Net_RopeC', (0.05, 0.55, 0.50), (0.3, 0.1, 0.2))):
    o = J.torus(name, loc, 0.16, 0.045, M_rope, PAL['shell'], 28, 6, rot=rot)
    smooth(o); box_uv(o); meshes.append(o)
    PIVOTS[name] = loc; movable_names.append(name)

# 4b. Drape rope across the mound top: ends + middle sit on the mound surface
#     (z from mound_z + 0.03 so the tube rests on the net, never floats).
drape_pts = [(-0.70, 0.25, mound_z(-0.70, 0.25) + 0.03),
             (-0.30, 0.10, mound_z(-0.30, 0.10) + 0.03),
             (0.20, -0.10, mound_z(0.20, -0.10) + 0.03),
             (0.65, -0.25, mound_z(0.65, -0.25) + 0.03)]
o = tube_curve('Net_RopeDrape', drape_pts, 0.028, M_rope, res=10, bev_seg=5)
box_uv(o); meshes.append(o); static_names.append(o.name)

# 4c. Rope knots scattered on the mound surface (light accents that break
#     up the dark mound from far away). Flat tori, tube sunk into the net.
for k, (kx, ky) in enumerate(((0.45, 0.30), (-0.50, 0.25), (0.10, 0.50),
                              (-0.20, -0.45), (0.55, -0.35), (-0.65, -0.15))):
    o = J.torus('Net_Knot%d' % k, (kx, ky, mound_z(kx, ky) + 0.005),
                0.04, 0.016, M_rope, PAL['shell'], 12, 5, rot=(0, 0, math.radians(60 * k)))
    smooth(o); box_uv(o); meshes.append(o); static_names.append(o.name)

# 5. Float balls tucked into the net. MOVABLE: pivot at own centre (roll).
#    Enlarged vs v2 (r 0.09 -> 0.11) + a 4th ball for the far-view rhythm.
for name, loc, mat in (('Net_BallA', (0.62, 0.28, 0.55), M_shell),
                       ('Net_BallB', (-0.15, 0.45, 0.60), M_signal),
                       ('Net_BallC', (-0.68, 0.12, 0.50), M_shell),
                       ('Net_BallD', (0.30, -0.50, 0.52), M_shell)):
    o = J.sphere(name, loc, 0.11, mat, PAL['shell'], seg=16, rings=10)
    smooth(o); box_uv(o); meshes.append(o)
    PIVOTS[name] = loc; movable_names.append(name)

GROUPS = {'Rig_Movable': movable_names, 'Static': static_names}
rep = finish_and_export(ASSET_ID, meshes, TARGET_DIMS, TRI_GOAL,
                        extra={'materials': ['Net_Rubber', 'Net_Strap', 'Net_Trap',
                                             'Net_Rope', 'Net_Shell', 'Net_Signal']},
                        pivots=PIVOTS, groups=GROUPS, bake_transform=True)
print('DONE', rep)
print('TRAP_AXES trapA long axis = world X; trapB long axis = R(50deg X, 30deg Z) @ (0,0,1)')
