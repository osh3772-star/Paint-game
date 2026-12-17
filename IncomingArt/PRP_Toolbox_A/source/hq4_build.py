# COPY of ~/jellydrift/hq4/build_hq4.py (rigpass 2026-12-17) placed in source/
# so the .blend in this folder is reproducible from here. On the home PC, adjust
# the absolute VM paths before running: ROOT, the compose_preview.py path in
# deliver(), and the results path HQ4. hq4_lib.py sits next to this file.
"""HQ4 rebuild from scratch: ARN_Flag_A, KIT_Shield_A, KIT_Pulse_A, PRP_Toolbox_A.
PBR textures (baked PIL textures in textures/), smooth shading, subdivision/bevel,
curved silhouettes. No vertex-color-only materials, no box/cylinder look.
Run: ~/blender/blender -b --python build_hq4.py

RIGPASS 2026-12-17 (rig-friendly tidy pass, geometry kept, no redesign):
- Dimension margins: every size that sat within 5 mm of its +5% limit was pulled
  at least 5 mm inside the limit (Flag D/H, Shield W/D/H, Pulse D, Toolbox D).
  Socket positions and moving-part origins were NOT moved.
- Floating parts fixed: Shield TeamCore assembly (was 28 mm off the shell plates,
  now stem-anchored into the back panel); Pulse FootL/FootR (were floating ~20 mm
  off the drum, now embedded in the drum, still touching the ground plane).
- Names: role-readable, no duplicates (ShellL/ShellR, GripL/GripR, FootL/FootR,
  VentL_*/VentR_*, StrapTop/StrapBottom, HingeLeafL/HingeLeafR).
- Collections: Body (static) / Moving_Vane / Moving_Rotor / Sockets per model.
- Legacy scripts in source/ (batch3_c.py, hq3_c.py) are NOT the generator of the
  current .blend; this file is. Copies live in each model's source/ as hq4_build.py.
"""
import sys, os, math, json, shutil, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hq4_lib as J
import bpy

ROOT = '/home/hatch/jellydrift/IncomingArt'
HQ4 = '/home/hatch/jellydrift/hq4'
RESULTS = []
R = math.radians

# ---------------- ARN_Flag_A  1.00 x 0.30 x 2.60, target ~4000 tri ----------------
def build_flag(m):
    # lathed foot (rubber) + metal pole, tapered, with collars
    # BaseFoot: lathed rubber foot. RIGPASS: max radius 0.155 -> 0.152 so depth
    # D 0.310 -> 0.304 (limit 0.315, was only 5 mm margin). Width is set by Vane.
    J.lathe('BaseFoot', (0, 0, 0), [(0.001, 0.0), (0.15, 0.0), (0.152, 0.015),
            (0.11, 0.05), (0.075, 0.09), (0.06, 0.13), (0.055, 0.15)],
            segments=48, mat=m['rubber'], axis='Z')
    J.torus('FootRing', (0, 0, 0.05), 0.115, 0.012, m['metal_dark'], 24, 6)
    J.lathe('Pole', (0, 0, 0), [(0.055, 0.13), (0.052, 0.6), (0.047, 1.2),
            (0.042, 1.9), (0.037, 2.56)], segments=32, mat=m['metal_teal'], axis='Z')
    J.torus('CollarLow', (0, 0, 0.18), 0.058, 0.010, m['metal_dark'], 24, 6)
    J.torus('CollarMid', (0, 0, 1.20), 0.048, 0.009, m['metal_dark'], 24, 6)
    J.rbox('CollarBase', (0, 0, 0.18), (0.17, 0.17, 0.06), m['metal_dark'], bev=0.01)
    J.rbox('PivotBlock', (0, 0, 2.02), (0.16, 0.16, 0.07), m['metal_dark'], bev=0.01)
    # finial: lathed gold ball + signal tip
    J.lathe('Cap', (0, 0, 0), [(0.001, 2.56), (0.05, 2.57), (0.075, 2.62),
            (0.06, 2.67), (0.02, 2.69), (0.001, 2.70)], segments=32, mat=m['gold'], axis='Z')
    # CapTip: signal tip on the gold finial. RIGPASS: z 2.71 -> 2.695 so height
    # H 2.725 -> 2.710 (limit 2.73, was only 5 mm margin). Still overlaps Cap (top 2.70).
    J.sphere('CapTip', (0, 0, 2.695), 0.015, m['signal'], seg=12, rings=8)

    # --- Vane: wind-bent curved plate, origin on pole axis, rotates about Blender Z (= Unity Y)
    def bow(x, zl):
        # x local -0.5..0.5, zl local -0.26..0.26; bow in +Y growing toward tip, twist with height
        t = max(0.0, x + 0.5)
        return 0.085 * (t ** 1.6) + 0.035 * (zl / 0.26) * t
    def vane_func(u, v):
        x = (u - 0.5) * 0.98
        zl = (v - 0.5) * 0.52
        return (x, bow(x, zl), zl)
    vane = J.mesh_from_grid('Vane', (0, 0, 2.30), vane_func, 12, 7, m['team_orange'])
    J.subdiv(vane, 1)
    J.apply_modifiers(vane)
    J.solidify(vane, 0.035)
    J.apply_modifiers(vane)
    # two checker holes, actually cut through the curved plate
    for i, x in enumerate((-0.25, 0.25)):
        J.boolean_cut(vane, (x, bow(x, 0.0), 2.30), (0.17, 0.16, 0.17), name='Hole%d' % i)
    J.smooth(vane)
    J.smart_uv(vane)
    # frame rails following the same bow (top/bottom/end strips), joined into Vane
    parts = [vane]
    for zl, tag in ((0.26, 'Top'), (-0.26, 'Bot')):
        def rf(u, v, zl=zl):
            x = (u - 0.5) * 1.0
            return (x, bow(x, zl) + 0.004, zl + (v - 0.5) * 0.045)
        r = J.mesh_from_grid('VaneFrame' + tag, (0, 0, 2.30), rf, 12, 2, m['metal_teal'])
        J.solidify(r, 0.015)
        J.apply_modifiers(r)
        J.smooth(r); J.smart_uv(r)
        parts.append(r)
    for xe, tag in ((-0.49, 'EndL'), (0.49, 'EndR')):
        def ef(u, v, xe=xe):
            zl = (v - 0.5) * 0.52
            return (xe + (u - 0.5) * 0.03, bow(xe, zl) + 0.004, zl)
        e = J.mesh_from_grid('VaneFrame' + tag, (0, 0, 2.30), ef, 2, 8, m['metal_teal'])
        J.solidify(e, 0.015)
        J.apply_modifiers(e)
        J.smooth(e); J.smart_uv(e)
        parts.append(e)
    J.join_into(vane, parts)
    J.smart_uv(vane)

# ---------------- KIT_Shield_A  0.68 x 0.32 x 0.62, target ~10000 tri ----------------
def dome_y(u, v):
    d = (1 - (2*u-1)**2) * (1 - (2*v-1)**2)
    return -0.03 - 0.11 * max(0.0, d) ** 0.8

def build_shield(m):
    J.rbox('Body', (0, -0.01, 0), (0.68, 0.06, 0.62), m['shell'], bev=0.015)
    # two overlapping curved shell plates with growth rings
    # Two overlapping curved shell plates. RIGPASS names: Plate0/Plate1 -> ShellL/ShellR
    # (sx -1 = screen-left seen from the front, +1 = screen-right).
    for i, sx in enumerate((-1, 1)):
        cx = sx * 0.13
        yoff = -0.012 if i == 1 else 0.0  # right plate sits proud so the overlap seam reads
        def pf(u, v, cx=cx):
            return ((u - 0.5) * 0.42, dome_y(u, v), (v - 0.5) * 0.58)
        plate = J.mesh_from_grid(('ShellL' if i == 0 else 'ShellR'), (cx, yoff, 0), pf, 26, 20, m['shell'])
        J.solidify(plate, 0.02)
        J.apply_modifiers(plate)
        J.smooth(plate); J.smart_uv(plate)
        # thin trim outlining each shell plate so the two plates read separately
        trim = J.torus(('ShellTrimL' if i == 0 else 'ShellTrimR'), (cx, -0.035 + yoff, 0), 0.25, 0.006,
                       m['metal_teal'], 40, 6, rot=(R(90), 0, 0))
        trim.scale = (0.84, 1.16, 1.0)
        bpy.context.view_layer.objects.active = trim
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        for j, rr in enumerate((0.10, 0.16)):
            # ring radius in plate-local normalised coords
            uu = rr / 0.21; vv = rr / 0.29
            dd = max(0.0, (1 - uu**2) * (1 - vv**2)) ** 0.8
            ry = -0.03 - 0.11 * dd - 0.001 + yoff
            ring = J.torus('GrowthRing%s_%d' % (('L' if i == 0 else 'R'), j), (cx, ry, 0), rr, 0.011,
                           m['shell'], 40, 6, rot=(R(90), 0, 0))
            ring.scale = (1.0, 1.38, 1.0)
            bpy.context.view_layer.objects.active = ring
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            J.smooth(ring); J.smart_uv(ring)
    # elliptical rim around the whole shield
    # RIGPASS: rim major 0.31 -> 0.307, x-scale 1.10 -> 1.09, so width W 0.713 -> ~0.697
    # (limit 0.714, was only 1 mm margin) and height H 0.648 -> ~0.642 (limit 0.651).
    # Rim still clears the 0.68 x 0.62 Body (half 0.34 / 0.31).
    rim = J.torus('Rim', (0, -0.03, 0), 0.307, 0.014, m['metal_teal'], 48, 8, rot=(R(90), 0, 0))
    rim.scale = (1.09, 1.0, 1.0)
    bpy.context.view_layer.objects.active = rim
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    # team centre: raised orange dome + blue border ring.
    # RIGPASS: the old dome (back disc at y -0.19) floated 28 mm in front of the
    # shell plates (plate front -0.162) - visible gap in the side preview. The new
    # profile is stem-anchored: a r=0.13 stem runs back to y -0.03, inside the Body
    # box (front face -0.04), crossing both shell plates, so the dome is fixed to
    # the back panel. Dome front is now -0.27 (was -0.30); depth D 0.334 -> ~0.304.
    # Signal socket (0, -0.35, 0) is NOT moved.
    J.lathe('TeamCore', (0, 0, 0), [(0.001, -0.03), (0.13, -0.03), (0.135, -0.10),
            (0.14, -0.16), (0.135, -0.20), (0.11, -0.24), (0.05, -0.265), (0.001, -0.27)],
            segments=40, mat=m['team_orange'], axis='Y')
    J.torus('CoreBorder', (0, -0.20, 0), 0.135, 0.012, m['team_blue'], 40, 8, rot=(R(90), 0, 0))
    stud = J.sphere('CoreStud', (0, -0.262, 0), 0.02, m['gold'], seg=16, rings=10)
    stud.scale = (1.0, 0.5, 1.0)
    bpy.context.view_layer.objects.active = stud
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    J.empty('Signal', (0, -0.35, 0))
    # back: shallow curved grip bar (depth budget leaves only ~0.015 behind the plate),
    # straps and hinge kept flush
    def gf(u, v):
        z = (v - 0.5) * 0.26
        return ((u - 0.5) * 0.04, 0.022 + 0.006 * math.sin(math.pi * (z + 0.13) / 0.26),
                z)
    grip = J.mesh_from_grid('HandleGrip', (0, 0, 0), gf, 4, 12, m['metal_teal'])
    J.solidify(grip, 0.006)
    J.apply_modifiers(grip)
    J.smooth(grip); J.smart_uv(grip)
    for i, zz in enumerate((-0.17, 0.17)):
        def sf(u, v, zz=zz):
            return ((u - 0.5) * 0.36, 0.020 + 0.004 * math.sin(math.pi * u), zz + (v - 0.5) * 0.045)
        # RIGPASS names: Strap0 (z -0.17, low) -> StrapBottom, Strap1 -> StrapTop.
        s = J.mesh_from_grid(('StrapBottom' if i == 0 else 'StrapTop'), (0, 0, 0), sf, 16, 3, m['metal_teal'])
        J.solidify(s, 0.006)
        J.apply_modifiers(s)
        J.smooth(s); J.smart_uv(s)
    # RIGPASS names: HingeLeaf0 (x -0.08) -> HingeLeafL, HingeLeaf1 -> HingeLeafR.
    J.rbox('HingeLeafL', (-0.08, 0.024, 0.26), (0.10, 0.016, 0.08), m['metal_dark'], bev=0.004)
    J.rbox('HingeLeafR', (0.08, 0.024, 0.26), (0.10, 0.016, 0.08), m['metal_dark'], bev=0.004)
    J.cyl('HingePin', (0, 0.024, 0.26), 0.007, 0.16, m['metal_teal'], verts=12, rot=(0, R(90), 0))

# ---------------- KIT_Pulse_A  0.54 x 0.48 x 0.56, target ~10000 tri ----------------
def build_pulse(m):
    J.rbox('Body', (0, -0.01, 0), (0.54, 0.06, 0.56), m['shell'], bev=0.015)
    # drum: lathed profile with concentric ripple lips around Blender Y (= Unity Z)
    prof = [(0.001, 0.0), (0.16, 0.0), (0.20, -0.02), (0.215, -0.06), (0.20, -0.10),
            (0.225, -0.14), (0.205, -0.18), (0.23, -0.22), (0.21, -0.26),
            (0.225, -0.30), (0.20, -0.34), (0.16, -0.38), (0.10, -0.40), (0.001, -0.41)]
    J.lathe('Drum', (0, 0, 0), prof, segments=64, mat=m['metal_teal'], axis='Y')
    # side vent rings hugging the drum
    # RIGPASS names: VentRing0 (y -0.10, near body) -> VentRingRear, VentRing1 -> VentRingFront.
    for i, (yy, rr) in enumerate(((-0.10, 0.212), (-0.26, 0.222))):
        J.torus(('VentRingRear' if i == 0 else 'VentRingFront'), (0, yy, 0), rr, 0.009, m['metal_dark'], 56, 8, rot=(R(90), 0, 0))
    # --- Rotor: origin on drum axis, spins about Blender Y (= Unity Z)
    rotor_parts = []
    hub = J.lathe('RotorHub', (0, -0.37, 0), [(0.001, 0.0), (0.07, 0.0), (0.075, -0.03),
                 (0.05, -0.06), (0.001, -0.065)], segments=48, mat=m['signal'], axis='Y')
    rotor_parts.append(hub)
    for k in range(6):
        th = math.radians(k * 60)
        dx, dz = math.cos(th), math.sin(th)
        px, pz = -dz, dx  # in-plane perpendicular (blade width dir)
        def bf(u, v, dx=dx, dz=dz, px=px, pz=pz):
            r = 0.08 + u * 0.12
            w = (v - 0.5) * 0.075 * (1.0 - 0.35 * u)
            twist = -0.035 * u
            return (dx * r + px * w, twist - 0.01, dz * r + pz * w)
        b = J.mesh_from_grid('RotorBlade%d' % k, (0, -0.37, 0), bf, 12, 6, m['metal_teal'])
        J.solidify(b, 0.012)
        J.apply_modifiers(b)
        J.smooth(b); J.smart_uv(b)
        rotor_parts.append(b)
    ring = J.torus('RotorRing', (0, -0.415, 0), 0.19, 0.015, m['metal_dark'], 64, 10, rot=(R(90), 0, 0))
    rotor_parts.append(ring)
    rotor = J.join_into(hub, rotor_parts)
    rotor.name = 'Rotor'
    J.smart_uv(rotor)
    # nozzle: flared open tube + glowing signal core inside.
    # RIGPASS: nozzle profile +0.007 in y and Core -0.42 -> -0.413, so the front
    # (was -0.47) is now -0.463 and depth D 0.501 -> ~0.494 (limit 0.504, was 3 mm
    # margin). Core front stays flush with the nozzle front, as before.
    # Muzzle socket (0, -0.45, 0) and Rotor origin (0, -0.37, 0) are NOT moved.
    J.lathe('Nozzle', (0, 0, 0), [(0.10, -0.373), (0.115, -0.413), (0.13, -0.463),
            (0.11, -0.463), (0.085, -0.393)], segments=40, mat=m['rubber'], axis='Y')
    J.sphere('Core', (0, -0.413, 0), 0.05, m['signal'], seg=20, rings=12)
    J.empty('Muzzle', (0, -0.45, 0))
    # side grips, vent slats, back handle, front feet
    # RIGPASS names: Grip0/Grip1 -> GripL/GripR, Vent0_*/Vent1_* -> VentL_*/VentR_*.
    # Vent slats moved 2 mm inward (x 0.255 -> 0.253) so they embed 3 mm into the
    # grip side instead of 1 mm.
    for i, sx in enumerate((-1, 1)):
        J.rbox(('GripL' if i == 0 else 'GripR'), (sx * 0.20, -0.13, 0), (0.10, 0.26, 0.20), m['rubber'], bev=0.02)
        for j, zz in enumerate((-0.06, 0.0, 0.06)):
            J.rbox('Vent%s_%d' % (('L' if i == 0 else 'R'), j), (sx * 0.253, -0.10, zz), (0.012, 0.16, 0.03),
                   m['metal_dark'], bev=0.003)
    # back handle: shallow curved grip bar (depth budget leaves ~0.015 behind plate)
    def hf(u, v):
        z = (v - 0.5) * 0.26
        return ((u - 0.5) * 0.05, 0.022 + 0.006 * math.sin(math.pi * (z + 0.13) / 0.26), z)
    hb = J.mesh_from_grid('HandleBar', (0, 0, 0), hf, 4, 12, m['metal_teal'])
    J.solidify(hb, 0.006)
    J.apply_modifiers(hb)
    J.smooth(hb); J.smart_uv(hb)
    # RIGPASS: the old feet (x +-0.15, z -0.25, 0.07 x 0.06) floated ~20 mm off the
    # drum (closest corner radial 0.248 vs drum max radius 0.23) - visible gap in the
    # side preview. New feet sit closer in and taller (x +-0.125, z -0.23, 0.09 x 0.10):
    # inner-top corner radial ~0.197 embeds ~0.025 into the drum at y -0.30, while the
    # bottom stays at z -0.28 (ground plane, same as Body bottom). Names FootL/FootR.
    for i, sx in enumerate((-1, 1)):
        J.rbox(('FootL' if i == 0 else 'FootR'), (sx * 0.125, -0.30, -0.23), (0.09, 0.12, 0.10), m['metal_dark'], bev=0.01)

# ---------------- PRP_Toolbox_A  0.84 x 0.46 x 0.42, target ~6000 tri, single Body ----------------
def build_toolbox(m):
    parts = []
    def add(o):
        parts.append(o)
        return o
    lower = add(J.rbox('Lower', (0, 0, 0.15), (0.84, 0.46, 0.30), m['metal_teal'], bev=0.02))
    J.subdiv(lower, 1); J.apply_modifiers(lower)
    lid = add(J.rbox('Lid', (0, 0, 0.36), (0.86, 0.465, 0.12), m['shell'], bev=0.02))
    J.subdiv(lid, 1); J.apply_modifiers(lid)
    add(J.rbox('Seam', (0, 0, 0.305), (0.855, 0.465, 0.025), m['rubber'], bev=0.005))
    # corner guards: 8 rounded bumpers, kept inside the 0.84 x 0.46 footprint
    for sx in (-1, 1):
        for sy in (-1, 1):
            for zz in (0.03, 0.39):
                add(J.sphere('Guard_%d%d_%g' % (sx, sy, zz), (sx * 0.40, sy * 0.20, zz),
                             0.03, m['metal_dark'], seg=12, rings=8))
    # low arched top handle (top stays within +5% height)
    handle = add(J.torus('Handle', (0, 0, 0.36), 0.11, 0.02, m['rubber'], 32, 10, rot=(R(90), 0, 0)))
    handle.scale = (1.0, 0.45, 1.0)
    bpy.context.view_layer.objects.active = handle
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    add(J.rbox('HandleBase', (0, 0, 0.425), (0.30, 0.10, 0.012), m['metal_dark'], bev=0.004))
    add(J.rbox('HandlePost0', (-0.11, 0, 0.415), (0.04, 0.05, 0.03), m['metal_dark'], bev=0.005))
    add(J.rbox('HandlePost1', (0.11, 0, 0.415), (0.04, 0.05, 0.03), m['metal_dark'], bev=0.005))
    # lid ribs: 3 curved strips across the lid top
    for i, yy in enumerate((-0.12, 0.0, 0.12)):
        def lf(u, v, yy=yy):
            return ((u - 0.5) * 0.70, yy + (v - 0.5) * 0.03,
                    0.42 + 0.006 * math.sin(math.pi * u))
        rib = add(J.mesh_from_grid('LidRib%d' % i, (0, 0, 0), lf, 16, 2, m['metal_teal']))
        J.solidify(rib, 0.006)
        J.apply_modifiers(rib)
        J.smooth(rib); J.smart_uv(rib)
    # front latches (-Y face) + back hinges (+Y face), kept inside depth budget.
    # RIGPASS: whole front stack moved +0.003..0.006 in y (LatchPin -0.240 -> -0.234
    # was the depth driver at -0.248): depth D 0.4805 -> ~0.4745 (limit 0.483, was
    # 2.5 mm margin). Every part still embeds >= 0.003 into the Lower front face.
    for i, sx in enumerate((-1, 1)):
        add(J.rbox('Latch%d' % i, (sx * 0.22, -0.229, 0.30), (0.09, 0.016, 0.10), m['metal_dark'], bev=0.005))
        add(J.rbox('Clasp%d' % i, (sx * 0.22, -0.233, 0.36), (0.07, 0.012, 0.06), m['gold'], bev=0.004))
        add(J.cyl('LatchPin%d' % i, (sx * 0.22, -0.234, 0.335), 0.008, 0.09, m['metal_teal'],
                verts=10, rot=(0, R(90), 0)))
        add(J.rbox('Hinge%d' % i, (sx * 0.22, 0.226, 0.30), (0.08, 0.012, 0.08), m['metal_dark'], bev=0.005))
    # front panel border frame
    for xx in (-0.30, 0.30):
        add(J.rbox('FrameV_%g' % xx, (xx, -0.230, 0.20), (0.02, 0.008, 0.24), m['metal_dark'], bev=0.003))
    add(J.rbox('FrameH', (0, -0.230, 0.31), (0.62, 0.008, 0.02), m['metal_dark'], bev=0.003))
    # spanner relief on +X side face: flat handle + open-end head with notch
    add(J.rbox('SpannerHandle', (0.428, 0, 0.20), (0.015, 0.06, 0.26), m['gold'], bev=0.004))
    head = add(J.cyl('SpannerHead', (0.428, 0, 0.335), 0.055, 0.015, m['gold'],
                   verts=24, rot=(0, R(90), 0)))
    J.boolean_cut(head, (0.428, 0, 0.385), (0.03, 0.04, 0.03), name='SpannerNotch')
    # nameplate + rivets on front face
    add(J.rbox('Nameplate', (0, -0.231, 0.18), (0.24, 0.012, 0.09), m['gold'], bev=0.004))
    for sx in (-1, 1):
        for zz in (0.15, 0.21):
            add(J.sphere('Rivet_%d_%g' % (sx, zz), (sx * 0.10, -0.234, zz), 0.007,
                         m['metal_dark'], seg=8, rings=6))
    # front panel grooves + feet
    for zz in (0.08, 0.12):
        add(J.rbox('Groove_%g' % zz, (0, -0.231, zz), (0.50, 0.008, 0.018), m['rubber'], bev=0.003))
    for sx in (-1, 1):
        for sy in (-1, 1):
            add(J.rbox('Foot_%d%d' % (sx, sy), (sx * 0.32, sy * 0.15, 0.015),
                       (0.09, 0.09, 0.03), m['rubber'], bev=0.006))
    # All parts above are joined into ONE static mesh 'Body' (no moving parts by
    # design). Part regions inside Body, for rigging/reference: Lower (base box),
    # Lid (lid), Seam (lid gasket), Guard_* (8 corner bumpers), Handle + HandleBase +
    # HandlePost0/1 (top handle), LidRib0/1/2 (lid ribs), Latch0/1 + Clasp0/1 +
    # LatchPin0/1 (front latches), Hinge0/1 (back hinges), FrameV/FrameH (front
    # frame), SpannerHandle + SpannerHead (side spanner relief, notch cut),
    # Nameplate + Rivet_* (front plate), Groove_* (front grooves), Foot_* (feet).
    # To animate the lid later, rebuild with Lid (+Handle) kept as a separate mesh.
    body = J.join_into(lower, parts)
    body.name = 'Body'
    J.smooth(body)
    J.smart_uv(body)

# ---------------- deliver ----------------
def render_views(mid, base, ground_z, b, mn, mx):
    vdir = base + '/preview/views'
    os.makedirs(vdir, exist_ok=True)
    cx, cy, cz = (mn[0]+mx[0])/2, (mn[1]+mx[1])/2, (mn[2]+mx[2])/2
    size = max(b[0], b[1], b[2])
    d = size * 2.2
    J.render_view(vdir + '/front.png', (cx, cy - d, cz), (cx, cy, cz))
    J.render_view(vdir + '/side.png', (cx + d, cy, cz), (cx, cy, cz))
    J.render_view(vdir + '/back34.png', (cx + d*0.7, cy + d*0.7, cz + d*0.5), (cx, cy, cz))
    J.render_view(vdir + '/thumb.png', (cx, cy - d, cz), (cx, cy, cz), res=(96, 64))
    return (cx, cy, cz, d)

# Rig-friendly collections: static Body / moving part / Sockets (empties).
# Names here are the FBX names Astra will rig against - keep them stable.
COLLECTIONS = {
    'ARN_Flag_A': [('Body', ['BaseFoot', 'FootRing', 'Pole', 'CollarLow', 'CollarMid',
                             'CollarBase', 'PivotBlock', 'Cap', 'CapTip']),
                   ('Moving_Vane', ['Vane'])],
    'KIT_Shield_A': [('Body', ['Body', 'ShellL', 'ShellR', 'ShellTrimL', 'ShellTrimR',
                               'GrowthRingL_0', 'GrowthRingL_1', 'GrowthRingR_0',
                               'GrowthRingR_1', 'Rim', 'TeamCore', 'CoreBorder',
                               'CoreStud', 'HandleGrip', 'StrapBottom', 'StrapTop',
                               'HingeLeafL', 'HingeLeafR', 'HingePin']),
                     ('Sockets', ['Signal'])],
    'KIT_Pulse_A': [('Body', ['Body', 'Drum', 'VentRingRear', 'VentRingFront', 'Nozzle', 'Core',
                             'GripL', 'GripR', 'VentL_0', 'VentL_1', 'VentL_2',
                             'VentR_0', 'VentR_1', 'VentR_2', 'HandleBar',
                             'FootL', 'FootR']),
                    ('Moving_Rotor', ['Rotor']),
                    ('Sockets', ['Muzzle'])],
    'PRP_Toolbox_A': [('Body', ['Body'])],
}

def organize(mid):
    """Move objects out of the scene root collection into the named collections."""
    root = bpy.context.scene.collection
    for cname, names in COLLECTIONS.get(mid, []):
        coll = bpy.data.collections.new(cname)
        bpy.context.scene.collection.children.link(coll)
        for n in names:
            o = bpy.data.objects.get(n)
            if o is None:
                print('ORGANIZE MISSING', mid, n)
                continue
            coll.objects.link(o)
            try:
                root.objects.unlink(o)
            except RuntimeError:
                pass  # was not directly linked in the scene root collection

def deliver(mid, dims, target, build, notes, origin_note, ground_z):
    base = ROOT + '/' + mid
    texdir = base + '/textures'
    J.new_scene()
    mats = J.pbr_materials(texdir)
    build(mats)
    organize(mid)
    tris = J.tri_count()
    pt = J.part_tris()
    b, mn, mx = J.bounds()
    for name, t in sorted(pt.items()):
        print('  PART', mid, name, t)
    os.makedirs(base + '/source', exist_ok=True)
    os.makedirs(base + '/export', exist_ok=True)
    os.makedirs(base + '/preview', exist_ok=True)
    J.save_blend(base + '/source/' + mid + '.blend')
    J.export_fbx(base + '/export/' + mid + '.fbx')
    J.add_lights(ground_z)
    c = render_views(mid, base, ground_z, b, mn, mx)
    # moving-part max pose (front view), then restore
    pose = None
    if mid == 'ARN_Flag_A':
        vane = bpy.data.objects.get('Vane')
        vane.rotation_euler.z += R(45)
        J.render_view(base + '/preview/views/vane_max.png', (c[0], c[1] - c[3], c[2]), (c[0], c[1], c[2]))
        vane.rotation_euler.z -= R(45)
        pose = 'Vane +45deg'
    if mid == 'KIT_Pulse_A':
        rotor = bpy.data.objects.get('Rotor')
        rotor.rotation_euler.y += R(35)
        J.render_view(base + '/preview/views/rotor_max.png', (c[0], c[1] - c[3], c[2]), (c[0], c[1], c[2]))
        rotor.rotation_euler.y -= R(35)
        pose = 'Rotor +35deg'
    # copy views to flat preview files + compose 1200x800 sheet
    pdir = base + '/preview'
    for src, dst in (('front', 'front'), ('side', 'side'), ('back34', 'rear34'), ('thumb', 'thumb')):
        shutil.copy(pdir + '/views/%s.png' % src, pdir + '/%s_%s.png' % (mid, dst))
    if pose:
        src = 'vane_max' if mid == 'ARN_Flag_A' else 'rotor_max'
        shutil.copy(pdir + '/views/%s.png' % src, pdir + '/%s_%s.png' % (mid, src))
    subprocess.run(['python3', '/home/hatch/jellydrift/scripts/compose_preview.py', pdir, mid], check=True)
    meshes = [o.name for o in bpy.context.scene.objects if o.type == 'MESH']
    sock = {}
    for o in bpy.context.scene.objects:
        if o.type == 'EMPTY':
            sock[o.name] = J.unity_pos(o.location)
    texfiles = sorted(os.listdir(texdir)) if os.path.isdir(texdir) else []
    with open(base + '/README.md', 'w') as f:
        f.write('# %s\n\n' % mid)
        f.write('- 제작 도구: Blender 4.2.16 LTS (헤드리스, bpy 스크립트)\n')
        f.write('- 소스: 외부 에셋 없음. 전부 새로 모델링한 오리지널. 기존 게임 캐릭터/마크/무기/지도 및 추출 파일 미사용.\n')
        f.write('- 지정 치수(W x D x H): %.2f x %.2f x %.2f m\n' % dims)
        f.write('- 실측 치수(W x D x H): %.3f x %.3f x %.3f m\n' % (b[0], b[1], b[2]))
        f.write('- 삼각형 LOD0: %d (목표 약 %d, 상한 폐기·고퀄 재설계), LOD1: 없음\n' % (tris, target))
        f.write('- 메시 수: %d (%s)\n' % (len(meshes), ', '.join(meshes)))
        f.write('- 재질: PBR 텍스처 (shell, rubber, metal_teal, metal_dark, signal, gold, team_orange, team_blue 중 사용). 스무스 셰이딩 + 서브디비전/베벨.\n')
        f.write('- 텍스처: textures/ (%s)\n' % ', '.join(texfiles))
        f.write('- 소켓 (Unity 기준 위치 x, y, z): %s\n' % (json.dumps(sock, ensure_ascii=False) if sock else '없음'))
        f.write('- 가동 각도/간섭 주의: %s\n' % notes)
        if pose:
            f.write('- 가동 포즈 미리보기: preview/%s_%s.png (%s)\n' % (mid, 'vane_max' if mid == 'ARN_Flag_A' else 'rotor_max', pose))
        f.write('- 원점: %s\n' % origin_note)
        f.write('- 미리보기: Eevee (조명·그림자), 1200x800 시트 + 정면/측면/뒤 3/4/96px 축소.\n')
    RESULTS.append({'id': mid, 'dims_spec': dims, 'dims_meas': [round(v, 3) for v in b],
                    'tris0': tris, 'target': target, 'meshes': meshes,
                    'sockets_unity': sock, 'textures': texfiles, 'notes': notes, 'pose': pose})
    print('DELIVER', mid, 'tris', tris, 'bounds', [round(v, 3) for v in b])

def main():
    deliver('ARN_Flag_A', (1.00, 0.30, 2.60), 4000, build_flag,
            'Vane 회전축 Y(Unity)=Z(Blender). 체커 구멍 2개 실제 절단. Vane 원점은 기둥 축. '
            '풍향판은 바람에 휘는 곡면 + 메탈 프레임. 전면 재설계(HQ4).',
            '접지면 중앙', 0.0)
    deliver('KIT_Shield_A', (0.68, 0.32, 0.62), 10000, build_shield,
            '움직이는 부품 없음. Signal 앞면(Unity z 0.35). 겹친 두 조개판은 성장 고리가 있는 곡면 껍데기, '
            'Team 중심 돔 + 블루 테두리. 전면 재설계(HQ4).',
            '뒤판 중앙 (정면 -Y 방향으로 돌출)', -0.31)
    deliver('KIT_Pulse_A', (0.54, 0.48, 0.56), 10000, build_pulse,
            'Rotor는 정면 Z(Unity)=Y(Blender) 축 회전. Muzzle은 드럼 끝. 동심원 립이 있는 곡면 드럼, '
            '6날 로터 + 노즐. 전면 재설계(HQ4).',
            '뒤판 중앙 (정면 -Y 방향으로 돌출)', -0.28)
    deliver('PRP_Toolbox_A', (0.84, 0.46, 0.42), 6000, build_toolbox,
            '단일 고정 메시 Body 하나로 합침. 움직이는 부품 없음. 곡면 뚜껑 이음새·걸쇠·모서리 보호대, '
            '측면 스패너 릴리프(노치 절단). 전면 재설계(HQ4).',
            '접지면 중앙', 0.0)
    with open(HQ4 + '/results_hq4.json', 'w') as f:
        json.dump(RESULTS, f, ensure_ascii=False, indent=2)
    print('HQ4 DONE', json.dumps([(r['id'], r['tris0']) for r in RESULTS]))

main()
