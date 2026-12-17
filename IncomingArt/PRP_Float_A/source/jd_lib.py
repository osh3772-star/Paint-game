# JellyDrift C-group shared build helpers (Blender 4.2, metric, Z-up, -Y front)
# Depends on the project shared helper: /home/hatch/jellydrift/scripts/jelly.py
# (palette, materials, primitives, FBX export settings). This file is copied
# into each asset's source/ folder next to its build script.
import bpy, bmesh, math, os, sys
from mathutils import Vector

sys.path.insert(0, '/home/hatch/jellydrift/scripts')
import jelly as J  # noqa: E402

PAL = J.PALETTE


def apply_all(obj):
    """Bake location/rotation/scale into mesh data; object transform -> identity."""
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.select_set(False)


def join_to_body(parts):
    """Join part objects into a single mesh named Body at origin, identity transform."""
    for o in parts:
        apply_all(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    body = bpy.context.active_object
    body.name = 'Body'
    body.location = (0.0, 0.0, 0.0)
    body.rotation_euler = (0.0, 0.0, 0.0)
    body.scale = (1.0, 1.0, 1.0)
    return body


def add_cube_uv(obj):
    """Valid UV0 set: per-loop cube-map projection, normalized to object bounds."""
    me = obj.data
    if 'UVMap' not in me.uv_layers:
        me.uv_layers.new(name='UVMap')
    uv = me.uv_layers['UVMap']
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    for v in me.vertices:
        for i in range(3):
            mn[i] = min(mn[i], v.co[i])
            mx[i] = max(mx[i], v.co[i])
    rng = [max(1e-6, mx[i] - mn[i]) for i in range(3)]
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if ax == 0:
                u, v = (co.y - mn[1]) / rng[1], (co.z - mn[2]) / rng[2]
            elif ax == 1:
                u, v = (co.x - mn[0]) / rng[0], (co.z - mn[2]) / rng[2]
            else:
                u, v = (co.x - mn[0]) / rng[0], (co.y - mn[1]) / rng[1]
            uv.data[li].uv = (u, v)


def triangulate(obj):
    """Triangulate in place (bmesh); returns triangle count."""
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.update()
    me.calc_loop_triangles()
    return len(me.loop_triangles)


def mesh_from_bmesh(name, bm, mat, color):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    me.materials.append(mat)
    attr = me.color_attributes.new(name='Paint', type='BYTE_COLOR', domain='POINT')
    for d in attr.data:
        d.color = color
    me.update()
    return obj


def ring_mesh(name, rings, verts, mat, color, cap_bottom=True, cap_top=True):
    """Lathe cylinder from (z, radius) ring profile. Outward winding + recalc."""
    bm = bmesh.new()
    ring_verts = []
    for (z, r) in rings:
        rv = []
        for i in range(verts):
            a = 2.0 * math.pi * i / verts
            rv.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        ring_verts.append(rv)
    bm.verts.ensure_lookup_table()
    for k in range(len(rings) - 1):
        for i in range(verts):
            j = (i + 1) % verts
            bm.faces.new((ring_verts[k][i], ring_verts[k][j],
                          ring_verts[k + 1][j], ring_verts[k + 1][i]))
    if cap_bottom:
        c = bm.verts.new((0.0, 0.0, rings[0][0]))
        for i in range(verts):
            j = (i + 1) % verts
            bm.faces.new((c, ring_verts[0][j], ring_verts[0][i]))
    if cap_top:
        c = bm.verts.new((0.0, 0.0, rings[-1][0]))
        for i in range(verts):
            j = (i + 1) % verts
            bm.faces.new((c, ring_verts[-1][i], ring_verts[-1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_from_bmesh(name, bm, mat, color)


def finish_and_export(asset_id, body, tri_budget, target_dims):
    """UV + triangulate + measure + save .blend + export FBX. Returns report dict."""
    add_cube_uv(body)
    ntri = triangulate(body)
    dims, mn, mx = J.bounds()
    print('TRIS', ntri, 'budget', tri_budget)
    print('BOUNDS dims', [round(d, 4) for d in dims],
          'min', [round(v, 4) for v in mn], 'max', [round(v, 4) for v in mx])
    ok = True
    for i in range(3):
        lo = target_dims[i] * 0.95
        hi = target_dims[i] * 1.05
        if not (lo <= dims[i] <= hi):
            print('DIM FAIL axis', i, dims[i], 'target', target_dims[i])
            ok = False
    if ntri > tri_budget:
        print('TRI FAIL', ntri, '>', tri_budget)
        ok = False
    base = '/home/hatch/jellydrift/IncomingArt/%s' % asset_id
    for sub in ('source', 'export', 'preview'):
        os.makedirs('%s/%s' % (base, sub), exist_ok=True)
    blend_path = '%s/source/%s.blend' % (base, asset_id)
    fbx_path = '%s/export/%s.fbx' % (base, asset_id)
    J.save_blend(blend_path)
    J.export_fbx(fbx_path)
    print('SAVED', blend_path, os.path.getsize(blend_path))
    print('EXPORTED', fbx_path, os.path.getsize(fbx_path))
    return {'id': asset_id, 'tris': ntri, 'dims': dims, 'min': mn, 'max': mx,
            'dims_ok': ok, 'blend': blend_path, 'fbx': fbx_path}
