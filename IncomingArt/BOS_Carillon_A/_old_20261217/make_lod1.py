# make_lod1.py — BOS_Carillon_A LOD1: decimate LOD0 to <=40% tris, separate file
# usage: blender -b --python make_lod1.py -- BOS_Carillon_A
import sys, os, json
argv = sys.argv[sys.argv.index('--') + 1:]
ASSET = argv[0]
BASE = os.path.expanduser(f'~/jellydrift/IncomingArt/{ASSET}')
SRC = os.path.join(BASE, 'source')
EXP = os.path.join(BASE, 'export')
import bpy

bpy.ops.wm.open_mainfile(filepath=os.path.join(SRC, f'{ASSET}.blend'))
sys.path.insert(0, SRC)
import jdlib as J

meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
lod0 = sum(J.tricount(o) for o in meshes)
target = int(lod0 * 0.40)
print(f'LOD0 tris={lod0} target<={target}')

def total():
    return sum(J.tricount(o) for o in meshes)

def decimate_all(ratio):
    for o in meshes:
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        m = o.modifiers.new('dec', 'DECIMATE')
        m.decimate_type = 'COLLAPSE'
        m.ratio = ratio
        m.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=m.name)
        o.select_set(False)

decimate_all(0.30)
t = total()
print(f'after 0.30: {t}')
while t > target:
    decimate_all(0.80)
    t = total()
    print(f'after extra 0.80: {t}')
    if t <= target:
        break

# re-measure dims (silhouette must hold)
bpy.context.view_layer.update()
m = J.measure(meshes)
print(f'LOD1 DIMS {m["dims"]} min_z={m["min"][2]}')

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SRC, f'{ASSET}_LOD1.blend'))
J.export_fbx(os.path.join(EXP, f'{ASSET}_LOD1.fbx'),
             [o for o in bpy.context.scene.objects
              if o.type in ('MESH', 'EMPTY')])
with open(os.path.join(SRC, 'lod1.json'), 'w') as f:
    json.dump({'lod0_tris': lod0, 'lod1_tris': t, 'target_max': target,
               'dims': m['dims']}, f, indent=2)
print(f'LOD1 DONE tris={t} ({100.0 * t / lod0:.1f}% of LOD0)')
