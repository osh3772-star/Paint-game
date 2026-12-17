# ARN_Spawn_A HQ rebuild from scratch (Blender 4.2, metric, Z-up, -Y front)
# 2.00 x 2.00 x 0.16 m, target ~6,000 tri. PBR image textures.
#
# Rigging (2026-12-17 cleanup pass): no moving parts - this is a static
# ground ring. Nothing is parented; every mesh is a direct child of the
# ARN_Spawn_A collection. See RIG_NOTES in the .blend.
#
# Seating fixes (2026-12-17): the ring top is domed (0.14 m flat band,
# sloping to 0.115 m at the rims), so the flat team plates floated up to
# 0.021 m at their inner/outer edges. Plates are now at z 0.138 (bottom
# 0.132, top 0.144): embedded in the flat band, 0.004 m proud, max edge
# gap ~0.006 m. The inner groove torus floated 0.004 m off the inner bevel
# with no contact; it is now at z 0.116, seated into the bevel corner.
# Marker3 sits on the DirectionNotch by design (4th cardinal marker).
import sys, os, math, json, subprocess, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jd_hq as J
import bpy, bmesh

ID = 'ARN_Spawn_A'
BASE = '/home/hatch/jellydrift/IncomingArt/' + ID
TEX = BASE + '/textures'
ROOT = '/home/hatch/jellydrift'

# Team plate centre height (plate is 0.012 thick, solidified around this z).
PLATE_Z = 0.138
# Inner groove torus centre height (tube radius 0.012, seated on the bevel).
GROOVE_Z = 0.116

def arc_plate(name, r_in, r_out, ang_center, ang_span, z, thick, mat, seg=16):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    a0 = math.radians(ang_center - ang_span / 2)
    a1 = math.radians(ang_center + ang_span / 2)
    outer, inner = [], []
    for i in range(seg + 1):
        a = a0 + (a1 - a0) * i / seg
        outer.append(bm.verts.new((r_out * math.cos(a), r_out * math.sin(a), z)))
        inner.append(bm.verts.new((r_in * math.cos(a), r_in * math.sin(a), z)))
    bm.verts.ensure_lookup_table()
    bm.faces.new(outer + inner[::-1])
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    mod = o.modifiers.new('Solidify', 'SOLIDIFY')
    mod.thickness = thick
    mod.offset = 0.0
    J._select(o)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return J.finish(o, mat, bevel=0.004, bevel_seg=2)

def build():
    J.new_scene()
    rubber = J.mat_pbr('rubber', TEX)
    metal = J.mat_pbr('metal_corr', TEX)
    shell = J.mat_pbr('shell', TEX)
    signal = J.mat_pbr('signal', TEX)
    gold = J.mat_pbr('gold', TEX)
    team_o = J.mat_pbr('team_orange', TEX)
    team_b = J.mat_pbr('team_blue', TEX)
    objs = []
    def add(o):
        J.mark_asset(o)
        objs.append(o)
        return o
    # Body: outer ring, rounded-top cross-section (closed lathe profile)
    profile = [(0.80, 0.0), (1.00, 0.0), (1.00, 0.08), (0.99, 0.115), (0.96, 0.132),
               (0.92, 0.14), (0.88, 0.14), (0.84, 0.132), (0.81, 0.115),
               (0.80, 0.08), (0.80, 0.0)]
    add(J.lathe('Body', profile, 80, shell))
    # inner groove line (dark recessed ring, seated on the inner bevel)
    add(J.torus('InnerGroove', (0, 0, GROOVE_Z), 0.80, 0.012, rubber, major_seg=64, minor_seg=6))
    # outer edge trim
    add(J.torus('OuterTrim', (0, 0, 0.07), 0.995, 0.014, metal, major_seg=64, minor_seg=6))
    # 4 quadrant team plates (alternating orange/blue, diagonals)
    for i, ang in enumerate((45, 135, 225, 315)):
        add(arc_plate('TeamPlate%d' % i, 0.83, 0.97, ang, 78, PLATE_Z, 0.012,
                      team_o if i % 2 == 0 else team_b))
    # direction notch at front (-Y = Unity +Z): gold inlay strip across the ring
    add(J.bevel_box('DirectionNotch', (0, -0.90, 0.145), (0.22, 0.10, 0.02), gold,
                    bevel=0.005, bevel_seg=2))
    add(J.sphere('NotchStud0', (-0.17, -0.90, 0.150), 0.012, signal, seg=14, rings=8))
    add(J.sphere('NotchStud1', (0.17, -0.90, 0.150), 0.012, signal, seg=14, rings=8))
    # 4 marker studs at cardinal points between plates
    for i, ang in enumerate((0, 90, 180, 270)):
        a = math.radians(ang)
        x, y = 0.90 * math.cos(a), 0.90 * math.sin(a)
        add(J.bevel_box('Marker%d' % i, (x, y, 0.148), (0.10, 0.05, 0.02), signal,
                        bevel=0.006, bevel_seg=2, rot=(0, 0, a + math.pi / 2)))
    return objs

RIG_NOTES = """ARN_Spawn_A rigging (Blender Z-up; Unity = (x, z, -y))
Moving parts: none - static ground ring, no parenting.
Static: Body, InnerGroove, OuterTrim, TeamPlate0-3, DirectionNotch,
NotchStud0/1, Marker0-3
Note: Marker3 sits on the DirectionNotch by design (4th cardinal marker).
"""

def main():
    objs = build()
    J.tidy_collection(ID)
    J.rig_notes(RIG_NOTES)
    tris, per = J.tri_count(objs)
    dims, mn, mx = J.bounds(objs)
    print('TRIS', tris)
    for k, v in sorted(per.items()):
        print('  ', k, v)
    print('DIMS', [round(d, 3) for d in dims], 'mn', [round(v, 3) for v in mn], 'mx', [round(v, 3) for v in mx])
    J.save_blend(BASE + '/source/%s.blend' % ID)
    J.export_fbx(BASE + '/export/%s.fbx' % ID, objs)
    J.render_all_views(BASE, ID)
    for src, dst in (('front', 'front'), ('side', 'side'), ('back34', 'rear34'), ('thumb', 'thumb')):
        shutil.copy(BASE + '/preview/views/%s.png' % src, BASE + '/preview/%s_%s.png' % (ID, dst))
    subprocess.run(['python3', ROOT + '/scripts/compose_preview.py', BASE + '/preview', ID], check=True)
    with open(BASE + '/source/%s_build.json' % ID, 'w') as f:
        json.dump({'id': ID, 'tris': tris, 'per_object': per,
                   'dims': [round(d, 3) for d in dims]}, f, indent=1)
    print('DONE', ID)

main()
