# Batch 3 group A HQ pass: ARN_Tram_A, ARN_Hangar_A, ARN_Garden_A, PRP_Toolbox_A
# Rebuilds the 4 A-group IDs from the original build_* code (kept verbatim)
# plus added detail parts. Same pipeline (jelly.py, deliver/render/export).
# Does NOT touch ARN_Baffle_A or any other ID.
#
# LEGACY NOTE (2026-12-17 rigpass): this script does NOT generate the current
# PRP_Toolbox_A .blend/.fbx. The current file is the HQ4 rebuild - see
# hq4_build.py + hq4_lib.py in the same source/ folder. Kept for history only.
# HQ-A Toolbox part map (all joined into one static mesh 'Body'): Base, Lid,
# LidSeam, HandleGrip + HandlePost0/1, CornerGuard* (8), Foot* (4), Latch,
# Clasp0/1, Hinge0/1, Hasp0/1, SpannerHandle/Head/Notch, GrooveH/GrooveV*,
# SideFrame*, Nameplate. No moving parts.
import sys, os, json, math, shutil
sys.path.insert(0, '/home/hatch/jellydrift/scripts')
import jelly as J
import bpy
from mathutils import Vector

ROOT = '/home/hatch/jellydrift/IncomingArt'
RESULTS = []
BEFORE = {'ARN_Tram_A': 556, 'ARN_Hangar_A': 504, 'ARN_Garden_A': 836, 'PRP_Toolbox_A': 84}
BEFORE1 = {'ARN_Tram_A': 164, 'ARN_Hangar_A': 162, 'ARN_Garden_A': 260, 'PRP_Toolbox_A': None}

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

def deliver(mid, dims, budget, build, lod=False, notes='', hq=''):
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
        f.write('- 삼각형 보강 전: LOD0 %d, LOD1 %s\n' % (BEFORE[mid], str(BEFORE1[mid]) if BEFORE1[mid] is not None else '없음'))
        f.write('- 메시 수: %d (%s)\n' % (len(meshes), ', '.join(meshes)))
        f.write('- 재질: Enamel, Team (최대 2개). 꼭짓점 색 Paint(BYTE_COLOR, POINT, 알파 1).\n')
        f.write('- 소켓 (Unity 기준 위치 x, y, z): %s\n' % (json.dumps(sock, ensure_ascii=False) if sock else '없음'))
        f.write('- 가동 각도/간섭 주의: %s\n' % notes)
        f.write('- 고퀄 보강(HQ): %s\n' % hq)
        f.write('- 원점: 접지면 중앙 (지시서 §3 기준)\n')
    RESULTS.append({'id': mid, 'dims_spec': dims, 'dims_meas': [round(v, 3) for v in b],
                    'tris0': tris, 'tris1': tris1, 'budget': budget, 'meshes': meshes,
                    'sockets_unity': sock, 'ok': tris <= budget and (tris1 is None or tris1 <= tris * 0.4),
                    'notes': notes, 'hq': hq})
    print('DELIVER', mid, 'tris', tris, 'lod1', tris1, 'bounds', [round(v, 3) for v in b])

def backup(mid):
    src = ROOT + '/' + mid + '/source/' + mid + '.blend'
    dst_dir = ROOT + '/' + mid + '/source/backup_pre_hq'
    os.makedirs(dst_dir, exist_ok=True)
    dst = dst_dir + '/' + mid + '.blend'
    if os.path.exists(src) and not os.path.exists(dst):
        shutil.copy2(src, dst)
        print('BACKUP', mid, '->', dst)

# ================= ARN_Tram_A 3.00x8.00x3.10 2500 ★ =================
def build_tram(m):
    # --- original parts (verbatim) ---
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
    # --- HQ additions (small parts: no bevel, 12 tris each) ---
    for si, sx in enumerate((-1, 1)):
        # window mullions on the side band (clear of doors at y=+-1.2)
        for i, y in enumerate((-3.0, -2.0, 2.0, 3.0)):
            J.box('Mullion%d_%d' % (si, i), (sx * 1.53, y, 2.05), (0.05, 0.10, 0.66), m['Enamel'], J.PALETTE['rubber'])
        # doors: leaf + dark window inset + handle strip + edge seams
        for di, dy in enumerate((-1.2, 1.2)):
            J.box('Door%d_%d' % (si, di), (sx * 1.525, dy, 1.45), (0.04, 1.1, 1.5), m['Enamel'], J.PALETTE['metal'])
            J.box('DoorWin%d_%d' % (si, di), (sx * 1.545, dy, 2.0), (0.02, 0.7, 0.45), m['Enamel'], J.PALETTE['dark'])
            J.box('DoorHandle%d_%d' % (si, di), (sx * 1.55, dy + 0.35, 1.5), (0.02, 0.05, 0.3), m['Enamel'], J.PALETTE['dark'])
            for ei, ey in enumerate((dy - 0.58, dy + 0.58)):
                J.box('DoorSeam%d_%d_%d' % (si, di, ei), (sx * 1.53, ey, 1.45), (0.03, 0.05, 1.5), m['Enamel'], J.PALETTE['dark'])
        # wave-stripe chevrons (3D relief on the stripe)
        for i, y in enumerate((-2.6, -0.9, 0.9, 2.6)):
            J.box('Chevron%d_%d' % (si, i), (sx * 1.525, y, 1.05), (0.05, 0.5, 0.14), m['Enamel'], J.PALETTE['signal'], rot=(math.radians(18 if y > 0 else -18), 0, 0))
        # side skirt + ribs
        J.box('Skirt%d' % si, (sx * 1.38, 0, 0.35), (0.05, 6.8, 0.4), m['Enamel'], J.PALETTE['dark'])
        for i, y in enumerate((-2.0, 0.0, 2.0)):
            J.box('SkirtRib%d_%d' % (si, i), (sx * 1.41, y, 0.35), (0.04, 0.08, 0.4), m['Enamel'], J.PALETTE['rubber'])
        # side mirror, flush on body
        J.box('Mirror%d' % si, (sx * 1.50, -3.7, 2.35), (0.06, 0.18, 0.3), m['Enamel'], J.PALETTE['dark'])
    # second wave stripe (signal) above the metal one
    J.box('WaveStripe2', (0, 0, 1.30), (3.02, 7.4, 0.08), m['Enamel'], J.PALETTE['signal'])
    # roof AC units + grilles, roof vents, roof rails + posts
    for i, y in enumerate((-2.0, 2.0)):
        J.box('RoofAC%d' % i, (0, y, 3.06), (1.7, 2.2, 0.16), m['Enamel'], J.PALETTE['metal'])
        for gi, gy in enumerate((y - 0.6, y, y + 0.6)):
            J.box('ACGrille%d_%d' % (i, gi), (0, gy, 3.15), (1.5, 0.18, 0.04), m['Enamel'], J.PALETTE['dark'])
    for i, y in enumerate((-0.5, 0.5)):
        J.cyl('RoofVent%d' % i, (0, y, 3.05), 0.12, 0.12, m['Enamel'], J.PALETTE['metal'], verts=10)
    for si, sx in enumerate((-1, 1)):
        J.box('RoofRail%d' % si, (sx * 1.35, 0, 3.03), (0.10, 7.6, 0.10), m['Enamel'], J.PALETTE['metal'])
        for i, y in enumerate((-3.0, 3.0)):
            J.box('RailPost%d_%d' % (si, i), (sx * 1.35, y, 3.02), (0.08, 0.08, 0.14), m['Enamel'], J.PALETTE['rubber'])
    # headlight housings + white reflector dots; rear lamps + housings
    for si, sx in enumerate((-1, 1)):
        J.box('LampHouseF%d' % si, (sx * 1.0, -3.90, 0.95), (0.36, 0.12, 0.36), m['Enamel'], J.PALETTE['dark'])
        J.cyl('LampDotF%d' % si, (sx * 1.0, -4.03, 0.95), 0.05, 0.02, m['Enamel'], J.PALETTE['white'], verts=8, rot=(math.radians(90), 0, 0))
        J.box('LampHouseR%d' % si, (sx * 1.0, 3.90, 0.95), (0.36, 0.12, 0.36), m['Enamel'], J.PALETTE['dark'])
        J.cyl('TailLamp%d' % si, (sx * 1.0, 3.98, 0.95), 0.12, 0.08, m['Enamel'], J.PALETTE['signal'], verts=10, rot=(math.radians(90), 0, 0))
    # bumpers front/rear
    J.box('BumperF', (0, -3.95, 0.55), (2.8, 0.22, 0.28), m['Enamel'], J.PALETTE['rubber'])
    J.box('BumperR', (0, 3.95, 0.55), (2.8, 0.22, 0.28), m['Enamel'], J.PALETTE['rubber'])
    # bogie detail: hubs, inner wheels, axles, suspension, under-chassis kit
    for si, sx in enumerate((-1, 1)):
        for bi, by in enumerate((-2.4, 2.4)):
            J.cyl('Hub%d_%d' % (si, bi), (sx * 1.0, by, 0.42), 0.16, 0.34, m['Enamel'], J.PALETTE['metal'], verts=10, rot=(0, math.radians(90), 0))
            J.cyl('WheelIn%d_%d' % (si, bi), (sx * 0.72, by, 0.42), 0.30, 0.10, m['Enamel'], J.PALETTE['rubber'], verts=10, rot=(0, math.radians(90), 0))
            J.box('Susp%d_%d' % (si, bi), (sx * 0.9, by, 0.78), (0.5, 0.5, 0.25), m['Enamel'], J.PALETTE['dark'])
    for bi, by in enumerate((-2.4, 2.4)):
        J.box('Axle%d' % bi, (0, by, 0.42), (2.0, 0.24, 0.18), m['Enamel'], J.PALETTE['dark'])
    for i, y in enumerate((-0.8, 0.8)):
        J.box('UnderBox%d' % i, (0, y, 0.22), (1.2, 1.0, 0.24), m['Enamel'], J.PALETTE['metal'])
    J.box('Battery', (0, 0, 0.20), (2.0, 1.2, 0.2), m['Enamel'], J.PALETTE['dark'])
    # windshield wipers + destination sign
    for si, sx in enumerate((-1, 1)):
        J.box('Wiper%d' % si, (sx * 0.6, -4.03, 2.0), (0.05, 0.05, 0.55), m['Enamel'], J.PALETTE['dark'], rot=(math.radians(-12), 0, 0))
    J.box('DestSign', (0, -4.02, 2.62), (1.2, 0.06, 0.28), m['Enamel'], J.PALETTE['dark'])
    J.box('DestStrip', (0, -4.06, 2.62), (1.0, 0.04, 0.08), m['Enamel'], J.PALETTE['signal'])

# ================= ARN_Hangar_A 9.00x6.00x6.50 2000 ★ =================
def build_hangar(m):
    # --- original parts (verbatim) ---
    J.box('Body', (0, 0, 2.25), (9.0, 6.0, 4.5), m['Enamel'], J.PALETTE['shell'], bevel=0.03)
    _roof = J.cyl('Roof', (0, 0, 4.6), 3.1, 9.0, m['Enamel'], J.PALETTE['metal'], verts=16, rot=(0, math.radians(90), 0))
    _roof.scale = (0.62, 1.0, 1.0)
    bpy.context.view_layer.objects.active = _roof
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    J.box('BaseTrim', (0, 0, 0.25), (9.1, 6.1, 0.5), m['Enamel'], J.PALETTE['rubber'], bevel=0.02)
    J.box('Door', (0, -3.02, 1.9), (3.6, 0.12, 3.6), m['Enamel'], J.PALETTE['metal'], bevel=0.02)
    J.box('DoorStripe', (0, -3.09, 1.9), (3.6, 0.04, 0.3), m['Enamel'], J.PALETTE['signal'], bevel=0.01)
    for si, sx in enumerate((-1, 1)):
        J.box('SideWindow%d' % si, (sx * 4.52, 0, 3.0), (0.06, 2.0, 0.9), m['Enamel'], J.PALETTE['dark'], bevel=0.01)
    J.torus('HoseReel', (4.55, 1.5, 1.2), 0.45, 0.09, m['Enamel'], J.PALETTE['rubber'], major_seg=12, minor_seg=6, rot=(0, math.radians(90), 0))
    J.cyl('HoseHub', (4.55, 1.5, 1.2), 0.18, 0.2, m['Enamel'], J.PALETTE['metal'], verts=10, rot=(0, math.radians(90), 0))
    # --- HQ additions ---
    # door rails + panels + hinges
    for si, sx in enumerate((-1, 1)):
        J.box('DoorRail%d' % si, (sx * 1.95, -3.02, 1.9), (0.18, 0.14, 3.8), m['Enamel'], J.PALETTE['rubber'])
    J.box('DoorRailTop', (0, -3.02, 3.85), (4.1, 0.14, 0.18), m['Enamel'], J.PALETTE['rubber'])
    for i, x in enumerate((-1.35, -0.45, 0.45, 1.35)):
        J.box('DoorPanel%d' % i, (x, -3.07, 1.9), (0.5, 0.05, 3.4), m['Enamel'], J.PALETTE['metal_d'])
    for i, z in enumerate((0.9, 2.9)):
        J.box('DoorBar%d' % i, (0, -3.07, z), (3.5, 0.05, 0.25), m['Enamel'], J.PALETTE['rubber'])
    for si, sx in enumerate((-1, 1)):
        for i, z in enumerate((0.8, 3.0)):
            J.box('DoorHinge%d_%d' % (si, i), (sx * 1.7, -3.07, z), (0.15, 0.08, 0.3), m['Enamel'], J.PALETTE['dark'])
    # roof purlins (follow arch slope) + ridge
    for i, (y, ang) in enumerate(((1.2, -14.6), (-1.2, 14.6), (2.2, -32.0), (-2.2, 32.0))):
        surf = 4.6 + 1.922 * math.sqrt(max(0.0, 1 - (y / 3.1) ** 2))
        J.box('Purlin%d' % i, (0, y, surf - 0.02), (9.0, 0.16, 0.12), m['Enamel'], J.PALETTE['metal_d'], rot=(math.radians(ang), 0, 0))
    J.box('Ridge', (0, 0, 6.44), (9.0, 0.34, 0.16), m['Enamel'], J.PALETTE['rubber'])
    # gable ribs on both end faces (vertical strips up to the arch)
    for si, sx in enumerate((-1, 1)):
        for i, y in enumerate((-2.0, -1.0, 0.0, 1.0, 2.0)):
            surf = 4.6 + 1.922 * math.sqrt(max(0.0, 1 - (y / 3.1) ** 2))
            h = surf - 4.5
            J.box('GableRib%d_%d' % (si, i), (sx * 4.52, y, 4.5 + h / 2), (0.1, 0.24, h), m['Enamel'], J.PALETTE['metal_d'])
    # wall panels: horizontal strips + vertical seams on both side walls
    for si, sx in enumerate((-1, 1)):
        for i, z in enumerate((1.5, 3.0)):
            J.box('WallPanel%d_%d' % (si, i), (sx * 4.52, 0, z), (0.06, 5.6, 0.3), m['Enamel'], J.PALETTE['metal_d'])
        for i, y in enumerate((-1.5, 1.5)):
            J.box('WallSeam%d_%d' % (si, i), (sx * 4.52, y, 2.25), (0.06, 0.3, 4.3), m['Enamel'], J.PALETTE['rubber'])
        # corner columns
        for ci, cy in enumerate((-2.9, 2.9)):
            J.box('CornerCol%d_%d' % (si, ci), (sx * 4.4, cy, 2.25), (0.35, 0.35, 4.5), m['Enamel'], J.PALETTE['rubber'])
    # base grooves on the trim
    for i, y in enumerate((-3.06, 3.06)):
        J.box('BaseGroove%d' % i, (0, y, 0.25), (8.8, 0.05, 0.15), m['Enamel'], J.PALETTE['dark'])
    # roof vents + caps
    for i, x in enumerate((-2.5, 2.5)):
        J.cyl('RoofVent%d' % i, (x, 0, 6.4), 0.28, 0.5, m['Enamel'], J.PALETTE['metal'], verts=12)
        J.cyl('VentCap%d' % i, (x, 0, 6.66), 0.34, 0.06, m['Enamel'], J.PALETTE['rubber'], verts=12)
    # wall louvers (front) + small windows front/back
    for i, x in enumerate((-3.0, 3.0)):
        J.box('Louver%d' % i, (x, -3.03, 3.2), (1.2, 0.08, 0.8), m['Enamel'], J.PALETTE['dark'])
        for s in range(3):
            J.box('LouverSlat%d_%d' % (i, s), (x, -3.04, 2.95 + s * 0.25), (1.1, 0.04, 0.08), m['Enamel'], J.PALETTE['metal'])
    for i, x in enumerate((-3.2, 3.2)):
        J.box('FrontWin%d' % i, (x, -3.03, 3.4), (1.4, 0.06, 0.8), m['Enamel'], J.PALETTE['dark'])
    for i, x in enumerate((-3.2, -1.1, 1.1, 3.2)):
        J.box('BackWin%d' % i, (x, 3.03, 3.4), (1.4, 0.06, 0.8), m['Enamel'], J.PALETTE['dark'])
    # coiled hose on the reel + nozzle + bracket
    J.torus('HoseCoil', (4.5, 1.5, 1.2), 0.45, 0.13, m['Enamel'], J.PALETTE['dark'], major_seg=12, minor_seg=6, rot=(0, math.radians(90), 0))
    J.box('HoseNozzle', (4.5, 1.5, 0.6), (0.15, 0.15, 0.4), m['Enamel'], J.PALETTE['metal'])
    J.box('HoseBracket', (4.5, 1.5, 1.85), (0.15, 0.5, 0.12), m['Enamel'], J.PALETTE['rubber'])
    # gutters along eaves + downspouts
    for i, y in enumerate((-3.0, 3.0)):
        J.cyl('Gutter%d' % i, (0, y, 4.55), 0.09, 9.0, m['Enamel'], J.PALETTE['rubber'], verts=10, rot=(0, math.radians(90), 0))
    for i, (x, y) in enumerate(((4.4, -3.02), (-4.4, 3.02))):
        J.cyl('Downspout%d' % i, (x, y, 2.2), 0.07, 4.4, m['Enamel'], J.PALETTE['metal'], verts=8)
    # door threshold strip (inside footprint)
    J.box('Threshold', (0, -2.95, 0.05), (4.0, 0.3, 0.1), m['Enamel'], J.PALETTE['dark'])

# ================= ARN_Garden_A 7.60x5.60x7.00 2400 ★ =================
def build_garden(m):
    # --- original parts (verbatim, except 4 bright windows instead of 2) ---
    J.box('Body', (0, 0, 0.6), (7.6, 5.6, 1.2), m['Enamel'], J.PALETTE['metal'], bevel=0.03)
    J.box('Glasshouse', (0, 0, 3.4), (7.0, 5.0, 4.4), m['Enamel'], J.PALETTE['metal_d'], bevel=0.02)
    for sy in (-1, 1):
        for i, x in enumerate((-2.4, -0.8, 0.8, 2.4)):
            col = J.PALETTE['gold'] if i in (1, 2) else J.PALETTE['metal']
            J.box('Window%d_%d' % (1 if sy > 0 else 0, i), (x, sy * 2.52, 3.4), (1.3, 0.06, 3.6), m['Enamel'], col, bevel=0.01)
    for si, sx in enumerate((-1, 1)):
        J.box('SideWindow%d' % si, (sx * 3.52, 0, 3.4), (0.06, 3.6, 3.6), m['Enamel'], J.PALETTE['metal'], bevel=0.01)
    for i, x in enumerate((-2.2, 0.0, 2.2)):
        J.box('Truss%d' % i, (x, 0, 5.9), (0.18, 5.0, 0.18), m['Enamel'], J.PALETTE['rubber'], bevel=0.01, rot=(0, 0, 0))
    J.box('RoofL', (0, -1.32, 6.25), (7.2, 2.9, 0.16), m['Enamel'], J.PALETTE['shell'], bevel=0.01, rot=(math.radians(24), 0, 0))
    J.box('RoofR', (0, 1.32, 6.25), (7.2, 2.9, 0.16), m['Enamel'], J.PALETTE['shell'], bevel=0.01, rot=(math.radians(-24), 0, 0))
    J.box('Ridge', (0, 0, 6.85), (7.2, 0.3, 0.2), m['Enamel'], J.PALETTE['rubber'], bevel=0.01)
    J.box('Door', (0, -2.82, 0.9), (1.6, 0.1, 1.8), m['Enamel'], J.PALETTE['rubber'], bevel=0.02)
    # --- HQ additions ---
    # leaf-vein diagonal ribs on both roof slopes (Euler XYZ: Rz first, then Rx)
    for si, (cy, tilt) in enumerate(((-1.32, 24.0), (1.32, -24.0))):
        ny, nz = -math.sin(math.radians(tilt)), math.cos(math.radians(tilt))
        for i, x in enumerate((-2.4, -0.8, 0.8, 2.4)):
            diag = 30.0 if (i % 2 == 0) else -30.0
            J.box('LeafRib%d_%d' % (si, i), (x, cy + ny * 0.05, 6.25 + nz * 0.05),
                  (0.14, 2.4, 0.08), m['Enamel'], J.PALETTE['rubber'],
                  rot=(math.radians(tilt), 0, math.radians(diag)))
        # ridge-to-eave main ribs
        for i, x in enumerate((-2.4, 0.0, 2.4)):
            J.box('MainRib%d_%d' % (si, i), (x, cy + ny * 0.05, 6.25 + nz * 0.05),
                  (0.16, 2.9, 0.08), m['Enamel'], J.PALETTE['metal_d'],
                  rot=(math.radians(tilt), 0, 0))
        # roof purlins along X on the slope
        for i, off in enumerate((-0.9, 0.9)):
            ly, lz = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
            J.box('Purlin%d_%d' % (si, i), (0, cy + off * ly + ny * 0.05, 6.25 + off * lz + nz * 0.05),
                  (7.0, 0.14, 0.08), m['Enamel'], J.PALETTE['metal_d'],
                  rot=(math.radians(tilt), 0, 0))
    # window mullions on front/back windows
    for sy in (-1, 1):
        for i, x in enumerate((-2.4, -0.8, 0.8, 2.4)):
            J.box('MullionV%d_%d' % (1 if sy > 0 else 0, i), (x, sy * 2.56, 3.4), (0.08, 0.05, 3.5), m['Enamel'], J.PALETTE['rubber'])
            J.box('MullionH%d_%d' % (1 if sy > 0 else 0, i), (x, sy * 2.56, 3.4), (1.24, 0.05, 0.08), m['Enamel'], J.PALETTE['rubber'])
    # side window mullions
    for si, sx in enumerate((-1, 1)):
        J.box('SideMullionV%d' % si, (sx * 3.56, 0, 3.4), (0.05, 0.08, 3.5), m['Enamel'], J.PALETTE['rubber'])
        J.box('SideMullionH%d' % si, (sx * 3.56, 0, 3.4), (0.05, 3.5, 0.08), m['Enamel'], J.PALETTE['rubber'])
    # glasshouse corner mullions
    for si, sx in enumerate((-1, 1)):
        for ci, cy in enumerate((-2.48, 2.48)):
            J.box('CornerMull%d_%d' % (si, ci), (sx * 3.48, cy, 3.4), (0.08, 0.08, 4.4), m['Enamel'], J.PALETTE['rubber'])
    # door frame + door panels + handle
    for si, sx in enumerate((-1, 1)):
        J.box('DoorPost%d' % si, (sx * 0.86, -2.84, 1.0), (0.12, 0.12, 2.0), m['Enamel'], J.PALETTE['shell'])
    J.box('DoorLintel', (0, -2.84, 1.95), (1.84, 0.12, 0.14), m['Enamel'], J.PALETTE['shell'])
    for i, x in enumerate((-0.4, 0.4)):
        J.box('DoorPanel%d' % i, (x, -2.88, 0.9), (0.6, 0.04, 0.7), m['Enamel'], J.PALETTE['metal'])
    J.cyl('DoorHandle', (0.55, -2.90, 1.0), 0.04, 0.1, m['Enamel'], J.PALETTE['gold'], verts=8, rot=(math.radians(90), 0, 0))
    # base steps in front of the door (inside footprint)
    J.box('Step0', (0, -2.68, 0.06), (2.4, 0.3, 0.12), m['Enamel'], J.PALETTE['shell'])
    J.box('Step1', (0, -2.70, 0.18), (1.8, 0.24, 0.24), m['Enamel'], J.PALETTE['metal'])
    # ridge vents + vent cylinders
    for i, x in enumerate((-2.2, 0.0, 2.2)):
        J.box('RidgeVent%d' % i, (x, 0, 6.98), (0.5, 0.3, 0.14), m['Enamel'], J.PALETTE['metal'])
    for i, x in enumerate((-1.1, 1.1)):
        J.cyl('RoofVent%d' % i, (x, 0, 6.98), 0.15, 0.14, m['Enamel'], J.PALETTE['metal'], verts=10)
    # ridge finials
    for i, x in enumerate((-3.5, 3.5)):
        J.cone('Finial%d' % i, (x, 0, 7.02), 0.12, 0.02, 0.3, m['Enamel'], J.PALETTE['gold'], verts=10)
    # base wall panels + corner columns
    for sy in (-1, 1):
        for i, x in enumerate((-2.4, 0.0, 2.4)):
            J.box('BasePanel%d_%d' % (1 if sy > 0 else 0, i), (x, sy * 2.82, 0.6), (2.0, 0.05, 0.25), m['Enamel'], J.PALETTE['metal_d'])
    for si, sx in enumerate((-1, 1)):
        for ci, cy in enumerate((-2.66, 2.66)):
            J.box('BaseCol%d_%d' % (si, ci), (sx * 3.66, cy, 0.6), (0.28, 0.28, 1.2), m['Enamel'], J.PALETTE['rubber'])
    # gutters at the glasshouse eaves + planters
    for i, y in enumerate((-2.78, 2.78)):
        J.box('Gutter%d' % i, (0, y, 1.28), (7.4, 0.12, 0.12), m['Enamel'], J.PALETTE['rubber'])
    for i, x in enumerate((-2.2, 2.2)):
        J.box('Planter%d' % i, (x, -2.55, 0.175), (1.6, 0.5, 0.35), m['Enamel'], J.PALETTE['shell'])
        J.box('PlanterSoil%d' % i, (x, -2.55, 0.36), (1.5, 0.4, 0.06), m['Enamel'], J.PALETTE['dark'])

# ================= PRP_Toolbox_A 0.84x0.46x0.42 480 =================
def build_toolbox(m):
    J.box('Base', (0, 0, 0.17), (0.84, 0.46, 0.34), m['Enamel'], J.PALETTE['metal'])
    J.box('Lid', (0, 0, 0.38), (0.80, 0.42, 0.08), m['Enamel'], J.PALETTE['shell'])
    # lid seam band between lid and base
    J.box('LidSeam', (0, 0, 0.335), (0.82, 0.44, 0.03), m['Enamel'], J.PALETTE['dark'])
    # angled handle: grip + 2 slanted posts
    J.box('HandleGrip', (0, 0, 0.42), (0.34, 0.05, 0.03), m['Enamel'], J.PALETTE['rubber'])
    for i, sx in enumerate((-1, 1)):
        J.box('HandlePost%d' % i, (sx * 0.14, 0, 0.395), (0.04, 0.04, 0.06), m['Enamel'], J.PALETTE['rubber'], rot=(0, math.radians(sx * 25), 0))
    # corner guards + feet
    for si, sx in enumerate((-1, 1)):
        for ci, cy in enumerate((-0.195, 0.195)):
            J.box('CornerGuard%d_%d' % (si, ci), (sx * 0.385, cy, 0.17), (0.07, 0.07, 0.34), m['Enamel'], J.PALETTE['rubber'])
            J.box('Foot%d_%d' % (si, ci), (sx * 0.32, cy * 0.77, 0.025), (0.10, 0.10, 0.05), m['Enamel'], J.PALETTE['dark'])
    # front latch + side clasps + back hinges + lid hasps
    J.box('Latch', (0, -0.21, 0.30), (0.16, 0.04, 0.12), m['Enamel'], J.PALETTE['gold'])
    for i, sx in enumerate((-1, 1)):
        J.box('Clasp%d' % i, (sx * 0.41, 0, 0.32), (0.04, 0.14, 0.12), m['Enamel'], J.PALETTE['gold'])
        J.box('Hinge%d' % i, (sx * 0.2, 0.215, 0.33), (0.14, 0.03, 0.10), m['Enamel'], J.PALETTE['metal_d'])
        J.box('Hasp%d' % i, (sx * 0.25, -0.21, 0.40), (0.06, 0.04, 0.06), m['Enamel'], J.PALETTE['gold'])
    # spanner relief on the front face: handle + head + notch
    J.box('SpannerHandle', (0.22, -0.235, 0.18), (0.26, 0.02, 0.06), m['Enamel'], J.PALETTE['dark'])
    J.cyl('SpannerHead', (0.05, -0.235, 0.18), 0.09, 0.02, m['Enamel'], J.PALETTE['dark'], verts=10, rot=(math.radians(90), 0, 0))
    J.box('SpannerNotch', (-0.03, -0.238, 0.18), (0.05, 0.025, 0.06), m['Enamel'], J.PALETTE['metal'])
    # panel grooves on the front face
    J.box('GrooveH', (0, -0.235, 0.10), (0.6, 0.02, 0.03), m['Enamel'], J.PALETTE['dark'])
    for i, x in enumerate((-0.3, 0.3)):
        J.box('GrooveV%d' % i, (x, -0.235, 0.18), (0.03, 0.02, 0.2), m['Enamel'], J.PALETTE['dark'])
    # side panel frames
    for i, sx in enumerate((-1, 1)):
        for j, z in enumerate((0.12, 0.26)):
            J.box('SideFrame%d_%d' % (i, j), (sx * 0.42, 0, z), (0.02, 0.3, 0.03), m['Enamel'], J.PALETTE['metal_d'])
    # nameplate on the lid
    J.box('Nameplate', (0, 0, 0.425), (0.2, 0.08, 0.02), m['Enamel'], J.PALETTE['metal'])
    # join everything into one Body mesh (strip live bevels first)
    for o in list(bpy.context.scene.objects):
        if o.type == 'MESH':
            for mod in list(o.modifiers):
                o.modifiers.remove(mod)
    bpy.ops.object.select_all(action='DESELECT')
    for o in list(bpy.context.scene.objects):
        if o.type == 'MESH':
            o.select_set(True)
    bpy.context.view_layer.objects.active = bpy.context.scene.objects['Base']
    bpy.ops.object.join()
    bpy.context.active_object.name = 'Body'

for _mid in ('ARN_Tram_A', 'ARN_Hangar_A', 'ARN_Garden_A', 'PRP_Toolbox_A'):
    backup(_mid)

deliver('ARN_Tram_A', (3.00, 8.00, 3.10), 2500, build_tram, lod=True,
        notes='움직이는 부품 없음. 선수 -Y(Blender) = +Z(Unity).',
        hq='창틀 멀리언, 문짝+창+손잡이+이음새, 물결 띠 2단+셰브론, 지붕 에어컨2+벤트+루프레일, 헤드라이트 하우징+흰 반사점+후미등, 범퍼 전후, 대차 허브+안쪽 바퀴+차축+현가+하부 장비, 사이드 스커트, 와이퍼, 행선판.')
deliver('ARN_Hangar_A', (9.00, 6.00, 6.50), 2000, build_hangar, lod=True,
        notes='움직이는 부품 없음. 문은 닫힌 상태 고정.',
        hq='문 레일+패널+힌지, 지붕 퍼린+마루+게이블 리브, 지붕 벤트2, 감긴 호스 코일+노즐, 벽 패널+이음새, 모서리 기둥, 받침 홈, 루버+작은 창 전후, 홈통+다운스파우트, 문턱.')
deliver('ARN_Garden_A', (7.60, 5.60, 7.00), 2400, build_garden, lod=True,
        notes='움직이는 부품 없음. 창은 불투명 청록, 밝은 창 4개 금색.',
        hq='잎맥형 대각 리브+주 리브+퍼린, 창 멀리언 전후/측면, 밝은 창 4개, 문틀+문 패널+손잡이, 받침 계단 2단, 지붕 마루 벤트+벤트 실린더+피니얼, 받침 패널+기둥, 홈통, 화단.')
deliver('PRP_Toolbox_A', (0.84, 0.46, 0.42), 480, build_toolbox,
        notes='단일 고정 메시 Body 하나로 합침. 움직이는 부품 없음.',
        hq='뚜껑 이음새 밴드, 비스듬한 손잡이(기울어진 포스트), 모서리 보호대, 옆면 스패너 릴리프(손잡이+헤드+노치), 다리 4개, 패널 홈 3개, 걸쇠(래치+측면 클라스프+뒷면 힌지+뚜껑 해스프), 측면 프레임, 명판. 단일 Body 유지.')

with open('/home/hatch/jellydrift/scripts/results_HQ_A.json', 'w') as f:
    json.dump(RESULTS, f, indent=2, ensure_ascii=False)
print('GROUP A HQ DONE', json.dumps(RESULTS, ensure_ascii=False))
