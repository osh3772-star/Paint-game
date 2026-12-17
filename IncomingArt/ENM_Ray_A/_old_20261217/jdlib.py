# jdlib.py — JellyDrift shared Blender helpers (new-creation only, no extracted assets)
import bpy, bmesh, math, os, json
from mathutils import Vector

# ---- palette: sRGB hex -> linear RGB (Blender vertex colors are linear) ----
def _srgb(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hexcol(h):
    h = h.lstrip('#')
    return tuple(_srgb(int(h[i:i+2], 16) / 255.0) for i in (0, 2, 4))

DARK   = hexcol('#18253B')  # rubber / gap
SHELL  = hexcol('#F4F8E8')  # shell base
SIGNAL = hexcol('#D1FF48')  # structure signal
METAL  = hexcol('#357784')  # corroded metal
GOLD   = hexcol('#FFCE47')  # collectible / resonance gold
WHITE  = (1.0, 1.0, 1.0)    # Team vertex color (game multiplies team color)

# ---------------- scene ----------------
def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x = 640
    sc.render.resolution_y = 640
    sc.eevee.use_soft_shadows = True
    world = bpy.data.worlds.new('World')
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.42, 0.47, 0.52, 1.0)  # mid gray-blue
    bg.inputs[1].default_value = 1.0
    return sc

def make_materials():
    mats = {}
    for name in ('Enamel', 'Team'):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes.get('Principled BSDF')
        bsdf.inputs['Base Color'].default_value = (1, 1, 1, 1)
        bsdf.inputs['Roughness'].default_value = 0.75
        attr = nt.nodes.new('ShaderNodeAttribute')
        attr.attribute_name = 'Paint'
        attr.attribute_type = 'GEOMETRY'
        nt.links.new(attr.outputs['Color'], bsdf.inputs['Base Color'])
        mats[name] = m
    return mats

MAT = None  # set by init()

def init():
    global MAT
    new_scene()
    MAT = make_materials()
    return MAT

# ---------------- vertex color / UV ----------------
def paint(obj, color):
    me = obj.data
    attr = me.color_attributes.get('Paint')
    if attr is None:
        attr = me.color_attributes.new(name='Paint', type='BYTE_COLOR', domain='POINT')
    me.color_attributes.active = attr
    if callable(color):
        for v in me.vertices:
            c = color(v.co)
            attr.data[v.index].color = (c[0], c[1], c[2], 1.0)
    else:
        for d in attr.data:
            d.color = (color[0], color[1], color[2], 1.0)

def add_uv(obj):
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    uv = me.uv_layers.active.data
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            a, b = [(v.y, v.z), (v.x, v.z), (v.x, v.y)][ax]
            uv[li].uv = ((a * 0.5 + 0.5) % 1.0, (b * 0.5 + 0.5) % 1.0)

def finish(obj, color, matname='Enamel', bevel_w=0.0, bevel_seg=1):
    if matname:
        obj.data.materials.append(MAT[matname])
    paint(obj, color)
    add_uv(obj)
    if bevel_w > 0:
        m = obj.modifiers.new('bev', 'BEVEL')
        m.width = bevel_w
        m.segments = bevel_seg
        m.limit_method = 'ANGLE'
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=m.name)
    return obj

# ---------------- primitives ----------------
def _apply_scale(obj):
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

def cube(name, loc, dims, color, matname='Enamel', bevel_w=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = (dims[0] / 2, dims[1] / 2, dims[2] / 2)
    _apply_scale(o)
    return finish(o, color, matname, bevel_w)

def cyl(name, loc, radius, depth, color, matname='Enamel', verts=16, rot=(0, 0, 0), bevel_w=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth,
                                        location=loc, rotation=rot, end_fill_type='NGON')
    o = bpy.context.active_object
    o.name = name
    return finish(o, color, matname, bevel_w)

def cone(name, loc, r1, r2, depth, color, matname='Enamel', verts=8, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth,
                                    location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish(o, color, matname)

def sphere(name, loc, radius, scale, color, matname='Enamel', seg=24, rings=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=radius, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    _apply_scale(o)
    return finish(o, color, matname)

def torus(name, loc, major, minor, color, matname='Enamel', maj_seg=24, min_seg=8, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
                                     major_segments=maj_seg, minor_segments=min_seg,
                                     location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish(o, color, matname)

def circle_disc(name, loc, radius, color, matname='Enamel', verts=16, quat=None):
    bpy.ops.mesh.primitive_circle_add(vertices=verts, radius=radius, fill_type='NGON', location=loc)
    o = bpy.context.active_object
    o.name = name
    if quat is not None:
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = quat
    return finish(o, color, matname)

def mesh_from(name, verts, faces, loc, color, matname='Enamel'):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    return finish(o, color, matname)

def lathe(name, profile, loc, color, matname='Enamel', segs=20):
    """profile: list of (radius, z) bottom->top; revolves around local Z."""
    verts, faces = [], []
    n = len(profile)
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        for (r, z) in profile:
            verts.append((r * ca, r * sa, z))
    for i in range(segs):
        j = (i + 1) % segs
        for k in range(n - 1):
            faces.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    # caps as ngon rings
    if profile[0][0] > 0.001:
        faces.append(tuple(i * n for i in range(segs)))
    if profile[-1][0] > 0.001:
        faces.append(tuple((segs - 1 - i) * n + (n - 1) for i in range(segs)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    return finish(o, color, matname)

def orient_cone_to(obj, direction):
    """Rotate a +Z-pointing cone so +Z aligns with direction."""
    d = Vector(direction).normalized()
    q = Vector((0, 0, 1)).rotation_difference(d)
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = q

def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    return o

def empty(name, loc, parent=None):
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=loc)
    o = bpy.context.active_object
    o.name = name
    o.empty_display_size = 0.15
    if parent is not None:
        o.parent = parent
    return o

def root_empty(asset_id):
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = asset_id
    o.empty_display_size = 0.3
    return o

def parent_to(obj, parent):
    obj.parent = parent
    obj.matrix_parent_inverse.identity()

# ---------------- measure / export ----------------
def tricount(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    n = len(bm.calc_loop_triangles())
    bm.free()
    return n

def measure(objs):
    mn = [1e9] * 3
    mx = [-1e9] * 3
    for o in objs:
        if o.type != 'MESH':
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], w[i])
                mx[i] = max(mx[i], w[i])
    dims = [mx[i] - mn[i] for i in range(3)]
    return {'min': mn, 'max': mx, 'dims': dims, 'center': [(mn[i] + mx[i]) / 2 for i in range(3)]}

def export_fbx(path, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={'MESH', 'EMPTY'},
        axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL',
        use_space_transform=True, bake_space_transform=True, use_triangles=True,
        bake_anim=False, add_leaf_bones=False, colors_type='LINEAR',
        mesh_smooth_type='FACE')

def shift_to_ground(all_objs):
    """Shift every child of the root so the lowest mesh vertex sits at z=0."""
    m = measure(all_objs)
    dz = -m['min'][2]
    if abs(dz) > 1e-6:
        for o in all_objs:
            if o.parent is not None:
                o.location.z += dz
    return dz

# ---------------- preview rendering ----------------
def _look_at(cam, target, loc):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = d.to_track_quat('-Z', 'Y')

def _render_view(path, target, loc, ortho, res):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    cam_data = bpy.data.cameras.new('prev')
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = ortho
    cam = bpy.data.objects.new('prev_cam', cam_data)
    bpy.context.collection.objects.link(cam)
    sc.camera = cam
    _look_at(cam, target, loc)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.cameras.remove(cam_data)

def _add_lights():
    bpy.ops.object.light_add(type='SUN', location=(3, -4, 6))
    sun = bpy.context.active_object
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    bpy.ops.object.light_add(type='SUN', location=(-3, 4, 3))
    fill = bpy.context.active_object
    fill.data.energy = 1.0
    fill.rotation_euler = (math.radians(60), 0, math.radians(-120))

def _resize_np(arr, th, tw):
    """arr: (h, w, 4) float; nearest resize to (th, tw)."""
    import numpy as np
    h, w = arr.shape[0], arr.shape[1]
    ys = (np.arange(th) * h / th).astype(int)
    xs = (np.arange(tw) * w / tw).astype(int)
    return arr[ys[:, None], xs[None, :], :]

def compose_preview(panels, out_path, canvas=(1200, 800)):
    """panels: list of (x, y_from_top, w, h, png_path). Compose with numpy."""
    import numpy as np
    W, H = canvas
    cv = np.zeros((H, W, 4), dtype=np.float32)
    cv[:, :, 0] = 0.42
    cv[:, :, 1] = 0.47
    cv[:, :, 2] = 0.52
    cv[:, :, 3] = 1.0
    for (x, y, w, h, path) in panels:
        img = bpy.data.images.load(path)
        px = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)
        px = np.flipud(px)  # to top-down
        px = _resize_np(px, h, w)
        cv[y:y + h, x:x + w, :] = px
        bpy.data.images.remove(img)
    img = bpy.data.images.new('composite', width=W, height=H, alpha=True)
    img.pixels = np.flipud(cv).reshape(-1).tolist()
    img.filepath_raw = out_path
    img.file_format = 'PNG'
    img.save()
    bpy.data.images.remove(img)

def render_preview(asset_id, workdir, center, size, max_pose_fn=None):
    """Renders front/side/back34 + max-pose + 96px thumb into one 1200x800 PNG."""
    _add_lights()
    sc = bpy.context.scene
    sc.render.image_settings.file_format = 'PNG'
    ortho = max(size) * 1.35
    cx, cy, cz = center
    dist = max(size) * 3 + 2
    views = [
        ('front', (cx, cy - dist, cz)),
        ('side', (cx + dist, cy, cz)),
        ('back34', (cx + dist * 0.7, cy + dist * 0.7, cz + dist * 0.55)),
    ]
    paths = {}
    for name, loc in views:
        p = os.path.join(workdir, f'pv_{name}.png')
        _render_view(p, center, loc, ortho, (380, 380))
        paths[name] = p
    if max_pose_fn is not None:
        saved = max_pose_fn(apply=True)
        p = os.path.join(workdir, 'pv_max.png')
        _render_view(p, center, (cx - dist * 0.7, cy - dist * 0.7, cz + dist * 0.5),
                     ortho, (380, 380))
        paths['max'] = p
        max_pose_fn(apply=False, saved=saved)
    p = os.path.join(workdir, 'pv_thumb.png')
    _render_view(p, center, (cx, cy - dist, cz), ortho, (96, 96))
    paths['thumb'] = p
    panels = [
        (10, 10, 380, 380, paths['front']),
        (410, 10, 380, 380, paths['side']),
        (810, 10, 380, 380, paths['back34']),
        (10, 410, 380, 380, paths.get('max', paths['front'])),
        (410, 410, 96, 96, paths['thumb']),
    ]
    out = os.path.join(workdir, f'{asset_id}.png')
    compose_preview(panels, out)
    return out
