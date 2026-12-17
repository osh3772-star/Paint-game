# build_BOS_Carillon_A.py — HQ rebuild from scratch, Blender 4.2.16, headless
# BOS_Carillon_A: sunken sea-bell guard robot, 4.60 x 3.80 x 4.00 m, target ~88k-176k tris
# Parts: Bell (top pivot, Unity X swing), ArmL/ArmR (shoulder pivot, Unity X swing),
#   Core (front chest), Muzzle (bell mouth, +Z Unity front)
# All new creation: bpy primitives / lathe / parametric meshes + procedural PBR textures.
#
# v2.1 (2026-12-17) 리깅 친화 정리 + 디테일 보강 — v2를 새로 만드는 게 아니라 검수·정리·보강:
#   * Body 원점을 월드 (0,0,0)으로 (v2는 (-0.75,-0.05,0.14)에 있었음) — Unity 임포트 시 Body 피벗=루트
#   * 전 오브젝트를 `<ID>` 이름의 전용 컬렉션으로 이동
#   * 디테일 추가: 어깨 갑주 금색 스파이크 3개/쪽, 종 허리 금색 스터드 8개, 전완 금색 손목 링,
#     목 금색 링 (치수·소켓·피벗 불변, 삼각형 +~3k 이내)
#   * 재질 이름은 전 JellyDrift 에셋 공통 HQ 6종 규격이라 바꾸지 않음
# Rigging (검수 완료, verify_hq.py의 PARTS와 동일):
#   * Bell — 피벗(Blender 원점) (0, -1.55, 3.35), 종 상단 요크 중심. 회전축 Blender X = Unity X swing,
#     가동 +25° (프리뷰). 종 몸통·클래퍼가 피벗 아래에 매달려 진자처럼 흔들림. Muzzle Empty는
#     종 입구 (Blender (0,-1.2,2.52)) = Unity (0, 2.52, 1.2).
#   * ArmL — 피벗 (-1.55, 0, 2.95), ArmR — (1.55, 0, 2.95), 어깨 관절 중심. 회전축 Blender X =
#     Unity X swing, 가동 -60° (프리뷰). 팔 전체(상완·전완·클로)가 피벗을 중심으로 앞뒤로 흔들림.
#     최대 자세에서 클로가 종 앞쪽까지 오지만 종 몸통을 심하게 관통하지 않음 (프리뷰 육안 확인).
#   * Core — 가슴 중앙 Empty, Blender (0,-0.68,2.30) = Unity (0, 2.3, 0.68).
#   * Body — 정적 메시, 원점 (0,0,0), 루트 Empty BOS_Carillon_A의 자식.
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

ASSET = 'BOS_Carillon_A'
BASE = os.path.expanduser(f'~/jellydrift/IncomingArt/{ASSET}')
SRC = os.path.join(BASE, 'source')
EXP = os.path.join(BASE, 'export')
PRV = os.path.join(BASE, 'preview')
for d in (SRC, EXP, PRV):
    os.makedirs(d, exist_ok=True)

J.new_scene()
root = J.root_empty(ASSET)

MATS = J.build_materials(EXP, ASSET, {
    'Shell':  {'base': '#F4F8E8', 'tones': ['#E4EBCF', '#D8E2B8', '#C9D6A8'],
               'rough': 0.55, 'rough_var': 0.25, 'metal': 0.0, 'seed': 31, 'size': 1024},
    'Dark':   {'base': '#18253B', 'tones': ['#0E1626', '#24344F', '#357784'],
               'rough': 0.35, 'rough_var': 0.15, 'metal': 0.2, 'seed': 32, 'size': 1024},
    'Metal':  {'base': '#357784', 'tones': ['#2A5F6B', '#4A8A96', '#6B7C5A'],
               'rough': 0.45, 'rough_var': 0.30, 'metal': 0.75, 'metal_var': 0.20,
               'seed': 33, 'size': 1024},
    'Signal': {'base': '#D1FF48', 'tones': ['#B8E835', '#E4FF7A', '#9AC22A'],
               'rough': 0.30, 'rough_var': 0.15, 'metal': 0.1, 'seed': 34, 'size': 512},
    'Gold':   {'base': '#FFCE47', 'tones': ['#E8B02E', '#FFE08A', '#C98F1B'],
               'rough': 0.28, 'rough_var': 0.20, 'metal': 0.85, 'metal_var': 0.15,
               'seed': 35, 'size': 1024},
    'Team':   {'base': '#FFFFFF', 'tones': [], 'rough': 0.5, 'seed': 36, 'size': 256},
})
Shell, Dark, Metal, Signal, Gold, Team = (MATS[k] for k in
    ('Shell', 'Dark', 'Metal', 'Signal', 'Gold', 'Team'))

def cyl_between(name, p1, p2, r, mat, verts=24):
    """Cylinder from p1 to p2 (world/local coords as given)."""
    p1, p2 = Vector(p1), Vector(p2)
    mid = (p1 + p2) / 2
    d = p2 - p1
    length = d.length
    o = J.cyl(name, mid, r, length, mat, verts=verts)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = q
    return o

# ---------- Body (joined) ----------
body_parts = []

# feet: two heavy treaded feet
for i, sx in enumerate((-1, 1)):
    f = J.cube(f'foot{i}', (sx * 0.75, -0.05, 0.14), (1.05, 1.55, 0.28), Metal, bevel_w=0.06)
    body_parts.append(f)
    tread = J.cube(f'tread{i}', (sx * 0.75, -0.05, 0.30), (1.09, 1.59, 0.05), Dark)
    body_parts.append(tread)
    # toe claws: 3 small cones at the front of each foot
    for k, dx in enumerate((-0.32, 0.0, 0.32)):
        claw = J.cone(f'toe{i}{k}', (sx * 0.75 + dx, -0.88, 0.12), 0.07, 0.0, 0.18,
                      Gold, verts=8, rot=(math.pi / 2, 0, 0))
        body_parts.append(claw)

# legs: armored pillars with knee rings
for i, sx in enumerate((-1, 1)):
    leg = J.cyl(f'leg{i}', (sx * 0.75, 0, 0.75), 0.34, 0.95, Shell, verts=32, bevel_w=0.05)
    body_parts.append(leg)
    knee = J.torus(f'knee{i}', (sx * 0.75, 0, 0.85), 0.36, 0.06, Gold, maj_seg=32,
                   min_seg=10)
    body_parts.append(knee)
    shin = J.cyl(f'shin{i}', (sx * 0.75, -0.05, 0.42), 0.28, 0.30, Metal, verts=32)
    body_parts.append(shin)
    # barnacle bumps on the legs
    for k in range(5):
        az = math.radians(k * 72 + i * 30)
        b = J.sphere(f'barn{i}{k}', (sx * 0.75 + math.cos(az) * 0.33,
                                     math.sin(az) * 0.33, 0.55 + k * 0.10),
                     0.05, (1, 1, 1), Dark, seg=10, rings=6)
        body_parts.append(b)

# hips: rounded armored block
hips = J.cube('hips', (0, 0, 1.45), (2.3, 1.6, 0.55), Shell, bevel_w=0.18)
body_parts.append(hips)
waist = J.torus('waist', (0, 0, 1.45), 0.95, 0.09, Team, maj_seg=48, min_seg=10)
waist.scale = (1.15, 0.85, 1.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
body_parts.append(waist)

# torso: big lathe armor, scaled wide (x) and deep (y)
tprofile = [(0.30, 0.00), (0.75, 0.05), (1.00, 0.25), (1.05, 0.55), (0.98, 0.85),
            (0.80, 1.10), (0.55, 1.28), (0.30, 1.38), (0.0, 1.40)]
torso = J.lathe('torso', tprofile, (0, 0, 1.65), Shell, segs=64, subsurf_levels=2)
torso.scale = (1.30, 0.95, 1.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
J.smooth(torso)
J.box_uv(torso)
body_parts.append(torso)

# chest resonance plates: gold concentric discs on the front chest
for k, (r, z) in enumerate([(0.48, 2.42), (0.34, 2.42), (0.20, 2.42)]):
    disc = J.cyl(f'plate{k}', (0, -0.92, z), r, 0.06, Gold, verts=48,
                 rot=(math.pi / 2, 0, 0), bevel_w=0.01)
    body_parts.append(disc)
plate_rim = J.torus('platerim', (0, -0.94, 2.42), 0.50, 0.035, Metal, maj_seg=48,
                    min_seg=10, rot=(math.pi / 2, 0, 0))
body_parts.append(plate_rim)
# core lens: dark glowing disc at the chest centre (Core socket sits here)
core_lens = J.sphere('corelens', (0, -0.95, 2.42), 0.13, (1.0, 1.0, 0.5), Dark,
                     seg=24, rings=12)
body_parts.append(core_lens)
core_rim = J.torus('corerim', (0, -0.96, 2.42), 0.15, 0.025, Signal, maj_seg=32,
                   min_seg=8, rot=(math.pi / 2, 0, 0))
body_parts.append(core_rim)

# back resonance plate + exhaust stacks
back_plate = J.cyl('backplate', (0, 0.92, 2.42), 0.42, 0.06, Gold, verts=48,
                   rot=(math.pi / 2, 0, 0), bevel_w=0.01)
body_parts.append(back_plate)
for i, sx in enumerate((-1, 1)):
    stack = J.cyl(f'stack{i}', (sx * 0.55, 1.15, 2.60), 0.16, 1.10, Metal, verts=24)
    body_parts.append(stack)
    cap = J.cyl(f'stackcap{i}', (sx * 0.55, 1.15, 3.18), 0.20, 0.10, Dark, verts=24)
    body_parts.append(cap)
    pipe = cyl_between(f'backpipe{i}', (sx * 0.55, 0.95, 2.30), (sx * 0.55, 1.15, 2.30),
                       0.10, Metal, verts=16)
    body_parts.append(pipe)
# rear keel plate (extends depth to target)
keel = J.cube('keel', (0, 1.35, 2.0), (0.5, 0.5, 1.2), Metal, bevel_w=0.08)
body_parts.append(keel)

# head: dome + signal slit eyes + hollow crown
head = J.sphere('head', (0, 0, 3.25), 0.45, (1.0, 1.0, 0.85), Shell, seg=48, rings=24)
J.subsurf(head, 1)
body_parts.append(head)
for i, sx in enumerate((-1, 1)):
    eye = J.cube(f'headeye{i}', (sx * 0.17, -0.40, 3.32), (0.16, 0.05, 0.06),
                 Signal, bevel_w=0.015)
    body_parts.append(eye)
    cheek = J.sphere(f'cheek{i}', (sx * 0.30, -0.32, 3.15), 0.07, (1, 1, 1),
                     Gold, seg=12, rings=8)
    body_parts.append(cheek)
# crown: base ring + 8 tall gold spikes, centre left hollow
crown_ring = J.torus('crownring', (0, 0, 3.55), 0.42, 0.07, Gold, maj_seg=48, min_seg=12)
body_parts.append(crown_ring)
for i in range(8):
    az = math.radians(i * 45)
    d = Vector((math.cos(az) * 0.25, math.sin(az) * 0.25, 1.0)).normalized()
    pos = Vector((math.cos(az) * 0.42, math.sin(az) * 0.42, 3.68))
    sp = J.cone(f'crownspike{i}', pos, 0.10, 0.0, 0.60, Gold, verts=6)
    J.orient_cone_to(sp, d)
    J.bevel(sp, 0.015, 1)
    body_parts.append(sp)
# hollow crown centre: dark inner disc (open hole look from above)
crown_hole = J.circle_disc('crownhole', (0, 0, 3.50), 0.36, Dark, verts=32)
body_parts.append(crown_hole)

# pauldrons: big smooth shoulder domes + team bands + gold trim
for i, sx in enumerate((-1, 1)):
    p = J.sphere(f'pauldron{i}', (sx * 1.55, 0, 2.95), 0.75, (1.0, 1.0, 0.62),
                 Shell, seg=48, rings=24)
    J.subsurf(p, 1)
    body_parts.append(p)
    band = J.torus(f'pauldband{i}', (sx * 1.55, 0, 2.95), 0.69, 0.05, Team,
                   maj_seg=48, min_seg=10, rot=(0, math.pi / 2, 0))
    body_parts.append(band)
    trim = J.torus(f'pauldtrim{i}', (sx * 1.55, 0, 2.78), 0.67, 0.03, Gold,
                   maj_seg=48, min_seg=8, rot=(0, math.pi / 2, 0))
    body_parts.append(trim)
    # v2.1: 3 gold spikes on top of each pauldron — the shoulder tops were
    # bare white domes. Base is sunk 0.04 below the dome ellipsoid surface
    # (never floating); tips reach z ~3.58, inside the v2 height bbox (3.802).
    for k, (dx, dy) in enumerate(((-0.25, 0.15), (0.0, -0.25), (0.28, 0.12))):
        surf_z = 2.95 + 0.465 * math.sqrt(max(0.0, 1 - (dx * dx + dy * dy) / 0.75 ** 2))
        d = Vector((sx * dx * 0.8, dy, 1.0)).normalized()
        pos = Vector((sx * (1.55 + dx), dy, surf_z - 0.04)) - d * 0.02
        sp = J.cone(f'pauldspike{i}{k}', pos, 0.07, 0.0, 0.22, Gold, verts=8)
        J.orient_cone_to(sp, d)
        body_parts.append(sp)

# v2.1: gold neck ring where the head meets the torso — hides the head/torso
# seam. Head radius at z 3.02 is ~0.36; ring major 0.36/minor 0.035 embeds
# into the head and pokes out 0.035.
neck = J.torus('neckring', (0, 0, 3.02), 0.36, 0.035, Gold, maj_seg=48, min_seg=10)
body_parts.append(neck)

# team plates on the front of each leg + knee bands (face -Y, visible from front)
for i, sx in enumerate((-1, 1)):
    lp = J.cube(f'legface{i}', (sx * 0.75, -0.32, 0.62), (0.36, 0.08, 0.40), Team,
                bevel_w=0.03)
    body_parts.append(lp)
    kb = J.torus(f'kneeband{i}', (sx * 0.75, 0, 1.15), 0.36, 0.05, Team, maj_seg=32,
                 min_seg=10)
    body_parts.append(kb)

# team stripe down the torso front centre (short, hugging the chest curve)
tstripe = J.cube('teamtorso', (0, -0.97, 2.10), (0.30, 0.06, 0.50), Team, bevel_w=0.02)
body_parts.append(tstripe)

# portholes on torso sides
for i, sx in enumerate((-1, 1)):
    ph = J.cyl(f'porthole{i}', (sx * 1.28, 0, 2.30), 0.20, 0.06, Dark, verts=32,
               rot=(0, math.pi / 2, 0))
    body_parts.append(ph)
    phr = J.torus(f'portrim{i}', (sx * 1.30, 0, 2.30), 0.21, 0.03, Gold, maj_seg=32,
                  min_seg=8, rot=(0, math.pi / 2, 0))
    body_parts.append(phr)

# hanging chains on the chest sides: torus links
for i, sx in enumerate((-1, 1)):
    for k in range(4):
        link = J.torus(f'chain{i}{k}', (sx * 1.05, -0.75, 2.75 - k * 0.16), 0.09,
                       0.025, Metal, maj_seg=16, min_seg=8,
                       rot=(0, 0, math.radians(90 if k % 2 else 0)))
        body_parts.append(link)

# rivets along the torso seam
for k in range(28):
    az = math.radians(k * (360.0 / 28))
    rv = J.sphere(f'rivet{k}', (math.cos(az) * 1.28, math.sin(az) * 0.93, 2.05),
                  0.045, (1, 1, 1), Gold, seg=12, rings=8)
    body_parts.append(rv)
# gold trim ring around the torso top
torso_trim = J.torus('torsotrim', (0, 0, 2.95), 0.55, 0.05, Gold, maj_seg=64, min_seg=10)
torso_trim.scale = (1.30, 0.95, 1.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
body_parts.append(torso_trim)
# signal chevrons on the torso front
for k, z in enumerate([2.85, 2.65]):
    ch = J.cube(f'chevron{k}', (0, -0.98, z), (0.9, 0.05, 0.07), Signal, bevel_w=0.015,
                rot=(0, 0, math.radians(12 if k % 2 else -12)))
    body_parts.append(ch)

body = J.join(body_parts, 'Body')
J.parent_to(body, root)

# ---------- Arms (separate meshes, origin at shoulder) ----------
def build_arm(name, sx):
    parts = []
    sh = Vector((sx * 1.55, 0, 2.95))
    elbow = Vector((sx * 1.25, -0.75, 2.75))
    hand = Vector((sx * 0.85, -1.45, 3.05))
    # upper arm
    ua = cyl_between(f'{name}_upper', sh + Vector((0, 0, 0.05)), elbow, 0.24, Shell, 48)
    parts.append(ua)
    # upper-arm armor plate (rounded box riding the upper arm)
    mid_ua = (sh + elbow) / 2
    plate = J.cube(f'{name}_uplate', mid_ua + Vector((sx * 0.10, -0.05, 0.10)),
                   (0.42, 0.85, 0.18), Metal, bevel_w=0.05,
                   rot=(math.radians(-38), 0, 0))
    parts.append(plate)
    # elbow joint ball
    el = J.sphere(f'{name}_elbow', elbow, 0.28, (1, 1, 1), Metal, seg=48, rings=24)
    parts.append(el)
    # elbow spike pointing outward
    esp = J.cone(f'{name}_espike', elbow + Vector((sx * 0.25, 0, 0)), 0.09, 0.0, 0.30,
                 Gold, verts=8, rot=(0, math.radians(sx * -90), 0))
    parts.append(esp)
    # forearm
    fa = cyl_between(f'{name}_fore', elbow, hand, 0.19, Shell, 48)
    parts.append(fa)
    # forearm team band
    mid = (elbow + hand) / 2
    fb = J.cyl(f'{name}_fband', mid, 0.21, 0.12, Team, verts=32)
    d = (hand - elbow).normalized()
    q = Vector((0, 0, 1)).rotation_difference(d)
    fb.rotation_mode = 'QUATERNION'
    fb.rotation_quaternion = q
    parts.append(fb)
    # v2.1: gold wrist ring next to the team band — same axis as the forearm.
    wrist = J.torus(f'{name}_wrist', mid + d * 0.14, 0.205, 0.025, Gold,
                    maj_seg=32, min_seg=8)
    wrist.rotation_mode = 'QUATERNION'
    wrist.rotation_quaternion = q
    parts.append(wrist)
    # claw hand: palm + 3 prongs gripping forward
    palm = J.sphere(f'{name}_palm', hand, 0.20, (1, 1, 1), Dark, seg=24, rings=12)
    parts.append(palm)
    for k, off in enumerate([(-0.12, -0.12), (0.0, -0.18), (0.12, -0.12)]):
        pr = J.cone(f'{name}_prong{k}', hand + Vector((off[0], off[1], 0.05)), 0.06,
                    0.0, 0.30, Metal, verts=10, rot=(math.radians(80), 0, 0))
        parts.append(pr)
    arm = J.join(parts, name)
    # origin = shoulder (world)
    J.set_origin(arm, tuple(sh))
    J.parent_to(arm, root)
    return arm

armL = build_arm('ArmL', -1)
armR = build_arm('ArmR', 1)

# ---------- Bell (separate mesh, origin at top pivot) ----------
bell_parts = []
pivot = Vector((0, -1.55, 3.35))
# yoke bar across the top
yoke = J.cyl('yoke', pivot + Vector((0, 0, 0.05)), 0.09, 1.30, Metal, verts=24,
             rot=(0, math.pi / 2, 0))
bell_parts.append(yoke)
for i, sx in enumerate((-1, 1)):
    knob = J.sphere(f'yokeknob{i}', pivot + Vector((sx * 0.65, 0, 0.05)), 0.12,
                    (1, 1, 1), Gold, seg=16, rings=10)
    bell_parts.append(knob)
    strap = cyl_between(f'strap{i}', pivot + Vector((sx * 0.45, 0, 0.0)),
                        pivot + Vector((sx * 0.30, 0, -0.28)), 0.05, Dark, 12)
    bell_parts.append(strap)
# bell body: classic bell lathe, gold, mouth at local z -0.83 (world 2.52)
bprofile = [(0.50, 0.00), (0.56, 0.02), (0.55, 0.06), (0.48, 0.16), (0.38, 0.32),
            (0.30, 0.47), (0.22, 0.62), (0.15, 0.74), (0.08, 0.80), (0.0, 0.82)]
bell_body = J.lathe('bellbody', bprofile, pivot + Vector((0, 0, -0.83)), Gold,
                    segs=128, subsurf_levels=1)
bell_parts.append(bell_body)
# decorative rings on the bell
for k, z in enumerate([-0.45, -0.20]):
    ring = J.torus(f'bellring{k}', pivot + Vector((0, 0, z)), 0.42 - k * 0.08, 0.03,
                   Metal, maj_seg=64, min_seg=8)
    bell_parts.append(ring)
# lip ring at the mouth
lip = J.torus('belllip', pivot + Vector((0, 0, -0.80)), 0.55, 0.045, Dark,
              maj_seg=64, min_seg=10)
bell_parts.append(lip)
# clapper: rod + ball hanging below the mouth
clapper_rod = J.cyl('clapperrod', pivot + Vector((0, 0, -0.90)), 0.035, 0.22, Dark,
                    verts=12)
bell_parts.append(clapper_rod)
clapper = J.sphere('clapper', pivot + Vector((0, 0, -1.05)), 0.11, (1, 1, 1),
                   Gold, seg=24, rings=12)
bell_parts.append(clapper)
# signal band around the bell waist
sband = J.torus('bellsig', pivot + Vector((0, 0, -0.35)), 0.335, 0.028, Signal,
                maj_seg=64, min_seg=8)
bell_parts.append(sband)
# v2.1: 8 gold studs around the bell waist — the bell flank was a bare gold
# lathe. Bell radius at waist (local z -0.35, profile z 0.48) is ~0.30;
# studs at radius 0.30, r 0.04, half-embedded. Part of Bell, so they swing.
for k in range(8):
    az = math.radians(k * 45 + 22)
    st = J.sphere(f'bellstud{k}', pivot + Vector((math.cos(az) * 0.30,
                                                  math.sin(az) * 0.30, -0.35)),
                  0.04, (1, 1, 1), Gold, seg=10, rings=6)
    bell_parts.append(st)
bell = J.join(bell_parts, 'Bell')
J.set_origin(bell, tuple(pivot))
J.parent_to(bell, root)

# ---------- Sockets (Unity coords) ----------
# Core: Unity (0, 2.3, 0.68) -> Blender (0, -0.68, 2.3)
core = J.empty('Core', (0, -0.68, 2.30), parent=root)
# Muzzle: Unity (0, 2.52, 1.2) -> Blender (0, -1.2, 2.52)
muzzle = J.empty('Muzzle', (0, -1.20, 2.52), parent=root)

# ---------- ground, measure, export ----------
all_objs = [body, armL, armR, bell, core, muzzle]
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
m = J.measure([body, armL, armR, bell])
tris = {o.name: J.tricount(o) for o in (body, armL, armR, bell)}
total_tris = sum(tris.values())
print(f'DIMS {m["dims"]} min={m["min"]} max={m["max"]} ground_shift={dz}')
print(f'TRIS {tris} total={total_tris} target=88000-176000')

blend_path = os.path.join(SRC, f'{ASSET}.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
fbx_path = os.path.join(EXP, f'{ASSET}.fbx')
J.export_fbx(fbx_path, [root, body, armL, armR, bell, core, muzzle])

# ---------- preview (neutral + max pose: bell 25deg, arms -60deg) ----------
def max_pose(apply=True, saved=None):
    if apply:
        saved = (bell.rotation_euler.x, armL.rotation_euler.x, armR.rotation_euler.x)
        bell.rotation_euler.x = math.radians(25)
        armL.rotation_euler.x = math.radians(-60)
        armR.rotation_euler.x = math.radians(-60)
        bpy.context.view_layer.update()
        return saved
    bell.rotation_euler.x, armL.rotation_euler.x, armR.rotation_euler.x = saved
    bpy.context.view_layer.update()
    return None

center = m['center']
size = m['dims']
png = J.render_preview(ASSET, PRV, center, size, max_pose_fn=max_pose)
print(f'PREVIEW {png}')

tex_list = sorted(f for f in os.listdir(EXP) if f.endswith('.png'))
info = {
    'id': ASSET, 'dims': m['dims'], 'dims_min': m['min'], 'dims_max': m['max'],
    'tris': tris, 'total_tris': total_tris, 'tri_target': [88000, 176000],
    'meshes': ['Body', 'ArmL', 'ArmR', 'Bell'],
    'materials': ['Shell', 'Dark', 'Metal', 'Signal', 'Gold', 'Team'],
    'textures': tex_list,
    'sockets_unity': {'Core': [0.0, 2.3, 0.68], 'Muzzle': [0.0, 2.52, 1.2]},
    'blend': blend_path, 'fbx': fbx_path, 'preview': png,
    'max_pose': {'Bell': 'Unity X swing +25 deg (preview shows +25)',
                 'ArmL': 'Unity X swing -60 deg (preview shows -60)',
                 'ArmR': 'Unity X swing -60 deg (preview shows -60)'},
}
with open(os.path.join(SRC, 'measurements.json'), 'w') as f:
    json.dump(info, f, indent=2)
print('DONE', ASSET)
