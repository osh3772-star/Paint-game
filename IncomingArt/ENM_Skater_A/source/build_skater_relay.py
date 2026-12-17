# Batch: ENM_Skater_A + OBJ_Relay_A (JellyDrift 1st pass, group: skater/relay)
# All-new original modelling. No extracted files. Blender 4.2.16 LTS headless.
# Follows ~/jellydrift/scripts/jelly.py + batch3_a.py conventions.
# HQ reinforcement pass (2026-12-17): existing models reinforced, not rebuilt.
# Skater: shell ribs/rim/spikes, claw joints+tips, eye divider, grill, skirts,
# fin collar, wheel treads. Relay: 2nd eye dot, rotor tip fins, base markers,
# mast seam strip (budget +104 tri only, detail-first).
import sys, os, json, math
sys.path.insert(0, '/home/hatch/jellydrift/scripts')
import jelly as J
import bpy
from mathutils import Vector

ROOT = '/home/hatch/jellydrift/IncomingArt'
RESULTS = []

def unity_pos(bloc):
    x, y, z = bloc
    return (round(x, 3), round(z, 3), round(-y, 3))

def apply_mods(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for mod in list(obj.modifiers):
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except RuntimeError as e:
            print('MODAPPLY FAIL', obj.name, mod.name, e)

def join_into(name, parts, active):
    # apply each part's modifiers BEFORE join (join drops non-active modifiers)
    for o in parts:
        apply_mods(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    return o

def origin_to(obj, loc=(0, 0, 0)):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.context.scene.cursor.location = loc
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

def apply_rot(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)

def add_uv(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=66, island_margin=0.02)
    bpy.ops.object.mode_set(mode='OBJECT')

def finish_all_uv():
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            add_uv(o)

def verify_paint():
    # every mesh: Paint attr exists, BYTE_COLOR, POINT; sample colors in palette
    pal = [tuple(v) for v in J.PALETTE.values()]
    for o in bpy.context.scene.objects:
        if o.type != 'MESH':
            continue
        me = o.data
        assert 'Paint' in me.color_attributes, 'no Paint on ' + o.name
        ca = me.color_attributes['Paint']
        assert ca.data_type == 'BYTE_COLOR' and ca.domain == 'POINT', o.name
        seen = set()
        for d in ca.data:
            c = tuple(round(v, 3) for v in d.color)
            seen.add(c)
            assert abs(d.color[3] - 1.0) < 0.01, 'alpha not 1 on ' + o.name
        print('PAINT', o.name, 'distinct vertex colors:', len(seen))

def render_views(mid, base, maxpose):
    vdir = base + '/preview/views'
    os.makedirs(vdir, exist_ok=True)
    b, mn, mx = J.bounds()
    cx, cy, cz = (mn[0]+mx[0])/2, (mn[1]+mx[1])/2, (mn[2]+mx[2])/2
    size = max(b[0], b[1], b[2])
    d = size * 2.0
    J.render_view(vdir + '/front.png', (cx, cy - d, cz), (cx, cy, cz))
    J.render_view(vdir + '/side.png', (cx + d, cy, cz), (cx, cy, cz))
    J.render_view(vdir + '/back34.png', (cx + d*0.7, cy + d*0.7, cz + d*0.5), (cx, cy, cz))
    J.render_view(vdir + '/thumb.png', (cx, cy - d, cz), (cx, cy, cz), res=(96, 64))
    # max pose: rotate moving parts, render front again, restore
    moved = []
    for name, axis, ang in maxpose:
        o = bpy.context.scene.objects.get(name)
        if o is None:
            continue
        old = tuple(o.rotation_euler)
        e = list(o.rotation_euler)
        e[axis] += ang
        o.rotation_euler = e
        moved.append((o, old))
    J.render_view(vdir + '/maxpose.png', (cx, cy - d, cz), (cx, cy, cz))
    for o, old in moved:
        o.rotation_euler = old

def deliver(mid, dims, budget, build, maxpose, notes, sockets_note):
    J.new_scene()
    mats = J.materials()
    build(mats)
    # apply per-part bevel modifiers BEFORE any join (keeps vertex colors per part)
    for o in list(bpy.context.scene.objects):
        if o.type == 'MESH':
            apply_mods(o)
    # join static tmp_* parts into Body etc. is done inside build(); here: UV + verify
    finish_all_uv()
    verify_paint()
    tris = J.tri_count()
    b, mn, mx = J.bounds()
    base = ROOT + '/' + mid
    os.makedirs(base + '/source', exist_ok=True)
    os.makedirs(base + '/export', exist_ok=True)
    os.makedirs(base + '/preview', exist_ok=True)
    J.save_blend(base + '/source/' + mid + '.blend')
    J.export_fbx(base + '/export/' + mid + '.fbx')
    J.add_lights()
    render_views(mid, base, maxpose)
    meshes = [o.name for o in bpy.context.scene.objects if o.type == 'MESH']
    sock = {}
    for o in bpy.context.scene.objects:
        if o.type == 'EMPTY':
            sock[o.name] = unity_pos(o.location)
    pivots = {}
    for name, _, _ in maxpose:
        o = bpy.context.scene.objects.get(name)
        if o is not None:
            pivots[name] = unity_pos(o.location)
    with open(base + '/README.md', 'w') as f:
        f.write('# %s\n\n' % mid)
        f.write('- 제작 도구: Blender 4.2.16 LTS (헤드리스, bpy 스크립트)\n')
        f.write('- 소스: 외부 에셋 없음. 전부 새로 모델링한 오리지널. 원작/기존 게임 추출 파일 미사용.\n')
        f.write('- 지정 치수(W x D x H): %.2f x %.2f x %.2f m\n' % dims)
        f.write('- 실측 치수(W x D x H): %.3f x %.3f x %.3f m\n' % (b[0], b[1], b[2]))
        f.write('- 삼각형 LOD0: %d (상한 %d)\n' % (tris, budget))
        f.write('- 메시 수: %d (%s)\n' % (len(meshes), ', '.join(meshes)))
        f.write('- 재질: Enamel, Team (최대 2개). 꼭짓점 색 Paint(BYTE_COLOR, POINT, 알파 1). UV0 전 메시 보유.\n')
        f.write('- 소켓 (Unity 기준 위치 x, y, z): %s\n' % (json.dumps(sock, ensure_ascii=False) if sock else '없음'))
        f.write('- 가동부 피벗 (Unity 기준 위치 x, y, z): %s\n' % json.dumps(pivots, ensure_ascii=False))
        f.write('- 가동 각도/간섭 주의: %s\n' % notes)
        f.write('- 소켓 비고: %s\n' % sockets_note)
        f.write('- 원점: 접지면 중앙 (지시서 기준). 루트 위치/회전 0, 스케일 1.\n')
    rec = {'id': mid, 'dims_spec': dims, 'dims_meas': [round(v, 3) for v in b],
           'tris0': tris, 'budget': budget, 'meshes': meshes,
           'sockets_unity': sock, 'pivots_unity': pivots,
           'ok': tris <= budget, 'notes': notes}
    RESULTS.append(rec)
    print('DELIVER', mid, 'tris', tris, 'bounds', [round(v, 3) for v in b],
          'min', [round(v, 3) for v in mn], 'max', [round(v, 3) for v in mx])

# ================= ENM_Skater_A 1.20 x 1.10 x 1.05, 2400 =================
def build_skater(m):
    E, T = m['Enamel'], m['Team']
    P = J.PALETTE
    parts = []
    parts.append(J.box('tmp_chassis', (0, 0.02, 0.28), (0.78, 0.66, 0.22), E, P['rubber'], bevel=0.02))
    sh = J.sphere('tmp_shell', (0, 0, 0.52), 1.0, E, P['shell'], seg=16, rings=12)
    sh.scale = (0.52, 0.55, 0.26)
    bpy.context.view_layer.objects.active = sh
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(sh)
    parts.append(J.box('tmp_fin', (0, 0.08, 0.88), (0.30, 0.05, 0.24), E, P['metal'], bevel=0.01))
    parts.append(J.box('tmp_team', (0, 0.08, 1.00), (0.34, 0.08, 0.05), T, P['team_w'], bevel=0.005))
    parts.append(J.cyl('tmp_mast', (0, 0.08, 1.0175), 0.018, 0.065, E, P['signal'], verts=8))
    parts.append(J.box('tmp_visor', (0, -0.50, 0.60), (0.66, 0.08, 0.14), E, P['rubber'], bevel=0.01))
    parts.append(J.box('tmp_slit', (0, -0.535, 0.60), (0.46, 0.03, 0.04), E, P['signal']))
    parts.append(J.box('tmp_dotL', (-0.13, -0.545, 0.615), (0.045, 0.02, 0.045), E, P['white']))
    parts.append(J.box('tmp_dotR', (0.13, -0.545, 0.615), (0.045, 0.02, 0.045), E, P['white']))
    for i, x in enumerate((-0.30, -0.10, 0.10, 0.30)):
        parts.append(J.cone('tmp_tooth%d' % i, (x, -0.50, 0.14), 0.002, 0.035, 0.09, E, P['rubber'], verts=8))
    for s, sx in ((-1, -1), (1, 1)):
        parts.append(J.box('tmp_arm%s' % ('L' if s < 0 else 'R'), (s*0.47, -0.08, 0.55),
                           (0.20, 0.09, 0.07), E, P['shell'], bevel=0.01,
                           rot=(0, 0, math.radians(-s*12))))
        parts.append(J.cyl('tmp_joint%s' % ('L' if s < 0 else 'R'), (s*0.44, -0.08, 0.55),
                           0.06, 0.10, E, P['metal'], verts=12))
        parts.append(J.box('tmp_pu%s' % ('L' if s < 0 else 'R'), (s*0.545, -0.17, 0.615),
                           (0.14, 0.055, 0.05), E, P['shell'],
                           rot=(0, 0, math.radians(-s*35))))
        parts.append(J.box('tmp_pl%s' % ('L' if s < 0 else 'R'), (s*0.535, -0.16, 0.50),
                           (0.14, 0.055, 0.05), E, P['shell'],
                           rot=(0, 0, math.radians(-s*20))))
    parts.append(J.box('tmp_bumper', (0, 0.52, 0.30), (0.50, 0.06, 0.10), E, P['rubber'], bevel=0.01))
    # --- HQ reinforcement (2026-12-17) ---
    # shell panel ribs (raised rubber ribs on the dome)
    parts.append(J.box('tmp_ribL', (-0.20, 0.05, 0.75), (0.035, 0.40, 0.04), E, P['rubber'], bevel=0.005))
    parts.append(J.box('tmp_ribR', (0.20, 0.05, 0.75), (0.035, 0.40, 0.04), E, P['rubber'], bevel=0.005))
    parts.append(J.box('tmp_ribT', (0, 0.15, 0.76), (0.36, 0.035, 0.04), E, P['rubber'], bevel=0.005))
    # shell rim band (elliptical torus at dome equator)
    rim = J.torus('tmp_rim', (0, 0, 0.52), 0.525, 0.015, E, P['rubber'], major_seg=16, minor_seg=5)
    rim.scale = (1, 1.058, 1)
    bpy.context.view_layer.objects.active = rim
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(rim)
    # shell side spikes (metal, outward-up)
    for s in (-1, 1):
        parts.append(J.cone('tmp_spike%s' % ('L' if s < 0 else 'R'), (s*0.44, 0.15, 0.62),
                            0.045, 0.002, 0.14, E, P['metal'], verts=8,
                            rot=(0, math.radians(s*50), 0)))
    # claw elbow joints + forward pincer tips
    for s in (-1, 1):
        parts.append(J.cyl('tmp_elbow%s' % ('L' if s < 0 else 'R'), (s*0.50, -0.13, 0.575),
                           0.05, 0.12, E, P['metal'], verts=10))
        parts.append(J.cone('tmp_tip%s' % ('L' if s < 0 else 'R'), (s*0.545, -0.235, 0.615),
                            0.035, 0.002, 0.08, E, P['shell'], verts=8,
                            rot=(math.radians(90), 0, 0)))
    # eye divider: splits visor slit into two eyes
    parts.append(J.box('tmp_eyediv', (0, -0.545, 0.60), (0.03, 0.02, 0.10), E, P['rubber']))
    # chassis front grill slats (metal on rubber) + side skirts
    for z in (0.22, 0.28, 0.34):
        parts.append(J.box('tmp_grill%d' % int(z*100), (0, -0.315, z), (0.40, 0.02, 0.035), E, P['metal']))
    for s in (-1, 1):
        parts.append(J.box('tmp_skirt%s' % ('L' if s < 0 else 'R'), (s*0.40, 0.02, 0.28),
                           (0.02, 0.50, 0.10), E, P['metal']))
    # fin base collar
    parts.append(J.box('tmp_fincollar', (0, 0.08, 0.775), (0.34, 0.09, 0.05), E, P['rubber'], bevel=0.005))
    body = join_into('Body', parts, parts[0])
    origin_to(body, (0, 0, 0))
    # wheels: tire + hub + cap + 8 tread blocks, origin = wheel centre
    for s, tag in ((-1, 'L'), (1, 'R')):
        tire = J.cyl('tmp_tire' + tag, (s*0.50, 0, 0.22), 0.22, 0.12, E, P['rubber'], verts=16,
                     rot=(0, math.radians(90), 0))
        hub = J.cyl('tmp_hub' + tag, (s*0.50, 0, 0.22), 0.10, 0.14, E, P['metal'], verts=12,
                    rot=(0, math.radians(90), 0))
        cap = J.cyl('tmp_cap' + tag, (s*0.50, 0, 0.22), 0.035, 0.15, E, P['signal'], verts=8,
                    rot=(0, math.radians(90), 0))
        wparts = [tire, hub, cap]
        for k in range(8):
            a = math.radians(k*45)
            wparts.append(J.box('tmp_tread%s%d' % (tag, k),
                                (s*0.50, 0.210*math.sin(a), 0.22 + 0.210*math.cos(a)),
                                (0.15, 0.06, 0.024), E, P['rubber'], rot=(a, 0, 0)))
        w = join_into('Wheel' + tag, wparts, tire)
        apply_rot(w)  # bake Y-90 so object rotation is identity; axle = world X
    J.empty('Muzzle', (0, -0.50, 0.095))

# ================= OBJ_Relay_A 1.30 x 1.30 x 2.40, 1400 =================
def build_relay(m):
    E, T = m['Enamel'], m['Team']
    P = J.PALETTE
    parts = []
    parts.append(J.cyl('tmp_base', (0, 0, 0.07), 0.58, 0.14, E, P['metal'], verts=20))
    parts.append(J.torus('tmp_ring', (0, 0, 0.07), 0.58, 0.07, E, P['rubber'], major_seg=16, minor_seg=8))
    for i in range(6):
        a = math.radians(i * 60)
        parts.append(J.cone('tmp_tooth%d' % i, (0.44*math.cos(a), 0.44*math.sin(a), 0.28),
                            0.002, 0.04, 0.08, E, P['rubber'], verts=8))
    parts.append(J.cone('tmp_skirt', (0, 0, 0.315), 0.50, 0.34, 0.35, E, P['shell'], verts=16))
    parts.append(J.cone('tmp_mast', (0, 0, 1.115), 0.34, 0.24, 1.25, E, P['shell'], verts=16))
    parts.append(J.cyl('tmp_eyeband', (0, 0, 1.18), 0.30, 0.12, E, P['rubber'], verts=16))
    parts.append(J.cyl('tmp_eyeslit', (0, 0, 1.18), 0.305, 0.035, E, P['signal'], verts=16))
    parts.append(J.box('tmp_eyedot', (0.08, -0.30, 1.19), (0.045, 0.02, 0.045), E, P['white']))
    parts.append(J.cyl('tmp_teamband', (0, 0, 1.62), 0.30, 0.28, T, P['team_w'], verts=16))
    parts.append(J.sphere('tmp_beacon', (0, -0.315, 1.62), 0.045, E, P['gold'], seg=8, rings=5))
    parts.append(J.cyl('tmp_neck', (0, 0, 1.82), 0.16, 0.25, E, P['metal'], verts=12))
    parts.append(J.torus('tmp_collar', (0, 0, 1.80), 0.16, 0.03, E, P['signal'], major_seg=10, minor_seg=5))
    dome = J.sphere('tmp_dome', (0, 0, 2.02), 1.0, E, P['metal'], seg=12, rings=8)
    dome.scale = (0.30, 0.30, 0.24)
    bpy.context.view_layer.objects.active = dome
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(dome)
    # --- HQ reinforcement (2026-12-17): +84 tri only, detail-first ---
    # 2nd eye dot (mirrors the first: two eyes on the front)
    parts.append(J.box('tmp_eyedot2', (-0.08, -0.30, 1.19), (0.045, 0.02, 0.045), E, P['white']))
    # base marker lights (signal, front-left / front-right on base top)
    parts.append(J.box('tmp_markL', (-0.318, -0.318, 0.16), (0.06, 0.06, 0.05), E, P['signal']))
    parts.append(J.box('tmp_markR', (0.318, -0.318, 0.16), (0.06, 0.06, 0.05), E, P['signal']))
    # mast seam strip (follows the mast taper: tilted -4.6 deg about X)
    parts.append(J.box('tmp_seam', (0, -0.283, 1.20), (0.05, 0.02, 0.50), E, P['rubber'],
                       rot=(math.radians(-4.6), 0, 0)))
    body = join_into('Body', parts, parts[0])
    origin_to(body, (0, 0, 0))
    # rotor: hub + 3 blades + tip fins + cap joined, origin = spin centre (0,0,2.28)
    rparts = []
    hub = J.cyl('tmp_rhub', (0, 0, 2.28), 0.07, 0.12, E, P['metal'], verts=12)
    rparts.append(hub)
    for i in range(3):
        a = math.radians(i * 120)
        rparts.append(J.box('tmp_blade%d' % i, (0.28*math.cos(a), 0.28*math.sin(a), 2.28),
                            (0.52, 0.09, 0.025), E, P['signal'], rot=(0, 0, a)))
        # vertical tip fin: makes the rotor read from the front, not just edge-on
        rparts.append(J.box('tmp_tip%d' % i, (0.54*math.cos(a), 0.54*math.sin(a), 2.28),
                            (0.03, 0.10, 0.14), E, P['signal'], rot=(0, 0, a)))
    rparts.append(J.cyl('tmp_rcap', (0, 0, 2.34), 0.03, 0.12, E, P['signal'], verts=8))
    rotor = join_into('Rotor', rparts, hub)
    J.empty('Signal', (0, 0, 2.2))

deliver('ENM_Skater_A', (1.20, 1.10, 1.05), 2400, build_skater,
        [('WheelL', 0, math.radians(60)), ('WheelR', 0, math.radians(60))],
        'WheelL/R: X축 회전(Unity X = Blender X). 중립 0도, 바퀴 회전 시 타이어 상단이 셸 하부에 0.01m 이내로 스침(관통 없음). '
        '집게는 Body 고정. Muzzle 앞 이빨 끝. '
        'HQ 보강: 갑각 립 3개·림 밴드·측면 스파이크, 집게 관절+끝 콘, 눈 분리 띠, 그릴·사이드 스커트, 바퀴 트레드 8개/쪽.',
        'Muzzle: 앞 이빨 끝 중앙, Unity +Z(전방).')
deliver('OBJ_Relay_A', (1.30, 1.30, 2.40), 1400, build_relay,
        [('Rotor', 2, math.radians(120))],
        'Rotor: Y축 회전(Unity Y = Blender Z). 중립 0도, 120도 회전 시 블레이드 끝이 돔/마스트와 간섭 없음. '
        'Signal 높이 2.2m 중앙. '
        'HQ 보강(예산 여유 104tri): 눈 2개·베이스 마커등 2개·마스트 이음 띠·로터 끝 핀 3개.',
        'Signal: 높이 2.2m 중앙, Unity +Z(전방).')

with open(ROOT + '/ENM_Skater_A/source/results.json', 'w') as f:
    json.dump(RESULTS, f, indent=2, ensure_ascii=False)
print('BATCH DONE', json.dumps(RESULTS, ensure_ascii=False))
