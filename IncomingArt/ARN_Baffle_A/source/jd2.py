# JellyDrift v2 shared helpers — full redesign pass (PBR textures, smooth/lofted forms)
# Blender 4.2.16 LTS, metric, Z-up, -Y front. No vertex-color-only rule: PBR image textures.
import bpy, math, os, json
from mathutils import Vector

ROOT = '/home/hatch/jellydrift/IncomingArt'

PALETTE = {
    'rubber': (0x18/255, 0x25/255, 0x3B/255, 1.0),
    'shell':  (0xF4/255, 0xF8/255, 0xE8/255, 1.0),
    'signal': (0xD1/255, 0xFF/255, 0x48/255, 1.0),
    'metal':  (0x35/255, 0x77/255, 0x84/255, 1.0),
    'gold':   (0xFF/255, 0xCE/255, 0x47/255, 1.0),
    'orange': (0xFF/255, 0x61/255, 0x29/255, 1.0),
    'blue':   (0x24/255, 0x5A/255, 0xFF/255, 1.0),
}

def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.eevee.use_soft_shadows = True
    w = bpy.data.worlds.new('World')
    w.color = (0.55, 0.62, 0.70)
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    if bg:
        bg.inputs['Color'].default_value = (0.55, 0.62, 0.70, 1.0)
        bg.inputs['Strength'].default_value = 0.9
    sc.world = w
    return sc

# ---------------- materials (PBR image textures) ----------------
_MAT_CACHE = {}

def pbr_material(mid, texname, metallic, label=None, emission=None, emission_strength=0.0):
    """texname: textures/<texname>_base.png + _rough.png in the ID folder."""
    key = (mid, texname, metallic, emission)
    if key in _MAT_CACHE:
        return _MAT_CACHE[key]
    name = label or texname
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Metallic'].default_value = metallic
    tdir = os.path.join(ROOT, mid, 'textures')
    base_p = os.path.join(tdir, texname + '_base.png')
    rough_p = os.path.join(tdir, texname + '_rough.png')
    if os.path.exists(base_p):
        img = bpy.data.images.load(base_p)
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = img
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    if os.path.exists(rough_p):
        img = bpy.data.images.load(rough_p)
        img.colorspace_settings.name = 'Non-Color'
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = img
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Roughness'])
    if emission is not None:
        bsdf.inputs['Emission Color'].default_value = (*emission, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    _MAT_CACHE[key] = m
    return m

def plain_material(name, rgb, metallic, rough, emission=None, estr=0.0):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*rgb, 1.0)
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = rough
    if emission is not None:
        bsdf.inputs['Emission Color'].default_value = (*emission, 1.0)
        bsdf.inputs['Emission Strength'].default_value = estr
    return m

def materials_for(mid):
    """Standard PBR set for one ID. Returns dict of materials."""
    T = os.path.join(ROOT, mid, 'textures')
    def has(n):
        return os.path.exists(os.path.join(T, n + '_base.png'))
    m = {}
    if has('shell'):      m['Shell']  = pbr_material(mid, 'shell', 0.15, 'PaintShell')
    if has('teal'):       m['Teal']   = pbr_material(mid, 'teal', 0.55, 'PaintTeal')
    if has('rubber'):     m['Rubber'] = pbr_material(mid, 'rubber', 0.05, 'RubberDark')
    if has('signal'):     m['Signal'] = pbr_material(mid, 'signal', 0.10, 'SignalLime')
    if has('gold'):       m['Gold']   = pbr_material(mid, 'gold', 0.60, 'GoldTrim')
    if has('glass_teal'): m['Glass']  = pbr_material(mid, 'glass_teal', 0.15, 'GlassTeal')
    if has('glass_lit'):  m['GlassLit'] = pbr_material(mid, 'glass_lit', 0.10, 'GlassLit',
                                                       emission=(1.0, 0.80, 0.25), emission_strength=0.9)
    if has('team_orange'): m['TeamO'] = pbr_material(mid, 'team_orange', 0.10, 'TeamOrange')
    if has('team_blue'):  m['TeamB'] = pbr_material(mid, 'team_blue', 0.10, 'TeamBlue')
    if has('steel'):      m['Steel']  = pbr_material(mid, 'steel', 0.85, 'SteelDark')
    if has('concrete'):   m['Concrete'] = pbr_material(mid, 'concrete', 0.0, 'ConcreteBase')
    if has('leaf'):       m['Leaf']   = pbr_material(mid, 'leaf', 0.0, 'LeafGreen')
    if has('soil'):       m['Soil']   = pbr_material(mid, 'soil', 0.0, 'SoilDark')
    if has('baffle'):     m['Baffle'] = pbr_material(mid, 'baffle', 0.05, 'BaffleFace')
    if has('lamp'):
        m['Lamp'] = pbr_material(mid, 'lamp', 0.0, 'LampWhite',
                                 emission=(1.0, 0.97, 0.82), emission_strength=2.5)
    else:
        m['Lamp'] = plain_material('LampWhite', (1.0, 0.98, 0.90), 0.0, 0.25,
                                   emission=(1.0, 0.97, 0.82), estr=2.5)
    if has('darkglass'):
        m['DarkGlass'] = pbr_material(mid, 'darkglass', 0.4, 'DarkGlass')
    else:
        m['DarkGlass'] = plain_material('DarkGlass', (0.05, 0.09, 0.12), 0.4, 0.12)
    return m

# ---------------- object helpers ----------------
def _finish(obj, mat, bevel=0.0, smooth=False, bevel_seg=2):
    if mat is not None:
        obj.data.materials.append(mat)
    if bevel and bevel > 0:
        mod = obj.modifiers.new('Bevel', 'BEVEL')
        mod.width = bevel
        mod.segments = bevel_seg
        mod.limit_method = 'ANGLE'
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj

def box(name, loc, dims, mat, bevel=0.0, rot=(0, 0, 0), bevel_seg=2):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _finish(o, mat, bevel, bevel_seg=bevel_seg)

def cyl(name, loc, radius, depth, mat, verts=24, bevel=0.0, rot=(0, 0, 0), smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return _finish(o, mat, bevel, smooth=smooth)

def cone(name, loc, r1, r2, depth, mat, verts=24, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth,
                                    location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return _finish(o, mat, 0.0, smooth=True)

def sphere(name, loc, radius, mat, seg=24, rings=16, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=radius, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _finish(o, mat, 0.0, smooth=True)

def torus(name, loc, major, minor, mat, major_seg=32, minor_seg=12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
                                     major_segments=major_seg, minor_segments=minor_seg,
                                     location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return _finish(o, mat, 0.0, smooth=True)

def superellipse_pts(a, b, n, cz=0.0, count=28):
    """Rounded-rectangle profile points (x, z), n>2 boxier, n=2 ellipse."""
    pts = []
    for k in range(count):
        t = 2 * math.pi * k / count
        c, s = math.cos(t), math.sin(t)
        x = a * math.copysign(abs(c) ** (2.0 / n), c)
        z = cz + b * math.copysign(abs(s) ** (2.0 / n), s)
        pts.append((x, z))
    return pts

def loft(name, stations, mat, closed=True, caps=True, smooth=True):
    """stations: list of lists of (x, y, z) ring points (same count each). Builds a lofted mesh."""
    n = len(stations[0])
    verts = []
    for ring in stations:
        verts.extend(ring)
    faces = []
    for si in range(len(stations) - 1):
        b0, b1 = si * n, (si + 1) * n
        for k in range(n):
            k2 = (k + 1) % n if closed else k + 1
            if not closed and k == n - 1:
                break
            faces.append((b0 + k, b1 + k, b1 + k2, b0 + k2))
    if caps and closed:
        # front cap (fan around centroid of first ring)
        c0 = [sum(p[i] for p in stations[0]) / n for i in range(3)]
        ci = len(verts); verts.append(tuple(c0))
        for k in range(n):
            faces.append((ci, (k + 1) % n, k))
        c1 = [sum(p[i] for p in stations[-1]) / n for i in range(3)]
        cj = len(verts); verts.append(tuple(c1))
        base = (len(stations) - 1) * n
        for k in range(n):
            faces.append((cj, base + k, base + (k + 1) % n))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    # cap faces flat, side faces smooth
    n_side = (len(stations) - 1) * (n if closed else n - 1)
    for i, p in enumerate(me.polygons):
        p.use_smooth = smooth and i < n_side
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    return _finish(o, mat, 0.0, smooth=False)

def tube(name, points, radius, mat, bevel_seg=8, res=2):
    """Polyline/bezigon tube via curve bevel; points = list of (x,y,z). Returns mesh object."""
    cu = bpy.data.curves.new(name + '_curve', 'CURVE')
    cu.dimensions = '3D'
    cu.resolution_u = res
    cu.bevel_depth = radius
    cu.bevel_resolution = bevel_seg
    sp = cu.splines.new('POLY')
    sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (co[0], co[1], co[2], 1.0)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.active_object
    o.name = name
    # cap the two open ends so the tube is a closed manifold solid (bmesh, no mode switches)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bedges = [e for e in bm.edges if len(e.link_faces) == 1]
    if bedges:
        bmesh.ops.holes_fill(bm, edges=bedges)
    bm.to_mesh(o.data)
    bm.free()
    return _finish(o, mat, 0.0, smooth=True)

def pivot_to(obj, new_origin):
    """Move an object's origin to new_origin (world coords) without moving its geometry.
    Use for rigging pivots: hinge lines (doors), spin centres (wheels/fans/reels).
    Call before apply_all_transforms(); rotation applied later spins about this origin."""
    mw = obj.matrix_world.copy()
    new_loc = Vector(new_origin)
    off = new_loc - mw.translation
    rinv = mw.to_3x3().inverted()
    for v in obj.data.vertices:
        v.co -= rinv @ off
    obj.location = new_loc

def join_objs(name, objs):
    """Join several mesh objects into one (all material slots kept).
    Origin = objs[0]'s origin — pass the part whose origin is the pivot as objs[0].
    Applies each part's modifiers FIRST: Blender's join merges modifier stacks, so
    joining bevelled parts would double-bevel thin pieces (e.g. 0.03 m door glass)
    into zero-area triangles. Applying per-part keeps the evaluated geometry identical
    to the pre-join state."""
    for obj in objs:
        bpy.context.view_layer.objects.active = obj
        for m in list(obj.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=m.name)
            except RuntimeError:
                pass
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    return o
    """Extrude a 2D (x,y) polygon along Z from z0 to z0+depth. poly2d CCW."""
    n = len(poly2d)
    verts = [(x, y, z0) for x, y in poly2d] + [(x, y, z0 + depth) for x, y in poly2d]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for k in range(n):
        k2 = (k + 1) % n
        faces.append((k, k2, n + k2, n + k))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    return _finish(o, mat, bevel)

# ---------------- scene finalize / measure / export ----------------
def apply_all_transforms():
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH':
            continue
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        o.select_set(False)

def uv_all():
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH':
            continue
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        try:
            bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.02)
        except Exception as e:
            print('UV WARN', o.name, e)
        bpy.ops.object.mode_set(mode='OBJECT')
        o.select_set(False)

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

def select_all_mesh():
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.context.scene.objects:
        if o.type in ('MESH', 'EMPTY'):
            o.select_set(True)
    bpy.context.view_layer.objects.active = None

def export_fbx(path):
    select_all_mesh()
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={'MESH', 'EMPTY'},
        axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL',
        use_space_transform=True, bake_space_transform=True,
        use_triangles=True, bake_anim=False, add_leaf_bones=False,
        path_mode='AUTO', mesh_smooth_type='FACE')

def decimate_all(ratio, min_tris=16):
    """Collapse-decimate, but never crush a mesh below min_tris base triangles:
    small parts (boxes, wipers, seams) decimated to 1-2 triangles become open
    single-triangle slivers with boundary edges. Objects at or below the floor
    are left untouched.
    - o['no_decimate']: skipped entirely (Windshield solidify shell — even a 0.70
      collapse opens its rim: 24 -> 16 tris, 18 nonmanifold edges).
    - o['gentle_decimate']: ONE gentle 0.70 collapse pass, then skipped (door
      leaves, DoorMain, PersonDoor — a single 0.70 pass stays manifold, verified;
      the aggressive 0.32 first pass is what opened them).
    NOTE: bake_all() runs after this and removes modifiers, so a SOLIDIFY-modifier
    check here would never fire; the flags are set at build time instead."""
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            if o.get('no_decimate'):
                continue
            if o.get('gentle_decimate'):
                if o.get('gentle_done'):
                    continue
                me = o.data
                me.calc_loop_triangles()
                n = len(me.loop_triangles)
                if n > min_tris:
                    mod = o.modifiers.new('Decimate', 'DECIMATE')
                    mod.ratio = max(0.70, min_tris / n)
                    mod.use_collapse_triangulate = True
                    bpy.context.view_layer.objects.active = o
                    bpy.ops.object.modifier_apply(modifier=mod.name)
                o['gentle_done'] = True
                continue
            me = o.data
            me.calc_loop_triangles()
            n = len(me.loop_triangles)
            if n <= min_tris:
                continue
            r = max(ratio, min_tris / n)
            mod = o.modifiers.new('Decimate', 'DECIMATE')
            mod.ratio = r
            mod.use_collapse_triangulate = True
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier=mod.name)

def bake_all():
    """Replace each mesh's data with its evaluated (modifier-applied) mesh and clear modifiers.
    Without this, decimate/bevel effects live only in evaluation and clean_all() would
    operate on the wrong (pre-modifier) mesh.
    The depsgraph is re-fetched for EVERY object: replacing one object's mesh and
    clearing its modifiers invalidates the graph.
    Uses evaluated_get().to_mesh() (copied) instead of meshes.new_from_object():
    new_from_object() silently returned the UNEVALUATED base mesh for the Windshield
    (Solidify shell 100 tris collapsed back to the 24-tri open loft, 26 boundary
    edges), while evaluated_get().to_mesh() returns the correct 100-tri shell."""
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH':
            continue
        dg = bpy.context.evaluated_depsgraph_get()
        ev = o.evaluated_get(dg)
        tmp = ev.to_mesh()
        me = tmp.copy()
        ev.to_mesh_clear()
        old = o.data
        o.data = me
        o.modifiers.clear()
        bpy.data.meshes.remove(old)

def clean_all():
    """Remove degenerate (zero-area) faces and loose geometry left by decimation."""
    import bmesh
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH':
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.0001)
        loose = [v for v in bm.verts if not v.link_faces]
        loose += [e for e in bm.edges if not e.link_faces]
        if loose:
            bmesh.ops.delete(bm, geom=loose, context='VERTS')
        bm.to_mesh(o.data)
        bm.free()

def snap_ground():
    """Shift everything so the lowest point touches z=0 (decimation can lift it)."""
    _, mn, _ = bounds()
    dz = -mn[2]
    if abs(dz) > 1e-9:
        for o in bpy.context.scene.objects:
            if o.type == 'MESH':
                o.location.z += dz

def add_lights():
    bpy.ops.object.light_add(type='SUN', location=(4, -5, 8))
    sun = bpy.context.active_object
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    bpy.ops.object.light_add(type='AREA', location=(-4, 4, 5))
    a = bpy.context.active_object
    a.data.energy = 400
    a.data.shape = 'DISK'
    a.data.size = 4
    bpy.ops.object.light_add(type='AREA', location=(0, -6, 2))
    b = bpy.context.active_object
    b.data.energy = 200
    b.data.shape = 'DISK'
    b.data.size = 3

def render_view(path, cam_loc, cam_target=(0, 0, 0.5), res=(1200, 800)):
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

def render_views(mid, base):
    vdir = base + '/preview/views'
    os.makedirs(vdir, exist_ok=True)
    b, mn, mx = bounds()
    cx, cy, cz = (mn[0]+mx[0])/2, (mn[1]+mx[1])/2, (mn[2]+mx[2])/2
    size = max(b[0], b[1], b[2])
    d = size * 2.0
    render_view(vdir + '/front.png', (cx, cy - d, cz), (cx, cy, cz))
    render_view(vdir + '/side.png', (cx + d, cy, cz), (cx, cy, cz))
    render_view(vdir + '/back34.png', (cx + d*0.7, cy + d*0.7, cz + d*0.5), (cx, cy, cz))
    render_view(vdir + '/thumb.png', (cx, cy - d, cz), (cx, cy, cz), res=(96, 64))
    # main preview = back34 at full res
    render_view(base + '/preview/' + mid + '.png', (cx + d*0.7, cy + d*0.7, cz + d*0.5), (cx, cy, cz))

def unity_pos(bloc):
    x, y, z = bloc
    return (round(x, 3), round(z, 3), round(-y, 3))

def organise_collections(moving):
    """Sort meshes into COL_Geo (static) / COL_Parts (moving, rigging pivots).
    moving: dict {object_name: 'pivot/axis note'}. Also writes a RIG_NOTES text
    block into the .blend so Astra can see pivots without opening the scripts."""
    moving = moving or {}
    col_geo = bpy.data.collections.new('COL_Geo')
    bpy.context.scene.collection.children.link(col_geo)
    col_parts = None
    if moving:
        col_parts = bpy.data.collections.new('COL_Parts')
        bpy.context.scene.collection.children.link(col_parts)
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH':
            continue
        dest = col_parts if (col_parts is not None and o.name in moving) else col_geo
        if o.name in bpy.context.scene.collection.objects:
            bpy.context.scene.collection.objects.unlink(o)
        dest.objects.link(o)
    lines = ['RIG NOTES',
             '좌표: Blender Z-up, 정면 -Y. Unity Y-up, 정면 +Z.',
             '축 변환: Blender X -> Unity X, Blender Y -> Unity -Z, Blender Z -> Unity Y.',
             '원점 = 피벗. 회전부는 원점을 축 위에 둠. COL_Parts = 움직이는 부품, COL_Geo = 고정.',
             '']
    if moving:
        for name in sorted(moving):
            o = bpy.data.objects.get(name)
            org = tuple(round(v, 3) for v in o.location) if o is not None else None
            lines.append('- %s | origin %s | %s' % (name, org, moving[name]))
    else:
        lines.append('움직이는 부품 없음 (전부 COL_Geo).')
    txt = bpy.data.texts.new('RIG_NOTES')
    txt.write('\n'.join(lines))
    return moving

def deliver(mid, dims, target, build, lod=False, notes='', hq='', textures=None, before=None, moving=None):
    new_scene()
    mats = materials_for(mid)
    mv = build(mats)
    if mv is None:
        mv = moving
    moving = mv
    apply_all_transforms()
    moving = organise_collections(moving)
    uv_all()
    tris = tri_count()
    b, mn, mx = bounds()
    base = ROOT + '/' + mid
    for sub in ('source', 'export', 'preview', 'textures'):
        os.makedirs(base + '/' + sub, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=base + '/source/' + mid + '.blend')
    export_fbx(base + '/export/' + mid + '.fbx')
    add_lights()
    try:
        render_views(mid, base)
        engine = 'EEVEE'
    except Exception as e:
        print('EEVEE FAILED, fallback Cycles:', e)
        sc = bpy.context.scene
        sc.render.engine = 'CYCLES'
        sc.cycles.samples = 48
        sc.cycles.device = 'CPU'
        render_views(mid, base)
        engine = 'CYCLES'
    tris1 = None
    if lod:
        # BAKE FIRST, then decimate. _finish() leaves Bevel modifiers live in the
        # stack; decimating first appends Decimate AFTER Bevel, and applying a
        # non-first modifier bakes the whole stack below it into the mesh while
        # LEAVING those modifiers in place — the Bevel then applies a second
        # time on the decimated mesh (evaluated 11,290 vs base 4,378 on Hangar).
        # Baking first leaves a clean modifier-free base for collapse decimation.
        bake_all()
        clean_all()
        decimate_all(0.25)
        tris1 = tri_count()
        # Loop extra 0.70 passes until LOD1 <= 40% of LOD0 (the 16-tri floor and
        # gentle-decimate parts cap what one pass can remove). Stops when the
        # count stops falling (floor reached) or after 4 extra passes.
        passes = 0
        while tris1 > tris * 0.40 and passes < 4:
            prev = tris1
            decimate_all(0.70)
            tris1 = tri_count()
            passes += 1
            if tris1 >= prev:
                break
        clean_all()
        snap_ground()
        tris1 = tri_count()
        export_fbx(base + '/export/' + mid + '_LOD1.fbx')
    meshes = [o.name for o in bpy.context.scene.objects if o.type == 'MESH']
    dupes = len(meshes) != len(set(meshes))
    with open(base + '/README.md', 'w') as f:
        f.write('# %s\n\n' % mid)
        f.write('- 제작 도구: Blender 4.2.16 LTS (헤드리스, bpy 스크립트) — 전면 재설계 v2 (2026-12-17)\n')
        f.write('- 소스: 외부 에셋 없음. 전부 새로 모델링한 오리지널. 기존 게임 캐릭터/마크/무기/지도 및 추출 파일 미사용.\n')
        f.write('- 지정 치수(W x D x H): %.2f x %.2f x %.2f m\n' % dims)
        f.write('- 실측 치수(W x D x H): %.3f x %.3f x %.3f m\n' % (b[0], b[1], b[2]))
        f.write('- 삼각형 LOD0: %d (목표 약 %d), LOD1: %s\n' % (tris, target, str(tris1) if tris1 is not None else '없음'))
        if before:
            f.write('- 삼각형 v1: LOD0 %d, LOD1 %s (박스·원통 위주 — 전면 재설계로 교체, 원본은 source/backup_v1/ 보존)\n'
                  % (before[0], str(before[1]) if before[1] is not None else '없음'))
        f.write('- 메시 수: %d\n' % len(meshes))
        if moving:
            f.write('- 움직이는 부품(COL_Parts, 원점=피벗): %s\n' % ', '.join(
                '%s [%s]' % (k, moving[k]) for k in sorted(moving)))
        else:
            f.write('- 움직이는 부품: 없음 (전부 COL_Geo)\n')
        f.write('- 컬렉션: COL_Geo(고정)%s. 리깅 노트는 .blend 내 RIG_NOTES 텍스트 참조.\n' % (
            ' / COL_Parts(움직이는 부품)' if moving else ''))
        f.write('- 재질(PBR, Principled BSDF + 이미지 텍스처): %s\n' % ', '.join(sorted(set(
            [mm.name for o in bpy.context.scene.objects if o.type == 'MESH' for mm in o.data.materials]))))
        f.write('- 텍스처(textures/): %s\n' % (', '.join(textures) if textures else '없음'))
        f.write('- 소켓 (Unity 기준 위치 x, y, z): 없음\n')
        f.write('- 가동 각도/간섭 주의: %s\n' % notes)
        f.write('- 고퀄 재설계(v2): %s\n' % hq)
        f.write('- 미리보기: Eevee(%s) 조명·그림자, 1200x800 정면/측면/뒤 3/4 + 96px 축소\n' % engine)
        f.write('- 원점: 접지면 중앙 (지시서 §3 기준)\n')
    print('DELIVER', mid, 'tris', tris, 'lod1', tris1, 'bounds', [round(v, 3) for v in b],
          'meshes', len(meshes), 'dupes', dupes, 'engine', engine)
    return {'id': mid, 'dims_spec': dims, 'dims_meas': [round(v, 3) for v in b],
            'tris0': tris, 'tris1': tris1, 'target': target, 'meshes': len(meshes),
            'engine': engine}
