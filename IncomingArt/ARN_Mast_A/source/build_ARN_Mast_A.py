# ARN_Mast_A HQ rebuild from scratch (Blender 4.2, metric, Z-up, -Y front)
# 1.40 x 1.00 x 5.20 m, target ~10,000 tri. PBR image textures.
# Curved tapering light mast, 3 heads, low base. No real lights.
#
# Rigging (2026-12-17 cleanup pass, see rig() below):
# - Moving parts: Head0/Head1/Head2 (lamp heads). Each Head parents its
#   Lens, HeadRim and HeadArm, so one head assembly tilts as a unit.
#   Pivot: HeadArm centre = the arm/bar joint, e.g. Head0 Blender
#   (-0.470, -0.305, 4.913) = Unity (-0.470, 4.913, 0.305).
#   Axis: head local X (left-right hinge, Unity local X) - tilt up/down.
#   Side heads keep their static 20 deg yaw; tilt is about local X.
# - Static: Body, BaseStep, BaseDome, Pole, CollarLow/Mid/High, HeadBar,
#   Cable, BaseBolt0-3.
#
# Cable seating (2026-12-17 fix): the front cable used to float 20-80 mm off
# the pole surface mid-height. Its control points are now set from the pole
# centreline minus (pole radius at that height + 0.012), so the 0.018-radius
# tube lies on the pole, slightly embedded (see CABLE_POINTS).
import sys, os, math, json, subprocess, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jd_hq as J
import bpy
from mathutils import Matrix, Vector

ID = 'ARN_Mast_A'
BASE = '/home/hatch/jellydrift/IncomingArt/' + ID
TEX = BASE + '/textures'
ROOT = '/home/hatch/jellydrift'

# Cable control points hugging the pole front (pole radius 0.15 tapering
# 1.0 -> 0.6; cable radius 0.018, centre 0.012 outside the pole surface).
CABLE_POINTS = [(0, -0.162, 0.35), (0, -0.192, 1.6), (0, -0.282, 3.2), (0, -0.421, 4.80)]

def head_rot(yaw_deg, tilt_down=12):
    return Matrix.Rotation(math.radians(yaw_deg), 4, 'Z') @ Matrix.Rotation(
        math.radians(90 + tilt_down), 4, 'X')

def build():
    J.new_scene()
    rubber = J.mat_pbr('rubber', TEX)
    metal = J.mat_pbr('metal_corr', TEX)
    shell = J.mat_pbr('shell', TEX)
    signal = J.mat_pbr('signal', TEX)
    gold = J.mat_pbr('gold', TEX)
    objs = []
    def add(o):
        J.mark_asset(o)
        objs.append(o)
        return o
    # Body: base plinth (main mesh)
    add(J.bevel_box('Body', (0, 0, 0.09), (1.40, 0.86, 0.18), metal, bevel=0.03, bevel_seg=3))
    add(J.bevel_box('BaseStep', (0, 0, 0.26), (1.06, 0.66, 0.16), rubber, bevel=0.025, bevel_seg=3))
    # domed foot collar where the pole meets the base
    add(J.lathe('BaseDome', [(0.0, 0.30), (0.22, 0.30), (0.24, 0.33), (0.20, 0.40),
                             (0.15, 0.44), (0.13, 0.46), (0.0, 0.46)], 40, metal))
    # curved tapered pole (bends toward -Y / front as it rises)
    add(J.tube('Pole', [(0, 0, 0.40), (0, -0.05, 1.6), (0, -0.17, 3.2), (0, -0.32, 4.85)],
               0.15, metal, res_u=24, bevel_res=4,
               taper=[(0, 1.0), (0.5, 0.8), (1, 0.6)]))
    # collars along the pole
    for name, z, y, major, mat in (('CollarLow', 1.55, -0.05, 0.145, gold),
                                   ('CollarMid', 2.90, -0.17, 0.130, rubber),
                                   ('CollarHigh', 4.15, -0.27, 0.110, signal)):
        add(J.torus(name, (0, y, z), major, 0.028, mat, major_seg=32, minor_seg=8))
    # curved crossbar at the top
    add(J.tube('HeadBar', [(-0.52, -0.30, 4.92), (-0.26, -0.34, 4.98), (0, -0.35, 4.99),
                           (0.26, -0.34, 4.98), (0.52, -0.30, 4.92)],
               0.055, metal, res_u=8, bevel_res=3))
    # 3 lamp heads
    housing_prof = [(0.0, 0.0), (0.10, 0.0), (0.16, 0.015), (0.19, 0.05), (0.20, 0.10),
                    (0.195, 0.15), (0.18, 0.185), (0.165, 0.20), (0.16, 0.19),
                    (0.175, 0.165), (0.185, 0.12), (0.18, 0.06), (0.14, 0.02),
                    (0.07, 0.005), (0.0, 0.005)]
    lens_prof = [(0.0, 0.175), (0.08, 0.172), (0.14, 0.16), (0.175, 0.14), (0.18, 0.12),
                 (0.17, 0.105), (0.09, 0.10), (0.0, 0.10)]
    for i, (x, y, z, yaw) in enumerate(((-0.45, -0.36, 4.90, 20),
                                        (0.0, -0.37, 4.92, 0),
                                        (0.45, -0.36, 4.90, -20))):
        R = head_rot(yaw)
        h = J.lathe('Head%d' % i, housing_prof, 28, metal)
        h.location = (x, y, z)
        h.rotation_euler = R.to_euler()
        add(h)
        ln = J.lathe('Lens%d' % i, lens_prof, 28, shell)
        ln.location = (x, y, z)
        ln.rotation_euler = R.to_euler()
        add(ln)
        rim = J.torus('HeadRim%d' % i, (0, 0, 0), 0.19, 0.012, signal, major_seg=28, minor_seg=6)
        rim.location = Vector((x, y, z)) + (R @ Vector((0, 0, 0.16)))
        rim.rotation_euler = R.to_euler()
        add(rim)
        arm = J.bevel_box('HeadArm%d' % i, (0, 0, 0), (0.08, 0.08, 0.20), rubber,
                          bevel=0.015, bevel_seg=2)
        arm.location = Vector((x, y, z)) + (R @ Vector((0, 0, -0.06)))
        arm.rotation_euler = R.to_euler()
        add(arm)
    # cable running up the front of the pole (seated on the pole, see CABLE_POINTS)
    add(J.tube('Cable', CABLE_POINTS, 0.018, rubber, res_u=8, bevel_res=2))
    # 4 hex anchor bolts on the base
    for i, (x, y) in enumerate(((-0.52, -0.30), (0.52, -0.30), (-0.52, 0.30), (0.52, 0.30))):
        add(J.cyl('BaseBolt%d' % i, (x, y, 0.195), 0.035, 0.05, gold, verts=6,
                  bevel=0.008, bevel_seg=1))
    return objs

def rig():
    """Rigging pass (2026-12-17 cleanup).
    Each lamp head becomes one moving assembly: Head{i} parents Lens{i},
    HeadRim{i} and HeadArm{i}. The pivot is moved from the housing centre to
    the HeadArm centre (the arm/bar joint), so tilting the head rotates it
    about its mount instead of its middle. Axis = head local X (Unity local
    X, left-right hinge). Origins are set BEFORE parenting so the children
    keep their world transforms."""
    sc = bpy.context.scene
    for i in range(3):
        head = sc.objects['Head%d' % i]
        pivot = sc.objects['HeadArm%d' % i].location.copy()
        sc.cursor.location = pivot
        bpy.ops.object.select_all(action='DESELECT')
        head.select_set(True)
        bpy.context.view_layer.objects.active = head
        bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
        for n in ('Lens%d' % i, 'HeadRim%d' % i, 'HeadArm%d' % i):
            ch = sc.objects[n]
            bpy.ops.object.select_all(action='DESELECT')
            ch.select_set(True)
            bpy.context.view_layer.objects.active = head
            bpy.ops.object.parent_set(type='OBJECT', keep_transform=True)
    bpy.ops.object.select_all(action='DESELECT')

RIG_NOTES = """ARN_Mast_A rigging (Blender Z-up; Unity = (x, z, -y))
Moving parts (pivot = arm/bar joint, axis = head local X, Unity local X):
- Head0 (+ Lens0, HeadRim0, HeadArm0)  pivot Unity (-0.470, 4.913, 0.305)
- Head1 (+ Lens1, HeadRim1, HeadArm1)  pivot Unity (0, 4.933, 0.311)
- Head2 (+ Lens2, HeadRim2, HeadArm2)  pivot Unity (0.470, 4.913, 0.305)
Static: Body, BaseStep, BaseDome, Pole, CollarLow, CollarMid, CollarHigh,
HeadBar, Cable, BaseBolt0-3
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
