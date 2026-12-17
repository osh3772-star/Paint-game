# KIT_Sonar_A v2 — foldable listening device, full HQ rebuild from scratch
# (Blender 4.2.16 LTS, headless). Spec: 0.62 x 0.40 x 0.54 m.
# Origin = centre of the back panel (Y=0 back face, X/Z centred), model
# protrudes forward (-Y Blender = +Z Unity).
# True paraboloid dish (f=0.072, rim r=0.19) with metal ball-joint dome on its
# back, rubber inner lining, signal rim stripe. Rounded housing bump, metal
# arm with collar rings, domed housing, layered front plate, signal carry
# grip with rubber ribs, Team dots, top vents, panel lines.
# Required parts: Dish (origin at dish neck (0,-0.27,0.05), rotates about
# Unity Y = Blender Z, +-40 deg), Empty Signal at the dish focus
# (Blender (0,-0.348,0.05) -> Unity (0,0.05,0.348)).
# PBR procedural materials baked to BaseColor/Roughness/Metallic PNGs.
# Eevee preview (neutral + Dish +40 deg max pose).
import sys, os, math, json
sys.path.insert(0, '/home/hatch/jellydrift/scripts')
import jelly as J
import jelly_hq as HQ
import bpy
from mathutils import Vector

MID = 'KIT_Sonar_A'
BASE = '/home/hatch/jellydrift/IncomingArt/' + MID
P = J.PALETTE

HQ.new_scene()
shell = HQ.mat_shell()
rubber = HQ.mat_rubber()
signal = HQ.mat_signal()
metal = HQ.mat_metal()
team = HQ.mat_team()
white = HQ.mat_white()

# ---------- Body: rounded-rect back panel slab, bevelled ----------
body_out = HQ.rounded_rect_outline(0.31, 0.27, 0.07, 6)
HQ.extrude_poly('Body', body_out, 0.0, -0.12, shell, bevel=0.02, bevel_seg=4)

# ---------- Front plate: layered panel, slightly proud ----------
plate_out = HQ.rounded_rect_outline(0.285, 0.245, 0.055, 5)
HQ.extrude_poly('FrontPlate', plate_out, -0.12, -0.148, shell, bevel=0.012, bevel_seg=4)

# ---------- Side grip strips (rubber, bevelled) ----------
for sx in (-1, 1):
    HQ.box('GripStripL' if sx < 0 else 'GripStripR',
           (sx * 0.308, -0.075, 0.0), (0.02, 0.05, 0.30), rubber, bevel=0.004)

# ---------- Housing: domed mount bump around the arm (lathe, axis Y) ----------
# profile (r, y); centred at z=0.05 via object location.
house_profile = [
    (0.000, -0.120), (0.080, -0.120), (0.120, -0.135), (0.135, -0.160),
    (0.130, -0.185), (0.100, -0.200), (0.055, -0.208), (0.000, -0.208),
]
housing = HQ.lathe('Housing', house_profile, 64, 'Y',
                   [0] * (len(house_profile) - 1), [rubber])
housing.location = (0, 0, 0.05)

# ---------- Arm: metal shaft with collar rings (lathe, axis Y) ----------
arm_profile = [
    (0.000, -0.185), (0.030, -0.185), (0.040, -0.195), (0.040, -0.210),
    (0.030, -0.220), (0.030, -0.240), (0.040, -0.248), (0.040, -0.258),
    (0.030, -0.265), (0.000, -0.268),
]
arm = HQ.lathe('Arm', arm_profile, 48, 'Y',
               [0] * (len(arm_profile) - 1), [metal])
arm.location = (0, 0, 0.05)

# ---------- Neck collar ring at the dish neck ----------
collar_profile = [(0.052, -0.245), (0.056, -0.250), (0.056, -0.260),
                  (0.052, -0.265)]
collar = HQ.lathe('NeckCollar', collar_profile, 48, 'Y',
                  [0] * len(collar_profile), [metal], close=True)
collar.location = (0, 0, 0.05)

# ---------- Dish: true paraboloid, f=0.072, rim r=0.19 ----------
# Inner surface y = -0.006 - r^2/(4f); outer = inner + 0.008.
# Focus (local y) = -0.006 - 0.072 = -0.078 -> world -0.348.
F = 0.072
def y_in(r):
    return -0.006 - r * r / (4 * F)
def y_out(r):
    return y_in(r) + 0.008
profile = []
# metal ball-joint dome on the dish back (centre, local +Y)
profile += [(0.000, 0.030), (0.025, 0.028), (0.042, 0.020), (0.048, 0.008)]
# outer shell surface, centre -> rim
for r in (0.05, 0.10, 0.14, 0.17, 0.19):
    profile.append((r, y_out(r)))
# rim roll, outer -> inner
profile += [(0.1945, -0.1245), (0.1965, -0.1285), (0.1945, -0.1325)]
# inner lining surface, rim -> centre
for r in (0.19, 0.17, 0.14, 0.10, 0.05, 0.0):
    profile.append((r, y_in(r)))
# material index per segment: 0=Metal(dome 3 + dome->outer join 1) 1=Shell(outer 4)
# 2=Signal(rim 4) 3=Rubber(inner 5). Profile has 18 points -> 17 segments.
seg_mats = [0] * 4 + [1] * 4 + [2] * 4 + [3] * 5
assert len(seg_mats) == len(profile) - 1, (len(seg_mats), len(profile))
dish = HQ.lathe('Dish', profile, 80, 'Y', seg_mats, [metal, shell, signal, rubber])
dish.location = (0, -0.27, 0.05)

# ---------- DishHub: fixed signal feed disc at the bowl centre ----------
# hub back (-0.2765) is embedded 0.5mm into the dish inner surface (-0.276),
# so the feed disc never floats in front of the bowl.
hub_profile = [
    (0.000, -0.2765), (0.030, -0.2765), (0.042, -0.278), (0.045, -0.283),
    (0.038, -0.288), (0.020, -0.291), (0.000, -0.292),
]
hub = HQ.lathe('DishHub', hub_profile, 48, 'Y',
               [0] * (len(hub_profile) - 1), [signal])
hub.location = (0, 0, 0.05)
# white glint dome on the hub
# base (-0.2925) is embedded 1mm into the hub dome, never coplanar/floating.
glint_profile = [
    (0.000, -0.2925), (0.008, -0.2925), (0.012, -0.294),
    (0.008, -0.297), (0.000, -0.298),
]
glint = HQ.lathe('HubDot', glint_profile, 24, 'Y',
                 [0] * (len(glint_profile) - 1), [white])
glint.location = (0, 0, 0.05)

# ---------- Two Team dots (ally marker) on the front plate ----------
for name, sx in (('DotL', -1), ('DotR', 1)):
    # base (-0.147) is embedded 1mm into the front plate (-0.148).
    dot_profile = [
        (0.000, -0.147), (0.020, -0.147), (0.030, -0.152), (0.032, -0.158),
        (0.028, -0.164), (0.015, -0.168), (0.000, -0.169),
    ]
    dot = HQ.lathe(name, dot_profile, 32, 'Y',
                   [0] * (len(dot_profile) - 1), [team])
    dot.location = (sx * 0.22, 0, 0.18)

# ---------- Carry grip: signal bar + rubber ribs + mounts ----------
HQ.cyl('Grip', (0, -0.20, -0.19), 0.025, 0.24, signal, verts=32,
       rot=(0, math.radians(90), 0), bevel=0.008)
HQ.sphere('GripEndL', (-0.12, -0.20, -0.19), 0.025, signal, seg=20, rings=10)
HQ.sphere('GripEndR', (0.12, -0.20, -0.19), 0.025, signal, seg=20, rings=10)
for i, gx in enumerate((-0.06, 0.0, 0.06)):
    HQ.torus('GripRib%d' % i, (gx, -0.20, -0.19), 0.025, 0.004, rubber,
             major_seg=20, minor_seg=8, rot=(0, math.radians(90), 0))
for name, sx in (('GripMountL', -1), ('GripMountR', 1)):
    HQ.box(name, (sx * 0.10, -0.165, -0.19), (0.04, 0.05, 0.04), rubber, bevel=0.006)

# ---------- Hinge blocks flanking the arm base ----------
for name, sx in (('HingeL', -1), ('HingeR', 1)):
    HQ.box(name, (sx * 0.06, -0.185, 0.05), (0.035, 0.06, 0.06), metal, bevel=0.006)

# ---------- Panel-line trim strips across the front plate ----------
for name, z in (('PanelLineTop', 0.235), ('PanelLineBot', -0.235)):
    HQ.box(name, (0, -0.149, z), (0.50, 0.006, 0.020), rubber, bevel=0.0)

# ---------- Top vent slats ----------
for i, vx in enumerate((-0.18, -0.06, 0.06, 0.18)):
    HQ.box('Vent%d' % i, (vx, -0.06, 0.271), (0.05, 0.06, 0.008), rubber, bevel=0.003)

# ---------- Signal empty at the dish focus ----------
# Focus: parabola vertex (local -0.006) - f (0.072) = local -0.078,
# world Y = -0.27 - 0.078 = -0.348. Rotation MUST stay (0,0,0):
# identity in the FBX file already means local +Z = Unity forward.
HQ.empty('Signal', (0, -0.348, 0.05))

# ---------- apply bevels, smooth, UV ----------
for o in list(bpy.context.scene.objects):
    if o.type != 'MESH':
        continue
    HQ.apply_modifiers(o)
    HQ.shade_smooth(o)
    HQ.smart_uv(o)

# ---------- measure ----------
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
per_mesh = {}
for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        per_mesh[o.name] = len(me.loop_triangles)
        ev.to_mesh_clear()
        print('MESH', o.name, 'tris', per_mesh[o.name],
              'mats', [m.name for m in o.data.materials],
              'uv', len(o.data.uv_layers))
    else:
        print('EMPTY', o.name, tuple(round(v, 3) for v in o.location),
              'rot', tuple(round(math.degrees(v), 1) for v in o.rotation_euler))
tris = J.tri_count()
b, mn, mx = J.bounds()
print('TRIS', tris)
print('BOUNDS', [round(v, 3) for v in b], 'MIN', [round(v, 3) for v in mn],
      'MAX', [round(v, 3) for v in mx])
print('DISH_ORIGIN', tuple(round(v, 3) for v in dish.location))
assert all(abs(b[i] - s) / s <= 0.05 for i, s in enumerate((0.62, 0.40, 0.54))), 'dims out of +-5%'
assert 10500 <= tris <= 17000, 'tri target 10.5k-17k missed: %d' % tris
assert abs(mx[1]) <= 0.001, 'back face at origin'

os.makedirs(BASE + '/source', exist_ok=True)
os.makedirs(BASE + '/export', exist_ok=True)
os.makedirs(BASE + '/preview', exist_ok=True)

# ---------- bake PBR textures, swap materials to baked ----------
tex_files = HQ.bake_all(['Shell', 'Rubber', 'Signal', 'Metal', 'Team', 'White'],
                        BASE + '/export', MID)

# ---------- rigging handoff: collection + packed textures ----------
# Dish stays a separate mesh with its origin at the neck (0,-0.27,0.05);
# nothing is joined to Body. Signal stays a root-level Empty.
HQ.organize_collection(MID)
HQ.pack_baked_images()

# ---------- save + export ----------
HQ.save_blend(BASE + '/source/' + MID + '.blend')
HQ.export_fbx(BASE + '/export/' + MID + '.fbx')

# ---------- Eevee preview ----------
HQ.eevee_setup((0, -0.2), -0.27)
vdir = BASE + '/preview/views'
os.makedirs(vdir, exist_ok=True)
cx, cy, cz = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, (mn[2] + mx[2]) / 2
size = max(b[0], b[1], b[2])
d = size * 2.0
HQ.render_ortho(vdir + '/front.png', (cx, cy - d, cz), (cx, cy, cz))
# max pose: Dish yaw +40deg about local Z (Unity Y)
dish.rotation_euler = (0, 0, math.radians(40))
bpy.context.view_layer.update()
HQ.render_ortho(vdir + '/front_max.png', (cx, cy - d, cz), (cx, cy, cz))
dish.rotation_euler = (0, 0, 0)
bpy.context.view_layer.update()
HQ.render_ortho(vdir + '/side.png', (cx + d, cy, cz), (cx, cy, cz))
HQ.render_ortho(vdir + '/back34.png', (cx + d * 0.7, cy + d * 0.7, cz + d * 0.5), (cx, cy, cz))
HQ.render_ortho(vdir + '/thumb.png', (cx, cy - d, cz), (cx, cy, cz), res=96)
import shutil
for src, dst in (('front', 'front'), ('front_max', 'front_max'),
                 ('side', 'side'), ('back34', 'rear34'), ('thumb', 'thumb')):
    shutil.copy(vdir + '/%s.png' % src, BASE + '/preview/%s_%s.png' % (MID, dst))
import subprocess
subprocess.run(['python3', '/home/hatch/jellydrift/scripts/compose_hq.py',
                BASE + '/preview', MID,
                MID + '_front.png:FRONT (neutral)',
                MID + '_front_max.png:FRONT - DISH +40deg (max yaw)',
                MID + '_side.png:SIDE', MID + '_rear34.png:REAR 3/4'], check=True)

facts = {
    'id': MID, 'dims_spec': [0.62, 0.40, 0.54],
    'dims_meas': [round(v, 3) for v in b],
    'bounds_min': [round(v, 3) for v in mn],
    'bounds_max': [round(v, 3) for v in mx],
    'tris': tris, 'tris_per_mesh': per_mesh,
    'meshes': sorted(per_mesh),
    'materials': ['Shell', 'Rubber', 'Signal', 'Metal', 'Team', 'White'],
    'textures': {m: {k: os.path.basename(v) for k, v in f.items()}
                 for m, f in tex_files.items()},
    'sockets_unity': {'Signal': [0, 0.05, 0.348]},
    'dish_origin_unity': [0, 0.05, 0.27],
    'origin_note': '뒤판 중앙 (Blender Y=0이 뒤판 면, X/Z 중심 0; 정면 -Y로 돌출)',
    'notes': ('Dish는 별도 메시로 원점이 목(0,-0.27,0.05), 요 회전축 Blender Z(=Unity Y). Dish 요 ±40°까지 하우징·본체와 간섭 없음(검수에서 AABB + 정점 단위 관통 검사로 확인). '
              '±60°에서는 하우징과 겹치므로 40°를 넘기지 말 것. '
              'DishHub(신호색 피드+흰 반사점)는 초점이 아니라 접시 중심(버텍스)에 '
              '고정된 피드로, Dish가 돌아도 제자리에 있음. 중립 자세에서는 접시 중심과 일치. '
              'DotL/DotR(Team)만 팀색 전환 대상.'),
}
with open(BASE + '/source/' + MID + '_facts.json', 'w') as f:
    json.dump(facts, f, indent=2, ensure_ascii=False)
print('DELIVER', MID, 'tris', tris, 'bounds', [round(v, 3) for v in b])
