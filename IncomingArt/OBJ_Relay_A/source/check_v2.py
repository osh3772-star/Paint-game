# Reimport check for JellyDrift v2 FBX.
# Usage: blender -b --python check_v2.py -- <MODEL>
import sys, os, json, math
import bpy, bmesh

MODEL = sys.argv[sys.argv.index('--') + 1]
BASE = '/home/hatch/jellydrift/IncomingArt/' + MODEL
FBX = BASE + '/export/' + MODEL + '.fbx'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=FBX)

meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
empties = [o for o in bpy.context.scene.objects if o.type == 'EMPTY']
out = {'id': MODEL, 'meshes': {}, 'empties': {}, 'issues': []}
mn = [1e9]*3; mx = [-1e9]*3
total_tris = 0
names = [o.name for o in bpy.context.scene.objects]
if len(names) != len(set(names)):
    out['issues'].append('duplicate object names')
for o in meshes:
    me = o.data
    me.calc_loop_triangles()
    ntri = len(me.loop_triangles)
    total_tris += ntri
    zero = sum(1 for t in me.loop_triangles if t.area < 1e-12)
    bm = bmesh.new()
    bm.from_mesh(me)
    vol = bm.calc_volume()
    bm.free()
    # world-space bounds (apply object matrix)
    for v in me.vertices:
        w = o.matrix_world @ v.co
        for i in range(3):
            mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    neg = any(s < 0 for s in o.scale)
    if neg:
        out['issues'].append('negative scale on ' + o.name)
    if zero:
        out['issues'].append('zero-area tris %d on %s' % (zero, o.name))
    if vol <= 0:
        out['issues'].append('non-positive signed volume %s (%.6f) on %s — possible flipped normals' % (MODEL, vol, o.name))
    out['meshes'][o.name] = {
        'tris': ntri, 'zero_area_tris': zero, 'signed_volume': round(vol, 6),
        'location': [round(v, 4) for v in o.location],
        'rotation_euler': [round(v, 4) for v in o.rotation_euler],
        'scale': [round(v, 4) for v in o.scale],
        'uv_layers': len(me.uv_layers),
        'materials': [m.name if m else None for m in me.materials],
    }
    # floating parts: mesh min z vs global min z
    zmin = min((o.matrix_world @ v.co).z for v in me.vertices)
    out['meshes'][o.name]['world_zmin'] = round(zmin, 4)
for o in empties:
    out['empties'][o.name] = [round(v, 4) for v in o.location]
dims = [mx[i]-mn[i] for i in range(3)]
out['dims_meas'] = [round(d, 3) for d in dims]
out['dims_min'] = [round(v, 3) for v in mn]
out['dims_max'] = [round(v, 3) for v in mx]
out['total_tris'] = total_tris
out['ground_min_z'] = round(mn[2], 4)
# floating check: only the model as a whole must touch the ground.
# Individual meshes may ride above ground by design (e.g. Body carried by wheels,
# Rotor spinning above the mast) — they are joined parts, not detached pieces.
if mn[2] > 0.005:
    out['issues'].append('whole model floats, ground min z %.3f' % mn[2])
out['textures_in_export'] = sorted([f for f in os.listdir(BASE + '/export') if f.endswith('.png')])
with open(BASE + '/source/check_v2.json', 'w') as f:
    json.dump(out, f, indent=2)
print('CHECK', json.dumps(out))
