# Batch 3 group B: ARN_Mast_A, ARN_Spawn_A, ARN_Zone_A, ARN_Speaker_A
import sys, os, json, math
sys.path.insert(0, '/home/hatch/jellydrift/scripts')
import jelly as J
import bpy

ROOT = '/home/hatch/jellydrift/IncomingArt'
RESULTS = []

def unity_pos(bloc):
    x, y, z = bloc
    return (round(x, 3), round(z, 3), round(-y, 3))

def render_views(mid, base):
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

def deliver(mid, dims, budget, build, lod=False, notes=''):
    J.new_scene()
    mats = J.materials()
    build(mats)
    tris = J.tri_count()
    b, mn, mx = J.bounds()
    base = ROOT + '/' + mid
    os.makedirs(base + '/source', exist_ok=True)
    os.makedirs(base + '/export', exist_ok=True)
    os.makedirs(base + '/preview', exist_ok=True)
    J.save_blend(base + '/source/' + mid + '.blend')
    J.export_fbx(base + '/export/' + mid + '.fbx')
    J.add_lights()
    render_views(mid, base)
    tris1 = None
    if lod:
        J.decimate_all(0.35)
        tris1 = J.tri_count()
        J.export_fbx(base + '/export/' + mid + '_LOD1.fbx')
    meshes = [o.name for o in bpy.context.scene.objects if o.type == 'MESH']
    sock = {}
    for o in bpy.context.scene.objects:
        if o.type == 'EMPTY':
            sock[o.name] = unity_pos(o.location)
    with open(base + '/README.md', 'w') as f:
        f.write('# %s\n\n' % mid)
        f.write('- 제작 도구: Blender 4.2.16 LTS (헤드리스, bpy 스크립트)\n')
        f.write('- 소스: 외부 에셋 없음. 전부 새로 모델링한 오리지널. 기존 게임 캐릭터/마크/무기/지도 및 추출 파일 미사용.\n')
        f.write('- 지정 치수(W x D x H): %.2f x %.2f x %.2f m\n' % dims)
        f.write('- 실측 치수(W x D x H): %.3f x %.3f x %.3f m\n' % (b[0], b[1], b[2]))
        f.write('- 삼각형 LOD0: %d (상한 %d), LOD1: %s\n' % (tris, budget, str(tris1) if tris1 is not None else '없음'))
        f.write('- 메시 수: %d (%s)\n' % (len(meshes), ', '.join(meshes)))
        f.write('- 재질: Enamel, Team (최대 2개). 꼭짓점 색 Paint(BYTE_COLOR, POINT, 알파 1).\n')
        f.write('- 소켓 (Unity 기준 위치 x, y, z): %s\n' % (json.dumps(sock, ensure_ascii=False) if sock else '없음'))
        f.write('- 가동 각도/간섭 주의: %s\n' % notes)
        f.write('- 원점: 접지면 중앙 (지시서 §3 기준)\n')
    RESULTS.append({'id': mid, 'dims_spec': dims, 'dims_meas': [round(v, 3) for v in b],
                    'tris0': tris, 'tris1': tris1, 'budget': budget, 'meshes': meshes,
                    'sockets_unity': sock, 'ok': tris <= budget and (tris1 is None or tris1 <= tris * 0.4),
                    'notes': notes})
    print('DELIVER', mid, 'tris', tris, 'lod1', tris1, 'bounds', [round(v, 3) for v in b])

# ---- ARN_Mast_A 1.40x1.00x5.20 780 ----
def build_mast(m):
    J.box('Body', (0, 0, 0.2), (1.4, 1.0, 0.4), m['Enamel'], J.PALETTE['rubber'], bevel=0.02)
    J.cyl('PoleLower', (0, 0, 1.9), 0.16, 3.0, m['Enamel'], J.PALETTE['metal'], verts=10)
    J.cyl('PoleUpper', (0, -0.20, 4.15), 0.13, 2.0, m['Enamel'], J.PALETTE['metal'], verts=10, rot=(math.radians(-12), 0, 0))
    J.box('HeadBar', (0, -0.38, 5.0), (1.2, 0.25, 0.25), m['Enamel'], J.PALETTE['shell'], bevel=0.02)
    for i, x in enumerate((-0.4, 0.0, 0.4)):
        J.box('Head%d' % i, (x, -0.38, 5.0), (0.3, 0.22, 0.22), m['Enamel'], J.PALETTE['shell'], bevel=0.01)
        J.cyl('Lens%d' % i, (x, -0.50, 4.98), 0.09, 0.04, m['Enamel'], J.PALETTE['dark'], verts=10, rot=(math.radians(90), 0, 0))
    J.box('BaseStripe', (0, 0, 0.42), (1.42, 1.02, 0.06), m['Enamel'], J.PALETTE['signal'], bevel=0.01)

# ---- ARN_Spawn_A 2.00x2.00x0.16 480 ----
def build_spawn(m):
    J.torus('Body', (0, 0, 0.09), 0.9, 0.07, m['Enamel'], J.PALETTE['shell'], major_seg=16, minor_seg=6)
    for i, (x, y) in enumerate(((0.64, 0.64), (-0.64, 0.64), (0.64, -0.64), (-0.64, -0.64))):
        J.box('TeamPlate%d' % i, (x, y, 0.12), (0.42, 0.16, 0.04), m['Team'], J.PALETTE['team_w'], rot=(0, 0, math.radians(45 if (x*y) > 0 else -45)))
    J.box('DirectionNotch', (0, -0.95, 0.08), (0.2, 0.12, 0.16), m['Enamel'], J.PALETTE['signal'])

# ---- ARN_Zone_A 0.46x0.46x0.90 340 ----
def build_zone(m):
    J.box('Body', (0, 0, 0.06), (0.46, 0.46, 0.12), m['Enamel'], J.PALETTE['rubber'], bevel=0.01)
    J.cyl('Pole', (0, 0, 0.48), 0.05, 0.72, m['Enamel'], J.PALETTE['metal'], verts=8)
    J.cone('Flag', (0, 0, 0.66), 0.24, 0.24, 0.03, m['Team'], J.PALETTE['team_w'], verts=3, rot=(math.radians(90), 0, 0))
    J.empty('Signal', (0, 0, 0.9))

# ---- ARN_Speaker_A 1.40x0.80x1.80 600 ----
def build_speaker(m):
    J.box('Body', (0, 0, 0.9), (1.4, 0.8, 1.8), m['Enamel'], J.PALETTE['shell'], bevel=0.03)
    J.box('BaseTrim', (0, 0, 0.1), (1.42, 0.82, 0.2), m['Enamel'], J.PALETTE['rubber'], bevel=0.01)
    J.cone('ConeLower', (0, -0.22, 0.55), 0.42, 0.18, 0.3, m['Enamel'], J.PALETTE['dark'], verts=12, rot=(math.radians(78), 0, 0))
    J.cone('ConeUpper', (0, -0.22, 1.35), 0.42, 0.18, 0.3, m['Enamel'], J.PALETTE['dark'], verts=12, rot=(math.radians(102), 0, 0))
    J.cyl('CoreLower', (0, -0.38, 0.55), 0.1, 0.05, m['Enamel'], J.PALETTE['signal'], verts=10, rot=(math.radians(90), 0, 0))
    J.cyl('CoreUpper', (0, -0.38, 1.35), 0.1, 0.05, m['Enamel'], J.PALETTE['signal'], verts=10, rot=(math.radians(90), 0, 0))
    J.box('Bracket', (0, 0.32, 0.9), (1.0, 0.15, 0.4), m['Enamel'], J.PALETTE['metal'], bevel=0.01)

deliver('ARN_Mast_A', (1.40, 1.00, 5.20), 780, build_mast,
        notes='움직이는 부품 없음. 실제 라이트 없음. 상단 폴이 정면(-Y)으로 휘어 있음.')
deliver('ARN_Spawn_A', (2.00, 2.00, 0.16), 480, build_spawn,
        notes='움직이는 부품 없음. 안지름 1.62m 확보. 방향 홈은 정면(-Y, Unity +Z).')
deliver('ARN_Zone_A', (0.46, 0.46, 0.90), 340, build_zone,
        notes='Flag은 고정. Signal 상단(Unity y 0.9).')
deliver('ARN_Speaker_A', (1.40, 0.80, 1.80), 600, build_speaker,
        notes='원추 2개는 고정(기울기만 표현). 실제 사운드 없음.')

with open('/home/hatch/jellydrift/scripts/results_B.json', 'w') as f:
    json.dump(RESULTS, f, indent=2, ensure_ascii=False)
print('GROUP B DONE', json.dumps(RESULTS, ensure_ascii=False))
