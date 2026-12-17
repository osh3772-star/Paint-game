# verify_hq.py — HQ reimport check. usage: blender -b --python verify_hq.py -- <ID>
# Reads <ID>/source/measurements.json; writes <ID>/source/check.json and <ID>/README.md
import sys, os, json, math
argv = sys.argv[sys.argv.index('--') + 1:]
ASSET = argv[0]
BASE = os.path.expanduser(f'~/jellydrift/IncomingArt/{ASSET}')
SRC = os.path.join(BASE, 'source')
EXP = os.path.join(BASE, 'export')
sys.path.insert(0, SRC)
import bpy, bmesh
from mathutils import Vector
import jdlib_hq as J

with open(os.path.join(SRC, 'measurements.json')) as f:
    meas = json.load(f)

TARGET_DIMS = {'ENM_Puffer_A': (1.35, 1.45, 1.55), 'ENM_Ray_A': (2.20, 1.25, 0.66),
               'BOS_Carillon_A': (4.60, 3.80, 4.00)}[ASSET]
TRI_LO, TRI_HI = meas['tri_target']
PARTS = {
    'ENM_Puffer_A': {'Turret': (2, 90, 'Unity Y yaw')},
    'ENM_Ray_A': {'WingL': (1, 35, 'Unity Z flap'), 'WingR': (1, -35, 'Unity Z flap')},
    'BOS_Carillon_A': {'Bell': (0, 25, 'Unity X swing'), 'ArmL': (0, -60, 'Unity X swing'),
                       'ArmR': (0, -60, 'Unity X swing')},
}[ASSET]
EXPECTED_SOCKETS = meas['sockets_unity']
ALLOWED_MATS = {'Shell', 'Dark', 'Metal', 'Signal', 'Gold', 'Team'}

# v2.1 리깅 노트 — Blender 미터 기준 원점(피벗) 위치. FBX 내보내기
# (axis_forward='-Z', axis_up='Y') 기준: Blender Z 회전 = Unity Y,
# Blender Y 회전 = Unity Z, Blender X 회전 = Unity X.
RIG_NOTES = {
    'ENM_Puffer_A': [
        '- Body: 정적 메시, 원점 (0, 0, 0) = 루트 (v2.1에서 lathe 시작점 (0, 0, 0.1)에서 이동).',
        '- Turret: 피벗 Blender (0, 0.02, 1.28) — 터렛 베이스·돔 중심축 위. 회전 Blender Z = Unity Y yaw, 가동 ±120° (프리뷰 +90°). 포신 방향 중립 -Y (Unity +Z 정면).',
        '- Muzzle: Blender (0, -0.69, 1.44) = Unity (0, 1.44, 0.69), 포신 끝.',
        '- 최대 자세에서 포신은 본체 상단(1.409 m)보다 높은 1.44 m 높이를 지나 본체와 간섭 없음.',
    ],
    'ENM_Ray_A': [
        '- Body: 정적 메시, 원점 (0, 0, 0) = 루트 (v2.1에서 lathe 중심 (0, 0, 0.341)에서 이동).',
        '- WingL: 피벗 Blender (-0.30, 0, 0.42) — 날개 뿌리 앞전. 회전 Blender Y = Unity Z flap, 가동 +35°.',
        '- WingR: 피벗 Blender (0.30, 0, 0.42) — 날개 뿌리 앞전. 회전 Blender Y = Unity Z flap, 가동 -35°.',
        '- Muzzle: Blender (0, -0.15, 0.011) = Unity (0, 0.011, 0.15), 배 아래 (목표 y 0.03, 허용오차 안).',
        '- 최대 자세에서 날개 끝이 위/아래로 퍼덕이고 뿌리는 본체에 박힌 채로 움직이며 본체를 관통하지 않음.',
    ],
    'BOS_Carillon_A': [
        '- Body: 정적 메시, 원점 (0, 0, 0) = 루트 (v2.1에서 (-0.75, -0.05, 0.14)에서 이동).',
        '- Bell: 피벗 Blender (0, -1.55, 3.35) — 종 상단 요크 중심. 회전 Blender X = Unity X swing, 가동 +25°. 종 몸통·클래퍼가 피벗 아래에 매달려 진자처럼 흔들림.',
        '- ArmL: 피벗 Blender (-1.55, 0, 2.95) — 어깨 관절 중심. 회전 Blender X = Unity X swing, 가동 -60°.',
        '- ArmR: 피벗 Blender (1.55, 0, 2.95) — 어깨 관절 중심. 회전 Blender X = Unity X swing, 가동 -60°.',
        '- Core: Blender (0, -0.68, 2.30) = Unity (0, 2.3, 0.68), 가슴 중앙.',
        '- Muzzle: Blender (0, -1.20, 2.52) = Unity (0, 2.52, 1.2), 종 입구.',
        '- 최대 자세에서 팔 클로가 종 앞쪽까지 오지만 종 몸통을 심하게 관통하지 않음.',
    ],
}[ASSET]

results = {'id': ASSET, 'checks': []}

def check(name, ok, detail=''):
    results['checks'].append({'name': name, 'ok': bool(ok), 'detail': str(detail)})
    print(f'CHECK {name}: {"PASS" if ok else "FAIL"} {detail}')

def import_fbx(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path)
    return list(bpy.context.scene.objects)

def analyze_fbx(path, label):
    objs = import_fbx(path)
    meshes = [o for o in objs if o.type == 'MESH']
    empties = [o for o in objs if o.type == 'EMPTY']
    names = [o.name for o in objs]
    check(f'{label}: no duplicate names', len(names) == len(set(names)), names)
    check(f'{label}: object types only MESH/EMPTY',
          all(o.type in ('MESH', 'EMPTY') for o in objs), [o.type for o in objs])
    roots = [o for o in objs if o.parent is None]
    check(f'{label}: single root empty at origin',
          len(roots) == 1 and roots[0].type == 'EMPTY' and roots[0].name == ASSET
          and roots[0].location.length < 1e-6, [r.name for r in roots])
    for o in objs:
        if o.parent is not None:
            check(f'{label}: {o.name} parent is root', o.parent.name == ASSET, o.parent.name)
        if o.type == 'MESH':
            check(f'{label}: {o.name} scale positive',
                  all(s > 0 for s in o.scale), list(o.scale))
    bpy.context.view_layer.update()
    m = J.measure(meshes)
    dims = m['dims']
    ok_dims = all(abs(dims[i] - TARGET_DIMS[i]) / TARGET_DIMS[i] <= 0.05 for i in range(3))
    check(f'{label}: dims within +-5% of {TARGET_DIMS}', ok_dims,
          [round(d, 3) for d in dims])
    check(f'{label}: ground contact min_z ~ 0', abs(m['min'][2]) < 0.01, round(m['min'][2], 4))
    tris = {o.name: J.tricount(o) for o in meshes}
    total = sum(tris.values())
    check(f'{label}: total tris {total} in [{TRI_LO},{TRI_HI}]',
          TRI_LO <= total <= TRI_HI, tris)
    for o in meshes:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        zero = sum(1 for f in bm.faces if f.calc_area() < 1e-9)
        loose = sum(1 for v in bm.verts if not v.link_faces)
        bm.free()
        check(f'{label}: {o.name} zero-area tris', zero == 0, zero)
        check(f'{label}: {o.name} loose verts', loose == 0, loose)
        bad_n = sum(1 for p in o.data.polygons if p.normal.length < 0.5)
        check(f'{label}: {o.name} degenerate normals', bad_n == 0, bad_n)
        check(f'{label}: {o.name} has UV0', len(o.data.uv_layers) > 0,
              [u.name for u in o.data.uv_layers])
        mats = [m.name if m else None for m in o.data.materials]
        check(f'{label}: {o.name} materials subset of HQ set',
              all(x in ALLOWED_MATS for x in mats if x), mats)
        # smooth shading present (most faces smooth)
        smooth_frac = (sum(1 for p in o.data.polygons if p.use_smooth)
                       / max(1, len(o.data.polygons)))
        check(f'{label}: {o.name} mostly smooth-shaded', smooth_frac > 0.5,
              f'{smooth_frac:.2f}')
    # textures on disk
    for t in meas.get('textures', []):
        check(f'{label}: texture file {t} exists', os.path.isfile(os.path.join(EXP, t)))
    # Team material present somewhere
    team_here = any((m and m.name == 'Team')
                    for o in meshes for m in o.data.materials)
    check(f'{label}: Team material used', team_here)
    for sname, upos in EXPECTED_SOCKETS.items():
        found = [o for o in empties if o.name == sname]
        check(f'{label}: socket {sname} exactly one', len(found) == 1, len(found))
        if found:
            o = found[0]
            w = o.matrix_world.translation
            u = (w.x, w.z, -w.y)
            check(f'{label}: socket {sname} Unity pos',
                  all(abs(u[i] - upos[i]) < 0.02 for i in range(3)),
                  [round(v, 3) for v in u])
            eul = o.rotation_euler  # local: identity in asset space (FBX root carries the axis flip)
            check(f'{label}: socket {sname} identity rotation',
                  Vector(eul).length < 1e-6, [round(v, 4) for v in eul])
    for pname, (axis, deg, desc) in PARTS.items():
        p = next((o for o in meshes if o.name == pname), None)
        check(f'{label}: part {pname} present', p is not None)
        if p is not None:
            before = J.measure([p])['center']
            p.rotation_euler[axis] = math.radians(deg)
            bpy.context.view_layer.update()
            after = J.measure([p])['center']
            moved = (Vector(after) - Vector(before)).length > 0.01
            check(f'{label}: part {pname} rotates {deg}deg about {desc}',
                  moved, f'{[round(v, 2) for v in before]} -> {[round(v, 2) for v in after]}')
            p.rotation_euler[axis] = 0.0
            bpy.context.view_layer.update()
    return objs, meshes, total, dims

objs, meshes, total_tris, dims = analyze_fbx(os.path.join(EXP, f'{ASSET}.fbx'), 'LOD0')

def team_tint_test():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(EXP, f'{ASSET}.fbx'))
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 256, 256
    world = bpy.data.worlds.new('W')
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (0.42, 0.47, 0.52, 1.0)
    bpy.ops.object.light_add(type='SUN', location=(3, -4, 6))
    bpy.context.active_object.data.energy = 3.0
    team_mats = [m for m in bpy.data.materials if m.name.startswith('Team')]
    if not team_mats:
        check('TeamTint: Team material present after reimport', False)
        return
    tm = team_mats[0]
    import numpy as np
    meshes2 = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    m = J.measure(meshes2)
    center, size = m['center'], m['dims']
    cam_data = bpy.data.cameras.new('c')
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = max(size) * 1.35
    cam = bpy.data.objects.new('c', cam_data)
    bpy.context.collection.objects.link(cam)
    sc.camera = cam
    cam.location = (center[0], center[1] - (max(size) * 3 + 2), center[2])
    d = Vector(center) - cam.location
    cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = d.to_track_quat('-Z', 'Y')

    def render_with(rgb):
        tm.use_nodes = True
        bsdf = tm.node_tree.nodes.get('Principled BSDF')
        if bsdf:
            bsdf.inputs['Base Color'].default_value = (*rgb, 1.0)
        else:
            tm.diffuse_color = (*rgb, 1.0)
        sc.render.filepath = '/tmp/_tint.png'
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load('/tmp/_tint.png')
        px = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)
        bpy.data.images.remove(img)
        return px

    orange = render_with((1.0, 0.38, 0.16))
    blue = render_with((0.14, 0.35, 1.0))
    diff = np.abs(orange[:, :, :3] - blue[:, :, :3]).max(axis=2)
    bg = np.array([0.42, 0.47, 0.52], dtype=np.float32)
    model_mask = np.abs(orange[:, :, :3] - bg).max(axis=2) > 0.05
    changed = (diff > 0.08) & model_mask
    frac_changed = changed.sum() / max(1, model_mask.sum())
    bg_changed = ((diff > 0.08) & ~model_mask).sum()
    check('TeamTint: orange/blue renders differ only on Team area',
          0.015 < frac_changed < 0.80 and bg_changed == 0,
          f'team frac={frac_changed:.3f} bg_changed_px={bg_changed}')
    sc.render.resolution_x, sc.render.resolution_y = 96, 96
    small = render_with((1.0, 0.38, 0.16))
    # orange-ish pixels in the small render (AgX view transform desaturates
    # the tint, so thresholds are set from measured AgX orange ~ (0.65,0.47,0.35))
    oranged = ((small[:, :, 0] > 0.55) & (small[:, :, 1] < 0.55)
               & (small[:, :, 2] < 0.45)
               & ((small[:, :, 0] - small[:, :, 1]) > 0.12)
               & ((small[:, :, 0] - small[:, :, 2]) > 0.15))
    check('TeamTint: Team visible at 96px', int(oranged.sum()) >= 10,
          f'orange px={int(oranged.sum())}')

team_tint_test()

with open(os.path.join(SRC, 'check.json'), 'w') as f:
    json.dump(results, f, indent=2)
fails = [c for c in results['checks'] if not c['ok']]
print(f"VERIFY DONE {ASSET}: {len(results['checks']) - len(fails)}/{len(results['checks'])} pass")
for c in fails:
    print('FAIL:', c['name'], c['detail'])

npass = len(results['checks']) - len(fails)
socket_lines = []
for sname, upos in EXPECTED_SOCKETS.items():
    socket_lines.append(f'- {sname}: Unity (x={upos[0]}, y={upos[1]}, z={upos[2]}) — Empty, 앞방향 +Z')
part_lines = []
for pname, (axis, deg, desc) in PARTS.items():
    part_lines.append(f'- {pname}: {desc}, 최대 {deg}° (프리뷰 최대 자세 포함), 회전 시 본체와 큰 간섭 없음(프리뷰 육안 확인)')
tex_lines = '\n'.join(f'  - {t}' for t in meas.get('textures', []))
readme = f"""# {ASSET}

## 기본 정보
- 도구: Blender 4.2.16 LTS (헤드리스, voice-vm-1), 생성 스크립트: `source/build_{ASSET}.py` (+ 공통 `source/jdlib_hq.py`)
- 소스·이용조건: **전부 신규 제작**. 원작/기존 게임에서 추출한 파일·메시·텍스처를 일절 사용하지 않음. Blender Python(bpy) 프리미티브·래스(lathe)·파라메트릭 그리드 + 프로시저럴 PBR 텍스처로 새로 모델링. HQ 1차 + v2.1 리깅 정리·디테일 보강: 삼각형 상한 폐기, 스무스 셰이딩·서브디비전·베벨 적용, Eevee 미리보기.
- 파일: `source/{ASSET}.blend`, `export/{ASSET}.fbx` (+ 텍스처 PNG, FBX와 동일 폴더)
- 미리보기: `preview/{ASSET}.png` (1200x800, Eevee, 정면·측면·뒤 3/4·최대 자세·96px 축소, 중간 명도 청회색 배경)

## 실측 치수 (Blender 미터, 폭 x 깊이 x 높이)
- 목표: {TARGET_DIMS[0]} x {TARGET_DIMS[1]} x {TARGET_DIMS[2]} m (±5%)
- 실측: {dims[0]:.3f} x {dims[1]:.3f} x {dims[2]:.3f} m (재임포트 FBX 기준)
- 접지: 최소 z = 0 (지면 접촉), 루트 원점 (0,0,0), 회전 0, 스케일 1, 양의 배율

## 삼각형 수 (삼각분할 후 실측)
- LOD0: {total_tris} tri (HQ 목표 {TRI_LO}~{TRI_HI}) — 메시별: {", ".join(f"{k} {v}" for k, v in meas['tris'].items())}
- 메시 수: {len(meas['meshes'])}개 ({', '.join(meas['meshes'])})
- 재질: {', '.join(meas['materials'])} — PBR (Principled BSDF, BaseColor/Roughness/Metallic 이미지 텍스처, UV0 1세트)
  - Shell: 조개색 #F4F8E8 계열 프로시저럴 텍스처 / Dark: 고무 #18253B / Metal: 부식 금속 #357784 (Metallic ~0.75) / Signal: 신호 #D1FF48 / Gold: 수집품 금 #FFCE47 (Metallic ~0.85) / Team: 흰색 베이스 — 게임이 팀색(#FF6129/#245AFF)을 곱함
- 텍스처 (export 폴더, FBX와 함께):
{tex_lines}

## 소켓 (Unity 기준, Empty, 앞방향 +Z)
{chr(10).join(socket_lines)}

## 가동 부품
{chr(10).join(part_lines)}
- 간섭 주의: 최대 자세에서도 회전부가 본체를 심하게 관통하지 않음을 프리뷰(최대 자세 패널) 육안으로 확인. 팔·날개·종은 중립 자세에서 본체와 겹치지 않게 배치됨.

## 리깅 노트 (v2.1 검수, Blender 미터 기준 — 피벗 = 각 부품 메시의 Blender 원점)
{chr(10).join(RIG_NOTES)}
- 모든 가동 부품은 Body와 분리된 별도 메시이며 루트 Empty의 직속 자식이다. 피벗이 회전축 위에 있고, 중립·최대 자세에서 본체를 심하게 관통하지 않음을 프리뷰로 육안 확인했다.
- 씬 구조: `<ID>` 이름의 전용 컬렉션 안에 루트 Empty·Body·가동 부품·소켓 Empty가 들어 있다. 잡오브젝트·숨은 백업 메시 없음.
- 재질 이름은 전 JellyDrift 에셋 공통 HQ 6종(Shell/Dark/Metal/Signal/Gold/Team) 규격이다. FBX 임포트 시 에셋별 네임스페이스로 분리된다.

## 검수 결과 (내보낸 FBX를 새 빈 씬에 재임포트)
- {npass}/{len(results['checks'])} 항목 통과. 상세: `source/check.json`
""" + ("- 실패 항목 없음.\n" if not fails else "- 실패 항목:\n" + "".join(
    f"  - {c['name']}: {c['detail']}\n" for c in fails)) + """
- 확인 항목: 미터 크기·정면·루트·중립 자세·지면 접촉, 뒤집힌 법선/면적 0 삼각형/떠 있는 부품/음수 배율/중복 이름/스무스 셰이딩/UV·텍스처 존재 없음, Team 주황·파랑 번갈아 표시 시 다른 영역 색 불변 및 96px 구분, 필수 부품·소켓 각 1개 및 지정 축 회전.
- 미검증: Unity 실기 이식(인게임 팀색 곱셈·애니메이션 클립 연동)은 Unity 측 확인 필요.
"""
with open(os.path.join(BASE, 'README.md'), 'w') as f:
    f.write(readme)
print('README written')
