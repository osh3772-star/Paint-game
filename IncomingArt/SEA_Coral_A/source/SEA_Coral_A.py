# JellyDrift Group B quality pass v3 — "quality + rigging-friendly" (2026-12-17):
# Builds on the v2 PBR rebuild (rebuild_B.py). Changes vs v2:
#  - NO single joined "Body": every functional part is a separate mesh with a
#    functional name (Branch0, Boulder1, Panel2, Post1, Column, Tube, ValveHandle
#    ...), parented under a root empty named <ID> at (0,0,0), rot 0, scale 1.
#    Each part's origin (pivot) sits where Astra would rotate / grab it
#    (branch base, boulder bottom, post foot, valve hub ...). See README part list.
#  - More detail: polyp cups + extra twigs + satellite rocks (coral); faceted
#    flat-shaded boulders + ledge + chips (rock); hex bolts + butt joints +
#    back plates (fascia); foot bolts + end balls + gussets + diagonals (rail);
#    cap/base bolts + seam strips + signal band + lifting eye + more shells
#    (pylon); end valve wheel + weld rings + flange rings + data plate (pipe).
#  - Dims stay within +-5% of spec (checked by verify_B3.py). No part may
#    push a bound past the limit: fascia bolts are flush, pipe valve is
#    end-mounted (a top valve would blow the 0.64 m height budget).
#  - Deterministic: fixed seeds everywhere (random.Random(1234) + per-part
#    seeds); same PBR texture files (regenerated with more variation by
#    texgen_B_v3.py, same filenames / sizes / v-conventions).
# Run inside Blender: ~/blender/blender -b --python quality_B.py
# Textures must already exist (texgen_B_v3.py) under <ID>/export/textures/.
import bpy, math, os, sys, json, subprocess, random
from mathutils import Vector

ROOT = '/home/hatch/jellydrift/IncomingArt'
TEX = lambda mid, base, kind: os.path.join(ROOT, mid, 'export', 'textures',
                                           '%s_%s.png' % (base, kind))
RESULTS = []
R = random.Random(1234)

# ------------------------------------------------------------- 3D value noise
def _hash3(ix, iy, iz, seed=0):
    h = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + seed * 1442695041)
    h = (h ^ (h >> 13)) * 1274126177
    h = h ^ (h >> 16)
    return ((h & 0x7FFFFFFF) / 0x7FFFFFFF)

def vnoise3(x, y, z, seed=0):
    ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = x - ix, y - iy, z - iz
    sx = fx * fx * (3 - 2 * fx); sy = fy * fy * (3 - 2 * fy); sz = fz * fz * (3 - 2 * fz)
    def g(dx, dy, dz):
        return _hash3(ix + dx, iy + dy, iz + dz, seed)
    c00 = g(0, 0, 0) * (1 - sx) + g(1, 0, 0) * sx
    c10 = g(0, 1, 0) * (1 - sx) + g(1, 1, 0) * sx
    c01 = g(0, 0, 1) * (1 - sx) + g(1, 0, 1) * sx
    c11 = g(0, 1, 1) * (1 - sx) + g(1, 1, 1) * sx
    c0 = c00 * (1 - sy) + c10 * sy
    c1 = c01 * (1 - sy) + c11 * sy
    return c0 * (1 - sz) + c1 * sz

def fbm3(x, y, z, octaves=3, seed=0):
    tot, amp, f = 0.0, 1.0, 1.0
    for o in range(octaves):
        tot += amp * vnoise3(x * f, y * f, z * f, seed + o * 17)
        amp *= 0.5; f *= 2.03
    return tot / (2 - 0.5 ** (octaves - 1))

# ------------------------------------------------------------- scene / helpers
def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.eevee.taa_render_samples = 64
    sc.eevee.use_shadows = True
    sc.eevee.use_soft_shadows = True
    w = bpy.data.worlds.new('World')
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.42, 0.48, 0.55, 1.0)
    bg.inputs['Strength'].default_value = 1.0
    sc.world = w
    return sc

def pbr_mat(name, mid, base, normal_strength=0.8):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value = 0.6
    def img_node(kind, noncolor):
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(TEX(mid, base, kind))
        if noncolor:
            n.image.colorspace_settings.name = 'Non-Color'
        return n
    alb = img_node('albedo', False)
    rgh = img_node('rough', True)
    met = img_node('metal', True)
    nrm = img_node('normal', True)
    nmap = nt.nodes.new('ShaderNodeNormalMap')
    nmap.inputs['Strength'].default_value = normal_strength
    uv = nt.nodes.new('ShaderNodeUVMap')
    nt.links.new(uv.outputs['UV'], alb.inputs['Vector'])
    nt.links.new(uv.outputs['UV'], rgh.inputs['Vector'])
    nt.links.new(uv.outputs['UV'], met.inputs['Vector'])
    nt.links.new(uv.outputs['UV'], nrm.inputs['Vector'])
    nt.links.new(alb.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(rgh.outputs['Color'], bsdf.inputs['Roughness'])
    nt.links.new(met.outputs['Color'], bsdf.inputs['Metallic'])
    nt.links.new(nrm.outputs['Color'], nmap.inputs['Color'])
    nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    return m

def set_mat(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj

def smooth_all(obj):
    for p in obj.data.polygons:
        p.use_smooth = True

def smooth_angle(obj, angle_deg=40):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_smooth_by_angle()
    obj.select_set(False)

def apply_transforms(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.select_set(False)

def bevel_apply(obj, width, segments=2):
    mod = obj.modifiers.new('Bevel', 'BEVEL')
    mod.width = width
    mod.segments = segments
    mod.limit_method = 'ANGLE'
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)

def subsurf_apply(obj, levels=1):
    mod = obj.modifiers.new('Subsurf', 'SUBSURF')
    mod.subdivision_type = 'CATMULL_CLARK'
    mod.levels = levels
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)

# ------------------------------------------------------------- v3 helpers
def flat_all(obj):
    """Flat shading: every face faceted (chiselled basalt look)."""
    for p in obj.data.polygons:
        p.use_smooth = False

def set_pivot(obj, pivot):
    """Move the object origin to a world-space pivot, keeping world geometry.
    Must run before parenting; object must be the only selected object."""
    bpy.context.view_layer.update()
    bpy.context.scene.cursor.location = Vector(pivot)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.ops.object.select_all(action='DESELECT')

def orient_quat(obj, direction):
    """Rotate obj so local +Z aligns with `direction` (world)."""
    d = Vector(direction).normalized()
    q = Vector((0, 0, 1)).rotation_difference(d)
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = q

def hex_bolt(name, loc, mat, r=0.015, depth=0.012, axis='Z'):
    """Small 6-sided bolt head. axis Z = head on a horizontal face,
    axis Y = head on a front/back face, axis X = head on a side face."""
    rot = {'Z': (0, 0, 0), 'Y': (math.radians(90), 0, 0),
           'X': (0, math.radians(90), 0)}[axis]
    b = cyl(name, loc, r, depth, mat, verts=6, rot=rot, smooth=False)
    return b

def strut(name, p0, p1, radius, mat, verts=10):
    """Cylinder between two world points (diagonal brace). Pivot: midpoint."""
    p0, p1 = Vector(p0), Vector(p1)
    mid = (p0 + p1) / 2
    d = p1 - p0
    o = cyl(name, tuple(mid), radius, d.length, mat, verts=verts, smooth=True)
    orient_quat(o, d)
    return o

def join_objs(objs, name):
    """Join several mesh objects into one (keeps world geometry + UVs)."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.select_all(action='DESELECT')
    return o

def box(name, loc, dims, mat, bevel=0.0, bseg=2, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    set_mat(o, mat)
    if bevel:
        bevel_apply(o, bevel, bseg)
    return o

def cyl(name, loc, radius, depth, mat, verts=16, rot=(0, 0, 0), smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    set_mat(o, mat)
    if smooth:
        smooth_all(o)
    return o

def cone(name, loc, r1, r2, depth, mat, verts=12, rot=(0, 0, 0), smooth=True):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth,
                                    location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    set_mat(o, mat)
    if smooth:
        smooth_all(o)
    return o

def torus(name, loc, major, minor, mat, major_seg=20, minor_seg=6, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
                                     major_segments=major_seg, minor_segments=minor_seg,
                                     location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    set_mat(o, mat)
    smooth_all(o)
    return o

def ico(name, loc, radius, mat, subdiv=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=radius, location=loc)
    o = bpy.context.active_object
    o.name = name
    set_mat(o, mat)
    smooth_all(o)
    return o

# ------------------------------------------------------------- UV helpers
def ensure_uv(obj):
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    return me.uv_layers.active.data

def uv_cyl(obj, axis='Z', u_scale=1.0, v_mode='norm', zmin=0.0, zmax=1.0):
    """Cylindrical UV in WORLD coordinates (object location/rotation applied).
    axis = tube axis in world space. v_mode 'norm': v=(axial coord-zmin)/(zmax-zmin);
    'meters': v = axial coord in metres (tile 1 m). u = angle fraction * u_scale.
    Local coords are wrong here: parts are created at nonzero locations, so a
    height-based v from local z wraps and paints texture bands at wrong heights
    (found 2026-12-17: pylon barnacles repeated at every collar)."""
    bpy.context.view_layer.update()
    me = obj.data
    uv = ensure_uv(obj)
    mw = obj.matrix_world
    for poly in me.polygons:
        us = []
        for li in poly.loop_indices:
            co = mw @ me.vertices[me.loops[li].vertex_index].co
            if axis == 'Z':
                ang = math.atan2(co.y, co.x); ax = co.z
            elif axis == 'X':
                ang = math.atan2(co.z, co.y); ax = co.x
            else:
                ang = math.atan2(co.z, co.x); ax = co.y
            u = ((ang / (2 * math.pi)) % 1.0) * u_scale
            v = (ax - zmin) / max(1e-6, zmax - zmin) if v_mode == 'norm' else ax
            uv[li].uv = (u, v)
            us.append(u)
        # seam weld: a face straddling u=0/1 would sample the texture backwards
        # across its whole width (zigzag crack on the rock). Shift the low side
        # up by one tile; texture Repeat makes u=1.0x identical to u=0.0x.
        if u_scale == 1.0 and us and max(us) - min(us) > 0.5:
            for li in poly.loop_indices:
                u, v = uv[li].uv
                if u < 0.5:
                    uv[li].uv = (u + 1.0, v)

def uv_planar(obj, u_scale=1.0, v_norm=None, v_offset=0.0):
    """World-space planar UV per face by dominant normal axis.
    v_norm=(zmin,zmax): side faces use normalised height for v (pylon barnacle zone).
    v_offset: added to world z for v when v_norm is None (fascia: v = metres above
    the board bottom, so v_offset=+0.8). Top/bottom faces use raw world coords."""
    bpy.context.view_layer.update()
    me = obj.data
    uv = ensure_uv(obj)
    mw = obj.matrix_world
    rot = mw.to_3x3()
    for poly in me.polygons:
        n = (rot @ poly.normal).normalized()
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = mw @ me.vertices[me.loops[li].vertex_index].co
            if ax == 0:
                u, vv = co.y, co.z + v_offset
            elif ax == 1:
                u, vv = co.x, co.z + v_offset
            else:
                u, vv = co.x, co.y
            if v_norm is not None and ax in (0, 1):
                vv = (co.z - v_norm[0]) / max(1e-6, v_norm[1] - v_norm[0])
            uv[li].uv = (u * u_scale, vv)

def uv_box_topbottom_planar(obj):
    uv_planar(obj)

# ------------------------------------------------------------- tube along spine
def uv_set_v(obj, v):
    """Force all loop UVs' v to a fixed value (keeps u). Used for tiny parts
    that must sample one texture row (e.g. coral polyp cups -> gold v=0.97);
    world-metre UVs would wrap and sample the wrong row."""
    me = obj.data
    uv = ensure_uv(obj)
    for li in range(len(uv)):
        u, _ = uv[li].uv
        uv[li].uv = (u, v)

def tube(name, spine, radii, radial, mat, ridge=0.05, seed=0, uv_mode='angle',
         tip_extend=0.6):
    """spine: list of Vector; radii: same length. UV: u=angle, v=along spine 0..1.
    uv_mode='length': u = metres along spine (tile 1 m), v = angle fraction.
    Rounded tip via final tiny ring + tip vertex; flat base cap fan."""
    n = len(spine)
    verts, faces, uvs = [], [], []
    spine_len = sum((spine[i + 1] - spine[i]).length for i in range(n - 1))
    frames = []
    for i, p in enumerate(spine):
        t = (spine[min(i + 1, n - 1)] - spine[max(i - 1, 0)]).normalized()
        ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        n1 = t.cross(ref).normalized()
        n2 = t.cross(n1).normalized()
        frames.append((t, n1, n2))
    for i, p in enumerate(spine):
        tt = i / max(1, n - 1)
        r = radii[i] * (1.0 + ridge * math.sin(tt * 38.0 + seed))
        t, n1, n2 = frames[i]
        for j in range(radial):
            a = 2 * math.pi * j / radial
            d = n1 * math.cos(a) + n2 * math.sin(a)
            wob = 1.0 + 0.03 * (fbm3(p.x * 3 + d.x, p.y * 3 + d.y, p.z * 3 + d.z,
                                     octaves=2, seed=seed) - 0.5)
            verts.append(p + d * r * wob)
            if uv_mode == 'length':
                uvs.append((tt * spine_len, j / radial))
            else:
                uvs.append((j / radial, tt))
    for i in range(n - 1):
        for j in range(radial):
            j2 = (j + 1) % radial
            a = i * radial + j; b = i * radial + j2
            c = (i + 1) * radial + j2; d2 = (i + 1) * radial + j
            faces.append((a, b, c, d2))
    # base cap (fan to centre vertex)
    base_c = len(verts)
    verts.append(spine[0] - frames[0][0] * 0.01)
    uvs.append((0.5, 0.0))
    for j in range(radial):
        faces.append((base_c, (j + 1) % radial, j))
    # tip vertex
    tip_c = len(verts)
    verts.append(spine[-1] + frames[-1][0] * radii[-1] * tip_extend)
    uvs.append((0.5, 1.0))
    last = (n - 1) * radial
    for j in range(radial):
        faces.append((tip_c, last + j, last + (j + 1) % radial))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    set_mat(o, mat)
    smooth_all(o)
    # Per-loop UVs with a seam weld: the ring column that wraps j=radial-1 -> 0
    # would otherwise sample the texture backwards across its whole width.
    uv = ensure_uv(o)
    for poly in me.polygons:
        ang = []
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            if vi < n * radial:
                j = vi % radial
                tt = (vi // radial) / max(1, n - 1)
                a = j / radial
                b = tt
            elif vi == base_c:
                a, b = 0.5, 0.0
            else:
                a, b = 0.5, 1.0
            if uv_mode == 'length':
                uv[li].uv = (b * spine_len, a)
            else:
                uv[li].uv = (a, b)
            ang.append(a)
        if ang and max(ang) - min(ang) > 0.5:
            for li in poly.loop_indices:
                u, v = uv[li].uv
                if uv_mode == 'length':
                    if v < 0.5:
                        uv[li].uv = (u, v + 1.0)
                else:
                    if u < 0.5:
                        uv[li].uv = (u + 1.0, v)
    return o

def bezier_spine(p0, p1, ctrl, steps):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        a = p0.lerp(ctrl, t)
        b = ctrl.lerp(p1, t)
        pts.append(a.lerp(b, t))
    return pts

# ------------------------------------------------------------- displacement
def displace(obj, amp, freq, seed=0):
    me = obj.data
    for v in me.vertices:
        d = fbm3(v.co.x * freq + 5.1, v.co.y * freq + 2.3, v.co.z * freq + 8.7,
                 octaves=3, seed=seed) - 0.5
        n = v.normal
        v.co += n * d * 2 * amp
    me.update()

def flatten_bottom(obj, z_floor=0.0, loc_z=None):
    """Clamp world z >= z_floor (object location assumed already set)."""
    me = obj.data
    lz = obj.location.z
    for v in me.vertices:
        wz = lz + v.co.z
        if wz < z_floor:
            v.co.z += (z_floor - wz)
    me.update()

def tri_count():
    total = 0
    for o in bpy.context.scene.objects:
        if o.type == 'MESH' and o.name != 'Ground':
            me = o.data
            me.calc_loop_triangles()
            total += len(me.loop_triangles)
    return total

def bounds():
    mn = [1e9] * 3; mx = [-1e9] * 3
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or o.name == 'Ground':
            continue
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            for i in range(3):
                mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    return [mx[i] - mn[i] for i in range(3)], mn, mx

# ============================================================ SEA_Coral_A
# 2.40 x 1.60 x 2.10 — 5 pipe-coral branches on a rock mound.
# Parts: RockBase (+ 3 satellite rocks + 4 pebbles), Branch0..4 (each with
# Twigs + a PolypCup on the tip), Sprout0..2.
# Pivots: branches/twigs/sprouts at their base point (sway about X/Y there);
# cups at the branch tip; rocks/pebbles at bottom centre.
def build_coral(m):
    rock_mat, coral_mat = m['RockC'], m['Coral']
    parts = []  # (obj, pivot Vector, rotation axis note, rigging note)

    def reg(obj, pivot, axis, note):
        parts.append((obj, Vector(pivot), axis, note))
        return obj

    rock = ico('RockBase', (0, 0, 0.12), 1.0, rock_mat, subdiv=4)
    rock.dimensions = (2.40, 1.60, 0.85)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    displace(rock, 0.13, 1.6, seed=3)  # v3: stronger, more rugged silhouette
    flatten_bottom(rock, 0.0)
    uv_cyl(rock, 'Z', v_mode='norm', zmin=0.0, zmax=0.55)
    reg(rock, (0, 0, 0), '-', 'static base; bottom centre pivot')
    # 3 satellite rocks sitting ON the mound (positions checked against the
    # ellipsoid surface so none floats off the edge)
    for si, (sx, sy, sz, sr) in enumerate(((0.85, 0.35, 0.28, 0.20),
                                           (-0.80, 0.30, 0.28, 0.18),
                                           (0.30, -0.62, 0.28, 0.16))):
        s = ico('RockSat%d' % si, (sx, sy, sz), sr, rock_mat, subdiv=2)
        displace(s, sr * 0.3, 2.0, seed=50 + si)
        flatten_bottom(s, 0.0)
        uv_cyl(s, 'Z', v_mode='norm', zmin=0.0, zmax=0.55)
        reg(s, (sx, sy, 0.0), '-', 'static; sits on RockBase')
    # 4 tiny pebbles on the mound
    for pi, (px, py, pz, pr) in enumerate(((1.00, -0.15, 0.32, 0.08),
                                           (-0.95, 0.45, 0.20, 0.07),
                                           (0.45, 0.62, 0.32, 0.075),
                                           (-0.30, 0.68, 0.30, 0.06))):
        p = ico('Pebble%d' % pi, (px, py, pz), pr, rock_mat, subdiv=1)
        displace(p, pr * 0.3, 2.5, seed=60 + pi)
        flatten_bottom(p, 0.0)
        uv_cyl(p, 'Z', v_mode='norm', zmin=0.0, zmax=0.55)
        reg(p, (px, py, 0.0), '-', 'static; sits on RockBase')
    # branch spec: base xy, tip direction tilt, length, base radius
    specs = [
        ((0.55, 0.15), (0.16, 0.05, 1.0), 1.70, 0.17, 2),
        ((-0.60, -0.10), (-0.15, -0.04, 1.0), 1.52, 0.16, 2),
        ((0.10, 0.45), (0.05, 0.18, 1.0), 1.32, 0.15, 1),
        ((-0.15, -0.50), (-0.05, -0.18, 1.0), 1.15, 0.15, 1),
        ((0.75, -0.35), (0.18, -0.10, 1.0), 0.95, 0.14, 1),
    ]
    for bi, (bxy, dvec, length, r0, ntwig) in enumerate(specs):
        base = Vector((bxy[0], bxy[1], 0.36))
        d = Vector(dvec).normalized()
        tip = base + d * length
        # bulge control point perpendicular to the spine
        side = Vector((-d.y, d.x, 0)).normalized()
        ctrl = base.lerp(tip, 0.5) + side * 0.14 + Vector((0, 0, 0.05))
        spine = bezier_spine(base, tip, ctrl, 28)
        radii = [r0 * (1 - t) ** 0.72 + 0.022 for t in
                 [i / 28 for i in range(29)]]
        radial = 20 if bi < 2 else 18  # v3: smoother silhouette on the tall pair
        br = tube('Branch%d' % bi, spine, radii, radial, coral_mat,
                  ridge=0.05, seed=bi * 3)
        reg(br, base, 'X/Y sway', 'sway about base pivot; tip at (%.2f, %.2f, %.2f)' %
            tuple(round(v, 2) for v in tip))
        # side twigs (v3: one extra twig on branches 1, 3, 4)
        twig_count = ntwig + (1 if bi in (1, 3, 4) else 0)
        for tw in range(twig_count):
            tt = 0.42 + tw * 0.22
            if tt > 0.86:
                tt = 0.86
            idx = int(tt * 28)
            p = spine[idx]
            tang = (spine[min(idx + 1, 28)] - spine[max(idx - 1, 0)]).normalized()
            out = Vector((-tang.y, tang.x, 0)).normalized()
            if tw % 2 == 1:
                out = -out
            tdir = (out * 0.8 + Vector((0, 0, 0.9))).normalized()
            tlen = 0.42 if bi < 2 else 0.34
            tbase = p + out * radii[idx] * 0.5
            ttip = tbase + tdir * tlen
            tctrl = tbase.lerp(ttip, 0.5) + Vector((0, 0, 0.06))
            tspine = bezier_spine(tbase, ttip, tctrl, 12)
            tradii = [0.062 * (1 - t) ** 0.7 + 0.018 for t in
                      [i / 12 for i in range(13)]]
            two = tube('Twig%d_%d' % (bi, tw), tspine, tradii, 10, coral_mat,
                       ridge=0.04, seed=bi * 7 + tw)
            reg(two, tbase, 'X/Y sway', 'sway about base pivot on Branch%d' % bi)
        # v3: open polyp cup on the branch tip — rim torus + recessed disc,
        # oriented along the branch direction
        r_tip = radii[-1]
        cup_c = tip + d * 0.02
        rim = torus('PolypCup%d' % bi, tuple(cup_c), r_tip * 1.15, 0.018,
                    coral_mat, major_seg=12, minor_seg=5)
        orient_quat(rim, d)
        uv_cyl(rim, 'Z', v_mode='meters')
        uv_set_v(rim, 0.97)  # gold row of the coral texture (meters UV would wrap dark)
        reg(rim, cup_c, 'spin Z', 'polyp rim on Branch%d tip; spin about branch axis' % bi)
        disc = cyl('PolypDisc%d' % bi, tuple(tip + d * 0.015), r_tip * 1.05,
                   0.008, coral_mat, verts=12, smooth=False)
        orient_quat(disc, d)
        uv_cyl(disc, 'Z', v_mode='meters')
        uv_set_v(disc, 0.97)  # gold row
        reg(disc, tip + d * 0.015, '-', 'recessed polyp mouth (gold in texture v=1)')
    # sprouts on the rock
    for si, (sx, sy, sh) in enumerate(((0.15, -0.15, 0.30), (-0.45, 0.35, 0.26),
                                       (0.85, 0.25, 0.22))):
        sbase = Vector((sx, sy, 0.38))
        stip = sbase + Vector((0.05 * (si - 1), 0.04, sh))
        sctrl = sbase.lerp(stip, 0.5) + Vector((0, 0, 0.03))
        sspine = bezier_spine(sbase, stip, sctrl, 8)
        sradii = [0.05 * (1 - t) ** 0.7 + 0.016 for t in
                  [i / 8 for i in range(9)]]
        sp = tube('Sprout%d' % si, sspine, sradii, 10, coral_mat,
                  ridge=0.04, seed=40 + si)
        reg(sp, sbase, 'X/Y sway', 'sway about base pivot on RockBase')
    return parts

# ============================================================ SEA_Rock_A
# 3.20 x 2.60 x 1.80 — three basalt boulders + pebbles, white tide band in texture.
# v3: flat-shaded chiselled facets (was smooth blobs), stronger displacement,
# pebbles use planar UV (cylindrical UV made them read as stacked discs),
# +2 pebbles, 5 chips, one overhang ledge slab on Boulder0.
# Pivots: boulders/pebbles/chips at bottom centre (lift/tilt from the ground).
def build_rock(m):
    rock_mat = m['Rock']
    parts = []

    def reg(obj, pivot, axis, note):
        parts.append((obj, Vector(pivot), axis, note))
        return obj

    specs = [
        ((-0.55, 0.10, 0.72), (1.05, 1.30, 0.95), 0.16, 4, 5),
        ((0.85, -0.30, 0.48), (0.75, 0.85, 0.72), 0.14, 4, 11),
        ((0.35, 0.80, 0.32), (0.55, 0.55, 0.45), 0.12, 3, 17),
    ]
    for i, (loc, dims, amp, subdiv, seed) in enumerate(specs):
        b = ico('Boulder%d' % i, loc, 1.0, rock_mat, subdiv=subdiv)
        b.dimensions = (dims[0] * 2, dims[1] * 2, dims[2] * 2)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        displace(b, amp, 1.8, seed=seed)  # v3: amp up, freq 1.4 -> 1.8
        flat_all(b)  # v3: chiselled facets instead of smooth blobs
        flatten_bottom(b, 0.0)
        mn_z = loc[2] - dims[2]
        uv_cyl(b, 'Z', v_mode='norm', zmin=0.0, zmax=loc[2] + dims[2] + amp)
        reg(b, (loc[0], loc[1], 0.0), 'X/Y tilt', 'tilt/roll about bottom centre')
    # v3: overhang ledge slab sticking out of Boulder0's -X face
    ledge = box('Ledge', (-1.05, 0.50, 1.05), (0.90, 0.60, 0.12), rock_mat,
                bevel=0.02, bseg=2, rot=(0.10, -0.12, 0.15))
    flat_all(ledge)
    uv_planar(ledge)
    reg(ledge, (-1.05, 0.50, 1.05), '-', 'static; inner end buried in Boulder0')
    # pebbles: planar UV so the tide band does not ring them like discs
    for i, (px, py, pr) in enumerate(((-1.15, -0.75, 0.22), (1.35, 0.45, 0.18),
                                      (-0.05, 1.15, 0.16), (0.15, -1.05, 0.20),
                                      (1.25, -0.95, 0.14), (-1.35, 0.55, 0.15),
                                      (-1.35, 1.00, 0.13), (0.95, 1.05, 0.12))):
        p = ico('Pebble%d' % i, (px, py, pr * 0.55), pr, rock_mat, subdiv=2)
        displace(p, pr * 0.35, 2.0, seed=30 + i)
        flat_all(p)
        flatten_bottom(p, 0.0)
        uv_planar(p)  # v3: was uv_cyl (disc look)
        reg(p, (px, py, 0.0), '-', 'static; rests on the ground')
    # 5 tiny angular chips on open ground (positions verified outside all
    # boulder footprints, so none ends up buried under an overhang)
    for i, (cx, cy, s) in enumerate(((-1.50, 0.90, 0.09), (1.50, -0.90, 0.08),
                                     (-1.50, -0.90, 0.07), (1.35, 0.95, 0.08),
                                     (-0.20, -1.25, 0.06))):
        c = ico('Chip%d' % i, (cx, cy, s * 0.4), s, rock_mat, subdiv=0)
        c.scale = (1.3, 0.9, 0.55)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        flat_all(c)
        flatten_bottom(c, 0.0)
        uv_planar(c)
        reg(c, (cx, cy, 0.0), '-', 'static; rests on the ground')
    return parts

# ============================================================ MOD_Fascia_A
# 4.00 x 0.22 x 0.80 — deck side board. Origin: top edge, back centre.
# Blender: x +-2, y -0.22 (front) .. 0 (back), z -0.80 .. 0 (top).
# v3: Panel0..3 + TopCap + Nosing + DripEdge + Rib0..7 + Groove0..2 +
# BackRail + EndCapL/R, plus hex bolts on the ribs (front face is already at
# the depth limit 0.230, so bolt heads sit only 0.5 mm proud: total 0.2305,
# still inside +-5%), staggered butt-joint strips on the planks, end-cap
# bolts, bottom rub strip. Pivots: part centres (repeat module: x=0).
def build_fascia(m):
    fmat, dmat = m['Fascia'], m['Dark']
    parts = []

    def reg(obj, pivot, axis, note):
        parts.append((obj, Vector(pivot), axis, note))
        return obj

    # 4 horizontal planks with gaps, slight alternating proud offset
    plank_z = []
    for i in range(4):
        zc = -0.0925 - i * 0.195
        plank_z.append(zc)
        p = box('Panel%d' % i, (0, -0.11, zc), (4.0, 0.22, 0.185), fmat,
                bevel=0.008, bseg=2)
        subsurf_apply(p, 1)
        uv_planar(p, v_offset=0.8)
        reg(p, (0, -0.11, zc), '-', 'static panel; centre pivot')
    # v3: staggered butt-joint strips (dark) on the plank fronts
    joint_x = ((-1.2, 0.8), (-0.4, 1.4), (-1.6, 0.4), (-0.8, 1.2))
    for i in range(4):
        for j, jx in enumerate(joint_x[i]):
            g = box('JointStrip%d_%d' % (i, j), (jx, -0.2215, plank_z[i]),
                    (0.014, 0.008, 0.185), dmat, bevel=0.003, bseg=1)
            uv_planar(g, v_offset=0.8)
            reg(g, (jx, -0.2215, plank_z[i]), '-', 'butt joint on Panel%d' % i)
    # rounded top nosing (full cylinder embedded at top front edge)
    nose = cyl('Nosing', (0, -0.20, -0.032), 0.025, 4.0, fmat, verts=16,
               rot=(0, math.radians(90), 0))
    uv_planar(nose, v_offset=0.8)
    reg(nose, (0, -0.20, -0.032), '-', 'static; centre pivot')
    # top cap rail
    cap = box('TopCap', (0, -0.11, -0.035), (4.0, 0.22, 0.07), fmat, bevel=0.01, bseg=2)
    uv_planar(cap, v_offset=0.8)
    reg(cap, (0, -0.11, -0.035), '-', 'static; centre pivot')
    # bottom drip edge (dark), angled
    drip = box('DripEdge', (0, -0.205, -0.76), (4.0, 0.03, 0.06), dmat,
               bevel=0.006, bseg=2, rot=(math.radians(18), 0, 0))
    uv_planar(drip, v_offset=0.8)
    reg(drip, (0, -0.205, -0.76), '-', 'static; centre pivot')
    # v3: bottom rub strip along the front bottom edge (0.5 mm behind the
    # rib faces so no coplanar z-fighting where ribs cross it)
    rub = box('RubStrip', (0, -0.2235, -0.775), (4.0, 0.012, 0.04), dmat,
              bevel=0.004, bseg=2)
    uv_planar(rub, v_offset=0.8)
    reg(rub, (0, -0.2235, -0.775), '-', 'static; embedded in Panel3 bottom edge')
    # front battens every 0.5 m (8), proud of the front face
    batten_x = (-1.75, -1.25, -0.75, -0.25, 0.25, 0.75, 1.25, 1.75)
    for i, bx in enumerate(batten_x):
        b = box('Rib%d' % i, (bx, -0.224, -0.40), (0.07, 0.012, 0.76), fmat,
                bevel=0.005, bseg=2)
        uv_planar(b, v_offset=0.8)
        reg(b, (bx, -0.224, -0.40), '-', 'static rib; centre pivot')
        # v3: 2 hex bolt heads per rib, 0.5 mm proud of the rib face
        for j, bz in enumerate((-0.15, -0.65)):
            bolt = hex_bolt('RibBolt%d_%d' % (i, j), (bx, -0.2265, bz), dmat,
                            r=0.013, depth=0.008, axis='Y')
            uv_planar(bolt, v_offset=0.8)
            reg(bolt, (bx, -0.2265, bz), '-', 'bolt on Rib%d' % i)
    # groove strips between planks (recessed dark lines)
    for i in range(3):
        g = box('Groove%d' % i, (0, -0.218, -0.19 - i * 0.195), (4.0, 0.012, 0.02),
                dmat, bevel=0.003, bseg=1)
        uv_planar(g, v_offset=0.8)
        reg(g, (0, -0.218, -0.19 - i * 0.195), '-', 'static; centre pivot')
    # back mounting rail (flush with back plane y=0)
    rail = box('BackRail', (0, -0.02, -0.65), (4.0, 0.04, 0.10), dmat, bevel=0.005, bseg=2)
    uv_planar(rail, v_offset=0.8)
    reg(rail, (0, -0.02, -0.65), '-', 'static; centre pivot (hidden inside panels)')
    # end caps + v3 end bolts on the outer faces
    for i, sx in enumerate((-1, 1)):
        e = box('EndCap%s' % ('L' if sx < 0 else 'R'), (sx * 1.97, -0.11, -0.40),
                (0.06, 0.22, 0.80), fmat, bevel=0.008, bseg=2)
        uv_planar(e, v_offset=0.8)
        reg(e, (sx * 1.97, -0.11, -0.40), '-', 'static end cap; centre pivot')
        for j, bz in enumerate((-0.20, -0.60)):
            bolt = hex_bolt('EndBolt%s_%d' % ('L' if sx < 0 else 'R', j),
                            (sx * 1.995, -0.11, bz), dmat,
                            r=0.013, depth=0.008, axis='X')
            uv_planar(bolt, v_offset=0.8)
            reg(bolt, (sx * 1.995, -0.11, bz), '-', 'bolt on EndCap%s' %
                ('L' if sx < 0 else 'R'))
    return parts

# ============================================================ MOD_Rail_A
# 4.00 x 0.14 x 1.00 — pier railing. Origin: bottom centre. Posts x=+-0.5,+-1.5.
# v3: Handrail + RailBar0/1 + Post0..3 (+ Foot, Cap, JointRings, Collar) +
# FootBolt (4 per foot), EndBallL/R on the handrail ends, Gusset under the
# handrail at each post, one diagonal brace per bay (alternating direction).
# Pivots: posts/feet at bottom centre (lift from the deck), rails at centre,
# braces at midpoint. End 0.1 m zones stay bars-only (braces run post to post).
def build_rail(m):
    rmat, dmat, amat = m['Rail'], m['Dark'], m['Accent']
    parts = []

    def reg(obj, pivot, axis, note):
        parts.append((obj, Vector(pivot), axis, note))
        return obj

    # top handrail: round tube, full length
    hand = cyl('Handrail', (0, 0, 0.95), 0.05, 4.0, rmat, verts=20,
               rot=(0, math.radians(90), 0))
    uv_cyl(hand, 'X', v_mode='meters')
    reg(hand, (0, 0, 0.95), '-', 'static; centre pivot')
    # v3: ball finials capping the handrail ends (centred 0.05 m inside the
    # ends so the module stays exactly 4.00 m long for the 3-copy repeat)
    for i, sx in enumerate((-1, 1)):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=10, ring_count=5, radius=0.055,
            location=(sx * 1.95, 0, 0.95))
        b = bpy.context.active_object
        b.name = 'EndBall%s' % ('L' if sx < 0 else 'R')
        set_mat(b, amat)
        smooth_all(b)
        uv_cyl(b, 'X', v_mode='meters')
        reg(b, (sx * 1.95, 0, 0.95), '-', 'static finial; centre pivot')
    # mid + bottom rails: beveled boxes, full length
    for i, z in enumerate((0.55, 0.15)):
        r = box('RailBar%d' % i, (0, 0, z), (4.0, 0.06, 0.08), rmat, bevel=0.012, bseg=2)
        uv_planar(r)
        reg(r, (0, 0, z), '-', 'static; centre pivot')
    for i, px in enumerate((-1.5, -0.5, 0.5, 1.5)):
        post = box('Post%d' % i, (px, 0, 0.48), (0.09, 0.09, 0.96), rmat,
                   bevel=0.015, bseg=2)
        uv_planar(post)
        reg(post, (px, 0, 0.0), 'X/Y tilt', 'tilt about foot pivot')
        foot = box('Foot%d' % i, (px, 0, 0.025), (0.20, 0.14, 0.05), dmat,
                   bevel=0.008, bseg=2)
        uv_planar(foot)
        reg(foot, (px, 0, 0.0), '-', 'static; bottom centre pivot')
        # v3: 4 hex bolts on each foot plate
        for j, (bx, by) in enumerate(((0.07, 0.045), (-0.07, 0.045),
                                      (0.07, -0.045), (-0.07, -0.045))):
            bolt = hex_bolt('FootBolt%d_%d' % (i, j), (px + bx, by, 0.052),
                            dmat, r=0.012, depth=0.015, axis='Z')
            uv_planar(bolt)
            reg(bolt, (px + bx, by, 0.052), '-', 'bolt on Foot%d' % i)
        cap = cyl('Cap%d' % i, (px, 0, 0.985), 0.055, 0.03, amat, verts=12)
        uv_cyl(cap, 'Z', v_mode='meters')
        reg(cap, (px, 0, 0.985), '-', 'static; centre pivot')
        # v3: gusset plate under the handrail at each post
        gus = box('Gusset%d' % i, (px, 0, 0.87), (0.05, 0.05, 0.12), rmat,
                  bevel=0.008, bseg=2)
        uv_planar(gus)
        reg(gus, (px, 0, 0.87), '-', 'static; centre pivot')
        ring = torus('JointRing%d' % i, (px, 0, 0.55), 0.055, 0.014, rmat,
                     major_seg=14, minor_seg=6)
        uv_cyl(ring, 'Z', v_mode='meters')
        reg(ring, (px, 0, 0.55), '-', 'static; centre pivot')
        bring = torus('JointRingLow%d' % i, (px, 0, 0.15), 0.055, 0.014, rmat,
                      major_seg=14, minor_seg=6)
        uv_cyl(bring, 'Z', v_mode='meters')
        reg(bring, (px, 0, 0.15), '-', 'static; centre pivot')
        collar = torus('Collar%d' % i, (px, 0, 0.90), 0.055, 0.012, rmat,
                       major_seg=14, minor_seg=6)
        uv_cyl(collar, 'Z', v_mode='meters')
        reg(collar, (px, 0, 0.90), '-', 'static; centre pivot')
    # v3: one diagonal brace per bay, alternating direction (post to post)
    bays = [(-1.5, -0.5, 0.18, 0.52), (-0.5, 0.5, 0.52, 0.18), (0.5, 1.5, 0.18, 0.52)]
    for i, (x0, x1, z0, z1) in enumerate(bays):
        br = strut('Brace%d' % i, (x0, 0, z0), (x1, 0, z1), 0.022, rmat, verts=10)
        uv_cyl(br, 'X', v_mode='meters')
        reg(br, ((x0 + x1) / 2, 0, (z0 + z1) / 2), '-', 'static; midpoint pivot')
    return parts

# ============================================================ MOD_Pylon_A
# 0.65 x 0.65 x 3.20 — deck support pylon. Origin: top centre (z=0 top, -3.20 bottom).
# v3: BasePlate + BaseFlare + Column + CapPlate + Lug0..3 + Collar0..2 (+Thin)
# + Shells (all barnacles joined into ONE mesh) + CapBolt0..3 + BaseBolt0..3
# + SeamStrip0..3 (taper-following grooves) + SignalBand + TopSocket (flush;
# a lifting eye would break the z=0 top anchor, so the mount is a socket).
# Pivots: base/column at bottom centre (0,0,-3.2), cap/eye at top (0,0,0),
# shells at the barnacle-zone centre (0,0,-2.6), rest at centre.
def build_pylon(m):
    pmat, dmat, amat = m['Pylon'], m['Dark'], m['Accent']
    parts = []

    def reg(obj, pivot, axis, note):
        parts.append((obj, Vector(pivot), axis, note))
        return obj

    # tapered square column: 4-sided cone, bottom 0.55 -> top 0.65 wide
    col = cone('Column', (0, 0, -1.6), 0.389, 0.460, 3.2, pmat, verts=4,
               rot=(0, 0, math.radians(45)))
    bevel_apply(col, 0.02, 2)
    uv_planar(col, v_norm=(-3.2, 0.0))
    reg(col, (0, 0, -3.2), 'X/Y tilt', 'tilt about base pivot')
    # top cap plate (dark) + side lugs on the cap
    cap = box('CapPlate', (0, 0, -0.04), (0.66, 0.66, 0.08), dmat, bevel=0.01, bseg=2)
    uv_planar(cap)
    reg(cap, (0, 0, 0.0), '-', 'static; top centre pivot')
    for i, (lx, ly) in enumerate(((0.29, 0), (-0.29, 0), (0, 0.29), (0, -0.29))):
        lug = box('Lug%d' % i, (lx, ly, -0.04), (0.08, 0.08, 0.08), dmat,
                  bevel=0.008, bseg=2)
        uv_planar(lug)
        reg(lug, (lx, ly, -0.04), '-', 'static; centre pivot')
    # v3: 4 hex bolts on the cap plate top (flush: depth 0.01, centre z=-0.005,
    # so the pylon top stays exactly at z=0 — the anchor plane)
    for i, (bx, by) in enumerate(((0.22, 0.22), (-0.22, 0.22),
                                  (0.22, -0.22), (-0.22, -0.22))):
        bolt = hex_bolt('CapBolt%d' % i, (bx, by, -0.005), dmat,
                        r=0.015, depth=0.01, axis='Z')
        uv_planar(bolt)
        reg(bolt, (bx, by, -0.005), '-', 'bolt on CapPlate (flush with top)')
    # v3: recessed top socket (dark disc, flush with the cap top) — a lifting
    # eye would stick 0.18 m above z=0 and break the top anchor + height spec,
    # so the mount point is a flush socket instead
    sock = cyl('TopSocket', (0, 0, -0.005), 0.09, 0.01, dmat, verts=16,
               smooth=False)
    uv_planar(sock)
    reg(sock, (0, 0, -0.005), '-', 'flush mounting socket on CapPlate')
    # collar bands (width follows taper)
    for i, (z, w) in enumerate(((-0.6, 0.65), (-1.6, 0.62), (-2.6, 0.59))):
        c = box('Collar%d' % i, (0, 0, z), (w, w, 0.10), pmat, bevel=0.01, bseg=2)
        uv_planar(c, v_norm=(-3.2, 0.0))
        reg(c, (0, 0, z), '-', 'static; centre pivot')
        thin = box('CollarThin%d' % i, (0, 0, z + 0.14), (w + 0.005, w + 0.005, 0.03),
                   dmat, bevel=0.005, bseg=2)
        uv_planar(thin, v_norm=(-3.2, 0.0))
        reg(thin, (0, 0, z + 0.14), '-', 'static; centre pivot')
    # v3: signal band (accent) wrapped around the column at z=-2.0
    # column face distance at z=-2.0 is 0.294; band boxes sit 0.006 proud
    for i, (bx, by, dims) in enumerate((
            (0, 0.297, (0.608, 0.012, 0.04)),
            (0, -0.297, (0.608, 0.012, 0.04)),
            (0.297, 0, (0.012, 0.608, 0.04)),
            (-0.297, 0, (0.012, 0.608, 0.04)))):
        band = box('SignalBand%d' % i, (bx, by, -2.0), dims, amat,
                   bevel=0.004, bseg=1)
        uv_planar(band, v_norm=(-3.2, 0.0))
        reg(band, (bx, by, -2.0), '-', 'static; accent wrap band')
    # v3: vertical seam strips on the column faces between collar0 and collar1
    # (short, so the 0.9 deg taper stays inside the 0.012 strip depth)
    for i, (sx, sy, rot) in enumerate(((0.310, 0, 0), (-0.310, 0, 0),
                                      (0, 0.310, math.radians(90)),
                                      (0, -0.310, math.radians(90)))):
        s = box('SeamStrip%d' % i, (sx, sy, -1.1), (0.012, 0.015, 0.7), dmat,
                bevel=0.004, bseg=1, rot=(0, 0, rot))
        uv_planar(s, v_norm=(-3.2, 0.0))
        reg(s, (sx, sy, -1.1), '-', 'static; groove line on Column face')
    # base flare
    flare = cone('BaseFlare', (0, 0, -3.02), 0.46, 0.42, 0.35, pmat, verts=4,
                 rot=(0, 0, math.radians(45)))
    bevel_apply(flare, 0.015, 2)
    uv_planar(flare, v_norm=(-3.2, 0.0))
    reg(flare, (0, 0, -3.2), '-', 'static; bottom centre pivot')
    base = box('BasePlate', (0, 0, -3.17), (0.64, 0.64, 0.06), dmat, bevel=0.01, bseg=2)
    uv_planar(base, v_norm=(-3.2, 0.0))
    reg(base, (0, 0, -3.2), '-', 'static; bottom centre pivot')
    # v3: 4 hex bolts on the base plate top
    for i, (bx, by) in enumerate(((0.24, 0.24), (-0.24, 0.24),
                                  (0.24, -0.24), (-0.24, -0.24))):
        bolt = hex_bolt('BaseBolt%d' % i, (bx, by, -3.135), dmat,
                        r=0.015, depth=0.02, axis='Z')
        uv_planar(bolt, v_norm=(-3.2, 0.0))
        reg(bolt, (bx, by, -3.135), '-', 'bolt on BasePlate')
    # barnacle clusters on the lower column faces (world-z planar UV -> barnacle zone)
    # v3: joined into ONE mesh 'Shells' (+ 12 sparse ones higher up, z -1.5..-2.05)
    shells = []
    for i in range(40):
        face = i % 4
        z = -2.15 - R.random() * 0.95
        w = 0.65 - 0.10 * (0 - z) / 3.2  # local column width at z
        along = (R.random() - 0.5) * (w - 0.16)
        r = 0.035 + R.random() * 0.025
        if face == 0:
            loc = (w / 2 - 0.03, along, z)
        elif face == 1:
            loc = (-w / 2 + 0.03, along, z)
        elif face == 2:
            loc = (along, w / 2 - 0.03, z)
        else:
            loc = (along, -w / 2 + 0.03, z)
        b = ico('Barnacle%d' % i, loc, r, pmat, subdiv=1 if i % 3 == 0 else 0)
        b.scale = (1.0, 1.0, 0.55)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        uv_planar(b, v_norm=(-3.2, 0.0))
        shells.append(b)
    for i in range(12):
        face = i % 4
        z = -1.50 - R.random() * 0.55
        w = 0.65 - 0.10 * (0 - z) / 3.2
        along = (R.random() - 0.5) * (w - 0.20)
        r = 0.025 + R.random() * 0.02
        if face == 0:
            loc = (w / 2 - 0.03, along, z)
        elif face == 1:
            loc = (-w / 2 + 0.03, along, z)
        elif face == 2:
            loc = (along, w / 2 - 0.03, z)
        else:
            loc = (along, -w / 2 + 0.03, z)
        b = ico('BarnacleHi%d' % i, loc, r, pmat, subdiv=0)
        b.scale = (1.0, 1.0, 0.55)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        uv_planar(b, v_norm=(-3.2, 0.0))
        shells.append(b)
    sh = join_objs(shells, 'Shells')
    reg(sh, (0, 0, -2.6), '-', '52 barnacles on Column faces; zone centre pivot')
    return parts

# ============================================================ MOD_Pipe_A
# 4.00 x 0.64 x 0.64 — straight water pipe, axis X, origin on axis centre.
# v3: Tube + FlangeL/R + EndLipL/R + Clamp0..2 + WeldSeam + ValveBody/Stem/
# Handle/Spoke0..1/Hub (end-mounted gate wheel on +X: a top valve would add
# 0.3 m to the 0.64 m height budget) + FlangeRingL/R + WeldRing0/1 + DataPlate.
# Pivots: tube/clamps/rings at centre (0,0,0); flanges at their centres;
# valve parts at the hub (2.10, 0, 0), handle spins about Blender X (= Unity X).
def build_pipe(m):
    pmat, fmat, amat = m['Pipe'], m['Flange'], m['Accent']
    parts = []

    def reg(obj, pivot, axis, note):
        parts.append((obj, Vector(pivot), axis, note))
        return obj

    dense = []
    for i in range(21):
        dense.append(Vector((-2.0 + i * 0.2, 0, 0)))
    main = tube('Tube', dense, [0.28] * 21, 36, pmat, ridge=0.0, seed=5,
                uv_mode='length', tip_extend=0.0)
    reg(main, (0, 0, 0), '-', 'static; centre pivot (axis X)')
    for i, sx in enumerate((-1, 1)):
        fl = cyl('Flange%s' % ('L' if sx < 0 else 'R'), (sx * 1.85, 0, 0),
                 0.32, 0.08, fmat, verts=24, rot=(0, math.radians(90), 0))
        uv_cyl(fl, 'X', v_mode='meters')
        reg(fl, (sx * 1.85, 0, 0), '-', 'static; centre pivot')
        lip = torus('EndLip%s' % ('L' if sx < 0 else 'R'), (sx * 1.98, 0, 0),
                    0.26, 0.025, fmat, major_seg=20, minor_seg=6,
                    rot=(0, math.radians(90), 0))
        uv_cyl(lip, 'X', v_mode='meters')
        reg(lip, (sx * 1.98, 0, 0), '-', 'static; centre pivot')
        # v3: raised gasket ring line on the flange outer face
        fr = torus('FlangeRing%s' % ('L' if sx < 0 else 'R'), (sx * 1.895, 0, 0),
                   0.30, 0.008, fmat, major_seg=24, minor_seg=5,
                   rot=(0, math.radians(90), 0))
        uv_cyl(fr, 'X', v_mode='meters')
        reg(fr, (sx * 1.895, 0, 0), '-', 'static; centre pivot')
    for i, cx in enumerate((-1.0, 0.0, 1.0)):
        band = torus('Clamp%d' % i, (cx, 0, 0), 0.29, 0.02, fmat,
                     major_seg=24, minor_seg=6, rot=(0, math.radians(90), 0))
        uv_cyl(band, 'X', v_mode='meters')
        reg(band, (cx, 0, 0), '-', 'static; centre pivot')
    seam = box('WeldSeam', (0, 0, 0.282), (4.0, 0.03, 0.015), pmat, bevel=0.005, bseg=2)
    uv_planar(seam)
    reg(seam, (0, 0, 0.282), '-', 'static; centre pivot')
    # v3: circumferential weld beads around the tube
    for i, wx in enumerate((-0.6, 0.6)):
        wr = torus('WeldRing%d' % i, (wx, 0, 0), 0.282, 0.008, pmat,
                   major_seg=28, minor_seg=5, rot=(0, math.radians(90), 0))
        uv_cyl(wr, 'X', v_mode='meters')
        reg(wr, (wx, 0, 0), '-', 'static; centre pivot')
    # v3: small data plate on top of the tube (centreline-embedded 0.002
    # into the tube so it sits on the curved surface, not floating)
    plate = box('DataPlate', (0.8, 0, 0.283), (0.30, 0.12, 0.01), fmat,
                bevel=0.004, bseg=1)
    uv_planar(plate)
    reg(plate, (0.8, 0, 0.283), '-', 'static; centre pivot')
    # v3: end gate valve on +X (wheel plane YZ, spins about Blender X)
    vb = cyl('ValveBody', (2.02, 0, 0), 0.07, 0.05, fmat, verts=16,
             rot=(0, math.radians(90), 0))
    uv_cyl(vb, 'X', v_mode='meters')
    reg(vb, (2.02, 0, 0), '-', 'static; centre pivot')
    vs = cyl('ValveStem', (2.06, 0, 0), 0.02, 0.06, fmat, verts=10,
             rot=(0, math.radians(90), 0))
    uv_cyl(vs, 'X', v_mode='meters')
    reg(vs, (2.06, 0, 0), '-', 'static; centre pivot')
    vh = torus('ValveHandle', (2.10, 0, 0), 0.11, 0.014, amat,
               major_seg=20, minor_seg=6, rot=(0, math.radians(90), 0))
    uv_cyl(vh, 'X', v_mode='meters')
    reg(vh, (2.10, 0, 0), 'X spin', 'spin about Blender X (= Unity X, pipe axis) to open/close')
    for i, ang in enumerate((0, 90)):
        sp = box('ValveSpoke%d' % i, (2.10, 0, 0), (0.015, 0.20, 0.015), amat,
                 bevel=0.004, bseg=1, rot=(math.radians(ang), 0, 0))
        uv_planar(sp)
        reg(sp, (2.10, 0, 0), 'X spin', 'spoke of ValveHandle; spins with it')
    hub = cyl('ValveHub', (2.10, 0, 0), 0.035, 0.04, fmat, verts=12,
              rot=(0, math.radians(90), 0))
    uv_cyl(hub, 'X', v_mode='meters')
    reg(hub, (2.10, 0, 0), 'X spin', 'hub of ValveHandle; spins with it')
    return parts

MODELS = [
    ('SEA_Coral_A', (2.40, 1.60, 2.10), 14000, build_coral,
     {'Coral': ('coral', 0.9), 'RockC': ('rockc', 1.0)}, 'ground', 0,
     '굵은 파이프 산호 5개(폴립 컵 5개·곁가지 10개) + 새싹 3개 + 위성 바위 3개 + 자갈 4개가 바위 돋움에 붙은 군락. 위 밝은 조개색·금색 끝, 아래 차가운 청록 그라데이션은 알베도 텍스처에 포함.'),
    ('SEA_Rock_A', (3.20, 2.60, 1.80), 6000, build_rock,
     {'Rock': ('rock', 1.0)}, 'ground', 0,
     '현무암 3덩이(플랫 셰이딩 깎인 면) + 돌출 선반 1개 + 자갈 8개 + 파편 5개. 바닥 흰 물때 띠는 알베도 텍스처의 v 밴드(높이 10~20%, v3에서 경계 부드럽게).'),
    ('MOD_Fascia_A', (4.00, 0.22, 0.80), 6000, build_fascia,
     {'Fascia': ('fascia', 0.8), 'Dark': ('dark', 0.8)}, 'fascia', 1,
     '데크 옆판. X 4m 반복, 원점 윗변·뒷면 중앙, +Z(Unity) 바깥쪽. 플랭크 4단 + 노징 + 배튼 8개 + 볼트 16개 + 이음매 8개 + 하단 마찰대.'),
    ('MOD_Rail_A', (4.00, 0.14, 1.00), 6000, build_rail,
     {'Rail': ('rail', 0.8), 'Dark': ('dark', 0.8), 'Accent': ('accent', 0.8)}, 'rail', 1,
     '잔교 난간. X 4m 반복, 원점 하단 중앙. 양 끝 0.1m는 가로대만. 손잡이 끝 볼 2개 + 발판 볼트 16개 + 거싯 4개 + 대각 브레이스 3개.'),
    ('MOD_Pylon_A', (0.65, 0.65, 3.20), 5000, build_pylon,
     {'Pylon': ('pylon', 0.9), 'Dark': ('dark', 0.8), 'Accent': ('accent', 0.8)}, 'pylon', 0,
     '데크 지지 기둥. 원점 윗면 중앙. 아래 조개 무리 52개(단일 Shells 메시) + 신호 띠 + 이음매 홈 4개 + 캡/베이스 볼트 8개 + 윗면 소켓.'),
    ('MOD_Pipe_A', (4.00, 0.64, 0.64), 6000, build_pipe,
     {'Pipe': ('pipe', 0.8), 'Flange': ('flange', 0.8), 'Accent': ('accent', 0.8)}, 'pipe', 0,
     '담수관 직선. 중심축 X, 원점 축 중앙. 양 끝 외경 0.56m, 플랜지 외경 0.64m. +X 끝에 게이트 밸브 휠(손잡이) + 용접 링 2개 + 플랜지 링 2개 + 데이터판.'),
]

# ============================================================ deliver (v3)
def organize(mid, parts):
    """v3: per-part scale-apply, set pivots, create root empty <ID> at the
    origin, move everything into a collection named <ID>, parent parts to
    the root. Returns (root, part_info) with per-part tri counts."""
    # scale-apply (location/rotation stay as built — they ARE the placement)
    for (obj, pivot, axis, note) in parts:
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bpy.ops.object.select_all(action='DESELECT')
    # pivots
    for (obj, pivot, axis, note) in parts:
        set_pivot(obj, pivot)
    # root empty + collection
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0))
    root = bpy.context.active_object
    root.name = mid
    root.empty_display_size = 0.3
    coll = bpy.data.collections.new(mid)
    bpy.context.scene.collection.children.link(coll)
    sc_coll = bpy.context.scene.collection
    for o in [root] + [p[0] for p in parts]:
        coll.objects.link(o)
        if any(x is o for x in sc_coll.objects):
            sc_coll.objects.unlink(o)
        if o is not root:
            o.parent = root
            o.matrix_parent_inverse.identity()
    info = []
    for (obj, pivot, axis, note) in parts:
        me = obj.data
        me.calc_loop_triangles()
        info.append({'name': obj.name, 'tris': len(me.loop_triangles),
                     'pivot': [round(v, 3) for v in pivot],
                     'axis': axis, 'note': note,
                     'mats': [m.name if m else None for m in me.materials]})
    return root, info

def render_view(path, cam_loc, target, res):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = path
    bpy.ops.object.camera_add(location=cam_loc)
    cam = bpy.context.active_object
    d = Vector(target) - Vector(cam_loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

def add_lights_ground(cx, cy, cz, gz):
    bpy.ops.object.light_add(type='SUN', location=(cx + 3, cy - 4, cz + 6))
    sun = bpy.context.active_object
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    bpy.ops.object.light_add(type='AREA', location=(cx - 3, cy + 3, cz + 4))
    a = bpy.context.active_object
    a.data.energy = 300
    a.data.shape = 'DISK'
    a.data.size = 3
    bpy.ops.object.light_add(type='AREA', location=(cx, cy - 5, cz + 2))
    a2 = bpy.context.active_object
    a2.data.energy = 120
    a2.data.shape = 'DISK'
    a2.data.size = 3
    bpy.ops.mesh.primitive_plane_add(size=16, location=(cx, cy, gz - 0.001))
    g = bpy.context.active_object
    g.name = 'Ground'
    gm = bpy.data.materials.new('GroundMat')
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (0.55, 0.58, 0.62, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.95
    g.data.materials.append(gm)

def deliver(mid, dims, target, build, matspec, anchor, repeat, notes):
    new_scene()
    mats = {}
    for name, (base, nstr) in matspec.items():
        mats[name] = pbr_mat(name, mid, base, normal_strength=nstr)
    parts = build(mats)
    root, info = organize(mid, parts)
    bpy.context.view_layer.update()  # parenting changes matrix_world; refresh before measuring
    tris = sum(p['tris'] for p in info)
    b, mn, mx = bounds()
    base = os.path.join(ROOT, mid)
    os.makedirs(base + '/source', exist_ok=True)
    os.makedirs(base + '/export', exist_ok=True)
    os.makedirs(base + '/preview', exist_ok=True)
    # copy this script into source/
    try:
        import shutil
        shutil.copy('/tmp/quality_B.py', base + '/source/' + mid + '.py')
    except Exception as e:
        print('COPY_SCRIPT_FAIL', e)
    bpy.ops.wm.save_as_mainfile(filepath=base + '/source/' + mid + '.blend')
    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True)
    for (obj, pivot, axis, note) in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.fbx(
        filepath=base + '/export/' + mid + '.fbx', use_selection=True,
        object_types={'MESH', 'EMPTY'},
        axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL',
        use_space_transform=True, bake_space_transform=True,
        use_triangles=True, bake_anim=False, add_leaf_bones=False,
        colors_type='LINEAR', mesh_smooth_type='FACE')
    # Eevee preview (ground + lights added AFTER export)
    cx, cy, cz = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, (mn[2] + mx[2]) / 2
    size = max(b[0], b[1], b[2])
    d = size * 2.2
    add_lights_ground(cx, cy, cz, mn[2])
    pv = base + '/preview'
    render_view(pv + '/%s_front.png' % mid, (cx, cy - d, cz), (cx, cy, cz), (600, 600))
    render_view(pv + '/%s_side.png' % mid, (cx + d, cy, cz), (cx, cy, cz), (600, 600))
    render_view(pv + '/%s_rear34.png' % mid, (cx + d * 0.7, cy + d * 0.7, cz + d * 0.45),
                (cx, cy, cz), (600, 600))
    render_view(pv + '/%s_thumb.png' % mid, (cx, cy - d, cz), (cx, cy, cz), (96, 64))
    subprocess.run(['/usr/bin/python3', '/home/hatch/jellydrift/scripts/compose_preview.py',
                    pv, mid], check=True)
    texfiles = sorted(os.listdir(base + '/export/textures'))
    meas = {'id': mid, 'dims_spec': list(dims),
            'dims_meas': [round(v, 3) for v in b],
            'min': [round(v, 3) for v in mn], 'max': [round(v, 3) for v in mx],
            'tris': tris, 'target': target, 'mats': list(mats.keys()),
            'textures': texfiles, 'anchor': anchor, 'repeat': repeat,
            'parts': info}
    with open(base + '/source/measurements.json', 'w') as f:
        json.dump(meas, f, indent=2, ensure_ascii=False)
    # ---- README v3 ----
    part_rows = '\n'.join(
        '- `%s`: %d tri, 피벗 Blender (%.2f, %.2f, %.2f), 회전축 %s — %s' % (
            p['name'], p['tris'], p['pivot'][0], p['pivot'][1], p['pivot'][2],
            p['axis'], p['note']) for p in info)
    with open(base + '/README.md', 'w') as f:
        f.write('# %s (퀄리티 패스 v3 — 리깅 친화 구조, 2026-12-17)\n\n' % mid)
        f.write('## 개요\n%s\n\n' % notes)
        f.write('## 제작\n')
        f.write('- 제작 도구: Blender 4.2.16 LTS (헤드리스, `~/blender/blender`), Blender Python(bpy) 스크립트로 신규 모델링\n')
        f.write('- 생성 스크립트: `source/%s.py` (공유 빌드 스크립트 `quality_B.py`, 6종 통합 — v2 `rebuild_B.py`의 후속)\n' % mid)
        f.write('- 사용한 소스: 외부 소스 없음. 기존 게임의 캐릭터·마크·무기·지도를 베끼거나 추출하지 않았고, 전부 새로 모델링했다. 이용 조건 문제 없음.\n')
        f.write('- v3 변경: 단일 Body 조인 폐기 → 기능별 분리 메시 + 루트 Empty `%s` + 컬렉션 `%s`. 모디파이어는 전부 적용됨(미적용 모디파이어 없음). 생성 스크립트는 고정 시드로 결정적 동작.\n' % (mid, mid))
        f.write('- 고정 문자·숫자·실존 로고·워터마크 없음. 작은 나사 수십 개는 생략.\n\n')
        f.write('## 실측\n')
        f.write('- 지정 치수: %.2f x %.2f x %.2f m (폭 x 깊이 x 높이)\n' % dims)
        f.write('- 실제 치수: %.3f x %.3f x %.3f m (오차 %.1f%% / %.1f%% / %.1f%%)\n' % (
            b[0], b[1], b[2],
            abs(b[0] - dims[0]) / dims[0] * 100,
            abs(b[1] - dims[1]) / dims[1] * 100,
            abs(b[2] - dims[2]) / dims[2] * 100))
        f.write('- 삼각형 수: %d (상한 %d, v2 대비 증가 — 퀄리티 패스)\n' % (tris, target))
        f.write('- 메시 수: %d개 (부품별 분리, 아래 목록 참조)\n' % len(info))
        f.write('- 재질: %s\n' % ', '.join(mats.keys()))
        f.write('- 텍스처 (`export/textures/`): %s\n' % ', '.join(texfiles))
        f.write('- UV: UVMap 1세트. 텍스처는 절차적 생성(numpy fbm 노이즈 → PNG) 후 이미지 텍스처로 적용(알베도 sRGB, 러프니스·메탈릭·노멀 Non-Color). v3에서 variation 강화(texgen_B_v3.py, 파일명·크기·v 규칙 동일).\n')
        f.write('- 원점: %s (루트 Empty `%s` 위치 (0,0,0), 회전 (0,0,0), 스케일 (1,1,1)). Unity Y-up, +Z 정면.\n\n' % (anchor, mid))
        f.write('## 부품 목록 (리깅·수정용)\n')
        f.write('- 구조: 루트 Empty `%s` 아래 부품 메시 %d개가 직접 자식으로 붙어 있음. 각 부품의 오브젝트 원점이 피벗이다. 기본 이름(Cube.001 등) 없음.\n' % (mid, len(info)))
        f.write('- 회전축 표기는 Blender 기준. FBX 내보내기(axis_forward \'-Z\', axis_up \'Y\')에서 Blender X→Unity X, Blender Y→Unity -Z, Blender Z→Unity Y로 매핑된다.\n')
        f.write(part_rows + '\n')
        f.write('- 의도적 분리: 모든 부품은 다른 부품과 맞닿아 있거나(볼트·링·컵 등 부착물) 지면에 닿아 있다. 떠 있는 부품은 없다(검수에서 접촉 검사). Shells(Pylon)는 52개 조개가 하나의 메시로 합쳐진 것으로, 각각이 Column 면에 붙어 있다.\n\n')
        f.write('## 소켓 (Unity 기준 위치)\n없음.\n\n')
        f.write('## 가동부\n')
        f.write('- 회전하는 가동부(관절·애니메이션 클립)는 없다. 전부 정지 장식이다.\n')
        f.write('- 다만 피벗이 잡혀 있어 Unity에서 바로 돌릴 수 있는 부품: MOD_Pipe_A의 ValveHandle/ValveSpoke0/1/ValveHub(Blender X축 = Unity X축, 파이프 축), SEA_Coral_A의 Branch/Twig/Sprout(베이스 피벗에서 X/Y 흔들림). 나머지 부품은 정적이며 피벗은 수정·교체용 기준점이다.\n\n')
        f.write('## 아스트라 인계 노트 (PC에서 이어받을 때)\n')
        f.write('- 열 파일: `source/%s.blend` — 컬렉션 `%s` 안에 루트 Empty `%s` + 부품 메시. Ground·라이트·카메라는 미리보기용으로만 쓰고 .blend에는 저장하지 않았다.\n' % (mid, mid, mid))
        f.write('- 재생성: `source/%s.py`는 6종 통합 스크립트 `quality_B.py`의 사본이다. 한 종만 다시 만들려면 스크립트 끝의 MODELS 목록에서 해당 종만 남기고 voice-vm-1에서 `~/blender/blender -b --python quality_B.py`로 실행한다. 텍스처는 `texgen_B_v3.py`로 먼저 만들어야 한다(경로 `~/jellydrift/IncomingArt/<ID>/export/textures/`).\n' % mid)
        f.write('- 수정 시: 부품 단위로 선택·이동·교체하면 된다. 치수·앵커·반복 이음(3개 연결 틈 0.00m)은 verify_B3.py가 다시 검사한다. 재질 이름(Pipe/Flange/Accent 등)과 텍스처 파일명은 바꾸지 말 것.\n')
        f.write('- 이전 버전 백업: `source/backup_pre_quality/` (v2 .blend/.py/.fbx/README + 텍스처).\n\n')
        f.write('## 파일\n')
        f.write('- `source/%s.blend` (+ 생성 스크립트 `source/%s.py` + 실측 `source/measurements.json`)\n' % (mid, mid))
        f.write('- `export/%s.fbx` (지정 내보내기 설정: use_selection, MESH/EMPTY, axis_forward \'-Z\', axis_up \'Y\', FBX_SCALE_ALL, use_triangles, colors LINEAR, mesh_smooth_type FACE)\n' % mid)
        f.write('- `export/textures/` PBR 텍스처 PNG (알베도·러프니스·메탈릭·노멀, 재질별 4장)\n')
        f.write('- `preview/%s.png` (1200x800, Eevee, 정면·측면·뒤 3/4·96px 축소 모습, 배경 중간 명도 청회색 #6E7F92)\n\n' % mid)
        f.write('## 검수 (FBX 재가져오기, 빈 씬)\n')
        f.write('- 방법: `~/jellydrift/scripts/verify_B3.py` 로 내보낸 FBX를 새 빈 씬에 다시 가져와 확인(검수 스크립트 실행 후 아래에 결과 추가).\n')
        f.write('- 미검증: Unity 에디터에서의 최종 가져오기 표시는 이 VM에 Unity가 없어 확인하지 못했다.\n')
    RESULTS.append(meas)
    print('DELIVER', mid, 'tris', tris, 'target', target, 'parts', len(info),
          'bounds', [round(v, 3) for v in b], 'min', [round(v, 3) for v in mn],
          'max', [round(v, 3) for v in mx])

for (mid, dims, target, build, matspec, anchor, repeat, notes) in MODELS:
    deliver(mid, dims, target, build, matspec, anchor, repeat, notes)

with open('/tmp/results_quality_B.json', 'w') as f:
    json.dump(RESULTS, f, indent=2, ensure_ascii=False)
print('QUALITY_B_DONE', json.dumps(RESULTS, ensure_ascii=False))
