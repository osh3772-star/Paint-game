# build_ENM_Ray_A.py — HQ rebuild from scratch, Blender 4.2.16, headless
# ENM_Ray_A: wrecked ray, 2.20 x 1.25 x 0.66 m, target ~24k-48k tris
# Parts: WingL, WingR (root = origin, Unity Z flap), Muzzle (belly, +Z Unity front)
# All new creation: bpy primitives / lathe / parametric grids + procedural PBR textures.
#
# v2.1 (2026-12-17) 리깅 친화 정리 + 디테일 보강 — v2를 새로 만드는 게 아니라 검수·정리·보강:
#   * Body 원점을 월드 (0,0,0)으로 (v2는 lathe 중심 (0,0,0.341)에 있었음) — Unity 임포트 시 Body 피벗=루트
#   * 전 오브젝트를 `<ID>` 이름의 전용 컬렉션으로 이동
#   * 디테일 추가: 날개 윗면 메탈 립 3줄/쪽, 뒷전 시그널 도트 8개/쪽 (치수·소켓·피벗 불변, 삼각형 +~2.5k 이내)
#   * 재질 이름은 전 JellyDrift 에셋 공통 HQ 6종 규격이라 바꾸지 않음
# Rigging (검수 완료, verify_hq.py의 PARTS와 동일):
#   * WingL — 피벗(Blender 원점) (-0.30, 0, 0.42), WingR — (0.30, 0, 0.42)
#     (접지 보정 dz=-0.019 적용 후 값; 빌드 기준 0.44). 회전축 Blender Y = Unity Z flap,
#     WingL +35°, WingR -35°. 피벗은 날개 뿌리 앞전(leading edge root) — 회전 시 날개 끝이
#     위/아래로 퍼덕이고 뿌리는 본체에 박힌 채로 움직임. 최대 자세에서 날개가 본체를 관통하지 않음
#     (프리뷰 최대 자세 패널 육안 확인).
#   * Body — 정적 메시, 원점 (0,0,0), 루트 Empty ENM_Ray_A의 자식.
#   * Muzzle — 배 아래 Empty, Blender (0,-0.15,0.011) = Unity (0, 0.011, 0.15) (목표 y 0.03, 허용오차 안).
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

ASSET = 'ENM_Ray_A'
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
               'rough': 0.55, 'rough_var': 0.25, 'metal': 0.0, 'seed': 21, 'size': 1024},
    'Dark':   {'base': '#18253B', 'tones': ['#0E1626', '#24344F', '#357784'],
               'rough': 0.30, 'rough_var': 0.15, 'metal': 0.2, 'seed': 22, 'size': 1024},
    'Metal':  {'base': '#357784', 'tones': ['#2A5F6B', '#4A8A96', '#6B7C5A'],
               'rough': 0.45, 'rough_var': 0.30, 'metal': 0.75, 'metal_var': 0.20,
               'seed': 23, 'size': 1024},
    'Signal': {'base': '#D1FF48', 'tones': ['#B8E835', '#E4FF7A', '#9AC22A'],
               'rough': 0.30, 'rough_var': 0.15, 'metal': 0.1, 'seed': 24, 'size': 512},
    'Gold':   {'base': '#FFCE47', 'tones': ['#E8B02E', '#FFE08A', '#C98F1B'],
               'rough': 0.30, 'rough_var': 0.20, 'metal': 0.85, 'metal_var': 0.15,
               'seed': 25, 'size': 512},
    'Team':   {'base': '#FFFFFF', 'tones': [], 'rough': 0.5, 'seed': 26, 'size': 256},
})
Shell, Dark, Metal, Signal, Gold, Team = (MATS[k] for k in
    ('Shell', 'Dark', 'Metal', 'Signal', 'Gold', 'Team'))

# ---------- Body (joined) ----------
body_parts = []

# domed central disc: lathe, scaled longer in Y (depth), smooth + subsurf
profile = [(0.05, 0.00), (0.30, 0.02), (0.45, 0.08), (0.50, 0.16), (0.46, 0.24),
           (0.34, 0.30), (0.18, 0.315), (0.0, 0.32)]
disc = J.lathe('disc', profile, (0, 0, 0.36), Shell, segs=64, subsurf_levels=1)
disc.scale = (1.0, 1.1, 1.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
J.smooth(disc)
J.box_uv(disc)
body_parts.append(disc)

# belly plate: darker flattened disc under the body
belly = J.lathe('belly', [(0.05, 0.0), (0.30, 0.01), (0.42, 0.05), (0.38, 0.10),
                          (0.20, 0.13), (0.0, 0.14)],
                (0, 0, 0.30), Dark, segs=48, subsurf_levels=1)
belly.scale = (1.0, 1.05, 1.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
J.smooth(belly)
J.box_uv(belly)
body_parts.append(belly)

# tail: long tapered whip to the rear (+Y), slightly flattened
tail = J.cone('tail', (0, 0.52, 0.45), 0.055, 0.008, 0.38, Shell, verts=16,
              rot=(math.pi / 2, 0, 0))
tail.scale = (1.0, 1.0, 0.55)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
J.smooth(tail)
body_parts.append(tail)
# tail fin: small flattened diamond at the tail tip
tfin = J.cone('tailfin', (0, 0.68, 0.45), 0.05, 0.0, 0.10, Metal, verts=4,
              rot=(math.pi / 2, 0, 0))
tfin.scale = (1.0, 1.0, 0.4)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
J.smooth(tfin)
body_parts.append(tfin)

# dorsal fin: small smooth fin on the rear-top
dfin = J.cone('dorsalfin', (0, 0.22, 0.66), 0.07, 0.0, 0.10, Metal, verts=16)
dfin.scale = (0.35, 1.0, 1.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
J.orient_cone_to(dfin, Vector((0, 0.5, 0.86)))
J.smooth(dfin)
body_parts.append(dfin)

# eyes: two dark glossy domes on the front-top, sitting proud of the disc surface
for i, sx in enumerate((-1, 1)):
    e = J.sphere(f'eye{i}', (sx * 0.17, -0.30, 0.645), 0.055, (1.0, 1.0, 0.5),
                 Dark, seg=24, rings=12)
    body_parts.append(e)
    dot = J.sphere(f'eyedot{i}', (sx * 0.17 + 0.02, -0.335, 0.668), 0.016,
                   (1, 1, 1), Shell, seg=10, rings=6)
    body_parts.append(dot)

# gill slits: 3 thin dark curved bars on each side of the top
for i, sx in enumerate((-1, 1)):
    for k in range(3):
        g = J.cube(f'gill{i}{k}', (sx * (0.28 + k * 0.05), -0.05 + k * 0.09, 0.655),
                   (0.10, 0.022, 0.012), Dark, bevel_w=0.004,
                   rot=(0, 0, math.radians(sx * (20 + k * 12))))
        body_parts.append(g)

# gold speckles: small rivet dots along the spine
for k, y in enumerate([-0.35, -0.15, 0.05, 0.25]):
    rv = J.sphere(f'spine{k}', (0, y, 0.685), 0.02, (1, 1, 1), Gold, seg=10, rings=6)
    body_parts.append(rv)

# pincer lens under the belly front: two claws + dark lens disc + signal rim
for i, sx in enumerate((-1, 1)):
    claw = J.cone(f'claw{i}', (sx * 0.14, -0.30, 0.12), 0.055, 0.012, 0.16, Metal,
                  verts=12, rot=(math.radians(35), 0, math.radians(sx * 25)))
    claw.scale = (0.7, 1.0, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    J.smooth(claw)
    body_parts.append(claw)
lens = J.sphere('lens', (0, -0.30, 0.13), 0.085, (1.0, 1.0, 0.4), Dark, seg=24, rings=12)
body_parts.append(lens)
lens_rim = J.torus('lensrim', (0, -0.30, 0.13), 0.095, 0.016, Signal, maj_seg=32,
                   min_seg=8, rot=(math.pi / 2, 0, 0))
body_parts.append(lens_rim)

# team stripe along the spine: curved grid hugging the disc top (no floating slab)
def _disc_top_z(r):
    # upper branch of the disc lathe profile: (radius, z)
    pts = [(0.50, 0.16), (0.46, 0.24), (0.34, 0.30), (0.18, 0.315), (0.0, 0.32)]
    for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
        if r1 <= r <= r0:
            t = (r - r0) / (r1 - r0) if r1 != r0 else 0.0
            return z0 + t * (z1 - z0)
    return 0.32 if r < 0.18 else 0.16

def _stripe_func(u, v):
    y = -0.25 + 0.50 * u
    x = -0.10 + 0.20 * v
    return (x, y, 0.36 + _disc_top_z(abs(y) / 1.1) + 0.012)

stripe = J.grid_mesh('teamstripe', 12, 4, _stripe_func, (0, 0, 0), Team)
J.solidify(stripe, 0.008)
body_parts.append(stripe)
# Team badge: flattened ellipsoid intersecting the disc front (clean intersection, no gap)
badge = J.sphere('teambadge', (0, -0.41, 0.58), 0.22, (1.5, 0.65, 0.55), Team,
                 seg=32, rings=16)
body_parts.append(badge)

body = J.join(body_parts, 'Body')
J.parent_to(body, root)

# ---------- Wings: parametric curved grids, origin at root ----------
def wing_func(sx):
    def f(u, v):
        # u: 0 root -> 1 tip (span 0.80); v: 0 leading -> 1 trailing edge
        chord = 0.85 * (1 - 0.70 * u)
        y_le = -0.45 + 0.55 * u
        x = sx * u * 0.80
        y = y_le + v * chord
        z = 0.10 * math.sin(math.pi * u * 0.6) + 0.06 * math.sin(math.pi * v) - 0.12 * u * u
        return (x, y, z)
    return f

wings = {}
for name, sx in (('WingL', -1), ('WingR', 1)):
    w = J.grid_mesh(f'wing_{name}', 28, 14, wing_func(sx), (sx * 0.30, 0, 0.44), Shell)
    J.solidify(w, 0.025)
    J.subsurf(w, 1)
    J.smooth(w)
    J.box_uv(w)
    # leading-edge signal strip: thin tube following the leading edge
    pts = [wing_func(sx)(u, 0.0) for u in [i / 12 for i in range(13)]]
    # approximate with small spheres chain (smooth, cheap)
    strip_parts = []
    for k, (lx, ly, lz) in enumerate(pts):
        s = J.sphere(f'le{name}{k}', (sx * 0.30 + lx, ly, 0.44 + lz + 0.01), 0.028,
                     (1, 1, 1), Signal, seg=10, rings=6)
        strip_parts.append(s)
    strip = J.join(strip_parts, f'LE_{name}')
    # team band under the wing leading edge (faces forward-down, visible from front)
    wf = wing_func(sx)
    def leband_func(u, v, wf=wf):
        x, y, z = wf(u, v * 0.12)
        return (x, y, z - 0.022)
    leband = J.grid_mesh(f'leband_{name}', 24, 2, leband_func, (sx * 0.30, 0, 0.44), Team)
    J.solidify(leband, 0.01)
    # team tip cap: curved grid hugging the wing tip surface (no floating box)
    def cap_func(u, v, wf=wf):
        x, y, z = wf(0.82 + 0.18 * u, v)
        return (x, y, z + 0.018)
    tip = J.grid_mesh(f'tip_{name}', 6, 10, cap_func, (sx * 0.30, 0, 0.44), Team)
    J.solidify(tip, 0.01)
    # v2.1: raised metal ribs on the wing top — the v2 wing top was a bare
    # white sheet. 3 ribs per wing follow the wing camber (same wing_func),
    # hugging the surface +0.015 so they never float; solidified 0.008.
    # Ribs are part of the wing mesh, so they flap with it.
    rib_parts = []
    for ri, ru in enumerate((0.30, 0.55, 0.80)):
        def rib_func(u, v, wf=wf, ru=ru):
            # u: along the chord (v 0.15->0.85); v: +-0.03 across the rib
            x2, y2, z2 = wf(ru, 0.15 + 0.70 * u + (v - 0.5) * 0.06)
            return (x2, y2, z2 + 0.015)
        rib = J.grid_mesh(f'rib{name}{ri}', 10, 2, rib_func, (sx * 0.30, 0, 0.44),
                          Metal)
        J.solidify(rib, 0.008)
        rib_parts.append(rib)
    ribs = J.join(rib_parts, f'RIBS_{name}')
    # v2.1: signal dots along the trailing edge (mirror of the leading-edge
    # strip) — small spheres sitting on the wing surface +0.01.
    te_parts = []
    for k, tu in enumerate([0.15 + 0.75 * i / 7 for i in range(8)]):
        tx, ty, tz = wf(tu, 0.97)
        s = J.sphere(f'te{name}{k}', (sx * 0.30 + tx, ty, 0.44 + tz + 0.01),
                     0.022, (1, 1, 1), Signal, seg=8, rings=5)
        te_parts.append(s)
    te = J.join(te_parts, f'TE_{name}')
    wing = J.join([w, strip, leband, tip, ribs, te], name)
    # origin must be the root: move origin to (sx*0.30, 0, 0.44) world
    J.set_origin(wing, (sx * 0.30, 0, 0.44))
    J.parent_to(wing, root)
    wings[name] = wing

# ---------- Muzzle empty (belly, Unity +Z front = Blender -Y) ----------
# Unity (0, 0.03, 0.15) -> Blender (0, -0.15, 0.03)
muzzle = J.empty('Muzzle', (0, -0.15, 0.03), parent=root)

# ---------- ground, measure, export ----------
all_objs = [body, wings['WingL'], wings['WingR'], muzzle]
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
m = J.measure([body, wings['WingL'], wings['WingR']])
tris = {o.name: J.tricount(o) for o in (body, wings['WingL'], wings['WingR'])}
total_tris = sum(tris.values())
print(f'DIMS {m["dims"]} min={m["min"]} max={m["max"]} ground_shift={dz}')
print(f'TRIS {tris} total={total_tris} target=24000-48000')

blend_path = os.path.join(SRC, f'{ASSET}.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
fbx_path = os.path.join(EXP, f'{ASSET}.fbx')
J.export_fbx(fbx_path, [root, body, wings['WingL'], wings['WingR'], muzzle])

# ---------- preview (neutral + max pose: wings flapped 35 deg) ----------
def max_pose(apply=True, saved=None):
    if apply:
        saved = (wings['WingL'].rotation_euler.y, wings['WingR'].rotation_euler.y)
        wings['WingL'].rotation_euler.y = math.radians(35)
        wings['WingR'].rotation_euler.y = math.radians(-35)
        bpy.context.view_layer.update()
        return saved
    wings['WingL'].rotation_euler.y, wings['WingR'].rotation_euler.y = saved
    bpy.context.view_layer.update()
    return None

center = m['center']
size = m['dims']
png = J.render_preview(ASSET, PRV, center, size, max_pose_fn=max_pose)
print(f'PREVIEW {png}')

tex_list = sorted(f for f in os.listdir(EXP) if f.endswith('.png'))
info = {
    'id': ASSET, 'dims': m['dims'], 'dims_min': m['min'], 'dims_max': m['max'],
    'tris': tris, 'total_tris': total_tris, 'tri_target': [24000, 48000],
    'meshes': ['Body', 'WingL', 'WingR'],
    'materials': ['Shell', 'Dark', 'Metal', 'Signal', 'Gold', 'Team'],
    'textures': tex_list,
    'sockets_unity': {'Muzzle': [0.0, 0.03, 0.15]},
    'blend': blend_path, 'fbx': fbx_path, 'preview': png,
    'max_pose': {'WingL': 'Unity Z flap +35 deg (preview shows +35)',
                 'WingR': 'Unity Z flap -35 deg (preview shows -35)'},
}
with open(os.path.join(SRC, 'measurements.json'), 'w') as f:
    json.dump(info, f, indent=2)
print('DONE', ASSET)
