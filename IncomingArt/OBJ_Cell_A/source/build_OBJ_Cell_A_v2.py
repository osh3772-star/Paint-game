# OBJ_Cell_A v2 — recovery capsule, full HQ rebuild from scratch
# (Blender 4.2.16 LTS, headless). Spec: 0.66 x 0.66 x 0.84 m.
# Smooth capsule shell, rubber base cup, two raised bands, leaf relief handle
# (Team) with gold vein + diamond + white glint. PBR procedural materials
# baked to BaseColor/Roughness/Metallic PNGs. Eevee preview.
# Blender: metric, Z up, -Y front. Origin = ground centre.
import sys, os, math, json
sys.path.insert(0, '/home/hatch/jellydrift/scripts')
import jelly as J
import jelly_hq as HQ
import bpy
from mathutils import Vector

MID = 'OBJ_Cell_A'
BASE = '/home/hatch/jellydrift/IncomingArt/' + MID
P = J.PALETTE

HQ.new_scene()
shell = HQ.mat_shell()
rubber = HQ.mat_rubber()
signal = HQ.mat_signal()
gold = HQ.mat_gold()
team = HQ.mat_team()
white = HQ.mat_white()

# ---------- Body: smooth capsule lathe, 64 sides ----------
# Dome profile: cylinder r=0.330 up to z=0.62, smooth shoulder to apex 0.84.
body_profile = [
    (0.000, 0.182), (0.200, 0.182), (0.300, 0.190), (0.328, 0.220),
    (0.330, 0.300), (0.330, 0.620), (0.326, 0.680), (0.310, 0.725),
    (0.275, 0.765), (0.225, 0.795), (0.160, 0.820), (0.085, 0.836),
    (0.000, 0.840),
]
HQ.lathe('Body', body_profile, 96, 'Z', [0] * (len(body_profile) - 1), [shell])

# ---------- BodyBase: rubber cup lathe, 64 sides ----------
base_profile = [
    (0.000, 0.000), (0.180, 0.000), (0.280, 0.010), (0.318, 0.040),
    (0.330, 0.090), (0.332, 0.140), (0.328, 0.175), (0.300, 0.190),
    (0.000, 0.190),
]
HQ.lathe('BodyBase', base_profile, 96, 'Z', [0] * (len(base_profile) - 1), [rubber])

# ---------- Foot ring: soft rubber torus at ground contact ----------
HQ.torus('FootRing', (0, 0, 0.014), 0.298, 0.012, rubber, major_seg=48, minor_seg=12)

# ---------- Gold trim ring at cup top edge ----------
HQ.torus('TrimRing', (0, 0, 0.175), 0.328, 0.005, gold, major_seg=48, minor_seg=8)

# ---------- Top panel-line ring on the dome ----------
HQ.torus('TopRing', (0, 0, 0.720), 0.312, 0.005, rubber, major_seg=48, minor_seg=8)

# ---------- Two raised rounded bands (closed lathe rings, 48 sides) ----------
for name, z0, z1, mat in (('BandDark', 0.27, 0.35, rubber),
                          ('BandSignal', 0.37, 0.45, signal)):
    prof = [(0.328, z0), (0.334, z0), (0.338, z0 + 0.012), (0.338, z1 - 0.012),
            (0.334, z1), (0.328, z1)]
    HQ.lathe(name, prof, 64, 'Z', [0] * len(prof), [mat], close=True)

# ---------- Leaf handle (Team relief) on the front ----------
leaf = [(0.000, 0.710), (0.038, 0.695), (0.058, 0.655), (0.065, 0.600),
        (0.055, 0.545), (0.032, 0.495), (0.000, 0.470), (-0.032, 0.495),
        (-0.055, 0.545), (-0.065, 0.600), (-0.058, 0.655), (-0.038, 0.695)]
HQ.extrude_poly('LeafHandle', leaf, -0.305, -0.346, team, bevel=0.006)

# ---------- Leaf centre vein (gold raised rib) ----------
vein = [(0.000, 0.685), (0.008, 0.660), (0.009, 0.600), (0.008, 0.540),
        (0.000, 0.505), (-0.008, 0.540), (-0.009, 0.600), (-0.008, 0.660)]
HQ.extrude_poly('LeafVein', vein, -0.344, -0.352, gold, bevel=0.003)

# ---------- Diamond marker (gold) on the leaf front ----------
diamond = [(0.000, 0.630), (0.032, 0.590), (0.000, 0.550), (-0.032, 0.590)]
HQ.extrude_poly('Diamond', diamond, -0.344, -0.350, gold, bevel=0.0)

# ---------- White glint dome on the diamond ----------
HQ.sphere('Glint', (0, -0.348, 0.605), 0.008, white, seg=16, rings=8,
          scale=(1.0, 0.5, 1.0))

# ---------- apply bevels, smooth, UV ----------
for o in list(bpy.context.scene.objects):
    if o.type != 'MESH':
        continue
    HQ.apply_modifiers(o)
    HQ.shade_smooth(o)
    HQ.smart_uv(o)

# ---------- measure ----------
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
per_mesh = {}
for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        per_mesh[o.name] = len(me.loop_triangles)
        ev.to_mesh_clear()
        print('MESH', o.name, 'tris', per_mesh[o.name],
              'mats', [m.name for m in o.data.materials],
              'uv', len(o.data.uv_layers))
tris = J.tri_count()
b, mn, mx = J.bounds()
print('TRIS', tris)
print('BOUNDS', [round(v, 3) for v in b], 'MIN', [round(v, 3) for v in mn],
      'MAX', [round(v, 3) for v in mx])
assert all(abs(b[i] - s) / s <= 0.05 for i, s in enumerate((0.66, 0.66, 0.84))), 'dims out of +-5%'
assert 8000 <= tris <= 12400, 'tri target 8.0k-12.4k missed: %d' % tris
assert abs(mn[2]) <= 0.001, 'ground contact'

os.makedirs(BASE + '/source', exist_ok=True)
os.makedirs(BASE + '/export', exist_ok=True)
os.makedirs(BASE + '/preview', exist_ok=True)

# ---------- bake PBR textures, swap materials to baked ----------
tex_files = HQ.bake_all(['Shell', 'Rubber', 'Signal', 'Gold', 'Team', 'White'],
                        BASE + '/export', MID)

# ---------- rigging handoff: collection + packed textures ----------
HQ.organize_collection(MID)
HQ.pack_baked_images()

# ---------- save + export ----------
HQ.save_blend(BASE + '/source/' + MID + '.blend')
HQ.export_fbx(BASE + '/export/' + MID + '.fbx')

# ---------- Eevee preview ----------
HQ.eevee_setup((0, 0), 0.0)
vdir = BASE + '/preview/views'
os.makedirs(vdir, exist_ok=True)
cx, cy, cz = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, (mn[2] + mx[2]) / 2
size = max(b[0], b[1], b[2])
d = size * 2.0
HQ.render_ortho(vdir + '/front.png', (cx, cy - d, cz), (cx, cy, cz))
HQ.render_ortho(vdir + '/side.png', (cx + d, cy, cz), (cx, cy, cz))
HQ.render_ortho(vdir + '/back34.png', (cx + d * 0.7, cy + d * 0.7, cz + d * 0.5), (cx, cy, cz))
HQ.render_ortho(vdir + '/thumb.png', (cx, cy - d, cz), (cx, cy, cz), res=96)
for src, dst in (('front', 'front'), ('side', 'side'), ('back34', 'rear34'),
                 ('thumb', 'thumb')):
    import shutil
    shutil.copy(vdir + '/%s.png' % src, BASE + '/preview/%s_%s.png' % (MID, dst))
import subprocess
subprocess.run(['python3', '/home/hatch/jellydrift/scripts/compose_hq.py',
                BASE + '/preview', MID,
                MID + '_front.png:FRONT', MID + '_side.png:SIDE',
                MID + '_rear34.png:REAR 3/4'], check=True)

facts = {
    'id': MID, 'dims_spec': [0.66, 0.66, 0.84],
    'dims_meas': [round(v, 3) for v in b],
    'bounds_min': [round(v, 3) for v in mn],
    'bounds_max': [round(v, 3) for v in mx],
    'tris': tris, 'tris_per_mesh': per_mesh,
    'meshes': sorted(per_mesh),
    'materials': ['Shell', 'Rubber', 'Signal', 'Gold', 'Team', 'White'],
    'textures': {m: {k: os.path.basename(v) for k, v in f.items()}
                 for m, f in tex_files.items()},
    'sockets_unity': {},
    'origin_note': '접지면 중앙 (Blender Z=0이 지면, X/Y 중심 0)',
    'notes': ('움직이는 부품 없음. 고정. 모든 메시 분리 상태(조인 없음), 컬렉션 OBJ_Cell_A에 정리, 베이크 텍스처 .blend 내장. LeafHandle(Team)만 팀색 전환 대상. '
              'Glint는 White 재질(고정 흰색)이라 팀색 전환 시 바뀌지 않음.'),
}
with open(BASE + '/source/' + MID + '_facts.json', 'w') as f:
    json.dump(facts, f, indent=2, ensure_ascii=False)
print('DELIVER', MID, 'tris', tris, 'bounds', [round(v, 3) for v in b])
