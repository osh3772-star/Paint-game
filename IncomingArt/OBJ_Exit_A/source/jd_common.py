"""JellyDrift shared build helpers (Blender 4.2, bpy).
Self-contained: copy into each asset source folder next to its make_*.py.
Rules enforced here:
- metric units, scale 1, Z up, -Y front (Blender) / Unity Y up +Z front via FBX export
- vertex colors only: attribute "Paint", BYTE_COLOR, POINT, alpha 1
- materials: Enamel (fixed vertex color) and Team (white vertex color) only,
  plain Principled BSDF, white base, no extra nodes
- meshes rebuilt from triangles with unique verts per corner (flat shading,
  per-face colors), valid UV0 (planar projection), no modifiers left over
"""
import bpy
import bmesh
import math
from mathutils import Vector

# ---- palette (sRGB hex) ----
C_RUBBER = (0x18/255, 0x25/255, 0x3B/255)   # #18253B dark rubber/gap
C_SHELL  = (0xF4/255, 0xF8/255, 0xE8/255)   # #F4F8E8 shell base
C_SIGNAL = (0xD1/255, 0xFF/255, 0x48/255)   # #D1FF48 signal
C_METAL  = (0x35/255, 0x77/255, 0x84/255)   # #357784 corroded metal
C_GOLD   = (0xFF/255, 0xCE/255, 0x47/255)   # #FFCE47 collectible
C_WHITE  = (1.0, 1.0, 1.0)
C_TEAM_O = (0xFF/255, 0x61/255, 0x29/255)   # preview orange (not stored)
C_TEAM_B = (0x24/255, 0x5A/255, 0xFF/255)   # preview blue (not stored)

TARGETS = {
    "COL_Star_A":   (0.46, 0.32, 0.54, 320),
    "OBJ_Coffer_A": (1.16, 0.82, 0.90, 1300),
    "OBJ_Exit_A":   (2.80, 2.80, 0.48, 1000),
}


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    return sc


def make_materials(want_team):
    mats = []
    en = bpy.data.materials.get("Enamel")
    if en is None:
        en = bpy.data.materials.new("Enamel")
        en.use_nodes = True
        en.diffuse_color = (1, 1, 1, 1)
        bsdf = en.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (1, 1, 1, 1)
            bsdf.inputs["Roughness"].default_value = 0.6
    mats.append(en)
    if want_team:
        tm = bpy.data.materials.get("Team")
        if tm is None:
            tm = bpy.data.materials.new("Team")
            tm.use_nodes = True
            tm.diffuse_color = (1, 1, 1, 1)
            bsdf = tm.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (1, 1, 1, 1)
                bsdf.inputs["Roughness"].default_value = 0.6
        mats.append(tm)
    return mats


def recalc_normals(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()


def _evaluated_mesh(obj):
    """Modifier-applied mesh in object-local space, as a fresh regular Mesh.
    NOTE: bpy.data.meshes.new_from_object does NOT apply modifiers in 4.2
    (verified: cube+bevel returned 6 faces); evaluated to_mesh() does, but
    its result cannot be assigned to the original object, so copy via bmesh."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    ev_me = ev.to_mesh()
    me = bpy.data.meshes.new(obj.data.name + "_eval")
    bm = bmesh.new()
    bm.from_mesh(ev_me)
    bm.to_mesh(me)
    bm.free()
    ev.to_mesh_clear()
    return me


def bake_modifiers(obj):
    """Replace object data with the evaluated (modifier-applied) mesh, local space."""
    me = _evaluated_mesh(obj)
    old = obj.data
    obj.data = me
    if old is not None and old.users == 0:
        bpy.data.meshes.remove(old)
    obj.modifiers.clear()
    return obj


def box_mesh(name, center, dims):
    """Exact-dimensions box via from_pydata (no object scale)."""
    cx, cy, cz = center
    dx, dy, dz = dims[0]/2, dims[1]/2, dims[2]/2
    verts = [
        (cx-dx, cy-dy, cz-dz), (cx+dx, cy-dy, cz-dz),
        (cx+dx, cy+dy, cz-dz), (cx-dx, cy+dy, cz-dz),
        (cx-dx, cy-dy, cz+dz), (cx+dx, cy-dy, cz+dz),
        (cx+dx, cy+dy, cz+dz), (cx-dx, cy+dy, cz+dz),
    ]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    recalc_normals(obj)
    return obj


def add_bevel(obj, width, segments=1):
    m = obj.modifiers.new("bevel", 'BEVEL')
    m.width = width
    m.segments = segments
    m.limit_method = 'ANGLE'
    return m


def add_cylinder(name, center, radius, depth, vertices, axis='Z'):
    if axis == 'Z':
        rot = (0, 0, 0)
    elif axis == 'Y':
        rot = (math.radians(90), 0, 0)
    else:
        rot = (0, math.radians(90), 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius,
                                        depth=depth, location=center, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    return obj


def annular_sector(name, r_in, r_out, z0, z1, a0_deg, a1_deg, seg):
    """Closed annular sector (horseshoe) solid, angles deg from +X, CCW in XY."""
    verts = []
    for i in range(seg + 1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * i / seg)
        ca, sa = math.cos(a), math.sin(a)
        verts.append((r_in*ca, r_in*sa, z0))   # 4i+0 IB
        verts.append((r_out*ca, r_out*sa, z0))  # 4i+1 OB
        verts.append((r_in*ca, r_in*sa, z1))   # 4i+2 IT
        verts.append((r_out*ca, r_out*sa, z1))  # 4i+3 OT
    faces = []
    for i in range(seg):
        b0, b1 = 4*i, 4*(i+1)
        faces.append((b0+2, b0+3, b1+3, b1+2))  # top
        faces.append((b0+0, b1+0, b1+1, b0+1))  # bottom
        faces.append((b0+1, b1+1, b1+3, b0+3))  # outer wall
        faces.append((b1+0, b0+0, b0+2, b1+2))  # inner wall
    faces.append((0, 2, 3, 1))                    # end cap a0
    e = 4*seg
    faces.append((e+0, e+1, e+3, e+2))            # end cap a1
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    recalc_normals(obj)
    return obj


def add_empty(name, location):
    """Empty whose forward is Unity +Z (Blender rotation X +90deg)."""
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = (math.radians(90), 0, 0)
    obj.empty_display_size = 0.12
    return obj


def join_objects(active, others):
    bpy.ops.object.select_all(action='DESELECT')
    for o in others:
        o.select_set(True)
    active.select_set(True)
    bpy.context.view_layer.objects.active = active
    bpy.ops.object.join()
    return active


def _planar_uv(co, n, mins, maxs):
    ax = abs(n.x); ay = abs(n.y); az = abs(n.z)
    if az >= ax and az >= ay:
        u = (co.x - mins[0]) / max(maxs[0]-mins[0], 1e-6)
        v = (co.y - mins[1]) / max(maxs[1]-mins[1], 1e-6)
    elif ay >= ax:
        u = (co.x - mins[0]) / max(maxs[0]-mins[0], 1e-6)
        v = (co.z - mins[2]) / max(maxs[2]-mins[2], 1e-6)
    else:
        u = (co.y - mins[1]) / max(maxs[1]-mins[1], 1e-6)
        v = (co.z - mins[2]) / max(maxs[2]-mins[2], 1e-6)
    return (min(max(u, 0.0), 1.0), min(max(v, 0.0), 1.0))


def finalize_mesh(obj, color_fn, mat_fn, materials):
    """Bake modifiers, triangulate, rebuild with unique verts per triangle,
    Paint BYTE_COLOR POINT colors, UV0, material indices.
    color_fn(center Vector, normal Vector, verts [Vector x3]) -> (r,g,b) sRGB 0..1
    mat_fn(center, normal, verts) -> material index into `materials`
    (verts are passed so small inlays can be told apart from the large
    triangulated faces underneath them.)
    Returns triangle count."""
    me = _evaluated_mesh(obj)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.calc_loop_triangles()
    tris = []
    for tri in me.loop_triangles:
        vs = [Vector(me.vertices[i].co) for i in tri.vertices]
        c = (vs[0] + vs[1] + vs[2]) / 3.0
        n = Vector(tri.normal)
        col = color_fn(c, n, vs)
        mi = mat_fn(c, n, vs) if mat_fn else 0
        tris.append((vs, col, mi))
    allv = [v for vs, _, _ in tris for v in vs]
    mins = [min(v[i] for v in allv) for i in range(3)]
    maxs = [max(v[i] for v in allv) for i in range(3)]
    new_me = bpy.data.meshes.new(obj.data.name + "_final")
    verts, cols, uvs, faces, matidx = [], [], [], [], []
    for vs, col, mi in tris:
        base = len(verts)
        n = (vs[1]-vs[0]).cross(vs[2]-vs[0])
        if n.length < 1e-12:
            n = Vector((0, 0, 1))
        n.normalize()
        for v in vs:
            verts.append(tuple(v))
            cols.append(col)
            uvs.append(_planar_uv(v, n, mins, maxs))
        faces.append((base, base+1, base+2))
        matidx.append(mi)
    new_me.from_pydata(verts, [], faces)
    for m in materials:
        new_me.materials.append(m)
    for poly, mi in zip(new_me.polygons, matidx):
        poly.material_index = mi
    uv_layer = new_me.uv_layers.new(name="UVMap")
    for loop, uv in zip(new_me.loops, uvs):
        uv_layer.data[loop.index].uv = uv
    ca = new_me.color_attributes.new(name="Paint", type='BYTE_COLOR', domain='POINT')
    for i, col in enumerate(cols):
        ca.data[i].color_srgb = (col[0], col[1], col[2], 1.0)
    try:
        new_me.color_attributes.active_color = ca
    except Exception:
        pass
    new_me.update()
    old = obj.data
    obj.data = new_me
    if old is not None and old.users == 0:
        bpy.data.meshes.remove(old)
    bpy.data.meshes.remove(me)
    obj.modifiers.clear()
    return len(tris)


def snap_to_ground_z(obj):
    """Translate mesh verts so min world Z == 0 (Body at origin: local==world).
    Compensates bevel tip cutback (e.g. star bottom points)."""
    minz = min(v.co.z for v in obj.data.vertices)
    if abs(minz) < 1e-9:
        return 0.0
    for v in obj.data.vertices:
        v.co.z -= minz
    obj.data.update()
    return minz


def world_bbox(obj):
    ws = [obj.matrix_world @ v.co for v in obj.data.vertices]
    xs = [v.x for v in ws]; ys = [v.y for v in ws]; zs = [v.z for v in ws]
    return ((min(xs), max(xs)), (min(ys), max(ys)), (min(zs), max(zs)))


def dims_of(objs):
    xs = []; ys = []; zs = []
    for o in objs:
        if o.type != 'MESH':
            continue
        (a, b), (c, d), (e, f) = world_bbox(o)
        xs += [a, b]; ys += [c, d]; zs += [e, f]
    return (max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs))


def export_fbx(path, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True,
        object_types={'MESH', 'EMPTY'},
        axis_forward='-Z', axis_up='Y',
        apply_scale_options='FBX_SCALE_ALL',
        use_space_transform=True, bake_space_transform=True,
        use_triangles=True, bake_anim=False, add_leaf_bones=False,
        colors_type='LINEAR', mesh_smooth_type='FACE')
    print("EXPORTED", path)


def report(asset_id, objs):
    tw, td, th = TARGETS[asset_id][:3]
    limit = TARGETS[asset_id][3]
    total = 0
    for o in objs:
        if o.type == 'MESH':
            n = len(o.data.polygons)
            total += n
            bb = world_bbox(o)
            print("  MESH %-8s tris=%d loc=(%.3f,%.3f,%.3f) scale=%s bbox X[%.3f,%.3f] Y[%.3f,%.3f] Z[%.3f,%.3f]" % (
                o.name, n, o.location.x, o.location.y, o.location.z,
                tuple(round(s, 3) for s in o.scale),
                bb[0][0], bb[0][1], bb[1][0], bb[1][1], bb[2][0], bb[2][1]))
        else:
            fw = o.matrix_world.to_quaternion() @ Vector((0, 0, 1))
            print("  EMPTY %-8s loc=(%.3f,%.3f,%.3f) world_fwd=(%.2f,%.2f,%.2f)" % (
                o.name, o.location.x, o.location.y, o.location.z, fw.x, fw.y, fw.z))
    d = dims_of(objs)
    print("ASSET %s dims W=%.3f D=%.3f H=%.3f target=%.2fx%.2fx%.2f tris=%d limit=%d %s" % (
        asset_id, d[0], d[1], d[2], tw, td, th, total, limit,
        "OK" if total <= limit and abs(d[0]-tw)/tw <= 0.05 and abs(d[1]-td)/td <= 0.05 and abs(d[2]-th)/th <= 0.05 else "OUT-OF-SPEC"))
    return total, d
