# HQ3 group C: ARN_Zone_A, ARN_Flag_A, KIT_Shield_A, KIT_Pulse_A
# High-quality reinforcement of the batch3 deliveries. Original build code is
# reproduced verbatim (same geometry, same pipeline), then HQ parts are added.
# Original .blend is backed up to source/backup_pre_hq/<ID>.blend first.
#
# LEGACY NOTE (2026-12-17 rigpass): this script does NOT generate the current
# .blend/.fbx. The current files are the HQ4 rebuild - see hq4_build.py +
# hq4_lib.py in the same source/ folder (copies of ~/jellydrift/hq4/). Kept here
# for history only; do not re-run it expecting the current geometry/names.
# Part comments below describe the HQ3-era parts; HQ4 part names differ
# (e.g. Shield Plate0/Plate1 -> ShellL/ShellR, Pulse Grip0 -> GripL).
import sys, os, json, math, shutil, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jelly as J
import bpy

ROOT = '/home/hatch/jellydrift/IncomingArt'
RESULTS = []
SHELL_D = (198/255, 206/255, 178/255, 1.0)  # darker shell (growth rings)

def unity_pos(bloc):
    x, y, z = bloc
    return (round(x, 3), round(z, 3), round(-y, 3))

def rbox(name, loc, dims, mat, color, rot):
    """Box with exact local dims under a rotation (J.box sets world bbox dims,
    which shrinks rotated boxes). Scale first, then keep the rotation."""
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = (dims[0]/2.0, dims[1]/2.0, dims[2]/2.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return J.finish_obj(o, mat, color)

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

def compose_sheet(mid, base):
    pdir = base + '/preview'
    for src, dst in (('front', 'front'), ('side', 'side'), ('back34', 'rear34'), ('thumb', 'thumb')):
        shutil.copy(pdir + '/views/%s.png' % src, pdir + '/%s_%s.png' % (mid, dst))
    comp = '/home/hatch/jellydrift/scripts/compose_preview.py'
    subprocess.run(['python3', comp, pdir, mid], check=True)

def deliver(mid, dims, budget, build, notes='', origin_note='접지면 중앙'):
    base = ROOT + '/' + mid
    # back up the original .blend (once)
    bdir = base + '/source/backup_pre_hq'
    os.makedirs(bdir, exist_ok=True)
    orig = base + '/source/' + mid + '.blend'
    bak = bdir + '/' + mid + '.blend'
    if os.path.exists(orig) and not os.path.exists(bak):
        shutil.copy2(orig, bak)
        print('BACKUP', mid, '->', bak)
    J.new_scene()
    mats = J.materials()
    build(mats)
    tris = J.tri_count()
    b, mn, mx = J.bounds()
    os.makedirs(base + '/source', exist_ok=True)
    os.makedirs(base + '/export', exist_ok=True)
    os.makedirs(base + '/preview', exist_ok=True)
    # per-object tri report (evaluated)
    dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            me.calc_loop_triangles()
            print('  PART', mid, o.name, len(me.loop_triangles),
                  [m.name if m else None for m in me.materials])
            ev.to_mesh_clear()
    J.save_blend(base + '/source/' + mid + '.blend')
    J.export_fbx(base + '/export/' + mid + '.fbx')
    J.add_lights()
    render_views(mid, base)
    compose_sheet(mid, base)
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
        f.write('- 삼각형 LOD0: %d (상한 %d), LOD1: 없음\n' % (tris, budget))
        f.write('- 메시 수: %d (%s)\n' % (len(meshes), ', '.join(meshes)))
        f.write('- 재질: Enamel, Team (최대 2개). 꼭짓점 색 Paint(BYTE_COLOR, POINT, 알파 1).\n')
        f.write('- 소켓 (Unity 기준 위치 x, y, z): %s\n' % (json.dumps(sock, ensure_ascii=False) if sock else '없음'))
        f.write('- 가동 각도/간섭 주의: %s\n' % notes)
        f.write('- 원점: %s\n' % origin_note)
    RESULTS.append({'id': mid, 'dims_spec': dims, 'dims_meas': [round(v, 3) for v in b],
                    'tris0': tris, 'tris1': None, 'budget': budget, 'meshes': meshes,
                    'sockets_unity': sock, 'ok': tris <= budget,
                    'notes': notes})
    print('DELIVER', mid, 'tris', tris, 'bounds', [round(v, 3) for v in b])

# ---- ARN_Zone_A 0.46x0.46x0.90 340 (different model; NOT part of the rigpass) ----
def build_zone(m):
    # original (batch3_b). Body: base block. Pole: mast. Flag: pennant (static here).
    # Signal: EMPTY socket at the top (Unity y 0.9).
    J.box('Body', (0, 0, 0.06), (0.46, 0.46, 0.12), m['Enamel'], J.PALETTE['rubber'], bevel=0.01)
    J.cyl('Pole', (0, 0, 0.48), 0.05, 0.72, m['Enamel'], J.PALETTE['metal'], verts=8)
    J.cone('Flag', (0, 0, 0.66), 0.24, 0.24, 0.03, m['Team'], J.PALETTE['team_w'], verts=3, rot=(math.radians(90), 0, 0))
    J.empty('Signal', (0, 0, 0.9))
    # HQ: base plinth + step, pole collars, flag border + ribs
    J.box('BasePlinth', (0, 0, 0.02), (0.475, 0.475, 0.04), m['Enamel'], J.PALETTE['dark'], bevel=0.01)
    J.box('BaseStep', (0, 0, 0.135), (0.38, 0.38, 0.03), m['Enamel'], J.PALETTE['signal'])
    J.cyl('PoleCollar', (0, 0, 0.175), 0.075, 0.05, m['Enamel'], J.PALETTE['metal_d'], verts=12)
    J.cyl('PoleCollarMid', (0, 0, 0.45), 0.07, 0.04, m['Enamel'], J.PALETTE['metal_d'], verts=8)
    J.cone('FlagBorder', (0, 0.009, 0.66), 0.25, 0.25, 0.006, m['Enamel'], J.PALETTE['metal'], verts=3, rot=(math.radians(90), 0, 0))
    J.box('FlagRibC0', (0, -0.020, 0.70), (0.025, 0.012, 0.28), m['Enamel'], J.PALETTE['metal'])
    J.box('FlagRibC1', (0, 0.020, 0.70), (0.025, 0.012, 0.28), m['Enamel'], J.PALETTE['metal'])
    rbox('FlagRibD0', (0.045, -0.020, 0.71), (0.025, 0.012, 0.28), m['Enamel'], J.PALETTE['metal'], rot=(0, math.radians(-30), 0))
    rbox('FlagRibD1', (-0.045, -0.020, 0.71), (0.025, 0.012, 0.28), m['Enamel'], J.PALETTE['metal'], rot=(0, math.radians(30), 0))
    rbox('FlagRibD2', (0.045, 0.020, 0.71), (0.025, 0.012, 0.28), m['Enamel'], J.PALETTE['metal'], rot=(0, math.radians(-30), 0))
    rbox('FlagRibD3', (-0.045, 0.020, 0.71), (0.025, 0.012, 0.28), m['Enamel'], J.PALETTE['metal'], rot=(0, math.radians(30), 0))

# ---- ARN_Flag_A 1.00x0.30x2.60 290 ----
def build_flag(m):
    # --- ARN_Flag_A parts (HQ3 names; HQ4 renamed Body -> BaseFoot etc.) ---
    # Body: base block (static). Pole: main mast, z 0.13..2.58 (static).
    # Vane (below): MOVING part, origin (0,0,2.30) on the pole axis, rotates about
    #   Blender Z (= Unity Y). Cap: gold finial ball on the pole top (static).
    J.box('Body', (0, 0, 0.075), (0.5, 0.3, 0.15), m['Enamel'], J.PALETTE['rubber'], bevel=0.01)
    J.cyl('Pole', (0, 0, 1.35), 0.07, 2.45, m['Enamel'], J.PALETTE['metal'], verts=10)
    vane = J.box('Vane', (0, 0, 2.3), (1.0, 0.05, 0.5), m['Team'], J.PALETTE['team_w'])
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
    # HQ: CollarBase (box collar at pole base) + PivotBlock (pivot the Vane turns
    #   on, z ~2.02) + CapSeat (finial seat) are static; the VaneFrame* rails are
    #   joined into Vane so they rotate with it.
    J.box('CollarBase', (0, 0, 0.18), (0.18, 0.18, 0.06), m['Enamel'], J.PALETTE['metal_d'])
    J.box('PivotBlock', (0, 0, 2.02), (0.16, 0.16, 0.06), m['Enamel'], J.PALETTE['metal_d'])
    J.box('CapSeat', (0, 0, 2.61), (0.16, 0.16, 0.05), m['Enamel'], J.PALETTE['gold'])
    f0 = J.box('VaneFrameTop', (0, 0, 2.56), (1.02, 0.06, 0.04), m['Enamel'], J.PALETTE['metal'])
    f1 = J.box('VaneFrameBottom', (0, 0, 2.04), (1.02, 0.06, 0.04), m['Enamel'], J.PALETTE['metal'])
    f2 = J.box('VaneFrameEndL', (-0.49, 0, 2.30), (0.04, 0.06, 0.52), m['Enamel'], J.PALETTE['metal'])
    f3 = J.box('VaneFrameEndR', (0.49, 0, 2.30), (0.04, 0.06, 0.52), m['Enamel'], J.PALETTE['metal'])
    bpy.ops.object.select_all(action='DESELECT')
    for o in (vane, f0, f1, f2, f3):
        o.select_set(True)
    bpy.context.view_layer.objects.active = vane
    bpy.ops.object.join()

# ---- KIT_Shield_A 0.68x0.32x0.62 820 (origin: back panel center) ----
def build_shield(m):
    # --- KIT_Shield_A parts (HQ3 names; HQ4: Plate0/1 -> ShellL/R etc.) ---
    # Body: back panel, origin = panel centre (front sticks out -Y). Plate0/Plate1:
    #   two overlapping curved shell plates on the front. TeamCore: orange centre
    #   dome. Rim: rim ring. Signal (below): EMPTY socket, Blender (0,-0.35,0) =
    #   Unity (0,0,+0.35). No moving parts.
    J.box('Body', (0, 0, 0), (0.68, 0.06, 0.62), m['Enamel'], J.PALETTE['shell'], bevel=0.01)
    for i, sx in enumerate((-1, 1)):
        s = J.sphere('Plate%d' % i, (sx * 0.14, -0.12, 0.0), 1.0, m['Enamel'], J.PALETTE['shell'], seg=12, rings=8)
        s.scale = (0.20, 0.12, 0.30)
        bpy.context.view_layer.objects.active = s
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    J.cyl('TeamCore', (0, -0.26, 0), 0.12, 0.05, m['Team'], J.PALETTE['team_w'], verts=12, rot=(math.radians(90), 0, 0))
    J.cyl('Rim', (0, -0.20, 0), 0.16, 0.03, m['Enamel'], J.PALETTE['metal'], verts=12, rot=(math.radians(90), 0, 0))
    J.empty('Signal', (0, -0.35, 0))
    # HQ: GrowthRing* (thin tori seated on each shell dome) + RimBarTop/Bottom
    #   (rim trim) + CoreBorder (blue ring around TeamCore) are front dressing;
    #   HandleGrip/HandlePost* (rear grip), Strap0/1 (rear straps) and
    #   HingeLeaf*/HingePin (top hinge) are on the back (+Y) face. All static.
    for i, sx in enumerate((-1, 1)):
        r = J.torus('GrowthRing%d' % i, (sx*0.14, -0.18, 0), 0.20, 0.01, m['Enamel'], SHELL_D,
                    major_seg=10, minor_seg=3, rot=(math.radians(90), 0, 0))
        r.scale = (0.865, 1.30, 1.0)
        bpy.context.view_layer.objects.active = r
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    J.box('RimBarTop', (0, 0, 0.3125), (0.69, 0.07, 0.015), m['Enamel'], J.PALETTE['metal'])
    J.box('RimBarBottom', (0, 0, -0.3125), (0.69, 0.07, 0.015), m['Enamel'], J.PALETTE['metal'])
    J.cyl('CoreBorder', (0, -0.24, 0), 0.135, 0.012, m['Enamel'], J.PALETTE['metal_d'], verts=12, rot=(math.radians(90), 0, 0))
    J.box('HandleGrip', (0, 0.038, 0), (0.05, 0.02, 0.28), m['Enamel'], J.PALETTE['rubber'])
    J.box('HandlePost0', (0, 0.038, -0.115), (0.05, 0.02, 0.05), m['Enamel'], J.PALETTE['rubber'])
    J.box('HandlePost1', (0, 0.038, 0.115), (0.05, 0.02, 0.05), m['Enamel'], J.PALETTE['rubber'])
    J.box('Strap0', (0, 0.037, -0.17), (0.44, 0.016, 0.07), m['Enamel'], J.PALETTE['rubber'])
    J.box('Strap1', (0, 0.037, 0.17), (0.44, 0.016, 0.07), m['Enamel'], J.PALETTE['rubber'])
    J.box('HingeLeaf0', (-0.08, 0.037, 0.26), (0.10, 0.016, 0.08), m['Enamel'], J.PALETTE['metal_d'])
    J.box('HingeLeaf1', (0.08, 0.037, 0.26), (0.10, 0.016, 0.08), m['Enamel'], J.PALETTE['metal_d'])
    J.cyl('HingePin', (0, 0.0385, 0.26), 0.009, 0.16, m['Enamel'], J.PALETTE['metal'], verts=8, rot=(0, math.radians(90), 0))

# ---- KIT_Pulse_A 0.54x0.48x0.56 800 (origin: back panel center) ----
def build_pulse(m):
    # --- KIT_Pulse_A parts (HQ3 names; HQ4: Rotor is a 6-blade fan, Drum lathed) ---
    # Body: back panel, origin = panel centre (front sticks out -Y). Rotor (below):
    #   MOVING part, origin (0,-0.37,0) on the drum axis, rotates about Blender Y
    #   (= Unity Z, front). Ring/Core/Nozzle: front rings + nozzle around the rotor.
    #   Grip0/1: side grips. Muzzle (below): EMPTY socket, Blender (0,-0.45,0) =
    #   Unity (0,0,+0.45).
    J.box('Body', (0, 0, 0), (0.54, 0.06, 0.56), m['Enamel'], J.PALETTE['shell'], bevel=0.01)
    rotor = J.cyl('Rotor', (0, -0.16, 0), 0.20, 0.28, m['Enamel'], J.PALETTE['metal'], verts=16, rot=(math.radians(90), 0, 0))
    J.torus('Ring', (0, -0.28, 0), 0.16, 0.03, m['Enamel'], J.PALETTE['shell'], major_seg=16, minor_seg=6, rot=(math.radians(90), 0, 0))
    J.cyl('Core', (0, -0.30, 0), 0.08, 0.06, m['Enamel'], J.PALETTE['signal'], verts=10, rot=(math.radians(90), 0, 0))
    J.cyl('Nozzle', (0, -0.36, 0), 0.10, 0.15, m['Enamel'], J.PALETTE['rubber'], verts=10, rot=(math.radians(90), 0, 0))
    for i, sx in enumerate((-1, 1)):
        J.box('Grip%d' % i, (sx * 0.20, -0.10, 0), (0.10, 0.30, 0.20), m['Enamel'], J.PALETTE['rubber'], bevel=0.01)
    J.empty('Muzzle', (0, -0.45, 0))
    # HQ: DrumRing0/1 (joined into Rotor, spin with it) + Grill* (front grill) +
    #   Vent* (side vent slats) + HandleBar/HandlePost* (rear handle) + Foot0/1
    #   (forward stand feet at the bottom front) are static except the drum rings.
    #   RIGPASS note: HQ4 moved Foot0/1 inward - the HQ3 feet floated off the drum.
    d0 = J.torus('DrumRing0', (0, -0.08, 0), 0.20, 0.008, m['Enamel'], J.PALETTE['shell'], major_seg=12, minor_seg=3, rot=(math.radians(90), 0, 0))
    d1 = J.torus('DrumRing1', (0, -0.24, 0), 0.20, 0.008, m['Enamel'], J.PALETTE['shell'], major_seg=12, minor_seg=3, rot=(math.radians(90), 0, 0))
    bpy.ops.object.select_all(action='DESELECT')
    for o in (rotor, d0, d1):
        o.select_set(True)
    bpy.context.view_layer.objects.active = rotor
    bpy.ops.object.join()
    for i, ang in enumerate((0, 60, 120)):
        rbox('Grill%d' % i, (0, -0.315, 0), (0.34, 0.012, 0.03), m['Enamel'], J.PALETTE['metal_d'], rot=(0, math.radians(ang), 0))
    for i, (sx, sz) in enumerate(((-1, -0.20), (-1, 0.20), (1, -0.20), (1, 0.20))):
        J.box('Vent%d' % i, (sx*0.22, -0.035, sz), (0.10, 0.012, 0.03), m['Enamel'], J.PALETTE['metal_d'])
    J.box('HandleBar', (0, 0.054, 0), (0.20, 0.02, 0.05), m['Enamel'], J.PALETTE['rubber'])
    J.box('HandlePost0', (-0.08, 0.0465, 0), (0.04, 0.035, 0.05), m['Enamel'], J.PALETTE['rubber'])
    J.box('HandlePost1', (0.08, 0.0465, 0), (0.04, 0.035, 0.05), m['Enamel'], J.PALETTE['rubber'])
    J.box('Foot0', (-0.15, -0.06, -0.25), (0.08, 0.12, 0.06), m['Enamel'], J.PALETTE['rubber'])
    J.box('Foot1', (0.15, -0.06, -0.25), (0.08, 0.12, 0.06), m['Enamel'], J.PALETTE['rubber'])

deliver('ARN_Zone_A', (0.46, 0.46, 0.90), 340, build_zone,
        notes='Flag은 고정. Signal 상단(Unity y 0.9). HQ 보강: 베이스 플린스·스텝, 기둥 칼라 2개, 깃판 테두리·리브(전/후면).',
        origin_note='접지면 중앙 (지시서 §3 기준)')
deliver('ARN_Flag_A', (1.00, 0.30, 2.60), 290, build_flag,
        notes='Vane 회전축 Y(Unity). 체커 구멍 2개 실제 절단. Vane 원점은 기둥 축. HQ 보강: 베인 프레임(Vane에 결합·함께 회전), 기둥 칼라, 피벗 블록, 꼭대기 캡 시트.')
deliver('KIT_Shield_A', (0.68, 0.32, 0.62), 820, build_shield,
        notes='움직이는 부품 없음. Signal 앞면(Unity z +0.35). HQ 보강: 성장 고리 2개, 림 트림, Team 코어 테두리, 뒤판 손잡이·스트랩·힌지.',
        origin_note='뒤판 중앙 (정면 -Y 방향으로 돌출)')
deliver('KIT_Pulse_A', (0.54, 0.48, 0.56), 800, build_pulse,
        notes='Rotor는 정면 Z(Unity) 축 회전. Muzzle은 드럼 끝. 회전 시 본체 관통 없음. HQ 보강: 동심원 드럼 링 2개(Rotor에 결합·함께 회전), 전면 그릴, 측면 벤트, 뒤판 손잡이, 받침 다리(전방 스탠드 발).',
        origin_note='뒤판 중앙 (정면 -Y 방향으로 돌출)')

with open('/home/hatch/jellydrift/scripts/results_hq3_C.json', 'w') as f:
    json.dump(RESULTS, f, indent=2, ensure_ascii=False)
print('HQ3 GROUP C DONE', json.dumps(RESULTS, ensure_ascii=False))
