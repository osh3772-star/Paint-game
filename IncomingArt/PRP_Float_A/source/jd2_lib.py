"""JellyDrift C-group v2/v3 shared build helpers (Blender 4.2, metric, Z-up, -Y front).
v3: rigging pivots (set_pivot, applied after apply_all) + collection
organisation. FBX export keeps v2 behaviour (bake_space_transform=True):
pivots live in the .blend + README, not in the FBX — bake=False was tried
and rejected (it writes a -90 deg X rotation on every node and breaks the
Signal Empty's Unity +Z forward mapping).
PBR path: textures are pre-generated PNGs (jd2_tex.py) in export/textures/;
relative to the .blend (//../export/...), so the FBX exporter writes them as
textures/<file>.png relative to the FBX.
Depends on project helper /home/hatch/jellydrift/scripts/jelly.py.
"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector

sys.path.insert(0, '/home/hatch/jellydrift/scripts')
import jelly as J  # noqa: E402

PAL = J.PALETTE
BASE = '/home/hatch/jellydrift/IncomingArt'

# ---------------------------------------------------------------- geometry
def lathe(name, profile, segments, mat, cap_bottom=True, cap_top=True):
    """Lathe from (z, r) profile, bottom -> top. Smooth shaded, outward normals."""
    bm = bmesh.new()
    rings = []
    for (z, r) in profile:
        rv = []
        for i in range(segments):
            a = 2.0 * math.pi * i / segments
            rv.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(rv)
    bm.verts.ensure_lookup_table()
    for k in range(len(profile) - 1):
        for i in range(segments):
            j = (i + 1) % segments
            bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    if cap_bottom and profile[0][1] > 0.001:
        c = bm.verts.new((0.0, 0.0, profile[0][0]))
        for i in range(segments):
            j = (i + 1) % segments
            bm.faces.new((c, rings[0][j], rings[0][i]))
    if cap_top and profile[-1][1] > 0.001:
        c = bm.verts.new((0.0, 0.0, profile[-1][0]))
        for i in range(segments):
            j = (i + 1) % segments
            bm.faces.new((c, rings[-1][i], rings[-1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    if mat is not None:
        me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return obj

def smooth(obj):
    for p in obj.data.polygons:
        p.use_smooth = True

def bevel(obj, width, segments=2, angle_deg=30.0):
    mod = obj.modifiers.new('Bevel', 'BEVEL')
    mod.width = width
    mod.segments = segments
    mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(angle_deg)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj

def apply_all(obj):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.select_set(False)

def tube_curve(name, points, radius, mat, res=12, bev_seg=6):
    """Tube along a 3D polyline (Bezier, bevel depth = radius). Points in world."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.resolution_u = res
    cu.bevel_depth = radius
    cu.bevel_resolution = bev_seg
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(points) - 1)
    for bp, co in zip(sp.bezier_points, points):
        bp.co = co
        bp.handle_left_type = 'AUTO'; bp.handle_right_type = 'AUTO'
    obj = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target='MESH')
    obj = bpy.context.active_object
    obj.select_set(False)
    if mat is not None:
        obj.data.materials.append(mat)
    smooth(obj)
    return obj

def displace(obj, fn):
    """Move every vertex: fn(Vector co) -> Vector new co (object space)."""
    me = obj.data
    for v in me.vertices:
        v.co = fn(v.co)
    me.update()

def noise3(x, y, z, seed=0.0):
    return (math.sin(x * 2.1 + seed) * math.sin(y * 2.7 + seed * 1.3)
            * math.sin(z * 1.9 + seed * 0.7)
            + 0.5 * math.sin(x * 4.3 + y * 3.1 + seed)
            + 0.3 * math.sin(y * 5.1 + z * 3.7 + seed * 2.0))

# ---------------------------------------------------------------- UVs (tileable, world scale)
def _ensure_uv(obj):
    me = obj.data
    if 'UVMap' not in me.uv_layers:
        me.uv_layers.new(name='UVMap')
    return me.uv_layers['UVMap']

def cyl_uv(obj, tile=0.5):
    """U wraps the Z axis (integer tile count -> seamless), V = height/tile.
    Cap faces (normal ~ +-Z) fall back to planar X/Y."""
    me = obj.data
    uv = _ensure_uv(obj)
    rs = [math.hypot(v.co.x, v.co.y) for v in me.vertices]
    r_avg = sum(rs) / max(1, len(rs)) or 0.4
    n_t = max(2, round(2 * math.pi * r_avg / tile))
    for poly in me.polygons:
        n = poly.normal
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if abs(n.z) > 0.7:
                u, v = co.x / tile, co.y / tile
            else:
                u = math.atan2(co.y, co.x) / (2 * math.pi) * n_t
                v = co.z / tile
            uv.data[li].uv = (u, v)

def box_uv(obj, tile=0.5):
    me = obj.data
    uv = _ensure_uv(obj)
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if ax == 0:
                u, v = co.y / tile, co.z / tile
            elif ax == 1:
                u, v = co.x / tile, co.z / tile
            else:
                u, v = co.x / tile, co.y / tile
            uv.data[li].uv = (u, v)

# ---------------------------------------------------------------- PBR materials
def load_img(texdir, name, colorspace):
    path = os.path.join(texdir, name)
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
    return img

def make_material(name, texdir, emission=None, emission_strength=0.0):
    """Principled BSDF wired to baked PNG set <name>_{alb,rgh,met,nrm}.png.
    Image filepath is stored relative to the .blend (//../export/textures/...)
    so FBX export writes textures/<file>.png next to the FBX."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    texdir_blend = texdir.replace(BASE, '..')  # /home/hatch/jellydrift/IncomingArt/<ID>/export/textures -> ../export/textures
    # NOTE: texdir is <asset>/export/textures; blend lives in <asset>/source/
    rel = os.path.join('//..', 'export', 'textures')
    nodes = {}
    for suffix, cs, out in (('alb', 'sRGB', 'Color'), ('rgh', 'Non-Color', 'Color'),
                            ('met', 'Non-Color', 'Color'), ('nrm', 'Non-Color', 'Color')):
        img = bpy.data.images.load(os.path.join(texdir, '%s_%s.png' % (name, suffix)),
                                   check_existing=True)
        img.colorspace_settings.name = cs
        img.filepath = os.path.join(rel, '%s_%s.png' % (name, suffix))
        img.filepath_raw = img.filepath
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = img
        t.label = '%s_%s' % (name, suffix)
        nodes[suffix] = t
    uv = nt.nodes.new('ShaderNodeUVMap')
    uv.uv_map = 'UVMap'
    for t in nodes.values():
        nt.links.new(uv.outputs['UV'], t.inputs['Vector'])
    nt.links.new(nodes['alb'].outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(nodes['rgh'].outputs['Color'], bsdf.inputs['Roughness'])
    nt.links.new(nodes['met'].outputs['Color'], bsdf.inputs['Metallic'])
    nmap = nt.nodes.new('ShaderNodeNormalMap')
    nmap.inputs['Strength'].default_value = 1.0
    nt.links.new(nodes['nrm'].outputs['Color'], nmap.inputs['Color'])
    nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    if emission is not None:
        bsdf.inputs['Emission Color'].default_value = tuple(emission)[:3] + (1.0,)
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    return mat

# ---------------------------------------------------------------- finish / export
def set_pivot(obj, pivot):
    """Rigging pivot: move the object's origin to `pivot` (world coords, which
    equal object space after apply_all baked the transform into the mesh).
    Mesh vertices shift by -pivot, object location becomes pivot, rotation and
    scale stay identity. World-space geometry is unchanged; only the origin
    moves, so rotating the object in Blender rotates it about `pivot`.
    NOTE: the FBX export bakes object transforms into the mesh (as in v2),
    so these pivots live in the .blend + README, NOT in the FBX — baking is
    what keeps the Signal Empty at Lcl Rotation 0 (Unity +Z forward), the
    axis mapping verified by binary-FBX parse in v1. Do NOT switch the
    export to bake_space_transform=False: it writes a -90 deg X rotation on
    every node and turns the Signal's local +Z from forward into up."""
    p = Vector(pivot)
    me = obj.data
    for v in me.vertices:
        v.co = v.co - p
    me.update()
    obj.location = p
    return obj

def _organize(groups):
    """Link objects into named collections (Static / Rig_Movable / Sockets)
    for a tidy .blend. Collections are not exported as FBX nodes; the FBX
    still contains exactly the mesh + empty objects (verified by re-import)."""
    scene = bpy.context.scene
    for cname, names in (groups or {}).items():
        if not names:
            continue
        coll = bpy.data.collections.get(cname)
        if coll is None:
            coll = bpy.data.collections.new(cname)
        if coll.name not in scene.collection.children:
            scene.collection.children.link(coll)
        for n in names:
            o = bpy.data.objects.get(n)
            if o is None:
                print('WARN organize: missing object', n)
                continue
            if o.name not in coll.objects:
                coll.objects.link(o)
            for c in list(o.users_collection):
                if c is not coll:
                    c.objects.unlink(o)

def _export_fbx(path, bake):
    """Same settings as jelly.export_fbx, except bake_space_transform is
    caller-controlled. bake=True (v2 behaviour, the default) bakes object
    transforms into the mesh vertices: FBX nodes come out identity, which is
    what keeps the Signal Empty at Lcl Rotation 0 (Unity +Z forward).
    bake=False was tried in v3 and REJECTED: it stores a -90 deg X rotation
    on every node and turns the Signal's local +Z from forward into up."""
    J.select_all_mesh_empty()
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={'MESH', 'EMPTY'},
        axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL',
        use_space_transform=True, bake_space_transform=bake,
        use_triangles=True, bake_anim=False, add_leaf_bones=False,
        colors_type='LINEAR', mesh_smooth_type='FACE')

def triangulate(obj):
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    me.update()
    me.calc_loop_triangles()
    return len(me.loop_triangles)

def finish_and_export(asset_id, meshes, target_dims, tri_goal, extra=(),
                      pivots=None, groups=None, bake_transform=True):
    """Apply transforms, UV already set by builders, triangulate, measure,
    set rigging pivots, organise collections, save .blend, export FBX.
    Returns report dict. Pivots are applied AFTER apply_all/triangulate so
    the baked world geometry is untouched. bake_transform=True (default, v2
    behaviour) bakes the pivot locations into the FBX mesh vertices, so the
    pivots themselves live in the .blend + README — see set_pivot NOTE."""
    for o in meshes:
        apply_all(o)
    # PBR path: no vertex colours — strip the Paint attribute the jelly
    # primitive helpers add, so the FBX carries only textures.
    for o in meshes:
        me = o.data
        while me.color_attributes:
            me.color_attributes.remove(me.color_attributes[0])
    total = 0
    for o in meshes:
        total += triangulate(o)
    for name, piv in (pivots or {}).items():
        o = bpy.data.objects.get(name)
        if o is None:
            print('WARN pivot: missing object', name)
            continue
        set_pivot(o, piv)
    _organize(groups)
    # set_pivot / _organize change locations without a depsgraph update, so
    # matrix_world is stale until this call — bounds must be measured after it.
    bpy.context.view_layer.update()
    dims, mn, mx = J.bounds()
    print('TRIS', total, 'goal~', tri_goal)
    print('BOUNDS dims', [round(d, 4) for d in dims],
          'min', [round(v, 4) for v in mn], 'max', [round(v, 4) for v in mx])
    ok = all(target_dims[i] * 0.95 <= dims[i] <= target_dims[i] * 1.05 for i in range(3))
    print('DIMS_OK', ok)
    base = '%s/%s' % (BASE, asset_id)
    for sub in ('source', 'export', 'export/textures', 'preview'):
        os.makedirs('%s/%s' % (base, sub), exist_ok=True)
    blend_path = '%s/source/%s.blend' % (base, asset_id)
    fbx_path = '%s/export/%s.fbx' % (base, asset_id)
    J.save_blend(blend_path)
    _export_fbx(fbx_path, bake_transform)
    print('SAVED', blend_path, os.path.getsize(blend_path))
    print('EXPORTED', fbx_path, os.path.getsize(fbx_path))
    rep = {'id': asset_id, 'tris': total, 'dims': [round(d, 4) for d in dims],
           'min': [round(v, 4) for v in mn], 'max': [round(v, 4) for v in mx],
           'dims_ok': ok, 'meshes': len(meshes), 'blend': blend_path, 'fbx': fbx_path}
    rep.update(extra)
    print('REPORT ' + json.dumps(rep))
    return rep
