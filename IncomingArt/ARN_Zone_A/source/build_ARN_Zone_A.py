# ARN_Zone_A HQ rebuild from scratch (Blender 4.2, metric, Z-up, -Y front)
# 0.46 x 0.46 x 0.90 m, target ~4,500 tri. PBR image textures.
#
# Rigging (2026-12-17 cleanup pass, see rig() below):
# - Moving part: Flag (cloth) + FlagBorderTop/Bot + FlagRib0/1 parented under it.
#   Pivot: pole axis at flag mid-height, Blender (0, 0, 0.73) = Unity (0, 0.73, 0).
#   Axis: Unity local Y (vertical spin; Blender Z).
# - Socket: Signal empty at Blender (0, 0, 0.9) = Unity (0, 0.9, 0). Not parented.
# - Everything else (Body, BaseStep, BaseCollar, Pole, collars, Finial, FinialTip)
#   is static. No moving-part origin is left at the world origin.
import sys, os, math, json, subprocess, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jd_hq as J
import bpy, bmesh

ID = 'ARN_Zone_A'
BASE = '/home/hatch/jellydrift/IncomingArt/' + ID
TEX = BASE + '/textures'
ROOT = '/home/hatch/jellydrift'

def cloth_flag(name, x0, x1, zc, h0, mat, nx=22, ny=13):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    grid = []
    for i in range(nx):
        x = x0 + (x1 - x0) * i / (nx - 1)
        u = (x - x0) / (x1 - x0)
        h = h0 * (1 - u)
        row = []
        for j in range(ny):
            t = j / (ny - 1) * 2 - 1
            z = zc + t * h - 0.012 * u * u
            y = 0.030 * math.sin(u * math.pi * 1.25) * u + 0.006 * math.sin(t * math.pi * 2 + x * 30)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    bm.verts.ensure_lookup_table()
    for i in range(nx - 1):
        for j in range(ny - 1):
            bm.faces.new((grid[i][j], grid[i+1][j], grid[i+1][j+1], grid[i][j+1]))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    mod = o.modifiers.new('Solidify', 'SOLIDIFY')
    mod.thickness = 0.004
    mod.offset = 0.0
    J._select(o)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return J.finish(o, mat)

def flag_edge_points(x0, x1, zc, h0, t, n=24):
    pts = []
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        u = (x - x0) / (x1 - x0)
        h = h0 * (1 - u)
        z = zc + t * h - 0.012 * u * u
        y = 0.030 * math.sin(u * math.pi * 1.25) * u + 0.006 * math.sin(t * math.pi * 2 + x * 30)
        pts.append((x, y, z))
    return pts

def flag_rib_points(x, x0, x1, zc, h0, n=14):
    u = (x - x0) / (x1 - x0)
    h = h0 * (1 - u)
    pts = []
    for i in range(n):
        t = i / (n - 1) * 2 - 1
        z = zc + t * h - 0.012 * u * u
        y = 0.030 * math.sin(u * math.pi * 1.25) * u + 0.006 * math.sin(t * math.pi * 2 + x * 30)
        pts.append((x, y, z))
    return pts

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
    # Body: base plinth (main mesh)
    add(J.bevel_box('Body', (0, 0, 0.05), (0.46, 0.46, 0.10), metal, bevel=0.02, bevel_seg=3))
    add(J.bevel_box('BaseStep', (0, 0, 0.14), (0.36, 0.36, 0.08), rubber, bevel=0.015, bevel_seg=3))
    # domed collar at pole foot
    add(J.lathe('BaseCollar', [(0.0, 0.18), (0.075, 0.18), (0.085, 0.20), (0.07, 0.235),
                               (0.04, 0.25), (0.0, 0.25)], 32, metal))
    # tapered pole
    add(J.lathe('Pole', [(0.0, 0.18), (0.034, 0.18), (0.032, 0.45), (0.028, 0.80),
                         (0.026, 0.88), (0.0, 0.88)], 40, metal))
    # collars
    add(J.lathe('PoleCollarLow', [(0.028, 0.43), (0.042, 0.44), (0.042, 0.47), (0.028, 0.48), (0.028, 0.43)], 32, gold))
    add(J.lathe('PoleCollarMid', [(0.026, 0.66), (0.038, 0.67), (0.038, 0.70), (0.026, 0.71), (0.026, 0.66)], 32, signal))
    # cloth flag (team orange), x 0.03..0.33, centre z 0.73, half-height 0.11
    x0, x1, zc, h0 = 0.03, 0.22, 0.73, 0.11
    add(cloth_flag('Flag', x0, x1, zc, h0, team_o, nx=26, ny=15))
    # border piping along top/bottom edges (team blue)
    add(J.tube('FlagBorderTop', flag_edge_points(x0, x1, zc, h0, 1.0), 0.006, team_b, res_u=1, bevel_res=2))
    add(J.tube('FlagBorderBot', flag_edge_points(x0, x1, zc, h0, -1.0), 0.006, team_b, res_u=1, bevel_res=2))
    # ribs across the cloth
    add(J.tube('FlagRib0', flag_rib_points(0.10, x0, x1, zc, h0), 0.004, shell, res_u=1, bevel_res=2))
    add(J.tube('FlagRib1', flag_rib_points(0.16, x0, x1, zc, h0), 0.004, shell, res_u=1, bevel_res=2))
    # finial + signal socket
    add(J.sphere('Finial', (0, 0, 0.895), 0.02, signal, seg=16, rings=10))
    add(J.cone('FinialTip', (0, 0, 0.915), 0.012, 0.0, 0.02, gold, verts=16))
    sig = J.empty('Signal', (0, 0, 0.9))
    J.mark_asset(sig)
    objs.append(sig)
    return objs

def rig():
    """Rigging pass (2026-12-17 cleanup).
    Moving part: Flag (cloth) with FlagBorderTop/Bot + FlagRib0/1 as children,
    so the whole flag assembly swings as one. Pivot = pole axis at flag
    mid-height (Blender (0, 0, 0.73) = Unity (0, 0.73, 0)); axis = Unity
    local Y (vertical spin). The Flag mesh itself already touches the pole
    (inner edge x 0.029 vs pole radius ~0.027), so no geometry move needed.
    Signal empty is a Unity socket, not a moving part: left unparented."""
    sc = bpy.context.scene
    flag = sc.objects['Flag']
    sc.cursor.location = (0, 0, 0.73)
    bpy.ops.object.select_all(action='DESELECT')
    flag.select_set(True)
    bpy.context.view_layer.objects.active = flag
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    for n in ('FlagBorderTop', 'FlagBorderBot', 'FlagRib0', 'FlagRib1'):
        ch = sc.objects[n]
        bpy.ops.object.select_all(action='DESELECT')
        ch.select_set(True)
        bpy.context.view_layer.objects.active = flag
        bpy.ops.object.parent_set(type='OBJECT', keep_transform=True)
    bpy.ops.object.select_all(action='DESELECT')

RIG_NOTES = """ARN_Zone_A rigging (Blender Z-up; Unity = (x, z, -y))
Moving part:
- Flag (+ children FlagBorderTop, FlagBorderBot, FlagRib0, FlagRib1)
  pivot Unity (0, 0.73, 0) on the pole axis, axis = Unity local Y (vertical spin)
Socket (Unity): Signal (0, 0.9, 0)
Static: Body, BaseStep, BaseCollar, Pole, PoleCollarLow, PoleCollarMid, Finial, FinialTip
"""

def main():
    objs = build()
    rig()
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
