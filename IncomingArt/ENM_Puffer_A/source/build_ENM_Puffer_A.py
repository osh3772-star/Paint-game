# build_ENM_Puffer_A.py — HQ rebuild from scratch, Blender 4.2.16, headless
# ENM_Puffer_A: inflated puffer sac, 1.35 x 1.45 x 1.55 m, target ~29k-58k tris
# Parts: Turret (origin at turret base, Unity Y rotation), Muzzle (barrel tip, +Z Unity front)
# All new creation: bpy primitives / lathe / parametric meshes + procedural PBR textures.
#
# v2.1 (2026-12-17) 리깅 친화 정리 + 디테일 보강 — v2를 새로 만드는 게 아니라 검수·정리·보강:
#   * Body 원점을 월드 (0,0,0)으로 (v2는 lathe 시작점 (0,0,0.1)에 있었음) — Unity 임포트 시 Body 피벗=루트
#   * 전 오브젝트를 `<ID>` 이름의 전용 컬렉션으로 이동 (Scene Collection 평탄 구조 해소)
#   * 디테일 추가: 하복부 메탈 범프 8개, 입술 금색 트림 상/하, 하단 그루브 링, 터렛 포신 베이스 금색 칼라
#     (치수·소켓·피벗 불변, 삼각형 +~3k 이내)
#   * 재질 이름은 전 JellyDrift 에셋 공통 HQ 6종(Shell/Dark/Metal/Signal/Gold/Team) 규격이라 바꾸지 않음
#     (verify_hq.py가 부분집합으로 검사, Unity 임포트 시 FBX별 네임스페이스 분리)
# Rigging (검수 완료, verify_hq.py의 PARTS와 동일):
#   * Turret — 피벗(Blender 원점) (0, 0.02, 1.28), 회전축 Blender Z = Unity Y yaw, 가동 ±120° (프리뷰 +90°)
#     피벗은 돔 중심축 위, 포신은 피벗 기준 -Y(Unity +Z 정면) 방향. 최대 자세에서 포신은 본체 상단(1.409m)보다
#     높은 1.44m 높이를 지나가 본체와 간섭 없음. Muzzle Empty는 포신 끝 (Blender (0,-0.69,1.44)).
#   * Body — 정적 메시, 원점 (0,0,0), 루트 Empty ENM_Puffer_A의 자식.
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import jdlib_hq as J


def organize_collection(asset_id, objs):
    """Rig-friendly scene layout (v2.1): move every asset object out of the
    flat Scene Collection into one collection named after the asset ID.
    Cameras/lights created later by the preview renderer stay in the scene
    collection. FBX export is unaffected (explicit object list)."""
    coll = bpy.data.collections.new(asset_id)
    bpy.context.scene.collection.children.link(coll)
    scene_coll = bpy.context.scene.collection
    for o in objs:
        if o.name in scene_coll.objects:
            coll.objects.link(o)
            scene_coll.objects.unlink(o)
    return coll

ASSET = 'ENM_Puffer_A'
BASE = os.path.expanduser(f'~/jellydrift/IncomingArt/{ASSET}')
SRC = os.path.join(BASE, 'source')
EXP = os.path.join(BASE, 'export')
PRV = os.path.join(BASE, 'preview')
for d in (SRC, EXP, PRV):
    os.makedirs(d, exist_ok=True)

J.new_scene()
root = J.root_empty(ASSET)

MATS = J.build_materials(EXP, ASSET, {
    'Shell':  {'base': '#F4F8E8', 'tones': ['#E4EBCF', '#D8E2B8', '#FFFFFF'],
               'rough': 0.55, 'rough_var': 0.25, 'metal': 0.0, 'seed': 11, 'size': 1024},
    'Dark':   {'base': '#18253B', 'tones': ['#0E1626', '#24344F', '#357784'],
               'rough': 0.35, 'rough_var': 0.15, 'metal': 0.15, 'seed': 12, 'size': 1024},
    'Metal':  {'base': '#357784', 'tones': ['#2A5F6B', '#4A8A96', '#6B7C5A'],
               'rough': 0.45, 'rough_var': 0.30, 'metal': 0.75, 'metal_var': 0.20,
               'seed': 13, 'size': 1024},
    'Signal': {'base': '#D1FF48', 'tones': ['#B8E835', '#E4FF7A', '#9AC22A'],
               'rough': 0.30, 'rough_var': 0.15, 'metal': 0.1, 'seed': 14, 'size': 512},
    'Gold':   {'base': '#FFCE47', 'tones': ['#E8B02E', '#FFE08A', '#C98F1B'],
               'rough': 0.30, 'rough_var': 0.20, 'metal': 0.85, 'metal_var': 0.15,
               'seed': 15, 'size': 512},
    'Team':   {'base': '#FFFFFF', 'tones': [], 'rough': 0.5, 'seed': 16, 'size': 256},
})
Shell, Dark, Metal, Signal, Gold, Team = (MATS[k] for k in
    ('Shell', 'Dark', 'Metal', 'Signal', 'Gold', 'Team'))

# ---------- Body (joined) ----------
body_parts = []

# plump sac: lathe, subsurf 2 -> smooth inflated body
profile = [(0.30, 0.00), (0.48, 0.02), (0.58, 0.10), (0.64, 0.30), (0.66, 0.55),
           (0.62, 0.80), (0.55, 1.00), (0.42, 1.15), (0.26, 1.25), (0.10, 1.30),
           (0.0, 1.31)]
sac = J.lathe('sac', profile, (0, 0, 0.10), Shell, segs=64, subsurf_levels=2)
body_parts.append(sac)

# belly scale bumps: flattened metal spheres on the lower belly
for i in range(12):
    az = math.radians(i * 30 + 15)
    pol = math.radians(115 + (i % 3) * 10)  # lower hemisphere
    d = Vector((math.sin(pol) * math.cos(az), math.sin(pol) * math.sin(az), math.cos(pol)))
    pos = Vector((d.x * 0.60, d.y * 0.60, 0.10 + 0.72 + d.z * 0.58))
    b = J.sphere(f'belly{i}', pos, 0.09, (1.0, 1.0, 0.45), Metal, seg=20, rings=10)
    body_parts.append(b)

# v2.1: second row of smaller belly bumps (pol ~100 deg) — fills the bare
# mid-belly band. Same ellipsoid formula; radius 0.07 keeps the outer
# extent (0.60+0.07=0.67) inside the v2 width bbox (0.6984 half-width).
for i in range(8):
    az = math.radians(i * 45 + 22)
    pol = math.radians(100 + (i % 2) * 8)
    d = Vector((math.sin(pol) * math.cos(az), math.sin(pol) * math.sin(az), math.cos(pol)))
    pos = Vector((d.x * 0.60, d.y * 0.60, 0.10 + 0.72 + d.z * 0.58))
    b = J.sphere(f'belly2_{i}', pos, 0.07, (1.0, 1.0, 0.45), Metal, seg=12, rings=6)
    body_parts.append(b)

# spikes: 20 short triangular cones on the upper hemisphere
for i in range(20):
    az = math.radians(i * 18 + (9 if i % 2 else 0))
    pol = math.radians(30 + (i % 4) * 12)
    d = Vector((math.sin(pol) * math.cos(az), math.sin(pol) * math.sin(az), math.cos(pol)))
    pos = Vector((d.x * 0.50, d.y * 0.50, 0.82 + d.z * 0.50)) - d * 0.03
    c = J.cone(f'spike{i}', pos, 0.075, 0.0, 0.17, Dark, verts=3)
    J.orient_cone_to(c, d)
    J.bevel(c, 0.015, 1)
    body_parts.append(c)
# small spike ring near the equator
for i in range(10):
    az = math.radians(i * 36 + 18)
    d = Vector((math.cos(az), math.sin(az), 0.25)).normalized()
    pos = Vector((d.x * 0.58, d.y * 0.58, 0.62)) - d * 0.03
    c = J.cone(f'spikeS{i}', pos, 0.055, 0.0, 0.12, Dark, verts=3)
    J.orient_cone_to(c, d)
    body_parts.append(c)

# square base + dark groove trim
base = J.cube('base', (0, 0, 0.09), (0.95, 0.95, 0.18), Metal, bevel_w=0.04)
body_parts.append(base)
base_groove = J.cube('basegroove', (0, 0, 0.165), (0.99, 0.99, 0.03), Dark)
body_parts.append(base_groove)
# 4 corner feet pads
for sx in (-1, 1):
    for sy in (-1, 1):
        f = J.cube(f'foot{sx}{sy}', (sx * 0.36, sy * 0.36, 0.03), (0.22, 0.22, 0.06),
                   Dark, bevel_w=0.015)
        body_parts.append(f)

# groove rings around the sac
groove = J.torus('groove', (0, 0, 1.05), 0.60, 0.018, Dark, maj_seg=64, min_seg=8)
groove.scale = (0.96, 1.03, 1.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
body_parts.append(groove)
sig_ring = J.torus('sigring', (0, 0, 0.86), 0.635, 0.022, Signal, maj_seg=64, min_seg=8)
sig_ring.scale = (0.97, 1.03, 1.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
body_parts.append(sig_ring)
# v2.1: lower groove ring at z 0.45 — panel definition for the bare lower sac.
# Sac radius there is ~0.655; ring outer extent 0.64*1.03+0.015=0.674 pokes
# out ~0.02 (visible) while staying inside the v2 width bbox (0.6984).
low_groove = J.torus('lowgroove', (0, 0, 0.45), 0.64, 0.015, Dark, maj_seg=64, min_seg=8)
low_groove.scale = (0.97, 1.03, 1.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
body_parts.append(low_groove)

# dorsal fin: flattened, smooth cone tilted back
dfin = J.cone('dorsalfin', (0, 0.52, 1.02), 0.13, 0.0, 0.28, Metal, verts=16)
dfin.scale = (0.35, 1.0, 1.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
J.orient_cone_to(dfin, Vector((0, 0.45, 0.89)))
J.smooth(dfin)
body_parts.append(dfin)

# pectoral fins: flattened smooth cones angled out-down
for i, sx in enumerate((-1, 1)):
    pf = J.cone(f'pecfin{i}', (sx * 0.60, 0.05, 0.78), 0.11, 0.0, 0.22, Metal, verts=16)
    pf.scale = (0.4, 1.0, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    J.orient_cone_to(pf, Vector((sx * 0.8, 0, -0.5)))
    J.smooth(pf)
    body_parts.append(pf)

# mouth: dark recessed band on the front (front = -Y), slightly embedded
mouth = J.cube('mouth', (0, -0.655, 0.60), (0.55, 0.10, 0.15), Dark, bevel_w=0.02)
body_parts.append(mouth)
# lower lip: shell-coloured rounded bar under the mouth
lip = J.cube('lip', (0, -0.66, 0.50), (0.58, 0.08, 0.06), Shell, bevel_w=0.02)
body_parts.append(lip)
# v2.1: gold trim bars above/below the mouth — frames the dark mouth band.
# Bars sit at y -0.665 (front face -0.695), inside the v2 front bbox (-0.7482).
for z in (0.685, 0.515):
    bar = J.cube(f'mouthtrim{z}', (0, -0.665, z), (0.58, 0.06, 0.035), Gold,
                 bevel_w=0.01)
    body_parts.append(bar)

# teeth: 7 small downward cones along the mouth top edge
for i, x in enumerate([-0.24, -0.16, -0.08, 0.0, 0.08, 0.16, 0.24]):
    t = J.cone(f'tooth{i}', (x, -0.685, 0.665), 0.038, 0.0, 0.10, Shell, verts=6,
               rot=(math.pi, 0, 0))
    J.smooth(t)
    body_parts.append(t)

# eyes: one row of 3 dark glossy lens spheres + white specular dots, front
for i, x in enumerate((-0.26, 0.0, 0.26)):
    xl = x / 0.675
    zl = (0.98 - 0.72) / 0.62
    yl = -math.sqrt(max(0.05, 1 - xl * xl - zl * zl))
    y = yl * 0.725
    n = Vector((x / (0.675 ** 2), y / (0.725 ** 2), (0.98 - 0.72) / (0.62 ** 2))).normalized()
    pos = Vector((x, y - 0.005, 0.98))
    e = J.sphere(f'eye{i}', pos, 0.085, (1.0, 1.0, 0.45), Dark, seg=24, rings=12)
    body_parts.append(e)
    dot_pos = pos + n * 0.045 + Vector((0.025, 0, 0.025))
    d = J.sphere(f'eyedot{i}', dot_pos, 0.024, (1, 1, 1), Shell, seg=12, rings=6)
    body_parts.append(d)
    # gold brow ridge above each eye
    brow = J.torus(f'brow{i}', pos + Vector((0, -0.01, 0.09)), 0.095, 0.016, Gold,
                   maj_seg=16, min_seg=6, rot=(math.radians(70), 0, 0))
    body_parts.append(brow)

# Team ring around the upper sac (white; game multiplies team colour)
ring = J.torus('teamring', (0, 0, 0.95), 0.64, 0.08, Team, maj_seg=64, min_seg=10)
ring.scale = (0.97, 1.03, 1.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
body_parts.append(ring)
# Team plate on the flat front face of the square base (flush, no gap)
bplate = J.cube('teamplate', (0, -0.49, 0.09), (0.52, 0.06, 0.12), Team, bevel_w=0.015)
body_parts.append(bplate)

body = J.join(body_parts, 'Body')
J.parent_to(body, root)

# ---------- Turret (separate rigid mesh, origin at its base) ----------
turret_parts = []
t_base = J.cyl('tbase', (0, 0, 0.05), 0.20, 0.10, Metal, verts=32, bevel_w=0.015)
turret_parts.append(t_base)
t_dome = J.sphere('tdome', (0, 0, 0.10), 1.0, (0.19, 0.19, 0.13), Shell, seg=32, rings=16)
J.subsurf(t_dome, 1)
turret_parts.append(t_dome)
# dome rivets
for i in range(8):
    az = math.radians(i * 45)
    rv = J.sphere(f'trivet{i}', (math.cos(az) * 0.16, math.sin(az) * 0.16, 0.16),
                  0.022, (1, 1, 1), Gold, seg=10, rings=6)
    turret_parts.append(rv)
t_barrel = J.cyl('tbarrel', (0, -0.36, 0.16), 0.065, 0.72, Metal, verts=24,
                 rot=(math.pi / 2, 0, 0), bevel_w=0.01)
turret_parts.append(t_barrel)
# v2.1: gold collar where the barrel leaves the dome — hides the barrel/dome
# seam and reads as a gun mount. Sweeps at radius 0.10+0.09=0.19 from the
# yaw axis, same as the dome radius, so it never clips the body.
t_collar = J.torus('tbarrelcollar', (0, -0.10, 0.16), 0.075, 0.015, Gold,
                   maj_seg=24, min_seg=8, rot=(math.pi / 2, 0, 0))
turret_parts.append(t_collar)
t_muzzle_ring = J.torus('tmuz', (0, -0.71, 0.16), 0.078, 0.022, Signal, maj_seg=24, min_seg=8,
                        rot=(math.pi / 2, 0, 0))
turret_parts.append(t_muzzle_ring)
t_brake = J.cyl('tbrake', (0, -0.68, 0.16), 0.092, 0.09, Metal, verts=24,
                rot=(math.pi / 2, 0, 0), bevel_w=0.01)
turret_parts.append(t_brake)
t_sight = J.cyl('tsight', (0, 0.06, 0.26), 0.035, 0.12, Signal, verts=16)
turret_parts.append(t_sight)
t_sight_tip = J.sphere('tsighttip', (0, 0.06, 0.33), 0.04, (1, 1, 0.7), Dark, seg=16, rings=8)
turret_parts.append(t_sight_tip)
t_grip = J.cyl('tgrip', (0.21, 0, 0.10), 0.028, 0.18, Metal, verts=12,
               rot=(0, math.pi / 2, 0))
turret_parts.append(t_grip)
t_team = J.torus('tteam', (0, 0, 0.10), 0.20, 0.04, Team, maj_seg=32, min_seg=8)
turret_parts.append(t_team)
turret = J.join(turret_parts, 'Turret')
turret.location = (0, 0.02, 1.28)
J.parent_to(turret, root)

# ---------- Muzzle empty (barrel tip, Unity +Z front = Blender -Y) ----------
muzzle = J.empty('Muzzle', (0, -0.69, 1.44), parent=root)

# ---------- ground, measure, export ----------
all_objs = [body, turret, muzzle]
dz = J.shift_to_ground(all_objs)
bpy.context.view_layer.update()
# v2.1: Body origin -> world (0,0,0) so the static body pivots exactly at
# the root in Unity. Done AFTER shift_to_ground on purpose: the ground
# shift moves children by dz, so an earlier origin_set would end up at
# (0,0,dz) instead of (0,0,0). Geometry is untouched — only the origin moves.
# (v2 Body origins were Puffer (0,0,0.1), Ray (0,0,0.341), Carillon
# (-0.75,-0.05,0.14).)
J.set_origin(body, (0, 0, 0))
# v2.1: one named collection for the whole asset (see organize_collection).
organize_collection(ASSET, all_objs + [root])
m = J.measure([body, turret])
tris = {o.name: J.tricount(o) for o in (body, turret)}
total_tris = sum(tris.values())
print(f'DIMS {m["dims"]} min={m["min"]} max={m["max"]} ground_shift={dz}')
print(f'TRIS {tris} total={total_tris} target=29000-58000')

blend_path = os.path.join(SRC, f'{ASSET}.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
fbx_path = os.path.join(EXP, f'{ASSET}.fbx')
J.export_fbx(fbx_path, [root, body, turret, muzzle])

# ---------- preview (neutral + max pose: turret yaw 90 deg) ----------
def max_pose(apply=True, saved=None):
    if apply:
        saved = turret.rotation_euler.z
        turret.rotation_euler.z = math.radians(90)
        bpy.context.view_layer.update()
        return saved
    turret.rotation_euler.z = saved
    bpy.context.view_layer.update()
    return None

center = m['center']
size = m['dims']
png = J.render_preview(ASSET, PRV, center, size, max_pose_fn=max_pose)
print(f'PREVIEW {png}')

tex_list = sorted(f for f in os.listdir(EXP) if f.endswith('.png'))
info = {
    'id': ASSET, 'dims': m['dims'], 'dims_min': m['min'], 'dims_max': m['max'],
    'tris': tris, 'total_tris': total_tris, 'tri_target': [29000, 58000],
    'meshes': ['Body', 'Turret'],
    'materials': ['Shell', 'Dark', 'Metal', 'Signal', 'Gold', 'Team'],
    'textures': tex_list,
    'sockets_unity': {'Muzzle': [0.0, 1.44, 0.69]},
    'blend': blend_path, 'fbx': fbx_path, 'preview': png,
    'max_pose': {'Turret': 'Unity Y yaw +/-120 deg (preview shows +90 deg)'},
}
with open(os.path.join(SRC, 'measurements.json'), 'w') as f:
    json.dump(info, f, indent=2)
print('DONE', ASSET)
