# Eevee preview for JellyDrift v2 models.
# Renders front / side / back34 / maxpose (Eevee, lit, shadowed) into preview/views/.
# Usage: blender -b <blend> --python preview_v2.py -- <MODEL> [team]
import sys, os, math
import bpy
from mathutils import Vector

MODEL = sys.argv[sys.argv.index('--') + 1]
TEAM = sys.argv[sys.argv.index('--') + 2] if len(sys.argv) > sys.argv.index('--') + 2 else None
BASE = '/home/hatch/jellydrift/IncomingArt/' + MODEL
VDIR = BASE + '/preview/views'
os.makedirs(VDIR, exist_ok=True)

sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.eevee.taa_render_samples = 64
sc.eevee.use_soft_shadows = True
# mid-tone blue-gray background
w = bpy.data.worlds.new('PrevWorld')
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.45, 0.50, 0.58, 1.0)
w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
sc.world = w
# frame on the MODEL bounds first (ground plane added after must not affect framing)
def bounds():
    mn = [1e9]*3; mx = [-1e9]*3
    for o in bpy.context.scene.objects:
        if o.type != 'MESH':
            continue
        for v in o.data.vertices:
            wv = o.matrix_world @ v.co
            for i in range(3):
                mn[i] = min(mn[i], wv[i]); mx[i] = max(mx[i], wv[i])
    return [mx[i]-mn[i] for i in range(3)], mn, mx

b, mn, mx = bounds()
cx, cy, cz = (mn[0]+mx[0])/2, (mn[1]+mx[1])/2, (mn[2]+mx[2])/2
size = max(b[0], b[1], b[2])
# fit model inside 50mm frame with 15% margin (vfov 27deg, hfov 39.6deg)
d = max((mx[2]-mn[2]) / (2*math.tan(math.radians(13.5))),
        (mx[0]-mn[0]) / (2*math.tan(math.radians(19.8))),
        (mx[1]-mn[1]) / (2*math.tan(math.radians(19.8)))) * 1.15
# ground plane (preview only, not saved)
bpy.ops.mesh.primitive_plane_add(size=max(b[0], b[1]) * 3.0, location=(0, 0, -0.001))
g = bpy.context.active_object
gm = bpy.data.materials.new('Ground')
gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.62, 0.65, 0.70, 1.0)
gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.95
g.data.materials.append(gm)
# lights
bpy.ops.object.light_add(type='SUN', location=(3, -4, 6))
sun = bpy.context.active_object
sun.data.energy = 3.0
sun.rotation_euler = (math.radians(50), 0, math.radians(30))
bpy.ops.object.light_add(type='AREA', location=(-3, 3, 4))
a = bpy.context.active_object
a.data.energy = 400
a.data.shape = 'DISK'
a.data.size = 3
bpy.ops.object.light_add(type='AREA', location=(2, 4, 2))
a2 = bpy.context.active_object
a2.data.energy = 150
a2.data.shape = 'DISK'
a2.data.size = 2
# team override (optional): tint Team material base texture color via Principled input
if TEAM:
    col = (1.0, 0.38, 0.16, 1.0) if TEAM == 'orange' else (0.14, 0.35, 1.0, 1.0)
    tm = bpy.data.materials.get('Team')
    if tm:
        # image-textured material: multiply via a Mix node is complex; instead set
        # the base-color texture node color via material color is not supported,
        # so swap Base Color link to a constant for this preview render.
        nt = tm.node_tree
        bsdf = nt.nodes.get('Principled BSDF')
        for l in list(nt.links):
            if l.to_node == bsdf and l.to_socket.name == 'Base Color':
                nt.links.remove(l)
        bsdf.inputs['Base Color'].default_value = col

def render_view(path, cam_loc, target, res=(600, 400)):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = path
    bpy.ops.object.camera_add(location=cam_loc)
    cam = bpy.context.active_object
    d = Vector(target) - Vector(cam_loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

suffix = ('_' + TEAM) if TEAM else ''
render_view(VDIR + '/front' + suffix + '.png', (cx, cy - d, cz), (cx, cy, cz))
render_view(VDIR + '/side' + suffix + '.png', (cx + d, cy, cz), (cx, cy, cz))
render_view(VDIR + '/back34' + suffix + '.png', (cx + d*0.7, cy + d*0.7, cz + d*0.5), (cx, cy, cz))
# max pose: rotate moving parts, render front, restore
moved = []
if MODEL == 'ENM_Skater_A':
    for name, ang in (('WheelL', math.radians(60)), ('WheelR', math.radians(60))):
        o = bpy.data.objects.get(name)
        if o:
            o.rotation_euler = (ang, 0, 0)
            moved.append((o, (0, 0, 0)))
else:
    o = bpy.data.objects.get('Rotor')
    if o:
        o.rotation_euler = (0, 0, math.radians(120))
        moved.append((o, (0, 0, 0)))
render_view(VDIR + '/maxpose' + suffix + '.png', (cx, cy - d, cz), (cx, cy, cz))
for o, r in moved:
    o.rotation_euler = r
print('PREVIEW DONE', MODEL, TEAM)
