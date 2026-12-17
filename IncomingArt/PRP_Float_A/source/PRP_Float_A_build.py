# PRP_Float_A v3 — pointed outer buoy reading currents. 0.90 x 0.90 x 1.70 m.
# Origin = waterline centre. Z: -0.30 (submerged pointed ballast tip) .. +1.40 (mast top).
# Signal Empty at the very top (0, 0, 1.40), rotation 0 (file local +Z = Unity +Z).
# No gold/yellow anywhere. PBR textures (jd2_tex.py), smooth shading, bevels.
#
# v3 changes over v2 (quality + rigging pass, 2026-12-17):
# - Reflector: bigger crossed plates (0.38 x 0.20 m, was 0.30 x 0.18) in Signal
#   lime, mounted on the mast just above the cone tip so they read at 96 px
#   (v2 plates were half-buried in the cone and read as dots).
# - Portholes enlarged (r 0.055 -> 0.07) + metal rim rings; fins widened
#   (0.12 -> 0.16) and set slightly prouder; mast collar + beacon base ring;
#   12 rivet studs around the seam ring.
# - Rigging: Mast / Beacon / ReflX / ReflY are separate meshes with their
#   origin (pivot) on the mast axis — see PIVOTS. Static parts keep identity
#   transforms. Collections: Rig_Movable / Static / Sockets.
# - FBX export keeps v2 behaviour (bake_space_transform=True): pivots live
#   in the .blend + README, not in the FBX — bake=False was tried and
#   rejected because it writes a -90 deg X rotation on every node and turns
#   the Signal's local +Z from forward into up. Deterministic: no randomness here.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '/home/hatch/jellydrift/scripts')
import bpy
import jelly as J
from jd2_lib import (lathe, bevel, smooth, apply_all, cyl_uv, box_uv,
                     make_material, finish_and_export, PAL)

ASSET_ID = 'PRP_Float_A'
TRI_GOAL = 7200
TARGET_DIMS = (0.90, 0.90, 1.70)
TEXDIR = '/home/hatch/jellydrift/IncomingArt/%s/export/textures' % ASSET_ID

# Rigging pivots (Blender coords): part origin = pivot; rotation axis + range.
# Mast: base of mast — tilt about X/Y (sway) or spin about Z.
# Beacon: own centre — spin about Z (flash housing).
# ReflX/ReflY: mast axis at plate centre — spin about Z together.
PIVOTS = {
    'Float_Mast': (0, 0, 1.27),
    'Float_Beacon': (0, 0, 1.345),
    'Float_ReflX': (0, 0, 1.29),
    'Float_ReflY': (0, 0, 1.29),
}
RIG_MOVABLE = list(PIVOTS)

sc = J.new_scene()
M_shell = make_material('Float_Shell', TEXDIR)
M_rubber = make_material('Float_Rubber', TEXDIR)
M_metal = make_material('Float_Metal', TEXDIR)
M_team = make_material('Float_Team', TEXDIR)
M_signal = make_material('Float_Signal', TEXDIR,
                         emission=(0.82, 1.0, 0.28, 1.0), emission_strength=0.3)
M_ballast = make_material('Float_Ballast', TEXDIR)
meshes = []
static_names = []

# 1. Submerged pointed ballast: apex -0.30 -> r 0.42 at the waterline.
o = lathe('Float_Ballast', [(-0.30, 0.005), (-0.24, 0.10), (-0.14, 0.24),
                            (-0.05, 0.35), (0.0, 0.42)], 40, M_ballast,
          cap_bottom=True, cap_top=False)
cyl_uv(o); meshes.append(o); static_names.append(o.name)

# 2. Main hull: gentle bulge, tumblehome shoulder to the cone seam.
o = lathe('Float_Hull', [(0.0, 0.42), (0.06, 0.445), (0.20, 0.45), (0.35, 0.45),
                         (0.55, 0.45), (0.75, 0.445), (0.88, 0.42), (0.90, 0.40)],
          40, M_shell, cap_bottom=False, cap_top=False)
cyl_uv(o); meshes.append(o); static_names.append(o.name)

# 3. Waterline collar ring (dark rubber torus).
o = J.torus('Float_Collar', (0, 0, 0.03), 0.44, 0.02, M_rubber, PAL['rubber'], 40, 6)
smooth(o); box_uv(o); meshes.append(o); static_names.append(o.name)

# 4. Team band (white; game multiplies team colour), 0.48..0.62, slightly proud.
o = J.cyl('Float_TeamBand', (0, 0, 0.55), 0.462, 0.14, M_team, PAL['team_w'], verts=40)
smooth(o); cyl_uv(o); meshes.append(o); static_names.append(o.name)

# 4b. Dark rubber edge strips framing the team band.
for name, z in (('Float_BandEdgeLo', 0.475), ('Float_BandEdgeHi', 0.625)):
    o = J.torus(name, (0, 0, z), 0.455, 0.012, M_rubber, PAL['rubber'], 40, 5)
    smooth(o); box_uv(o); meshes.append(o); static_names.append(o.name)

# 5. Junction trim ring at the hull / cone seam (z=0.90).
o = J.torus('Float_SeamRing', (0, 0, 0.90), 0.43, 0.02, M_rubber, PAL['rubber'], 40, 6)
smooth(o); box_uv(o); meshes.append(o); static_names.append(o.name)

# 5b. Rivet studs around the seam ring (12x, proud of the ring surface).
for k in range(12):
    a = math.radians(30 * k)
    o = J.sphere('Float_Rivet%d' % k, (0.448 * math.cos(a), 0.448 * math.sin(a), 0.90),
                 0.012, M_metal, PAL['metal'], seg=8, rings=6)
    smooth(o); box_uv(o); meshes.append(o); static_names.append(o.name)

# 6. Pointed upper cone, convex curve, r 0.40 -> 0.045, z 0.90..1.28.
o = lathe('Float_TopCone', [(0.90, 0.40), (1.00, 0.33), (1.10, 0.24),
                            (1.18, 0.15), (1.24, 0.08), (1.28, 0.045)],
          40, M_shell, cap_bottom=False, cap_top=True)
cyl_uv(o); meshes.append(o); static_names.append(o.name)

# 6b. Mast collar at the cone tip (rubber ring the mast sits in).
o = J.torus('Float_MastCollar', (0, 0, 1.28), 0.045, 0.01, M_rubber, PAL['rubber'], 20, 5)
smooth(o); box_uv(o); meshes.append(o); static_names.append(o.name)

# 7. Mast, corroded teal metal, z 1.27..1.36. MOVABLE: pivot at its base.
o = J.cyl('Float_Mast', (0, 0, 1.315), 0.04, 0.09, M_metal, PAL['metal'], verts=24)
smooth(o); cyl_uv(o); meshes.append(o)

# 8. Signal beacon ball, centre z=1.345, r=0.055 -> top exactly 1.40.
#    MOVABLE: pivot at its centre (spin about Z).
o = J.sphere('Float_Beacon', (0, 0, 1.345), 0.055, M_signal, PAL['signal'], seg=20, rings=12)
smooth(o); box_uv(o); meshes.append(o)

# 8b. Beacon base ring (metal, around the beacon's lower half).
o = J.torus('Float_BeaconRing', (0, 0, 1.31), 0.05, 0.008, M_metal, PAL['metal'], 20, 5)
smooth(o); box_uv(o); meshes.append(o); static_names.append(o.name)

# 9. Radar-reflector cross plates on the mast, Signal lime so they read at
#    96 px. Centred z=1.29 (just above the cone tip), 0.38 wide x 0.16 tall;
#    the beacon ball sits through their crossing. MOVABLE: pivot on mast axis.
for name, rot in (('Float_ReflX', (0, 0, 0)), ('Float_ReflY', (0, 0, math.pi / 2))):
    o = J.box(name, (0, 0, 1.29), (0.38, 0.02, 0.16), M_signal, PAL['signal'], rot=rot)
    bevel(o, 0.008, 2); box_uv(o); meshes.append(o)

# 10. Four current fins around the hull at 45 deg diagonals, beveled.
#     Widened vs v2 (0.12 -> 0.16 tangential) so they read as fins, not strips.
for k, ang in enumerate((45, 135, 225, 315)):
    a = math.radians(ang)
    o = J.box('Float_Fin%d' % k, (0.45 * math.cos(a), 0.45 * math.sin(a), 0.62),
              (0.06, 0.16, 0.46), M_metal, PAL['metal'], rot=(0, 0, a))
    bevel(o, 0.008, 2); box_uv(o); meshes.append(o); static_names.append(o.name)

# 11. Four recessed portholes (dark discs) at the cardinal points, z=0.30.
#     Enlarged vs v2 (r 0.055 -> 0.07) + metal rim ring each.
for k, ang in enumerate((0, 90, 180, 270)):
    a = math.radians(ang)
    # Euler XYZ: R = Rz(a) * Ry(90deg) maps the cylinder axis (local Z) to radial.
    o = J.cyl('Float_Port%d' % k, (0.448 * math.cos(a), 0.448 * math.sin(a), 0.30),
              0.07, 0.012, M_rubber, PAL['rubber'], verts=20, rot=(0, math.pi / 2, a))
    smooth(o); box_uv(o); meshes.append(o); static_names.append(o.name)
    o = J.torus('Float_PortRim%d' % k, (0.452 * math.cos(a), 0.452 * math.sin(a), 0.30),
                0.072, 0.010, M_metal, PAL['metal'], 20, 5, rot=(0, math.pi / 2, a))
    smooth(o); box_uv(o); meshes.append(o); static_names.append(o.name)

# Signal socket: empty at mast top, rotation (0,0,0). Do NOT rotate it.
J.empty('Signal', (0, 0, 1.40))

GROUPS = {'Rig_Movable': RIG_MOVABLE, 'Static': static_names, 'Sockets': ['Signal']}
rep = finish_and_export(ASSET_ID, meshes, TARGET_DIMS, TRI_GOAL,
                        extra={'materials': ['Float_Shell', 'Float_Rubber', 'Float_Metal',
                                             'Float_Team', 'Float_Signal', 'Float_Ballast']},
                        pivots=PIVOTS, groups=GROUPS, bake_transform=True)
print('DONE', rep)
