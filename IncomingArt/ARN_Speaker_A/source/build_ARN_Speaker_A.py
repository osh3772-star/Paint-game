# ARN_Speaker_A HQ rebuild from scratch (Blender 4.2, metric, Z-up, -Y front)
# 1.40 x 0.80 x 1.80 m, target ~8,000 tri. PBR image textures.
# Two-stage harbour speaker: two cones tilted toward the centre, bracket.
#
# Rigging (2026-12-17 cleanup pass, see rig() below):
# - Moving parts: Cone0 / Cone1 (diaphragms). Each Cone parents its DustCap
#   and Surround, so the diaphragm pumps as one.
#   Pivot: cone centre, Blender (0, -0.345, 0.60) / (0, -0.345, 1.14)
#   = Unity (0, 0.60, 0.345) / (0, 1.14, 0.345) - already the object origin.
#   Axis: cone local Z (facing axis, Unity local Z) - pump in/out.
# - BaffleRing / GrillRing stay static (mounted on the baffle, not the cone).
# - Static: Body, BasePlinth, Baffle, RearPanel, Bracket, Arm0/1, Bolt0-3,
#   Vent0-2, Badge, Cable.
#
# Seating fixes (2026-12-17): the top U-bracket legs ended 0.04 m above the
# cabinet top (floating); the leg ends are now at z 1.44, embedded 0.02 m
# into the cabinet top (1.46). The rear cable mid-point floated 0.005 m off
# the cabinet back; it is now at y 0.318, embedded in the back face (0.31).
import sys, os, math, json, subprocess, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jd_hq as J
import bpy
from mathutils import Matrix, Vector

ID = 'ARN_Speaker_A'
BASE = '/home/hatch/jellydrift/IncomingArt/' + ID
TEX = BASE + '/textures'
ROOT = '/home/hatch/jellydrift'

# Top U-bracket: legs reach into the cabinet top (z 1.46) instead of floating.
BRACKET_POINTS = [(-0.45, 0, 1.44), (-0.45, 0, 1.66), (0, 0, 1.70),
                  (0.45, 0, 1.66), (0.45, 0, 1.44)]
# Rear cable: mid-point seated against the cabinet back face (y 0.31).
CABLE_POINTS = [(0.30, 0.31, 0.30), (0.38, 0.318, 0.18), (0.44, 0.34, 0.06)]

def cone_profile():
    prof = [(0.0, 0.105), (0.03, 0.104), (0.06, 0.098), (0.085, 0.088)]
    for i in range(1, 19):
        r = 0.085 + (0.27 - 0.085) * i / 18
        u = i / 18
        z = 0.088 * (1 - u) + 0.008 * math.sin(u * math.pi * 3) * (1 - u)
        prof.append((r, z))
    prof += [(0.26, -0.012), (0.15, -0.012), (0.05, -0.008), (0.0, -0.008)]
    return prof

def build():
    J.new_scene()
    rubber = J.mat_pbr('rubber', TEX)
    metal = J.mat_pbr('metal_corr', TEX)
    shell = J.mat_pbr('shell', TEX)
    # NOTE: no 'signal' material here (2026-12-17 cleanup) - it was loaded but
    # never assigned to any mesh, leaving 4 orphan texture images in the .blend.
    gold = J.mat_pbr('gold', TEX)
    objs = []
    def add(o):
        J.mark_asset(o)
        objs.append(o)
        return o
    # Body: cabinet (main mesh) + plinth
    add(J.bevel_box('Body', (0, 0, 0.80), (1.24, 0.62, 1.32), metal, bevel=0.07, bevel_seg=4))
    add(J.bevel_box('BasePlinth', (0, 0, 0.07), (1.34, 0.74, 0.14), rubber, bevel=0.02, bevel_seg=3))
    # front baffle panel (proud of the cabinet)
    add(J.bevel_box('Baffle', (0, -0.315, 0.82), (1.14, 0.05, 1.22), shell, bevel=0.02, bevel_seg=2))
    # rear panel
    add(J.bevel_box('RearPanel', (0, 0.30, 0.80), (1.10, 0.03, 1.20), rubber, bevel=0.01, bevel_seg=2))
    # two cones, tilted toward the centre (lower tips up, upper tips down)
    for i, (z, tilt) in enumerate(((0.60, 80), (1.14, 100))):
        R = Matrix.Rotation(math.radians(tilt), 4, 'X')
        c = J.lathe('Cone%d' % i, cone_profile(), 32, rubber)
        c.location = (0, -0.345, z)
        c.rotation_euler = R.to_euler()
        add(c)
        cap = J.lathe('DustCap%d' % i,
                      [(0, 0.118), (0.03, 0.115), (0.055, 0.102), (0.07, 0.088), (0.075, 0.072),
                       (0.07, 0.06), (0.03, 0.055), (0.0, 0.055)],
                      24, shell)
        cap.location = (0, -0.345, z)
        cap.rotation_euler = R.to_euler()
        add(cap)
        sur = J.torus('Surround%d' % i, (0, 0, 0), 0.27, 0.025, rubber, major_seg=32, minor_seg=8)
        sur.location = (0, -0.345, z)
        sur.rotation_euler = R.to_euler()
        add(sur)
        ring = J.lathe('BaffleRing%d' % i,
                       [(0.27, 0.0), (0.30, 0.0), (0.315, 0.012), (0.30, 0.024), (0.27, 0.024), (0.27, 0.0)],
                       32, metal)
        ring.location = (0, -0.345, z)
        ring.rotation_euler = R.to_euler()
        add(ring)
        grill = J.torus('GrillRing%d' % i, (0, 0, 0), 0.30, 0.008, gold, major_seg=32, minor_seg=6)
        grill.location = (0, -0.345, z)
        grill.rotation_euler = R.to_euler()
        add(grill)
    # gold badge between the cones
    add(J.cyl('Badge', (0, -0.345, 0.87), 0.05, 0.02, gold, verts=24, rot=(math.radians(90), 0, 0)))
    # top handle bracket (U tube, legs seated into the cabinet top)
    add(J.tube('Bracket', BRACKET_POINTS, 0.035, metal, res_u=6, bevel_res=2))
    for i, x in enumerate((-0.63, 0.63)):
        add(J.bevel_box('Arm%d' % i, (x, 0, 1.28), (0.06, 0.50, 0.12), metal,
                        bevel=0.015, bevel_seg=2))
    # baffle bolts
    for i, (x, z) in enumerate(((-0.48, 0.32), (0.48, 0.32), (-0.48, 1.32), (0.48, 1.32))):
        add(J.cyl('Bolt%d' % i, (x, -0.345, z), 0.03, 0.03, gold, verts=6,
                  rot=(math.radians(90), 0, 0), bevel=0.006, bevel_seg=1))
    # rear vent slots
    for i, z in enumerate((1.28, 1.36, 1.44)):
        add(J.bevel_box('Vent%d' % i, (0, 0.305, z), (0.30, 0.03, 0.035), rubber,
                        bevel=0.005, bevel_seg=1))
    # rear cable (seated against the cabinet back, see CABLE_POINTS)
    add(J.tube('Cable', CABLE_POINTS, 0.015, rubber, res_u=6, bevel_res=1))
    return objs

def rig():
    """Rigging pass (2026-12-17 cleanup).
    Each cone diaphragm becomes one moving assembly: Cone{i} parents
    DustCap{i} and Surround{i}. The cone origin is already its centre, on
    the vibration axis, so no origin move is needed. Axis = cone local Z
    (facing axis, Unity local Z). BaffleRing{i} / GrillRing{i} are mounted
    on the baffle and stay static."""
    sc = bpy.context.scene
    for i in range(2):
        cone = sc.objects['Cone%d' % i]
        for n in ('DustCap%d' % i, 'Surround%d' % i):
            ch = sc.objects[n]
            bpy.ops.object.select_all(action='DESELECT')
            ch.select_set(True)
            bpy.context.view_layer.objects.active = cone
            bpy.ops.object.parent_set(type='OBJECT', keep_transform=True)
    bpy.ops.object.select_all(action='DESELECT')

RIG_NOTES = """ARN_Speaker_A rigging (Blender Z-up; Unity = (x, z, -y))
Moving parts (pivot = cone centre, axis = cone local Z, Unity local Z):
- Cone0 (+ DustCap0, Surround0)  pivot Unity (0, 0.60, 0.345)
- Cone1 (+ DustCap1, Surround1)  pivot Unity (0, 1.14, 0.345)
Static: Body, BasePlinth, Baffle, RearPanel, BaffleRing0/1, GrillRing0/1,
Badge, Bracket, Arm0/1, Bolt0-3, Vent0-2, Cable
"""

def main():
    objs = build()
    rig()
    J.tidy_collection(ID)
    J.rig_notes(RIG_NOTES)
    tris, per = J.tri_count(objs)
    dims, mn, mx = J.bounds(objs)
    print('TRIS', tris)
    for k, v in sorted(per.items()):
        print('  ', k, v)
    print('DIMS', [round(d, 3) for d in dims], 'mn', [round(v, 3) for v in mn], 'mx', [round(v, 3) for v in mx])
    J.save_blend(BASE + '/source/%s.blend' % ID)
    J.export_fbx(BASE + '/export/%s.fbx' % ID, objs)
    J.render_all_views(BASE, ID)
    for src, dst in (('front', 'front'), ('side', 'side'), ('back34', 'rear34'), ('thumb', 'thumb')):
        shutil.copy(BASE + '/preview/views/%s.png' % src, BASE + '/preview/%s_%s.png' % (ID, dst))
    subprocess.run(['python3', ROOT + '/scripts/compose_preview.py', BASE + '/preview', ID], check=True)
    with open(BASE + '/source/%s_build.json' % ID, 'w') as f:
        json.dump({'id': ID, 'tris': tris, 'per_object': per,
                   'dims': [round(d, 3) for d in dims]}, f, indent=1)
    print('DONE', ID)

main()
