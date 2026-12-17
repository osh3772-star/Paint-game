# JellyDrift shared Blender helpers (Blender 4.2, metric, Z-up, -Y front)
import bpy, math, os
from mathutils import Vector

PALETTE = {
    'rubber': (0x18/255, 0x25/255, 0x3B/255, 1.0),   # #18253B
    'shell':  (0xF4/255, 0xF8/255, 0xE8/255, 1.0),   # #F4F8E8
    'signal': (0xD1/255, 0xFF/255, 0x48/255, 1.0),   # #D1FF48
    'metal':  (0x35/255, 0x77/255, 0x84/255, 1.0),   # #357784
    'metal_d':(0x2A/255, 0x5E/255, 0x6A/255, 1.0),   # darkened metal, distant
    'gold':   (0xFF/255, 0xCE/255, 0x47/255, 1.0),   # #FFCE47
    'team_w': (1.0, 1.0, 1.0, 1.0),                  # Team slot: white vertices
    'white':  (1.0, 1.0, 1.0, 1.0),
    'dark':   (0x10/255, 0x18/255, 0x28/255, 1.0),
}
TEAM_ORANGE = (0xFF/255, 0x61/255, 0x29/255, 1.0)
TEAM_BLUE   = (0x24/255, 0x5A/255, 0xFF/255, 1.0)

def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'STUDIO'
    sc.display.shading.color_type = 'VERTEX'
    sc.display.shading.show_cavity = False
    sc.world = bpy.data.worlds.new('World')
    sc.world.color = (0.42, 0.48, 0.55)
    return sc

def materials():
    out = {}
    for name in ('Enamel', 'Team'):
        m = bpy.data.materials.get(name)
        if m is None:
            m = bpy.data.materials.new(name)
            m.use_nodes = True
            bsdf = m.node_tree.nodes.get('Principled BSDF')
            if bsdf:
                bsdf.inputs['Base Color'].default_value = (1, 1, 1, 1)
                bsdf.inputs['Roughness'].default_value = 0.7
        out[name] = m
    return out

def paint_vertices(obj, color):
    me = obj.data
    if 'Paint' not in me.color_attributes:
        me.color_attributes.new(name='Paint', type='BYTE_COLOR', domain='POINT')
    attr = me.color_attributes['Paint']
    for d in attr.data:
        d.color = color

def paint_by_z(obj, c_low, c_high, zmin, zmax):
    """Two-tone by height: low=zmin -> c_low, high=zmax -> c_high (linear)."""
    me = obj.data
    if 'Paint' not in me.color_attributes:
        me.color_attributes.new(name='Paint', type='BYTE_COLOR', domain='POINT')
    attr = me.color_attributes['Paint']
    span = max(1e-6, zmax - zmin)
    for v, d in zip(me.vertices, attr.data):
        t = max(0.0, min(1.0, (v.co.z - zmin) / span))
        d.color = tuple(c_low[i] * (1 - t) + c_high[i] * t for i in range(4))

def finish_obj(obj, mat, color, bevel=0.0):
    if mat is not None:
        obj.data.materials.append(mat)
    if color is not None:
        paint_vertices(obj, color)
    if bevel and bevel > 0:
        mod = obj.modifiers.new('Bevel', 'BEVEL')
        mod.width = bevel
        mod.segments = 1
        mod.limit_method = 'ANGLE'
    return obj

def box(name, loc, dims, mat, color, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish_obj(o, mat, color, bevel)

def cyl(name, loc, radius, depth, mat, color, verts=12, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish_obj(o, mat, color, bevel)

def cone(name, loc, r1, r2, depth, mat, color, verts=12, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth,
                                    location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish_obj(o, mat, color, bevel)

def sphere(name, loc, radius, mat, color, seg=12, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=radius, location=loc)
    o = bpy.context.active_object
    o.name = name
    return finish_obj(o, mat, color)

def torus(name, loc, major, minor, mat, color, major_seg=16, minor_seg=8, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
                                     major_segments=major_seg, minor_segments=minor_seg,
                                     location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish_obj(o, mat, color)

def empty(name, loc, rot=(0, 0, 0)):
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.empty_display_size = 0.15
    return o

def select_all_mesh_empty():
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.context.scene.objects:
        if o.type in ('MESH', 'EMPTY'):
            o.select_set(True)
    bpy.context.view_layer.objects.active = None

def tri_count():
    # evaluated counts: modifiers (e.g. bevel) are applied at FBX export, so count them
    total = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            me.calc_loop_triangles()
            total += len(me.loop_triangles)
            ev.to_mesh_clear()
    return total

def bounds():
    # tight bounds from actual mesh vertices (bound_box corners overestimate rotated objects)
    mn = [1e9, 1e9, 1e9]; mx = [-1e9, -1e9, -1e9]
    for o in bpy.context.scene.objects:
        if o.type != 'MESH':
            continue
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            for i in range(3):
                mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    return [mx[i] - mn[i] for i in range(3)], mn, mx

def export_fbx(path):
    select_all_mesh_empty()
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={'MESH', 'EMPTY'},
        axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL',
        use_space_transform=True, bake_space_transform=True,
        use_triangles=True, bake_anim=False, add_leaf_bones=False,
        colors_type='LINEAR', mesh_smooth_type='FACE')

def decimate_all(ratio):
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            mod = o.modifiers.new('Decimate', 'DECIMATE')
            mod.ratio = ratio
            mod.use_collapse_triangulate = True
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier=mod.name)

def add_lights():
    bpy.ops.object.light_add(type='SUN', location=(3, -4, 6))
    sun = bpy.context.active_object
    sun.data.energy = 2.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    bpy.ops.object.light_add(type='AREA', location=(-3, 3, 4))
    a = bpy.context.active_object
    a.data.energy = 300
    a.data.shape = 'DISK'
    a.data.size = 3

def render_view(path, cam_loc, cam_target=(0, 0, 0.5), res=(600, 400)):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = path
    bpy.ops.object.camera_add(location=cam_loc)
    cam = bpy.context.active_object
    d = Vector(cam_target) - Vector(cam_loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

def save_blend(path):
    bpy.ops.wm.save_as_mainfile(filepath=path)
