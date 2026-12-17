"""JellyDrift HQ rebuild shared helpers (Blender 4.2, metric, Z-up, -Y front).
Fresh code for the batch-3 HQ rebuild: PBR image textures, smooth shading,
bevel/subdiv, Eevee previews with shadow catcher. Not derived from batch3 shapes.

Rigging cleanup (2026-12-17): build scripts call rig() (origins + parenting
of moving parts) and tidy_collection() before save_blend()/export_fbx().
FBX export keeps the object hierarchy and each moving part's pivot: verified
by re-importing an exported FBX and checking parents + object locations.
Unity coords from Blender coords: Unity (x, y, z) = Blender (x, z, -y).
"""
import bpy, math, os
from mathutils import Vector

PALETTE = {
    'rubber': (0x18/255, 0x25/255, 0x3B/255, 1.0),
    'shell':  (0xF4/255, 0xF8/255, 0xE8/255, 1.0),
    'signal': (0xD1/255, 0xFF/255, 0x48/255, 1.0),
    'metal':  (0x35/255, 0x77/255, 0x84/255, 1.0),
    'gold':   (0xFF/255, 0xCE/255, 0x47/255, 1.0),
}
TEAM_ORANGE = (0xFF/255, 0x61/255, 0x29/255, 1.0)
TEAM_BLUE   = (0x24/255, 0x5A/255, 0xFF/255, 1.0)

MAT_CACHE = {}

def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = 800, 800
    sc.eevee.use_soft_shadows = True
    sc.eevee.taa_render_samples = 64
    w = bpy.data.worlds.new('World')
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.42, 0.48, 0.55, 1.0)
    bg.inputs['Strength'].default_value = 0.9
    sc.world = w
    return sc

def add_lights():
    bpy.ops.object.light_add(type='SUN', location=(3, -4, 6))
    sun = bpy.context.active_object
    sun.data.energy = 3.0
    sun.data.angle = math.radians(5)
    sun.rotation_euler = (math.radians(52), 0, math.radians(28))
    bpy.ops.object.light_add(type='AREA', location=(-3.5, 3.5, 4))
    a = bpy.context.active_object
    a.data.energy = 500
    a.data.shape = 'DISK'
    a.data.size = 3.5
    bpy.ops.object.light_add(type='AREA', location=(0, -5, 1.2))
    b = bpy.context.active_object
    b.data.energy = 180
    b.data.shape = 'DISK'
    b.data.size = 2.5

def mat_pbr(name, texdir):
    """Principled BSDF fed by base/rough/metal/normal image textures."""
    if name in MAT_CACHE:
        return MAT_CACHE[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    def tex(suffix, colorspace):
        img = bpy.data.images.load(os.path.join(texdir, '%s_%s.png' % (name, suffix)))
        img.colorspace_settings.name = colorspace
        node = nt.nodes.new('ShaderNodeTexImage')
        node.image = img
        return node
    base = tex('base', 'sRGB')
    rough = tex('rough', 'Non-Color')
    metal = tex('metal', 'Non-Color')
    norm = tex('normal', 'Non-Color')
    nmap = nt.nodes.new('ShaderNodeNormalMap')
    nmap.inputs['Strength'].default_value = 0.7
    nt.links.new(base.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(rough.outputs['Color'], bsdf.inputs['Roughness'])
    nt.links.new(metal.outputs['Color'], bsdf.inputs['Metallic'])
    nt.links.new(norm.outputs['Color'], nmap.inputs['Color'])
    nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    MAT_CACHE[name] = m
    return m

def _select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

def finish(obj, mat=None, bevel=0.0, bevel_seg=2, smooth_angle=True, uv=True):
    """Apply bevel (if any), smart UV, smooth-by-angle shading."""
    if mat is not None:
        obj.data.materials.append(mat)
    if bevel and bevel > 0:
        mod = obj.modifiers.new('Bevel', 'BEVEL')
        mod.width = bevel
        mod.segments = bevel_seg
        mod.limit_method = 'ANGLE'
        _select(obj)
        bpy.ops.object.modifier_apply(modifier=mod.name)
    if uv:
        smart_uv(obj)
    if smooth_angle:
        _select(obj)
        try:
            bpy.ops.object.shade_smooth_by_angle()
        except Exception:
            bpy.ops.object.shade_smooth()
    return obj

def smart_uv(obj):
    _select(obj)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
    bpy.ops.object.mode_set(mode='OBJECT')

def bevel_box(name, loc, dims, mat, bevel=0.02, bevel_seg=3, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, mat, bevel=bevel, bevel_seg=bevel_seg)

def cyl(name, loc, radius, depth, mat, verts=32, rot=(0, 0, 0), bevel=0.0, bevel_seg=2):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish(o, mat, bevel=bevel, bevel_seg=bevel_seg)

def cone(name, loc, r1, r2, depth, mat, verts=32, rot=(0, 0, 0), bevel=0.0, bevel_seg=2):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth,
                                    location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish(o, mat, bevel=bevel, bevel_seg=bevel_seg)

def sphere(name, loc, radius, mat, seg=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=radius, location=loc)
    o = bpy.context.active_object
    o.name = name
    return finish(o, mat)

def torus(name, loc, major, minor, mat, major_seg=48, minor_seg=12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
                                     major_segments=major_seg, minor_segments=minor_seg,
                                     location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish(o, mat)

def lathe(name, profile, steps, mat, angle=2 * math.pi):
    """Revolve a (radius, z) profile polyline around Z. Endpoints on axis close caps."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0.0, z)) for r, z in profile]
    bm.verts.ensure_lookup_table()
    for i in range(len(vs) - 1):
        bm.edges.new((vs[i], vs[i + 1]))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    mod = o.modifiers.new('Screw', 'SCREW')
    mod.axis = 'Z'
    mod.angle = angle
    mod.steps = steps
    mod.render_steps = steps
    mod.use_merge_vertices = True
    mod.merge_threshold = 0.0005
    mod.use_smooth_shade = True
    _select(o)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    # weld coincident vertices (closed-loop profiles have duplicate end verts)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.0005)
    bm.to_mesh(o.data)
    bm.free()
    return finish(o, mat)

def tube(name, points, radius, mat, res_u=48, bevel_res=3, taper=None):
    """Tube along a Bezier curve. points: list of (x,y,z). taper: list of (t, factor).
    The curve passes through every control point, so a cable laid on a surface
    must have its points ON that surface (offset by ~tube radius), not merely
    near it - see the Mast cable seating fix (2026-12-17)."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.resolution_u = res_u
    cu.bevel_depth = radius
    cu.bevel_resolution = bevel_res
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p
        bp.handle_left_type = 'AUTO'
        bp.handle_right_type = 'AUTO'
    if taper:
        tc = bpy.data.curves.new(name + '_taper', 'CURVE')
        tc.dimensions = '2D'
        tsp = tc.splines.new('POLY')
        tsp.points.add(len(taper) - 1)
        for tp, (t, f) in zip(tsp.points, taper):
            tp.co = (t, f, 0, 1)
        to = bpy.data.objects.new(name + '_taper', tc)
        bpy.context.scene.collection.objects.link(to)
        cu.taper_object = to
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    _select(o)
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.active_object
    o.name = name
    if taper:
        bpy.data.objects.remove(to, do_unlink=True)
    # cap open tube ends so the mesh is watertight
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bnd = [e for e in bm.edges if len(e.link_faces) == 1]
    if bnd:
        bmesh.ops.holes_fill(bm, edges=bnd)
    bm.to_mesh(o.data)
    bm.free()
    return finish(o, mat)

def empty(name, loc, rot=(0, 0, 0)):
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.empty_display_size = 0.12
    return o

def asset_objects():
    return [o for o in bpy.context.scene.objects if o.get('jd_asset')]

def mark_asset(obj):
    obj['jd_asset'] = True
    return obj

def tri_count(objs=None):
    total = 0
    per = {}
    dg = bpy.context.evaluated_depsgraph_get()
    for o in (objs if objs is not None else bpy.context.scene.objects):
        if o.type == 'MESH':
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            me.calc_loop_triangles()
            per[o.name] = len(me.loop_triangles)
            total += len(me.loop_triangles)
            ev.to_mesh_clear()
    return total, per

def bounds(objs=None):
    mn = [1e9, 1e9, 1e9]; mx = [-1e9, -1e9, -1e9]
    for o in (objs if objs is not None else bpy.context.scene.objects):
        if o.type != 'MESH':
            continue
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            for i in range(3):
                mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    return [mx[i] - mn[i] for i in range(3)], mn, mx

def tidy_collection(mid):
    """Move every jd_asset object into one named collection (rigging tidy-up).
    The FBX export below is selection-based, so collections do not change
    the export; they only keep the .blend readable for the rigger on PC."""
    col = bpy.data.collections.new(mid)
    bpy.context.scene.collection.children.link(col)
    for o in list(bpy.context.scene.collection.objects):
        if o.get('jd_asset'):
            col.objects.link(o)
            bpy.context.scene.collection.objects.unlink(o)
    return col

def rig_notes(text):
    """Store a short rigging handoff note as a 'RIG_NOTES' text block in the
    .blend, so the rigger on PC sees moving parts / pivots / axes without
    opening the README."""
    tb = bpy.data.texts.new('RIG_NOTES')
    tb.clear()
    tb.write(text)
    return tb

def export_fbx(path, objs):
    # Z-up -> Y-up export per spec section 3. Parenting and object origins
    # (moving-part pivots) survive this export: bake_space_transform only
    # bakes the axis conversion, the hierarchy is written as-is (verified by
    # FBX re-import 2026-12-17: parents + pivot locations intact).
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    if objs:
        bpy.context.view_layer.objects.active = objs[0]
    kwargs = dict(filepath=path, use_selection=True, object_types={'MESH', 'EMPTY'},
                  axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL',
                  use_space_transform=True, bake_space_transform=True,
                  use_triangles=True, bake_anim=False, add_leaf_bones=False,
                  path_mode='COPY', mesh_smooth_type='FACE')
    try:
        bpy.ops.export_scene.fbx(embed_textures=True, **kwargs)
    except TypeError:
        bpy.ops.export_scene.fbx(**kwargs)

def render_view(path, cam_loc, cam_target=(0, 0, 0.5), res=(800, 800)):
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

def render_all_views(base, mid):
    import os
    vdir = base + '/preview/views'
    os.makedirs(vdir, exist_ok=True)
    # ground shadow catcher (preview only, never exported)
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    gp = bpy.context.active_object
    gp.name = 'GroundPreview'
    gp.is_shadow_catcher = True
    add_lights()
    b, mn, mx = bounds(asset_objects())
    cx, cy, cz = (mn[0]+mx[0])/2, (mn[1]+mx[1])/2, (mn[2]+mx[2])/2
    size = max(b[0], b[1], b[2])
    d = size * 2.2
    render_view(vdir + '/front.png', (cx, cy - d, cz + size * 0.15), (cx, cy, cz))
    render_view(vdir + '/side.png', (cx + d, cy, cz + size * 0.15), (cx, cy, cz))
    render_view(vdir + '/back34.png', (cx + d*0.7, cy + d*0.7, cz + d*0.45), (cx, cy, cz))
    render_view(vdir + '/thumb.png', (cx, cy - d, cz + size * 0.15), (cx, cy, cz), res=(96, 64))
    bpy.data.objects.remove(gp, do_unlink=True)

def save_blend(path):
    bpy.ops.wm.save_as_mainfile(filepath=path)
