"""Eevee preview renderer for JellyDrift HQ assets.
Usage: blender -b --python preview_hq.py -- ID BLEND TMPDIR [EXTRA_JSON]
Renders front / side / rear-3/4 + one extra view + a 96px-wide thumb,
on transparent film (composited over mid grey-blue by compose_hq.py).
Lighting: Nishita sky world + sun + 2 area lights, ground plane at z=0.
EXTRA_JSON: {"kind": "front34"|"lid_open"|"rotor45", "object": "Lid"|"Rotor",
             "axis": "x"|"z", "angle_deg": -105}
"""
import sys, os, json, math
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
asset_id, blend_path, tmp = argv[0], argv[1], argv[2]
extra = json.loads(argv[3]) if len(argv) > 3 else {"kind": "front34"}
os.makedirs(tmp, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend_path)

sc = bpy.context.scene
# --- render / Eevee setup ---
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
ee = sc.eevee
ee.use_shadows = True
ee.use_soft_shadows = True
ee.taa_render_samples = 64
# --- world: Nishita sky (bright enough for metals to reflect) ---
world = bpy.data.worlds.new("Studio")
world.use_nodes = True
nt = world.node_tree
nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputWorld')
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs['Strength'].default_value = 0.7
sky = nt.nodes.new('ShaderNodeTexSky')
sky.sky_type = 'NISHITA'
sky.sun_elevation = math.radians(55)
sky.sun_rotation = math.radians(30)
sky.altitude = 0.0
sky.air_density = 1.0
sky.dust_density = 0.3
sky.ozone_density = 1.0
nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
sc.world = world
# --- lights ---
def add_light(name, ltype, energy, loc, rot, size=None, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, ltype)
    ld.energy = energy
    ld.color = color
    if size is not None:
        ld.shape = 'DISK'
        ld.size = size
    o = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    return o

add_light("Sun", 'SUN', 2.5, (0, 0, 5),
          (math.radians(50), 0, math.radians(30)))
add_light("Key", 'AREA', 700, (4, -4, 3),
          (math.radians(55), 0, math.radians(35)), size=3.0)
add_light("Fill", 'AREA', 250, (-4, 3, 2),
          (math.radians(60), 0, math.radians(-130)), size=4.0,
          color=(0.85, 0.9, 1.0))
# --- bounds of the asset meshes (BEFORE adding the ground plane) ---
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
mins = [1e9, 1e9, 1e9]; maxs = [-1e9, -1e9, -1e9]
for o in meshes:
    for v in o.bound_box:
        w = o.matrix_world @ Vector(v)
        for i in range(3):
            mins[i] = min(mins[i], w[i])
            maxs[i] = max(maxs[i], w[i])
dims = [maxs[i] - mins[i] for i in range(3)]
cx, cy, cz = [(mins[i] + maxs[i]) / 2 for i in range(3)]
d = max(dims) * 2.1 + 0.3
# --- ground plane (matte mid grey-blue, catches shadows) ---
bpy.ops.mesh.primitive_plane_add(size=max(max(dims) * 6.0, 4.0),
                                 location=(0, 0, -0.001))
gp = bpy.context.active_object
gp.name = "Ground"
gmat = bpy.data.materials.new("GroundMat")
gmat.use_nodes = True
bsdf = gmat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.30, 0.35, 0.42, 1)
bsdf.inputs["Roughness"].default_value = 1.0
gp.data.materials.append(gmat)
# --- camera ---
cam = bpy.data.cameras.new("Cam")
cam.lens = 50
co = bpy.data.objects.new("Cam", cam)
bpy.context.collection.objects.link(co)
sc.camera = co


def look_at(loc, target):
    co.location = loc
    direction = Vector(target) - Vector(loc)
    co.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()


def render_view(path, loc, size=(600, 600)):
    look_at(loc, (cx, cy, cz))
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


views = [
    ('front', (cx, cy - d, cz)),
    ('side', (cx + d, cy, cz)),
    ('rear34', (cx + d * 0.65, cy + d * 0.65, cz + d * 0.35)),
]
for name, loc in views:
    render_view('%s/%s.png' % (tmp, name), loc)
# --- extra view ---
kind = extra.get("kind", "front34")
if kind == "front34":
    render_view('%s/extra.png' % tmp, (cx + d * 0.65, cy - d * 0.65, cz + d * 0.35))
elif kind in ("lid_open", "rotor45"):
    obj = bpy.context.scene.objects.get(extra["object"])
    axis = extra["axis"]
    ang = math.radians(extra["angle_deg"])
    saved = tuple(obj.rotation_euler)
    rot = list(saved)
    rot["xyz".index(axis)] += ang
    obj.rotation_euler = rot
    bpy.context.view_layer.update()
    if kind == "lid_open":
        render_view('%s/extra.png' % tmp, (cx, cy - d, cz))
    else:
        render_view('%s/extra.png' % tmp, (cx + d * 0.65, cy + d * 0.65, cz + d * 0.35))
    obj.rotation_euler = saved
    bpy.context.view_layer.update()
# --- 96px thumb (front view) ---
render_view('%s/thumb.png' % tmp, (cx, cy - d, cz), size=(96, 96))
meta = {'id': asset_id, 'dims': dims, 'min': mins, 'max': maxs,
        'center': [cx, cy, cz], 'extra_kind': kind, 'tmp': tmp}
json.dump(meta, open('%s/meta.json' % tmp, 'w'), indent=2)
print('PREVIEW_RENDER_DONE', tmp)
