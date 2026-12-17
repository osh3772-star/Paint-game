# Batch 3 group A: ARN_Tram_A, ARN_Hangar_A, ARN_Garden_A, ARN_Baffle_A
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

def deliver(mid, dims, budget, build, lod=False, sockets=None, notes=''):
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
    # sockets were recorded before decimate; recompute from scene empties
    sock = {}
    for o in bpy.context.scene.objects:
        if o.type == 'EMPTY':
            sock[o.name] = unity_pos(o.location)
    # write README (socket positions in Unity coords)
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

# ---- ARN_Tram_A 3.00x8.00x3.10 2500 ★ ----
def build_tram(m):
    J.box('Body', (0, 0, 1.80), (3.0, 8.0, 1.8), m['Enamel'], J.PALETTE['shell'], bevel=0.03)
    J.box('Chassis', (0, 0, 0.55), (2.7, 7.4, 0.7), m['Enamel'], J.PALETTE['rubber'], bevel=0.02)
    J.box('Roof', (0, 0, 2.85), (2.9, 7.8, 0.3), m['Enamel'], J.PALETTE['rubber'], bevel=0.03)
    J.box('WindowBand', (0, 0, 2.05), (3.04, 7.0, 0.7), m['Enamel'], J.PALETTE['dark'], bevel=0.01)
    J.box('WaveStripe', (0, 0, 1.05), (3.04, 7.6, 0.18), m['Enamel'], J.PALETTE['metal'], bevel=0.01)
    J.box('Windshield', (0, -3.95, 2.05), (2.6, 0.12, 0.8), m['Enamel'], J.PALETTE['dark'], bevel=0.01, rot=(math.radians(-12), 0, 0))
    for si, sx in enumerate((-1, 1)):
        J.cyl('Headlamp%d' % si, (sx * 1.0, -3.98, 0.95), 0.14, 0.08, m['Enamel'], J.PALETTE['signal'], verts=10, rot=(math.radians(90), 0, 0))
        J.cyl('BogieF%d' % si, (sx * 1.0, -2.4, 0.42), 0.42, 0.3, m['Enamel'], J.PALETTE['rubber'], verts=12, rot=(0, math.radians(90), 0))
        J.cyl('BogieR%d' % si, (sx * 1.0, 2.4, 0.42), 0.42, 0.3, m['Enamel'], J.PALETTE['rubber'], verts=12, rot=(0, math.radians(90), 0))
    J.box('TeamPlate', (0, 0, 1.45), (3.06, 1.2, 0.5), m['Team'], J.PALETTE['team_w'], bevel=0.01)

# ---- ARN_Hangar_A 9.00x6.00x6.50 2000 ★ ----
def build_hangar(m):
    J.box('Body', (0, 0, 2.25), (9.0, 6.0, 4.5), m['Enamel'], J.PALETTE['shell'], bevel=0.03)
    # curved roof: half-buried cylinder along X, flattened
    _roof = J.cyl('Roof', (0, 0, 4.6), 3.1, 9.0, m['Enamel'], J.PALETTE['metal'], verts=16, rot=(0, math.radians(90), 0))
    _roof.scale = (0.62, 1.0, 1.0)  # local X = world Z after Y-90 rotation
    bpy.context.view_layer.objects.active = _roof
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    J.box('BaseTrim', (0, 0, 0.25), (9.1, 6.1, 0.5), m['Enamel'], J.PALETTE['rubber'], bevel=0.02)
    J.box('Door', (0, -3.02, 1.9), (3.6, 0.12, 3.6), m['Enamel'], J.PALETTE['metal'], bevel=0.02)
    J.box('DoorStripe', (0, -3.09, 1.9), (3.6, 0.04, 0.3), m['Enamel'], J.PALETTE['signal'], bevel=0.01)
    for si, sx in enumerate((-1, 1)):
        J.box('SideWindow%d' % si, (sx * 4.52, 0, 3.0), (0.06, 2.0, 0.9), m['Enamel'], J.PALETTE['dark'], bevel=0.01)
    J.torus('HoseReel', (4.55, 1.5, 1.2), 0.45, 0.09, m['Enamel'], J.PALETTE['rubber'], major_seg=12, minor_seg=6, rot=(0, math.radians(90), 0))
    J.cyl('HoseHub', (4.55, 1.5, 1.2), 0.18, 0.2, m['Enamel'], J.PALETTE['metal'], verts=10, rot=(0, math.radians(90), 0))

# ---- ARN_Garden_A 7.60x5.60x7.00 2400 ★ ----
def build_garden(m):
    J.box('Body', (0, 0, 0.6), (7.6, 5.6, 1.2), m['Enamel'], J.PALETTE['metal'], bevel=0.03)
    J.box('Glasshouse', (0, 0, 3.4), (7.0, 5.0, 4.4), m['Enamel'], J.PALETTE['metal_d'], bevel=0.02)
    # opaque teal window panels on front/back (few bright ones)
    for sy in (-1, 1):
        for i, x in enumerate((-2.4, -0.8, 0.8, 2.4)):
            col = J.PALETTE['gold'] if i == 1 else J.PALETTE['metal']
            J.box('Window%d_%d' % (1 if sy > 0 else 0, i), (x, sy * 2.52, 3.4), (1.3, 0.06, 3.6), m['Enamel'], col, bevel=0.01)
    for si, sx in enumerate((-1, 1)):
        J.box('SideWindow%d' % si, (sx * 3.52, 0, 3.4), (0.06, 3.6, 3.6), m['Enamel'], J.PALETTE['metal'], bevel=0.01)
    # leaf-vein roof trusses: 3 angled thin boxes
    for i, x in enumerate((-2.2, 0.0, 2.2)):
        J.box('Truss%d' % i, (x, 0, 5.9), (0.18, 5.0, 0.18), m['Enamel'], J.PALETTE['rubber'], bevel=0.01, rot=(0, 0, 0))
    J.box('RoofL', (0, -1.32, 6.25), (7.2, 2.9, 0.16), m['Enamel'], J.PALETTE['shell'], bevel=0.01, rot=(math.radians(24), 0, 0))
    J.box('RoofR', (0, 1.32, 6.25), (7.2, 2.9, 0.16), m['Enamel'], J.PALETTE['shell'], bevel=0.01, rot=(math.radians(-24), 0, 0))
    J.box('Ridge', (0, 0, 6.85), (7.2, 0.3, 0.2), m['Enamel'], J.PALETTE['rubber'], bevel=0.01)
    J.box('Door', (0, -2.82, 0.9), (1.6, 0.1, 1.8), m['Enamel'], J.PALETTE['rubber'], bevel=0.02)

# ---- ARN_Baffle_A 4.00x0.35x2.00 440 ----
def build_baffle(m):
    J.box('Body', (0, 0, 1.0), (4.0, 0.35, 2.0), m['Enamel'], J.PALETTE['shell'], bevel=0.02)
    for i, x in enumerate((-1.5, -0.5, 0.5, 1.5)):
        J.box('AbsorbPad%d' % i, (x, -0.145, 1.0), (0.9, 0.06, 1.4), m['Enamel'], J.PALETTE['rubber'], bevel=0.01)
    J.box('TopGroove', (0, 0, 1.98), (3.6, 0.2, 0.06), m['Enamel'], J.PALETTE['dark'], bevel=0.01)
    J.box('BaseTrim', (0, 0, 0.1), (4.0, 0.35, 0.2), m['Enamel'], J.PALETTE['rubber'], bevel=0.01)

deliver('ARN_Tram_A', (3.00, 8.00, 3.10), 2500, build_tram, lod=True,
        notes='움직이는 부품 없음. 선수 -Y(Blender) = +Z(Unity).')
deliver('ARN_Hangar_A', (9.00, 6.00, 6.50), 2000, build_hangar, lod=True,
        notes='움직이는 부품 없음. 문은 닫힌 상태 고정.')
deliver('ARN_Garden_A', (7.60, 5.60, 7.00), 2400, build_garden, lod=True,
        notes='움직이는 부품 없음. 창은 불투명 청록, 밝은 창 2개만 금색.')
deliver('ARN_Baffle_A', (4.00, 0.35, 2.00), 440, build_baffle, lod=False,
        notes='X 4m 반복 모듈. 양 끝은 비워 두지 않았으나 패드는 끝에서 0.05m 안쪽.')

with open('/home/hatch/jellydrift/scripts/results_A.json', 'w') as f:
    json.dump(RESULTS, f, indent=2, ensure_ascii=False)
print('GROUP A DONE', json.dumps(RESULTS, ensure_ascii=False))
