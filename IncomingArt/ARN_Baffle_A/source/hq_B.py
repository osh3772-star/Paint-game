# JellyDrift 3rd pass HQ reinforcement — Group B: ARN_Baffle_A, ARN_Mast_A, ARN_Spawn_A, ARN_Speaker_A
# Same pipeline as batch3_a/b.py (jelly.py helpers, same FBX settings, same render views).
# Mast: FIXED the detached upper pole — re-aimed +12 deg so its bottom end lands
# inside the lower pole (was -12 deg: bottom end floated at y=-0.408, z=3.17 while
# the lower pole top was at y=0, z=3.4; head bar was also off the pole top).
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
                    'sockets_unity': sock, 'ok': tris <= budget,
                    'notes': notes})
    print('DELIVER', mid, 'tris', tris, 'bounds', [round(v, 3) for v in b])

# ---- ARN_Baffle_A 4.00x0.35x2.00 440 (was 308) ----
def build_baffle(m):
    J.box('Body', (0, 0, 1.0), (4.0, 0.35, 2.0), m['Enamel'], J.PALETTE['shell'], bevel=0.02)
    # absorb grid: each former pad -> 3 slats, centre slat proud, side slats recessed
    for i, x in enumerate((-1.5, -0.5, 0.5, 1.5)):
        J.box('Slat%d_0' % i, (x - 0.32, -0.1525, 1.0), (0.26, 0.05, 1.4), m['Enamel'], J.PALETTE['rubber'])
        J.box('Slat%d_1' % i, (x, -0.15, 1.0), (0.26, 0.06, 1.4), m['Enamel'], J.PALETTE['rubber'])
        J.box('Slat%d_2' % i, (x + 0.32, -0.1525, 1.0), (0.26, 0.05, 1.4), m['Enamel'], J.PALETTE['rubber'])
        # raised bump on the centre slat (front -0.1875, inside D tolerance)
        J.box('Bump%d' % i, (x, -0.178, 1.0), (0.18, 0.015, 0.3), m['Enamel'], J.PALETTE['metal'])
    J.box('TopGroove', (0, 0, 1.98), (3.6, 0.2, 0.06), m['Enamel'], J.PALETTE['dark'], bevel=0.01)
    J.box('BaseTrim', (0, 0, 0.1), (4.0, 0.35, 0.2), m['Enamel'], J.PALETTE['rubber'])
    # side frame posts, inset so the outer 0.1 m at each end is crossbars only
    for i, sx in enumerate((-1, 1)):
        J.box('FramePost%d' % i, (sx * 1.85, 0, 1.0), (0.1, 0.36, 1.9), m['Enamel'], J.PALETTE['metal'])
        J.box('Foot%d' % i, (sx * 1.5, 0, 0.07), (0.4, 0.36, 0.14), m['Enamel'], J.PALETTE['rubber'])
        J.box('EndBar%d' % i, (sx * 1.95, 0, 1.95), (0.1, 0.36, 0.1), m['Enamel'], J.PALETTE['shell'])
    # colour stripe, front and back
    J.box('StripeF', (0, -0.175, 1.62), (3.8, 0.01, 0.12), m['Enamel'], J.PALETTE['signal'])
    J.box('StripeB', (0, 0.175, 0.5), (3.8, 0.01, 0.12), m['Enamel'], J.PALETTE['signal'])

# ---- ARN_Mast_A 1.40x1.00x5.20 780 (was 444) ----
def build_mast(m):
    J.box('Body', (0, 0, 0.2), (1.4, 1.0, 0.4), m['Enamel'], J.PALETTE['rubber'], bevel=0.02)
    # tapered lower pole
    J.cone('PoleLower', (0, 0, 1.9), 0.18, 0.14, 3.0, m['Enamel'], J.PALETTE['metal'], verts=12)
    # FIXED: upper pole re-aimed +12 deg (was -12 deg, detached). Bottom end now at
    # (0, 0, 3.25), inside the lower pole (top z=3.4); top end (0, -0.395, 5.108)
    # lands inside the head bar.
    J.cone('PoleUpper', (0, -0.1975, 4.179), 0.14, 0.11, 1.9, m['Enamel'], J.PALETTE['metal'],
           verts=12, rot=(math.radians(12), 0, 0))
    # joint collar + hinge + pin at the bend
    J.cyl('JointCollar', (0, -0.02, 3.30), 0.19, 0.28, m['Enamel'], J.PALETTE['metal_d'], verts=12)
    J.box('Hinge', (0, -0.16, 3.30), (0.34, 0.12, 0.40), m['Enamel'], J.PALETTE['shell'])
    J.cyl('HingePin', (0, -0.16, 3.30), 0.04, 0.42, m['Enamel'], J.PALETTE['metal'], verts=6,
          rot=(0, math.radians(90), 0))
    # cable conduit: down the back of the lower pole (foot embedded in the base),
    # then along the upper pole into the head bar
    J.cyl('CableLow', (0, 0.17, 1.85), 0.04, 3.3, m['Enamel'], J.PALETTE['dark'], verts=6)
    J.cyl('CableUp', (0, -0.0575, 4.179), 0.04, 1.7, m['Enamel'], J.PALETTE['dark'], verts=6,
          rot=(math.radians(12), 0, 0))
    # base bolts
    for i, (bx, by) in enumerate(((0.55, 0.35), (-0.55, 0.35), (0.55, -0.35), (-0.55, -0.35))):
        J.cyl('BaseBolt%d' % i, (bx, by, 0.43), 0.05, 0.06, m['Enamel'], J.PALETTE['metal_d'], verts=6)
    J.box('HeadBar', (0, -0.36, 5.02), (1.2, 0.25, 0.25), m['Enamel'], J.PALETTE['shell'], bevel=0.02)
    for i, x in enumerate((-0.4, 0.0, 0.4)):
        J.box('Head%d' % i, (x, -0.36, 5.02), (0.3, 0.22, 0.22), m['Enamel'], J.PALETTE['shell'], bevel=0.01)
        J.cyl('Lens%d' % i, (x, -0.485, 5.0), 0.09, 0.04, m['Enamel'], J.PALETTE['dark'], verts=10,
              rot=(math.radians(90), 0, 0))
        # opaque lens face + white specular dot (no real light)
        J.cyl('LensDot%d' % i, (x + 0.03, -0.51, 5.03), 0.03, 0.015, m['Enamel'], J.PALETTE['white'],
              verts=6, rot=(math.radians(90), 0, 0))
    J.box('BaseStripe', (0, 0, 0.42), (1.42, 1.02, 0.06), m['Enamel'], J.PALETTE['signal'], bevel=0.01)

# ---- ARN_Spawn_A 2.00x2.00x0.16 480 (was 252) ----
def build_spawn(m):
    J.torus('Body', (0, 0, 0.09), 0.9, 0.07, m['Enamel'], J.PALETTE['shell'], major_seg=16, minor_seg=6)
    for i, (x, y) in enumerate(((0.64, 0.64), (-0.64, 0.64), (0.64, -0.64), (-0.64, -0.64))):
        J.box('TeamPlate%d' % i, (x, y, 0.12), (0.42, 0.16, 0.04), m['Team'], J.PALETTE['team_w'],
              rot=(0, 0, math.radians(45 if (x*y) > 0 else -45)))
    J.box('DirectionNotch', (0, -0.95, 0.08), (0.2, 0.12, 0.16), m['Enamel'], J.PALETTE['signal'])
    # raised rim segments on the ring top, at the 4 axes (top z=0.165, +3.1% of H)
    J.box('RimN', (0, 0.9, 0.15), (0.35, 0.14, 0.03), m['Enamel'], J.PALETTE['shell'])
    J.box('RimS', (0, -0.9, 0.15), (0.35, 0.14, 0.03), m['Enamel'], J.PALETTE['shell'])
    J.box('RimE', (0.9, 0, 0.15), (0.14, 0.35, 0.03), m['Enamel'], J.PALETTE['shell'])
    J.box('RimW', (-0.9, 0, 0.15), (0.14, 0.35, 0.03), m['Enamel'], J.PALETTE['shell'])
    # inner ring groove (dark line on the inner wall; inner dia 1.61 m at the groove)
    J.torus('InnerGroove', (0, 0, 0.09), 0.82, 0.015, m['Enamel'], J.PALETTE['dark'],
            major_seg=8, minor_seg=3)
    # 4-division markers on the floor inside the ring, at the axes
    J.box('MarkerN', (0, 0.6, 0.015), (0.12, 0.06, 0.03), m['Enamel'], J.PALETTE['signal'])
    J.box('MarkerS', (0, -0.6, 0.015), (0.12, 0.06, 0.03), m['Enamel'], J.PALETTE['signal'])
    J.box('MarkerE', (0.6, 0, 0.015), (0.06, 0.12, 0.03), m['Enamel'], J.PALETTE['signal'])
    J.box('MarkerW', (-0.6, 0, 0.015), (0.06, 0.12, 0.03), m['Enamel'], J.PALETTE['signal'])
    # floor studs at the diagonals
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        J.box('Stud%d' % i, (sx * 0.45, sy * 0.45, 0.015), (0.08, 0.08, 0.03),
              m['Enamel'], J.PALETTE['metal'])

# ---- ARN_Speaker_A 1.40x0.80x1.80 600 (was 292) ----
def build_speaker(m):
    J.box('Body', (0, 0, 0.9), (1.4, 0.8, 1.8), m['Enamel'], J.PALETTE['shell'], bevel=0.03)
    J.box('BaseTrim', (0, 0, 0.1), (1.42, 0.82, 0.2), m['Enamel'], J.PALETTE['rubber'], bevel=0.01)
    J.cone('ConeLower', (0, -0.22, 0.55), 0.42, 0.18, 0.3, m['Enamel'], J.PALETTE['dark'], verts=12,
           rot=(math.radians(78), 0, 0))
    J.cone('ConeUpper', (0, -0.22, 1.35), 0.42, 0.18, 0.3, m['Enamel'], J.PALETTE['dark'], verts=12,
           rot=(math.radians(102), 0, 0))
    J.cyl('CoreLower', (0, -0.38, 0.55), 0.1, 0.05, m['Enamel'], J.PALETTE['signal'], verts=10,
          rot=(math.radians(90), 0, 0))
    J.cyl('CoreUpper', (0, -0.38, 1.35), 0.1, 0.05, m['Enamel'], J.PALETTE['signal'], verts=10,
          rot=(math.radians(90), 0, 0))
    J.box('Bracket', (0, 0.32, 0.9), (1.0, 0.15, 0.4), m['Enamel'], J.PALETTE['metal'], bevel=0.01)
    # cone rib + grill rings on the front face around each cone tip (tilt kept)
    for i, z in enumerate((0.55, 1.35)):
        J.torus('Rib%d' % i, (0, -0.40, z), 0.30, 0.02, m['Enamel'], J.PALETTE['metal'],
                major_seg=6, minor_seg=3, rot=(math.radians(90), 0, 0))
        J.torus('Grill%d' % i, (0, -0.40, z), 0.22, 0.02, m['Enamel'], J.PALETTE['dark'],
                major_seg=6, minor_seg=3, rot=(math.radians(90), 0, 0))
    # bracket arms as top mounting lugs (stay inside the H tolerance)
    for i, sx in enumerate((-1, 1)):
        J.box('Arm%d' % i, (sx * 0.45, 0, 1.83), (0.12, 0.30, 0.10), m['Enamel'], J.PALETTE['metal'])
    # mounting bolts on the front face corners
    for i, (bx, bz) in enumerate(((0.6, 0.30), (-0.6, 0.30), (0.6, 1.50), (-0.6, 1.50))):
        J.box('Bolt%d' % i, (bx, -0.41, bz), (0.08, 0.03, 0.08), m['Enamel'], J.PALETTE['metal'])
    # cable lying on the top face
    J.cyl('Cable', (0, 0, 1.83), 0.03, 1.0, m['Enamel'], J.PALETTE['dark'], verts=6,
          rot=(0, math.radians(90), 0))
    # housing seam around the middle
    J.box('HousingSeam', (0, 0, 1.0), (1.42, 0.82, 0.03), m['Enamel'], J.PALETTE['dark'])

deliver('ARN_Baffle_A', (4.00, 0.35, 2.00), 440, build_baffle,
        notes='X 4m 반복 모듈. 양 끝 0.1m는 가로대만(슬랫·범프 없음). 흡음 슬랫 12개+범프 4개, 측면 프레임 기둥 2개, 받침 다리 2개, 전후 신호 띠, 상단 끝 가로대 2개.')
deliver('ARN_Mast_A', (1.40, 1.00, 5.20), 780, build_mast,
        notes='움직이는 부품 없음. 실제 라이트 없음. 상단 폴 +12도로 교정해 하단 폴과 연결(분리 결함 수정). 관절 칼라·힌지·힌지핀·케이블관·베이스 볼트 4개·렌즈 흰 반사점 3개. 테이퍼 폴.')
deliver('ARN_Spawn_A', (2.00, 2.00, 0.16), 480, build_spawn,
        notes='움직이는 부품 없음. 안지름 1.61m(링 홈 기준), 링 본체 1.66m. 방향 홈은 정면(-Y, Unity +Z). raised 림 4구간, 안쪽 링 홈, 바닥 스터드 4개, 4분할 마커 4개. Team판 베벨은 예산 초과로 미적용.')
deliver('ARN_Speaker_A', (1.40, 0.80, 1.80), 600, build_speaker,
        notes='원추 2개는 고정(기울기만 표현). 실제 사운드 없음. 콘 리브·그릴 링 각 2개, 상단 브래킷 암 2개, 장착 볼트 4개, 상단 케이블, 하우징 이음새.')

with open('/home/hatch/jellydrift/scripts/results_hq_B.json', 'w') as f:
    json.dump(RESULTS, f, indent=2, ensure_ascii=False)
print('GROUP B HQ DONE', json.dumps(RESULTS, ensure_ascii=False))
