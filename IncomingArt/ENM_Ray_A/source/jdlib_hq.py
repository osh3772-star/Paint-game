# jdlib_hq.py — JellyDrift HQ shared helpers (new creation only, no extracted assets)
# Changes vs old jdlib: triangle cap lifted, PBR procedural textures baked to
# PNG (BaseColor + Roughness + Metallic), smooth shading / subsurf / bevel.
import bpy, bmesh, math, os, json
import numpy as np
from mathutils import Vector

def _srgb(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hexcol(h):
    h = h.lstrip('#')
    return tuple(_srgb(int(h[i:i+2], 16) / 255.0) for i in (0, 2, 4))

def hex_srgb(h):
    """sRGB 0..1 triplet (for texture painting)."""
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4))

DARK   = hexcol('#18253B')
SHELL  = hexcol('#F4F8E8')
SIGNAL = hexcol('#D1FF48')
METAL  = hexcol('#357784')
GOLD   = hexcol('#FFCE47')
WHITE  = (1.0, 1.0, 1.0)
ORANGE = hexcol('#FF6129')
BLUE   = hexcol('#245AFF')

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
    bg.inputs[0].default_value = (0.42, 0.47, 0.52, 1.0)
    bg.inputs[1].default_value = 1.0
    return sc

# ---------------- procedural PBR textures (numpy -> PNG) ----------------
def _resize_bilinear(arr, size):
    """Bilinear resize of a (h, w) float array to (size, size). Pure numpy."""
    h, w = arr.shape
    ys = np.linspace(0, h - 1, size)
    xs = np.linspace(0, w - 1, size)
    y0 = np.floor(ys).astype(int); x0 = np.floor(xs).astype(int)
    y1 = np.minimum(y0 + 1, h - 1); x1 = np.minimum(x0 + 1, w - 1)
    fy = (ys - y0)[:, None]; fx = (xs - x0)[None, :]
    top = arr[y0[:, None], x0[None, :]] * (1 - fx) + arr[y0[:, None], x1[None, :]] * fx
    bot = arr[y1[:, None], x0[None, :]] * (1 - fx) + arr[y1[:, None], x1[None, :]] * fx
    return top * (1 - fy) + bot * fy

def _fbm(size, seed, octaves=4, base_freq=4):
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        g = max(2, base_freq * (2 ** o))
        small = rng.random((g, g)).astype(np.float32)
        acc += _resize_bilinear(small, size) * amp
        tot += amp
        amp *= 0.5
    return acc / tot

def _speckle(size, seed, n, rmin=1, rmax=3):
    rng = np.random.default_rng(seed + 777)
    layer = np.zeros((size, size), dtype=np.float32)
    for _ in range(n):
        cx, cy = rng.integers(0, size, 2)
        r = rng.integers(rmin, rmax + 1)
        x0, x1 = max(0, cx - r), min(size, cx + r + 1)
        y0, y1 = max(0, cy - r), min(size, cy + r + 1)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        m = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
        layer[y0:y1, x0:x1][m] = 1.0
    return layer

def make_textures(outdir, name, base_hex, tone_hexes, seed=1, size=1024,
                  rough_base=0.55, rough_var=0.25, metal_base=0.0,
                  metal_var=0.05, blotch=0.35, speckle_n=2500):
    """Procedurally paint BaseColor/Roughness/Metallic PNGs. Returns dict of paths."""
    os.makedirs(outdir, exist_ok=True)
    base = np.array(hex_srgb(base_hex), dtype=np.float32)
    n1 = _fbm(size, seed, 4, 4)
    n2 = _fbm(size, seed + 31, 3, 9)
    # blotch tint: mix base toward tone colours by low-freq noise
    img = np.ones((size, size, 3), dtype=np.float32) * base
    tones = [np.array(hex_srgb(t), dtype=np.float32) for t in tone_hexes]
    for i, tone in enumerate(tones):
        w = np.clip((n1 - (0.35 + 0.2 * i)) * 3.0, 0, 1) * blotch
        img = img * (1 - w[..., None]) + tone * w[..., None]
    # fine mottling
    mottle = (n2 - 0.5) * 0.22
    img = np.clip(img + mottle[..., None], 0, 1)
    # speckles (slightly darker)
    sp = _speckle(size, seed, speckle_n)
    img = np.clip(img - sp[..., None] * 0.10, 0, 1)
    # faint scratches: thin bright/dark lines
    rng = np.random.default_rng(seed + 99)
    for _ in range(60):
        x0, y0 = rng.integers(0, size, 2)
        ln = int(rng.integers(30, 160))
        ang = rng.random() * math.pi
        xs = np.clip((x0 + np.arange(ln) * math.cos(ang)).astype(int), 0, size - 1)
        ys = np.clip((y0 + np.arange(ln) * math.sin(ang)).astype(int), 0, size - 1)
        img[ys, xs] = np.clip(img[ys, xs] + rng.choice([-0.06, 0.05]), 0, 1)
    paths = {}
    for key, arr in (
            ('BaseColor', (img * 255).astype(np.uint8)),
            ('Roughness', np.clip((rough_base + (n1 - 0.5) * rough_var
                                   + (n2 - 0.5) * 0.12) * 255, 0, 255).astype(np.uint8)),
            ('Metallic', np.clip((metal_base + (n2 - 0.5) * metal_var) * 255, 0, 255).astype(np.uint8))):
        p = os.path.join(outdir, f'{name}_{key}.png')
        if arr.ndim == 2:
            rgba = np.stack([arr, arr, arr, np.full_like(arr, 255)], axis=-1)
        else:
            rgba = np.concatenate([arr, np.full((size, size, 1), 255, dtype=np.uint8)], axis=-1)
        im = bpy.data.images.new(f'{name}_{key}', width=size, height=size, alpha=True)
        # bpy image pixels are bottom-up; flip rows
        im.pixels = (np.flipud(rgba).astype(np.float32) / 255.0).reshape(-1).tolist()
        im.filepath_raw = p
        im.file_format = 'PNG'
        im.save()
        bpy.data.images.remove(im)
        paths[key] = p
    return paths

def make_material(name, tex, metal_scalar=None, rough_scalar=None):
    """Principled PBR material from baked texture paths (tex: dict from make_textures).
    If tex is None, plain white base (Team material) with roughness map only."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
    if tex is not None and 'BaseColor' in tex:
        im = nt.nodes.new('ShaderNodeTexImage')
        im.image = bpy.data.images.load(tex['BaseColor'])
        im.image.colorspace_settings.name = 'sRGB'
        nt.links.new(mp.outputs['Vector'], im.inputs['Vector'])
        nt.links.new(im.outputs['Color'], bsdf.inputs['Base Color'])
    else:
        bsdf.inputs['Base Color'].default_value = (1, 1, 1, 1)
    if tex is not None and 'Roughness' in tex:
        im = nt.nodes.new('ShaderNodeTexImage')
        im.image = bpy.data.images.load(tex['Roughness'])
        im.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs['Vector'], im.inputs['Vector'])
        nt.links.new(im.outputs['Color'], bsdf.inputs['Roughness'])
    elif rough_scalar is not None:
        bsdf.inputs['Roughness'].default_value = rough_scalar
    if tex is not None and 'Metallic' in tex:
        im = nt.nodes.new('ShaderNodeTexImage')
        im.image = bpy.data.images.load(tex['Metallic'])
        im.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs['Vector'], im.inputs['Vector'])
        nt.links.new(im.outputs['Color'], bsdf.inputs['Metallic'])
    elif metal_scalar is not None:
        bsdf.inputs['Metallic'].default_value = metal_scalar
    return m

def build_materials(exp_dir, asset, specs):
    """specs: name -> dict(base, tones, rough, metal, size, seed). Returns {name: mat}.
    'Team' gets plain white base + roughness map."""
    mats = {}
    for name, s in specs.items():
        tex = make_textures(exp_dir, f'{asset}_{name}', s['base'], s.get('tones', []),
                            seed=s.get('seed', 1), size=s.get('size', 1024),
                            rough_base=s.get('rough', 0.55),
                            rough_var=s.get('rough_var', 0.25),
                            metal_base=s.get('metal', 0.0),
                            metal_var=s.get('metal_var', 0.05),
                            blotch=s.get('blotch', 0.35))
        if name == 'Team':
            # white base so the game can multiply the team colour; texture only for roughness
            m = bpy.data.materials.new('Team')
            m.use_nodes = True
            nt = m.node_tree
            bsdf = nt.nodes.get('Principled BSDF')
            bsdf.inputs['Base Color'].default_value = (1, 1, 1, 1)
            bsdf.inputs['Roughness'].default_value = 0.5
            bsdf.inputs['Metallic'].default_value = 0.0
            mats[name] = m
        else:
            mats[name] = make_material(name, tex)
    return mats

# ---------------- mesh helpers ----------------
def _apply_scale(obj):
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

def assign_mat(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj

def smooth(obj):
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj

def box_uv(obj):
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
    return obj

def subsurf(obj, levels=1):
    m = obj.modifiers.new('sub', 'SUBSURF')
    m.levels = levels
    m.render_levels = levels
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=m.name)
    return obj

def bevel(obj, width=0.02, seg=2):
    m = obj.modifiers.new('bev', 'BEVEL')
    m.width = width
    m.segments = seg
    m.limit_method = 'ANGLE'
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=m.name)
    return obj

def solidify(obj, thickness=0.03):
    m = obj.modifiers.new('sol', 'SOLIDIFY')
    m.thickness = thickness
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=m.name)
    return obj

def finish(obj, mat, do_smooth=True):
    assign_mat(obj, mat)
    if do_smooth:
        smooth(obj)
    box_uv(obj)
    return obj

def cube(name, loc, dims, mat, bevel_w=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = (dims[0] / 2, dims[1] / 2, dims[2] / 2)
    _apply_scale(o)
    if bevel_w > 0:
        bevel(o, bevel_w, 2)
    return finish(o, mat)

def cyl(name, loc, radius, depth, mat, verts=32, rot=(0, 0, 0), bevel_w=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth,
                                        location=loc, rotation=rot, end_fill_type='NGON')
    o = bpy.context.active_object
    o.name = name
    if bevel_w > 0:
        bevel(o, bevel_w, 2)
    return finish(o, mat)

def cone(name, loc, r1, r2, depth, mat, verts=12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth,
                                    location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish(o, mat)

def sphere(name, loc, radius, scale, mat, seg=48, rings=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=radius, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    _apply_scale(o)
    return finish(o, mat)

def torus(name, loc, major, minor, mat, maj_seg=48, min_seg=12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
                                     major_segments=maj_seg, minor_segments=min_seg,
                                     location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish(o, mat)

def circle_disc(name, loc, radius, mat, verts=32, quat=None):
    bpy.ops.mesh.primitive_circle_add(vertices=verts, radius=radius, fill_type='NGON', location=loc)
    o = bpy.context.active_object
    o.name = name
    if quat is not None:
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = quat
    return finish(o, mat, do_smooth=False)

def mesh_from(name, verts, faces, loc, mat, do_smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    return finish(o, mat, do_smooth=do_smooth)

def lathe(name, profile, loc, mat, segs=64, subsurf_levels=0):
    """profile: list of (radius, z) bottom->top; revolves around local Z.
    Radius-0 endpoints become a single pole vertex with a fan (no degenerate quads)."""
    verts, faces = [], []
    prof = [(r, z) for (r, z) in profile]
    bot_pole = prof[0][0] <= 0.001
    top_pole = prof[-1][0] <= 0.001
    rings = prof[1:-1] if (bot_pole and top_pole) else \
        (prof[1:] if bot_pole else (prof[:-1] if top_pole else prof))
    n = len(rings)
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        for (r, z) in rings:
            verts.append((r * ca, r * sa, z))
    for i in range(segs):
        j = (i + 1) % segs
        for k in range(n - 1):
            faces.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    if bot_pole:
        c = len(verts); verts.append((0, 0, prof[0][1]))
        for i in range(segs):
            j = (i + 1) % segs
            faces.append((j * n, i * n, c))
    else:
        c = len(verts); verts.append((0, 0, prof[0][1]))
        for i in range(segs):
            j = (i + 1) % segs
            faces.append((j * n, i * n, c))
    if top_pole:
        c = len(verts); verts.append((0, 0, prof[-1][1]))
        for i in range(segs):
            j = (i + 1) % segs
            faces.append((i * n + n - 1, j * n + n - 1, c))
    else:
        c = len(verts); verts.append((0, 0, prof[-1][1]))
        for i in range(segs):
            j = (i + 1) % segs
            faces.append((i * n + n - 1, j * n + n - 1, c))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    finish(o, mat)
    if subsurf_levels:
        subsurf(o, subsurf_levels)
        smooth(o)
        box_uv(o)
    return o

def grid_mesh(name, nu, nv, func, loc, mat):
    """Parametric grid: func(u, v) -> (x, y, z) local. u,v in [0,1]."""
    verts = []
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            u = i / nu
            verts.append(func(u, v))
    faces = []
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            b = a + 1
            c = a + nu + 1
            d = c + 1
            faces.append((a, c, d, b))
    return mesh_from(name, verts, faces, loc, mat)

def orient_cone_to(obj, direction):
    d = Vector(direction).normalized()
    q = Vector((0, 0, 1)).rotation_difference(d)
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = q

def set_origin(obj, loc):
    """Move object origin to loc (world), keeping mesh in place."""
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.scene.cursor.location = loc
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    # bake the active part's rotation/scale into the mesh so the joined object
    # has identity rotation (parts must rotate about the named Unity axis)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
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
        mesh_smooth_type='FACE', path_mode='COPY')

def shift_to_ground(all_objs):
    m = measure(all_objs)
    dz = -m['min'][2]
    if abs(dz) > 1e-6:
        for o in all_objs:
            if o.parent is not None:
                o.location.z += dz
    return dz

# ---------------- preview rendering (Eevee) ----------------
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
    bpy.ops.object.light_add(type='AREA', location=(0, -5, 4))
    key = bpy.context.active_object
    key.data.energy = 800.0
    key.data.size = 4.0
    key.rotation_euler = (math.radians(65), 0, 0)

def _resize_np(arr, th, tw):
    h, w = arr.shape[0], arr.shape[1]
    ys = (np.arange(th) * h / th).astype(int)
    xs = (np.arange(tw) * w / tw).astype(int)
    return arr[ys[:, None], xs[None, :], :]

def compose_preview(panels, out_path, canvas=(1200, 800)):
    W, H = canvas
    cv = np.zeros((H, W, 4), dtype=np.float32)
    cv[:, :, 0] = 0.42
    cv[:, :, 1] = 0.47
    cv[:, :, 2] = 0.52
    cv[:, :, 3] = 1.0
    for (x, y, w, h, path) in panels:
        img = bpy.data.images.load(path)
        px = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)
        px = np.flipud(px)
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
