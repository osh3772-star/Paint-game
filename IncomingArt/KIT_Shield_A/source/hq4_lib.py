# COPY of ~/jellydrift/hq4/hq4_lib.py (rigpass 2026-12-17). Companion to
# hq4_build.py in the same source/ folder. No paths to adjust in this file.
"""HQ4 shared helpers: PBR materials from baked textures, curved geometry,
Eevee preview renders, FBX export. Blender 4.2.16 LTS, metric, Z-up, -Y front.
Unity mapping: Unity(x,y,z) = Blender(x, z, -y).
"""
import bpy, math, os
from mathutils import Vector

PALETTE = {
    'rubber': (0x18/255, 0x25/255, 0x3B/255, 1.0),
    'shell':  (0xF4/255, 0xF8/255, 0xE8/255, 1.0),
    'signal': (0xD1/255, 0xFF/255, 0x48/255, 1.0),
    'metal':  (0x35/255, 0x77/255, 0x84/255, 1.0),
    'gold':   (0xFF/255, 0xCE/255, 0x47/255, 1.0),
    'team_orange': (0xFF/255, 0x61/255, 0x29/255, 1.0),
    'team_blue':   (0x24/255, 0x5A/255, 0xFF/255, 1.0),
}

def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.eevee.use_soft_shadows = True
    w = bpy.data.worlds.new('World')
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.52, 0.58, 0.64, 1.0)
    bg.inputs['Strength'].default_value = 0.9
    sc.world = w
    return sc

def pbr_materials(texdir):
    """One Principled material per texture set; BaseColor/Roughness/Metallic images."""
    out = {}
    for name in ('shell', 'rubber', 'metal_teal', 'metal_dark', 'signal', 'gold',
                 'team_orange', 'team_blue'):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes.get('Principled BSDF')
        bsdf.inputs['Roughness'].default_value = 0.6
        bsdf.inputs['Metallic'].default_value = 0.0
        bc = os.path.join(texdir, name + '_basecolor.png')
        if os.path.exists(bc):
            for fname, sock, noncolor in (
                    (name + '_basecolor.png', 'Base Color', False),
                    (name + '_roughness.png', 'Roughness', True),
                    (name + '_metallic.png', 'Metallic', True)):
                p = os.path.join(texdir, fname)
                if not os.path.exists(p):
                    continue
                img = bpy.data.images.load(p)
                if noncolor:
                    img.colorspace_settings.name = 'Non-Color'
                node = nt.nodes.new('ShaderNodeTexImage')
                node.image = img
                nt.links.new(node.outputs['Color'], bsdf.inputs[sock])
        else:
            base = {'shell': PALETTE['shell'], 'rubber': PALETTE['rubber'],
                    'metal_teal': PALETTE['metal'], 'metal_dark': (0x2A/255, 0x5E/255, 0x6A/255, 1.0),
                    'signal': PALETTE['signal'], 'gold': PALETTE['gold'],
                    'team_orange': PALETTE['team_orange'], 'team_blue': PALETTE['team_blue']}[name]
            bsdf.inputs['Base Color'].default_value = base
        out[name] = m
    return out

def set_mat(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj

def smooth(obj):
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj

def apply_modifiers(obj):
    bpy.context.view_layer.objects.active = obj
    for mod in list(obj.modifiers):
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception as e:
            print('APPLY FAIL', obj.name, mod.name, e)
    return obj

def bevel(obj, width, segments=3):
    mod = obj.modifiers.new('Bevel', 'BEVEL')
    mod.width = width
    mod.segments = segments
    mod.limit_method = 'ANGLE'
    return obj

def subdiv(obj, level=1):
    mod = obj.modifiers.new('Subdiv', 'SUBSURF')
    mod.subdivision_type = 'CATMULL_CLARK'
    mod.levels = level
    mod.render_levels = level
    return obj

def smart_uv(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
    bpy.ops.object.mode_set(mode='OBJECT')
    return obj

def finish(obj, mat=None, uv=True):
    if mat is not None:
        set_mat(obj, mat)
    smooth(obj)
    if uv:
        smart_uv(obj)
    return obj

# ---- primitive builders (dimensions set via scale-then-apply so bevels stay true) ----
def rbox(name, loc, dims, mat=None, bev=0.008, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = (dims[0]/2.0, dims[1]/2.0, dims[2]/2.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev:
        bevel(o, bev, 3)
    return finish(o, mat)

def cyl(name, loc, radius, depth, mat=None, verts=32, rot=(0, 0, 0), bev=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if bev:
        bevel(o, bev, 2)
    return finish(o, mat)

def sphere(name, loc, radius, mat=None, seg=24, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=radius, location=loc)
    o = bpy.context.active_object
    o.name = name
    return finish(o, mat)

def torus(name, loc, major, minor, mat=None, major_seg=48, minor_seg=10, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
                                     major_segments=major_seg, minor_segments=minor_seg,
                                     location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish(o, mat)

def empty(name, loc):
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=loc)
    o = bpy.context.active_object
    o.name = name
    o.empty_display_size = 0.12
    return o

def mesh_from_grid(name, loc, func, nu, nv, mat=None):
    """func(u, v) -> (x, y, z) local coords, u,v in [0,1]."""
    verts, faces = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            verts.append(func(i / nu, j / nv))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            b = a + 1
            c = a + nu + 1
            d = c + 1
            faces.append((a, c, d, b))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return finish(o, mat)

def lathe(name, loc, profile, segments=48, mat=None, axis='Y'):
    """profile: list of (radius, along) from one end to the other.
    axis 'Y': revolve around local Y (drum axis, front -Y). axis 'Z': around Z."""
    verts, faces = [], []
    n = len(profile)
    for s in range(segments):
        a = 2 * math.pi * s / segments
        ca, sa = math.cos(a), math.sin(a)
        for (r, t) in profile:
            if axis == 'Y':
                verts.append((r * ca, t, r * sa))
            else:
                verts.append((r * ca, r * sa, t))
    for s in range(segments):
        s2 = (s + 1) % segments
        for k in range(n - 1):
            a = s * n + k; b = s2 * n + k; c = s2 * n + k + 1; d = s * n + k + 1
            faces.append((a, b, c, d))
    # end caps: fan to centre if radius > 0
    def cap(idx_ring, tval, flip):
        r0 = profile[idx_ring][0]
        if r0 <= 1e-6:
            return
        ci = len(verts)
        if axis == 'Y':
            verts.append((0.0, tval, 0.0))
        else:
            verts.append((0.0, 0.0, tval))
        for s in range(segments):
            s2 = (s + 1) % segments
            a = s * n + idx_ring; b = s2 * n + idx_ring
            faces.append((ci, b, a) if flip else (ci, a, b))
    cap(0, profile[0][1], False)
    cap(n - 1, profile[-1][1], True)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return finish(o, mat)

def solidify(obj, thickness):
    mod = obj.modifiers.new('Solidify', 'SOLIDIFY')
    mod.thickness = thickness
    mod.offset = 0.0
    return obj

def boolean_cut(target, cutter_loc, cutter_dims, cutter_rot=(0, 0, 0), name='Cut'):
    bpy.ops.mesh.primitive_cube_add(location=cutter_loc, rotation=cutter_rot)
    cut = bpy.context.active_object
    cut.name = name
    cut.dimensions = cutter_dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = target.modifiers.new(name, 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.solver = 'EXACT'
    mod.object = cut
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cut, do_unlink=True)
    return target

def join_into(active, parts):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active
    bpy.ops.object.join()
    return active

# ---- measure / export / render ----
def tri_count():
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

def part_tris():
    dg = bpy.context.evaluated_depsgraph_get()
    out = {}
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            me.calc_loop_triangles()
            out[o.name] = len(me.loop_triangles)
            ev.to_mesh_clear()
    return out

def bounds():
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
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.context.scene.objects:
        if o.type in ('MESH', 'EMPTY'):
            o.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={'MESH', 'EMPTY'},
        axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL',
        use_space_transform=True, bake_space_transform=True,
        use_triangles=True, bake_anim=False, add_leaf_bones=False,
        mesh_smooth_type='FACE')

def add_lights(ground_z=None):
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
    b = bpy.context.active_object
    b.data.energy = 200
    b.data.shape = 'DISK'
    b.data.size = 2
    if ground_z is not None:
        bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, ground_z))
        g = bpy.context.active_object
        g.name = 'Ground'
        m = bpy.data.materials.new('GroundMat')
        m.use_nodes = True
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.62, 0.65, 0.68, 1.0)
        m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.95
        g.data.materials.append(m)

def render_view(path, cam_loc, cam_target, res=(800, 800)):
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

def unity_pos(bloc):
    x, y, z = bloc
    return (round(x, 3), round(z, 3), round(-y, 3))
