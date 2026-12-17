# Batch 3 group C: ARN_Flag_A, KIT_Shield_A, KIT_Pulse_A, PRP_Toolbox_A
#
# LEGACY NOTE (2026-12-17 rigpass): this script does NOT generate the current
# .blend/.fbx. The current files are the HQ4 rebuild - see hq4_build.py +
# hq4_lib.py in the same source/ folder. Kept for history only.
# Part map (batch3 names; HQ4 renamed most parts, see hq4_build.py):
#   Flag: Body(base) + Pole(mast) + Vane(MOVING, origin (0,0,2.30), rot Blender Z)
#         + Cap(finial).  Shield: Body(back panel) + Plate0/1(shells) + TeamCore
#         (dome) + Rim + Signal EMPTY socket Unity (0,0,+0.35). No moving parts.
#   Pulse: Body + Rotor(MOVING, origin (0,-0.37,0), rot Blender Y) + Ring/Core/
#         Nozzle(front) + Grip0/1 + Muzzle EMPTY socket Unity (0,0,+0.45).
#   Toolbox: Base+Lid+Handle+HandlePost0/1+Latch+Spanner, all joined into one
#         static mesh 'Body'. No moving parts.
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

def deliver(mid, dims, budget, build, lod=False, notes='', origin_note='접지면 중앙'):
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
        f.write('- 원점: %s\n' % origin_note)
    RESULTS.append({'id': mid, 'dims_spec': dims, 'dims_meas': [round(v, 3) for v in b],
                    'tris0': tris, 'tris1': tris1, 'budget': budget, 'meshes': meshes,
                    'sockets_unity': sock, 'ok': tris <= budget and (tris1 is None or tris1 <= tris * 0.4),
                    'notes': notes})
    print('DELIVER', mid, 'tris', tris, 'lod1', tris1, 'bounds', [round(v, 3) for v in b])

# ---- ARN_Flag_A 1.00x0.30x2.60 290 ----
def build_flag(m):
    J.box('Body', (0, 0, 0.075), (0.5, 0.3, 0.15), m['Enamel'], J.PALETTE['rubber'], bevel=0.01)
    J.cyl('Pole', (0, 0, 1.35), 0.07, 2.45, m['Enamel'], J.PALETTE['metal'], verts=10)
    vane = J.box('Vane', (0, 0, 2.3), (1.0, 0.05, 0.5), m['Team'], J.PALETTE['team_w'])
    # checker holes: 2 boolean cutters
    for i, x in enumerate((-0.25, 0.25)):
        bpy.ops.mesh.primitive_cube_add(location=(x, 0, 2.3))
        cut = bpy.context.active_object
        cut.name = 'Cutter%d' % i
        cut.dimensions = (0.18, 0.12, 0.18)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        mod = vane.modifiers.new('Bool%d' % i, 'BOOLEAN')
        mod.operation = 'DIFFERENCE'
        mod.object = cut
        bpy.context.view_layer.objects.active = vane
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut, do_unlink=True)
    J.sphere('Cap', (0, 0, 2.6), 0.09, m['Enamel'], J.PALETTE['gold'], seg=8, rings=4)

# ---- KIT_Shield_A 0.68x0.32x0.62 820 (origin: back panel center) ----
def build_shield(m):
    J.box('Body', (0, 0, 0), (0.68, 0.06, 0.62), m['Enamel'], J.PALETTE['shell'], bevel=0.01)
    for i, sx in enumerate((-1, 1)):
        s = J.sphere('Plate%d' % i, (sx * 0.14, -0.12, 0.0), 1.0, m['Enamel'], J.PALETTE['shell'], seg=12, rings=8)
        s.scale = (0.20, 0.12, 0.30)
        bpy.context.view_layer.objects.active = s
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    J.cyl('TeamCore', (0, -0.26, 0), 0.12, 0.05, m['Team'], J.PALETTE['team_w'], verts=12, rot=(math.radians(90), 0, 0))
    J.cyl('Rim', (0, -0.20, 0), 0.16, 0.03, m['Enamel'], J.PALETTE['metal'], verts=12, rot=(math.radians(90), 0, 0))
    J.empty('Signal', (0, -0.35, 0))

# ---- KIT_Pulse_A 0.54x0.48x0.56 800 (origin: back panel center) ----
def build_pulse(m):
    J.box('Body', (0, 0, 0), (0.54, 0.06, 0.56), m['Enamel'], J.PALETTE['shell'], bevel=0.01)
    J.cyl('Rotor', (0, -0.16, 0), 0.20, 0.28, m['Enamel'], J.PALETTE['metal'], verts=16, rot=(math.radians(90), 0, 0))
    J.torus('Ring', (0, -0.28, 0), 0.16, 0.03, m['Enamel'], J.PALETTE['shell'], major_seg=16, minor_seg=6, rot=(math.radians(90), 0, 0))
    J.cyl('Core', (0, -0.30, 0), 0.08, 0.06, m['Enamel'], J.PALETTE['signal'], verts=10, rot=(math.radians(90), 0, 0))
    J.cyl('Nozzle', (0, -0.36, 0), 0.10, 0.15, m['Enamel'], J.PALETTE['rubber'], verts=10, rot=(math.radians(90), 0, 0))
    for i, sx in enumerate((-1, 1)):
        J.box('Grip%d' % i, (sx * 0.20, -0.10, 0), (0.10, 0.30, 0.20), m['Enamel'], J.PALETTE['rubber'], bevel=0.01)
    J.empty('Muzzle', (0, -0.45, 0))

# ---- PRP_Toolbox_A 0.84x0.46x0.42 480 (single fixed mesh) ----
def build_toolbox(m):
    J.box('Base', (0, 0, 0.17), (0.84, 0.46, 0.34), m['Enamel'], J.PALETTE['metal'], bevel=0.02)
    J.box('Lid', (0, 0, 0.38), (0.80, 0.42, 0.08), m['Enamel'], J.PALETTE['shell'], bevel=0.01)
    J.box('Handle', (0, 0, 0.40), (0.30, 0.06, 0.04), m['Enamel'], J.PALETTE['rubber'], bevel=0.01)
    J.box('HandlePost0', (-0.13, 0, 0.40), (0.04, 0.04, 0.04), m['Enamel'], J.PALETTE['rubber'], bevel=0.01)
    J.box('HandlePost1', (0.13, 0, 0.40), (0.04, 0.04, 0.04), m['Enamel'], J.PALETTE['rubber'], bevel=0.01)
    J.box('Latch', (0, -0.21, 0.30), (0.16, 0.04, 0.12), m['Enamel'], J.PALETTE['gold'], bevel=0.01)
    J.box('Spanner', (0.25, -0.22, 0.18), (0.30, 0.02, 0.10), m['Enamel'], J.PALETTE['dark'], bevel=0.01)
    # join everything into one Body mesh (strip live bevels first: they create
    # degenerate tris on the joined intersecting boxes)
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

deliver('ARN_Flag_A', (1.00, 0.30, 2.60), 290, build_flag,
        notes='Vane 회전축 Y(Unity). 체커 구멍 2개 실제 절단. Vane 원점은 기둥 축.')
deliver('KIT_Shield_A', (0.68, 0.32, 0.62), 820, build_shield,
        notes='움직이는 부품 없음. Signal 앞면(Unity z +0.35).',
        origin_note='뒤판 중앙 (정면 -Y 방향으로 돌출)')
deliver('KIT_Pulse_A', (0.54, 0.48, 0.56), 800, build_pulse,
        notes='Rotor는 정면 Z(Unity) 축 회전. Muzzle은 드럼 끝. 회전 시 본체 관통 없음.',
        origin_note='뒤판 중앙 (정면 -Y 방향으로 돌출)')
deliver('PRP_Toolbox_A', (0.84, 0.46, 0.42), 480, build_toolbox,
        notes='단일 고정 메시 Body 하나로 합침. 움직이는 부품 없음.')

with open('/home/hatch/jellydrift/scripts/results_C.json', 'w') as f:
    json.dump(RESULTS, f, indent=2, ensure_ascii=False)
print('GROUP C DONE', json.dumps(RESULTS, ensure_ascii=False))
