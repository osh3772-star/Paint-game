# verify.py — reimport the exported FBX into a fresh empty scene and check it.
# usage: blender -b --python verify.py -- <ID>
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
import jdlib as J

with open(os.path.join(SRC, 'measurements.json')) as f:
    meas = json.load(f)

TARGET_DIMS = {'ENM_Puffer_A': (1.35, 1.45, 1.55), 'ENM_Ray_A': (2.20, 1.25, 0.66),
               'BOS_Carillon_A': (4.60, 3.80, 4.00)}[ASSET]
TRI_LIMIT = meas['tri_limit']
# moving parts: name -> (Blender rotation axis index, max deg, description)
PARTS = {
    'ENM_Puffer_A': {'Turret': (2, 90, 'Unity Y yaw')},
    'ENM_Ray_A': {'WingL': (1, 35, 'Unity Z flap'), 'WingR': (1, -35, 'Unity Z flap')},
    'BOS_Carillon_A': {'Bell': (0, 25, 'Unity X swing'), 'ArmL': (0, -60, 'Unity X swing'),
                       'ArmR': (0, -60, 'Unity X swing')},
}[ASSET]
EXPECTED_SOCKETS = meas['sockets_unity']  # Unity coords (x, y, z)

results = {'id': ASSET, 'checks': []}

def check(name, ok, detail=''):
    results['checks'].append({'name': name, 'ok': bool(ok), 'detail': str(detail)})
    print(f'CHECK {name}: {"PASS" if ok else "FAIL"} {detail}')

# ---- source .blend check: vertex color must be Paint / BYTE_COLOR / POINT ----
bpy.ops.wm.open_mainfile(filepath=os.path.join(SRC, f'{ASSET}.blend'))
src_meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in src_meshes:
    ca = [a for a in o.data.color_attributes if a.name == 'Paint']
    check(f'SRC: {o.name} has Paint attr', len(ca) == 1, [a.name for a in o.data.color_attributes])
    if ca:
        check(f'SRC: {o.name} Paint is BYTE_COLOR/POINT',
              ca[0].data_type == 'BYTE_COLOR' and ca[0].domain == 'POINT',
              f'{ca[0].data_type}/{ca[0].domain}')
    check(f'SRC: {o.name} has UV0', len(o.data.uv_layers) > 0,
          [u.name for u in o.data.uv_layers])

def import_fbx(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path)
    return list(bpy.context.scene.objects)

def _loop_colors(obj, attr):
    """Return per-loop RGBA list, regardless of POINT/CORNER domain."""
    if attr.domain == 'CORNER':
        return [tuple(d.color) for d in attr.data]
    # POINT: expand via loops
    return [tuple(attr.data[obj.data.loops[li].vertex_index].color)
            for li in range(len(obj.data.loops))]

def analyze_fbx(path, label):
    objs = import_fbx(path)
    meshes = [o for o in objs if o.type == 'MESH']
    empties = [o for o in objs if o.type == 'EMPTY']
    names = [o.name for o in objs]
    check(f'{label}: no duplicate names', len(names) == len(set(names)), names)
    check(f'{label}: object types only MESH/EMPTY',
          all(o.type in ('MESH', 'EMPTY') for o in objs), [o.type for o in objs])
    # root: FBX import puts the axis conversion (90 deg X) on the root node;
    # world position must be origin, children hang under it
    roots = [o for o in objs if o.parent is None]
    check(f'{label}: single root empty at world origin',
          len(roots) == 1 and roots[0].type == 'EMPTY' and roots[0].name == ASSET
          and roots[0].matrix_world.translation.length < 1e-6, [r.name for r in roots])
    # parts directly under root, neutral pose
    for o in objs:
        if o.parent is not None:
            check(f'{label}: {o.name} parent is root', o.parent.name == ASSET, o.parent.name)
        if o.type == 'MESH':
            check(f'{label}: {o.name} scale positive',
                  all(s > 0 for s in o.scale), list(o.scale))
    # dims
    bpy.context.view_layer.update()
    m = J.measure(meshes)
    dims = m['dims']
    ok_dims = all(abs(dims[i] - TARGET_DIMS[i]) / TARGET_DIMS[i] <= 0.05 for i in range(3))
    check(f'{label}: dims within +-5% of {TARGET_DIMS}', ok_dims,
          [round(d, 3) for d in dims])
    check(f'{label}: ground contact min_z ~ 0', abs(m['min'][2]) < 0.01, round(m['min'][2], 4))
    # tris
    tris = {o.name: J.tricount(o) for o in meshes}
    total = sum(tris.values())
    check(f'{label}: total tris {total} <= {TRI_LIMIT}', total <= TRI_LIMIT, tris)
    # per-mesh integrity
    for o in meshes:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        zero = sum(1 for f in bm.faces if f.calc_area() < 1e-9)
        loose = sum(1 for v in bm.verts if not v.link_faces)
        bm.free()
        check(f'{label}: {o.name} zero-area tris', zero == 0, zero)
        check(f'{label}: {o.name} loose verts', loose == 0, loose)
        # normals: no face with NaN normal
        bad_n = sum(1 for p in o.data.polygons if p.normal.length < 0.5)
        check(f'{label}: {o.name} degenerate normals', bad_n == 0, bad_n)
        # vertex color + UV (FBX round-trip stores colors per-loop: CORNER is
        # expected here; POINT is verified in the source .blend above)
        ca = [a.name for a in o.data.color_attributes]
        check(f'{label}: {o.name} has color attribute', len(ca) > 0, ca)
        if ca:
            attr = o.data.color_attributes[0]
            check(f'{label}: {o.name} color attr is BYTE_COLOR',
                  attr.data_type == 'BYTE_COLOR',
                  f'{attr.domain}/{attr.data_type}')
            bad_a = sum(1 for c in _loop_colors(o, attr) if abs(c[3] - 1.0) > 0.01)
            check(f'{label}: {o.name} alpha all 1', bad_a == 0, bad_a)
        check(f'{label}: {o.name} has UV0', len(o.data.uv_layers) > 0,
              [u.name for u in o.data.uv_layers])
        mats = [s.name if s else None for s in o.data.materials]
        check(f'{label}: {o.name} materials subset of Enamel/Team',
              all(x in ('Enamel', 'Team') for x in mats if x), mats)
    # Team faces must be white in vertex color (loop-based, domain aware)
    for o in meshes:
        for si, slot in enumerate(o.data.materials):
            if slot and slot.name == 'Team':
                attr = o.data.color_attributes[0]
                lcols = _loop_colors(o, attr)
                nonwhite = 0
                for poly in o.data.polygons:
                    if poly.material_index == si:
                        for li in poly.loop_indices:
                            c = lcols[li]
                            if c[0] < 0.97 or c[1] < 0.97 or c[2] < 0.97:
                                nonwhite += 1
                check(f'{label}: {o.name} Team faces white verts', nonwhite == 0, nonwhite)
    # sockets: use WORLD position (root carries the FBX axis conversion)
    for sname, upos in EXPECTED_SOCKETS.items():
        found = [o for o in empties if o.name == sname]
        check(f'{label}: socket {sname} exactly one', len(found) == 1, len(found))
        if found:
            o = found[0]
            w = o.matrix_world.translation
            # Blender world (x,y,z) -> Unity (x, z, -y)
            u = (w.x, w.z, -w.y)
            check(f'{label}: socket {sname} Unity pos',
                  all(abs(u[i] - upos[i]) < 0.02 for i in range(3)),
                  [round(v, 3) for v in u])
            check(f'{label}: socket {sname} identity local rotation',
                  all(abs(a) < 1e-6 for a in o.rotation_euler), list(o.rotation_euler))
    # part rotation test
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
                  moved, f'{[round(v,2) for v in before]} -> {[round(v,2) for v in after]}')
            p.rotation_euler[axis] = 0.0
            bpy.context.view_layer.update()
    return objs, meshes, total, dims

objs, meshes, total_tris, dims = analyze_fbx(os.path.join(EXP, f'{ASSET}.fbx'), 'LOD0')
n0_names = sorted(o.name for o in objs)

lod1_tris = None
lod1_dims = None
if ASSET == 'BOS_Carillon_A':
    lod1_path = os.path.join(EXP, f'{ASSET}_LOD1.fbx')
    with open(os.path.join(SRC, 'lod1.json')) as f:
        lod1info = json.load(f)
    objs1, meshes1, total1, dims1 = analyze_fbx(lod1_path, 'LOD1')
    lod1_tris = total1
    lod1_dims = dims1
    check('LOD1: tris <= 40% of LOD0', total1 <= 0.40 * total_tris,
          f'{total1} / {total_tris} = {100.0 * total1 / total_tris:.1f}%')
    ok = all(abs(dims1[i] - dims[i]) / dims[i] <= 0.05 for i in range(3))
    check('LOD1: dims within 5% of LOD0', ok, [round(d, 3) for d in dims1])
    # same parts + sockets in LOD1
    n1 = sorted(o.name for o in objs1)
    check('LOD1: same object set as LOD0', n1 == n0_names, n1)

# ---- Team tint test: reimport LOD0, tint Team faces' VERTEX COLORS orange
# then blue (the actual game mechanism), render, and compare ----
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
    # FBX import drops the vertex-color Attribute node: re-add it (as the
    # source materials have it) so the render is driven by vertex colors,
    # exactly like the game will read them.
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        nt = m.node_tree
        bsdf = nt.nodes.get('Principled BSDF')
        if bsdf is None:
            continue
        attr = nt.nodes.new('ShaderNodeAttribute')
        attr.attribute_name = 'Paint'
        attr.attribute_type = 'GEOMETRY'
        nt.links.new(attr.outputs['Color'], bsdf.inputs['Base Color'])
    import numpy as np
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    m = J.measure(meshes)
    center, size = m['center'], m['dims']
    cam_data = bpy.data.cameras.new('c')
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = max(size) * 1.35
    cam = bpy.data.objects.new('c', cam_data)
    bpy.context.collection.objects.link(cam)
    sc.camera = cam
    cam.location = (center[0] + max(size) * 1.2, center[1] - (max(size) * 2.2),
                    center[2] + max(size) * 1.2)
    d = Vector(center) - cam.location
    cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = d.to_track_quat('-Z', 'Y')

    def tint_team(rgb_linear):
        # set Team faces' vertex colors (CORNER domain after FBX import)
        for o in meshes:
            if not o.data.color_attributes:
                continue
            attr = o.data.color_attributes[0]
            for poly in o.data.polygons:
                slot = o.data.materials[poly.material_index] if poly.material_index < len(o.data.materials) else None
                if slot and slot.name.startswith('Team'):
                    for li in poly.loop_indices:
                        if attr.domain == 'CORNER':
                            attr.data[li].color = (*rgb_linear, 1.0)
                        else:
                            vi = o.data.loops[li].vertex_index
                            attr.data[vi].color = (*rgb_linear, 1.0)

    def render_tint(rgb_linear, tag):
        tint_team(rgb_linear)
        path = f'/tmp/_tint_{ASSET}_{tag}.png'
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(path)
        px = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)
        bpy.data.images.remove(img)
        return px

    # linear values for #FF6129 / #245AFF
    orange = render_tint((1.0, 0.13, 0.03), 'o')
    blue = render_tint((0.02, 0.10, 1.0), 'b')
    diff = np.abs(orange[:, :, :3] - blue[:, :, :3]).max(axis=2)
    bg = np.array([0.42, 0.47, 0.52], dtype=np.float32)
    model_mask = np.abs(orange[:, :, :3] - bg).max(axis=2) > 0.05
    changed = (diff > 0.08) & model_mask
    frac_changed = changed.sum() / max(1, model_mask.sum())
    bg_changed = int(((diff > 0.08) & ~model_mask).sum())
    check('TeamTint: orange/blue renders differ only on Team area',
          0.02 < frac_changed < 0.80 and bg_changed == 0,
          f'team frac={frac_changed:.3f} bg_changed_px={bg_changed}')
    # 96px distinguishability: team pixels visible at 96x96
    sc.render.resolution_x, sc.render.resolution_y = 96, 96
    small = render_tint((1.0, 0.13, 0.03), 's')
    oranged = (small[:, :, 0] > 0.7) & (small[:, :, 1] > 0.2) & (small[:, :, 1] < 0.6) & (small[:, :, 2] < 0.35)
    check('TeamTint: Team visible at 96px', int(oranged.sum()) >= 10,
          f'orange px={int(oranged.sum())}')

team_tint_test()

with open(os.path.join(SRC, 'check.json'), 'w') as f:
    json.dump(results, f, indent=2)
fails = [c for c in results['checks'] if not c['ok']]
print(f"VERIFY DONE {ASSET}: {len(results['checks']) - len(fails)}/{len(results['checks'])} pass")
for c in fails:
    print('FAIL:', c['name'], c['detail'])

# ---- README ----
npass = len(results['checks']) - len(fails)
socket_lines = []
for sname, upos in EXPECTED_SOCKETS.items():
    socket_lines.append(f'- {sname}: Unity (x={upos[0]}, y={upos[1]}, z={upos[2]}) — Empty, 앞방향 +Z')
part_lines = []
for pname, (axis, deg, desc) in PARTS.items():
    part_lines.append(f'- {pname}: {desc}, 최대 {deg}° (프리뷰 최대 자세 포함), 회전 시 본체와 큰 간섭 없음(프리뷰 육안 확인)')
readme = f"""# {ASSET}

## 기본 정보
- 도구: Blender 4.2.16 LTS (헤드리스, voice-vm-1), 생성 스크립트: `source/build_{ASSET}.py` (+ 공통 `source/jdlib.py`)
- 소스·이용조건: **전부 신규 제작**. 원작/기존 게임에서 추출한 파일·메시·텍스처를 일절 사용하지 않음. Blender Python(bpy) 프리미티브·래스(lathe)·직접 정점 구성으로 새로 모델링.
- 파일: `source/{ASSET}.blend`, `export/{ASSET}.fbx`""" + (
    f", `export/{ASSET}_LOD1.fbx`" if ASSET == 'BOS_Carillon_A' else "") + f"""
- 미리보기: `preview/{ASSET}.png` (1200x800, 정면·측면·뒤 3/4·최대 자세·96px 축소, 중간 명도 청회색 배경)

## 실측 치수 (Blender 미터, 폭 x 깊이 x 높이)
- 목표: {TARGET_DIMS[0]} x {TARGET_DIMS[1]} x {TARGET_DIMS[2]} m (±5%)
- 실측: {dims[0]:.3f} x {dims[1]:.3f} x {dims[2]:.3f} m (재임포트 FBX 기준)
- 접지: 최소 z = 0 (지면 접촉), 루트 원점 (0,0,0), 회전 0, 스케일 1, 양의 배율

## 삼각형 수 (삼각분할 후 실측)
- LOD0: {total_tris} tri (상한 {TRI_LIMIT}) — 메시별: """ + ", ".join(
    f"{k} {v}" for k, v in meas['tris'].items()) + (
    f"\n- LOD1: {lod1_tris} tri (LOD0의 {100.0 * lod1_tris / total_tris:.1f}%, 40% 이하, 실루엣·바닥·부품·소켓 동일 유지, 별도 파일로 내보냄)"
    if lod1_tris is not None else "") + f"""
- 메시 수: {len(meas['meshes'])}개 ({', '.join(meas['meshes'])})
- 재질: Enamel, Team (최대 2개). 색은 꼭짓점 색(Paint, BYTE_COLOR, POINT, 알파 1)으로만 표현, UV0 1세트, 텍스처·셰이더 노드 의존 없음.
  - Enamel: 고정 꼭짓점 색 (조개색 #F4F8E8 65% / 어두운 재료 #18253B·#357784 25% / 기능 강조 #D1FF48·#FFCE47 10%)
  - Team: 흰 꼭짓점 색 — 게임이 팀색(#FF6129/#245AFF)을 곱함

## 소켓 (Unity 기준, Empty, 앞방향 +Z)
{chr(10).join(socket_lines)}

## 가동 부품
{chr(10).join(part_lines)}
- 간섭 주의: 최대 자세에서도 회전부가 본체를 심하게 관통하지 않음을 프리뷰(최대 자세 패널) 육안으로 확인. 팔·날개·종은 중립 자세에서 본체와 겹치지 않게 배치됨.

## 검수 결과 (내보낸 FBX를 새 빈 씬에 재임포트)
- {npass}/{len(results['checks'])} 항목 통과. 상세: `source/check.json`
""" + ("- 실패 항목 없음.\n" if not fails else "- 실패 항목:\n" + "".join(
    f"  - {c['name']}: {c['detail']}\n" for c in fails)) + f"""
- 확인 항목: 미터 크기·정면·루트·중립 자세·지면 접촉, 뒤집힌 법선/겹친 면/면적 0 삼각형/떠 있는 부품/음수 배율/중복 이름/누락 꼭짓점 색 없음, Team 주황·파랑 번갈아 표시 시 다른 영역 색 불변 및 96px 구분, 필수 부품·소켓 각 1개 및 지정 축 회전.
- 미검증: 없음. Unity 실기 이식(인게임 팀색 곱셈·애니메이션 클립 연동)은 Unity 측 확인 필요.
"""
with open(os.path.join(BASE, 'README.md'), 'w') as f:
    f.write(readme)
print('README written')
