# JellyDrift Group B rebuild v2 — new rules (2026-12-17 user final):
# tri budget abolished (~10x old), PBR textures (procedural PNG: albedo/rough/
# metal/normal), smooth shading + subdivision + bevel, Eevee preview.
# Models: SEA_Coral_A, SEA_Rock_A, MOD_Fascia_A, MOD_Rail_A, MOD_Pylon_A, MOD_Pipe_A.
# Run inside Blender: ~/blender/blender -b --python rebuild_B.py
# Textures must already exist (texgen_B.py) under <ID>/export/textures/.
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
def build_coral(m):
    rock_mat, coral_mat = m['RockC'], m['Coral']
    rock = ico('RockBase', (0, 0, 0.12), 1.0, rock_mat, subdiv=4)
    rock.dimensions = (2.40, 1.60, 0.85)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    displace(rock, 0.09, 1.6, seed=3)
    flatten_bottom(rock, 0.0)
    uv_cyl(rock, 'Z', v_mode='norm', zmin=0.0, zmax=0.55)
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
        tube('Branch%d' % bi, spine, radii, 18, coral_mat, ridge=0.05, seed=bi * 3)
        # side twigs
        for tw in range(ntwig):
            tt = 0.42 + tw * 0.22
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
            tube('Twig%d_%d' % (bi, tw), tspine, tradii, 10, coral_mat,
                 ridge=0.04, seed=bi * 7 + tw)
    # sprouts on the rock
    for si, (sx, sy, sh) in enumerate(((0.15, -0.15, 0.30), (-0.45, 0.35, 0.26),
                                       (0.85, 0.25, 0.22))):
        sbase = Vector((sx, sy, 0.38))
        stip = sbase + Vector((0.05 * (si - 1), 0.04, sh))
        sctrl = sbase.lerp(stip, 0.5) + Vector((0, 0, 0.03))
        sspine = bezier_spine(sbase, stip, sctrl, 8)
        sradii = [0.05 * (1 - t) ** 0.7 + 0.016 for t in
                  [i / 8 for i in range(9)]]
        tube('Sprout%d' % si, sspine, sradii, 10, coral_mat, ridge=0.04, seed=40 + si)

# ============================================================ SEA_Rock_A
# 3.20 x 2.60 x 1.80 — three basalt boulders + pebbles, white tide band in texture.
def build_rock(m):
    rock_mat = m['Rock']
    specs = [
        ((-0.55, 0.10, 0.72), (1.05, 1.30, 0.95), 0.12, 4, 5),
        ((0.85, -0.30, 0.48), (0.75, 0.85, 0.72), 0.10, 4, 11),
        ((0.35, 0.80, 0.32), (0.55, 0.55, 0.45), 0.08, 3, 17),
    ]
    for i, (loc, dims, amp, subdiv, seed) in enumerate(specs):
        b = ico('Boulder%d' % i, loc, 1.0, rock_mat, subdiv=subdiv)
        b.dimensions = (dims[0] * 2, dims[1] * 2, dims[2] * 2)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        displace(b, amp, 1.4, seed=seed)
        flatten_bottom(b, 0.0)
        mn_z = loc[2] - dims[2]
        uv_cyl(b, 'Z', v_mode='norm', zmin=0.0, zmax=loc[2] + dims[2] + amp)
    for i, (px, py, pr) in enumerate(((-1.15, -0.75, 0.22), (1.35, 0.45, 0.18),
                                      (-0.05, 1.15, 0.16), (0.15, -1.05, 0.20),
                                      (1.25, -0.95, 0.14), (-1.35, 0.55, 0.15))):
        p = ico('Pebble%d' % i, (px, py, pr * 0.55), pr, rock_mat, subdiv=2)
        displace(p, pr * 0.25, 2.0, seed=30 + i)
        flatten_bottom(p, 0.0)
        uv_cyl(p, 'Z', v_mode='norm', zmin=0.0, zmax=pr * 1.2)

# ============================================================ MOD_Fascia_A
# 4.00 x 0.22 x 0.80 — deck side board. Origin: top edge, back centre.
# Blender: x +-2, y -0.22 (front) .. 0 (back), z -0.80 .. 0 (top).
def build_fascia(m):
    fmat, dmat = m['Fascia'], m['Dark']
    # 4 horizontal planks with gaps, slight alternating proud offset
    for i in range(4):
        zc = -0.0925 - i * 0.195
        p = box('Plank%d' % i, (0, -0.11, zc), (4.0, 0.22, 0.185), fmat,
                bevel=0.008, bseg=2)
        subsurf_apply(p, 1)
        uv_planar(p, v_offset=0.8)
    # rounded top nosing (full cylinder embedded at top front edge)
    nose = cyl('Nosing', (0, -0.20, -0.032), 0.025, 4.0, fmat, verts=16,
               rot=(0, math.radians(90), 0))
    uv_planar(nose, v_offset=0.8)
    # top cap rail
    cap = box('TopCap', (0, -0.11, -0.035), (4.0, 0.22, 0.07), fmat, bevel=0.01, bseg=2)
    uv_planar(cap, v_offset=0.8)
    # bottom drip edge (dark), angled
    drip = box('DripEdge', (0, -0.205, -0.76), (4.0, 0.03, 0.06), dmat,
               bevel=0.006, bseg=2, rot=(math.radians(18), 0, 0))
    uv_planar(drip, v_offset=0.8)
    # front battens every 0.5 m (8), proud of the front face
    for i, bx in enumerate((-1.75, -1.25, -0.75, -0.25, 0.25, 0.75, 1.25, 1.75)):
        b = box('Batten%d' % i, (bx, -0.224, -0.40), (0.07, 0.012, 0.76), fmat,
                bevel=0.005, bseg=2)
        uv_planar(b, v_offset=0.8)
    # groove strips between planks (recessed dark lines)
    for i in range(3):
        g = box('Groove%d' % i, (0, -0.218, -0.19 - i * 0.195), (4.0, 0.012, 0.02),
                dmat, bevel=0.003, bseg=1)
        uv_planar(g, v_offset=0.8)
    # back mounting rail (flush with back plane y=0)
    rail = box('BackRail', (0, -0.02, -0.65), (4.0, 0.04, 0.10), dmat, bevel=0.005, bseg=2)
    uv_planar(rail, v_offset=0.8)
    # end caps
    for i, sx in enumerate((-1, 1)):
        e = box('EndCap%d' % i, (sx * 1.97, -0.11, -0.40), (0.06, 0.22, 0.80), fmat,
                bevel=0.008, bseg=2)
        uv_planar(e, v_offset=0.8)

# ============================================================ MOD_Rail_A
# 4.00 x 0.14 x 1.00 — pier railing. Origin: bottom centre. Posts x=+-0.5,+-1.5.
def build_rail(m):
    rmat, dmat, amat = m['Rail'], m['Dark'], m['Accent']
    # top handrail: round tube, full length
    hand = cyl('Handrail', (0, 0, 0.95), 0.05, 4.0, rmat, verts=20,
               rot=(0, math.radians(90), 0))
    uv_cyl(hand, 'X', v_mode='meters')
    # mid + bottom rails: beveled boxes, full length
    for i, z in enumerate((0.55, 0.15)):
        r = box('RailBar%d' % i, (0, 0, z), (4.0, 0.06, 0.08), rmat, bevel=0.012, bseg=2)
        uv_planar(r)
    for i, px in enumerate((-1.5, -0.5, 0.5, 1.5)):
        post = box('Post%d' % i, (px, 0, 0.48), (0.09, 0.09, 0.96), rmat,
                   bevel=0.015, bseg=2)
        uv_planar(post)
        foot = box('Foot%d' % i, (px, 0, 0.025), (0.20, 0.14, 0.05), dmat,
                   bevel=0.008, bseg=2)
        uv_planar(foot)
        cap = cyl('Cap%d' % i, (px, 0, 0.985), 0.055, 0.03, amat, verts=12)
        uv_cyl(cap, 'Z', v_mode='meters')
        ring = torus('JointRing%d' % i, (px, 0, 0.55), 0.055, 0.014, rmat,
                     major_seg=14, minor_seg=6)
        uv_cyl(ring, 'Z', v_mode='meters')
        bring = torus('JointRingLow%d' % i, (px, 0, 0.15), 0.055, 0.014, rmat,
                      major_seg=14, minor_seg=6)
        uv_cyl(bring, 'Z', v_mode='meters')
        collar = torus('Collar%d' % i, (px, 0, 0.90), 0.055, 0.012, rmat,
                       major_seg=14, minor_seg=6)
        uv_cyl(collar, 'Z', v_mode='meters')

# ============================================================ MOD_Pylon_A
# 0.65 x 0.65 x 3.20 — deck support pylon. Origin: top centre (z=0 top, -3.20 bottom).
def build_pylon(m):
    pmat, dmat = m['Pylon'], m['Dark']
    # tapered square column: 4-sided cone, bottom 0.55 -> top 0.65 wide
    col = cone('Column', (0, 0, -1.6), 0.389, 0.460, 3.2, pmat, verts=4,
               rot=(0, 0, math.radians(45)))
    bevel_apply(col, 0.02, 2)
    uv_planar(col, v_norm=(-3.2, 0.0))
    # top cap plate (dark) + side lugs on the cap
    cap = box('CapPlate', (0, 0, -0.04), (0.66, 0.66, 0.08), dmat, bevel=0.01, bseg=2)
    uv_planar(cap)
    for i, (lx, ly) in enumerate(((0.29, 0), (-0.29, 0), (0, 0.29), (0, -0.29))):
        lug = box('Lug%d' % i, (lx, ly, -0.04), (0.08, 0.08, 0.08), dmat,
                  bevel=0.008, bseg=2)
        uv_planar(lug)
    # collar bands (width follows taper)
    for i, (z, w) in enumerate(((-0.6, 0.65), (-1.6, 0.62), (-2.6, 0.59))):
        c = box('Collar%d' % i, (0, 0, z), (w, w, 0.10), pmat, bevel=0.01, bseg=2)
        uv_planar(c, v_norm=(-3.2, 0.0))
        thin = box('CollarThin%d' % i, (0, 0, z + 0.14), (w + 0.005, w + 0.005, 0.03),
                   dmat, bevel=0.005, bseg=2)
        uv_planar(thin, v_norm=(-3.2, 0.0))
    # base flare
    flare = cone('BaseFlare', (0, 0, -3.02), 0.46, 0.42, 0.35, pmat, verts=4,
                 rot=(0, 0, math.radians(45)))
    bevel_apply(flare, 0.015, 2)
    uv_planar(flare, v_norm=(-3.2, 0.0))
    base = box('BasePlate', (0, 0, -3.17), (0.64, 0.64, 0.06), dmat, bevel=0.01, bseg=2)
    uv_planar(base, v_norm=(-3.2, 0.0))
    # barnacle clusters on the lower column faces (world-z planar UV -> barnacle zone)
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

# ============================================================ MOD_Pipe_A
# 4.00 x 0.64 x 0.64 — straight water pipe, axis X, origin on axis centre.
def build_pipe(m):
    pmat, fmat = m['Pipe'], m['Flange']
    spine = None  # straight pipe: dense spine below
    dense = []
    for i in range(21):
        dense.append(Vector((-2.0 + i * 0.2, 0, 0)))
    main = tube('PipeBody', dense, [0.28] * 21, 36, pmat, ridge=0.0, seed=5,
                uv_mode='length', tip_extend=0.0)
    for i, sx in enumerate((-1, 1)):
        fl = cyl('Flange%d' % i, (sx * 1.85, 0, 0), 0.32, 0.08, fmat, verts=24,
                 rot=(0, math.radians(90), 0))
        uv_cyl(fl, 'X', v_mode='meters')
        lip = torus('EndLip%d' % i, (sx * 1.98, 0, 0), 0.26, 0.025, fmat,
                    major_seg=20, minor_seg=6, rot=(0, math.radians(90), 0))
        uv_cyl(lip, 'X', v_mode='meters')
    for i, cx in enumerate((-1.0, 0.0, 1.0)):
        band = torus('Clamp%d' % i, (cx, 0, 0), 0.29, 0.02, fmat,
                     major_seg=24, minor_seg=6, rot=(0, math.radians(90), 0))
        uv_cyl(band, 'X', v_mode='meters')
    seam = box('WeldSeam', (0, 0, 0.282), (4.0, 0.03, 0.015), pmat, bevel=0.005, bseg=2)
    uv_planar(seam)

MODELS = [
    ('SEA_Coral_A', (2.40, 1.60, 2.10), 8500, build_coral,
     {'Coral': ('coral', 0.9), 'RockC': ('rockc', 1.0)}, 'ground', 0,
     '굵은 파이프 산호 5개 + 곁가지 7개 + 새싹 3개가 바위 돋움에 붙은 군락. 위 밝은 조개색·금색 끝, 아래 차가운 청록 그라데이션은 알베도 텍스처에 포함.'),
    ('SEA_Rock_A', (3.20, 2.60, 1.80), 3800, build_rock,
     {'Rock': ('rock', 1.0)}, 'ground', 0,
     '현무암 3덩이 + 자갈 6개. 바닥 흰 물때 띠는 알베도 텍스처의 v 밴드(높이 10~20%).'),
    ('MOD_Fascia_A', (4.00, 0.22, 0.80), 3200, build_fascia,
     {'Fascia': ('fascia', 0.8), 'Dark': ('dark', 0.8)}, 'fascia', 1,
     '데크 옆판. X 4m 반복, 원점 윗변·뒷면 중앙, +Z(Unity) 바깥쪽. 플랭크 4단 + 노징 + 배튼 8개.'),
    ('MOD_Rail_A', (4.00, 0.14, 1.00), 3200, build_rail,
     {'Rail': ('rail', 0.8), 'Dark': ('dark', 0.8), 'Accent': ('accent', 0.8)}, 'rail', 1,
     '잔교 난간. X 4m 반복, 원점 하단 중앙. 양 끝 0.1m는 가로대만.'),
    ('MOD_Pylon_A', (0.65, 0.65, 3.20), 2800, build_pylon,
     {'Pylon': ('pylon', 0.9), 'Dark': ('dark', 0.8)}, 'pylon', 0,
     '데크 지지 기둥. 원점 윗면 중앙. 아래 0.9m 조개 무리(지오메트리 26개 + 텍스처 군락).'),
    ('MOD_Pipe_A', (4.00, 0.64, 0.64), 3000, build_pipe,
     {'Pipe': ('pipe', 0.8), 'Flange': ('flange', 0.8)}, 'pipe', 0,
     '담수관 직선. 중심축 X, 원점 축 중앙. 양 끝 외경 0.56m, 플랜지 외경 0.64m.'),
]

# ============================================================ deliver
def join_body():
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    for o in meshes:
        apply_transforms(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    body = bpy.context.active_object
    body.name = 'Body'
    return body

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
    build(mats)
    body = join_body()
    tris = tri_count()
    b, mn, mx = bounds()
    base = os.path.join(ROOT, mid)
    os.makedirs(base + '/source', exist_ok=True)
    os.makedirs(base + '/export', exist_ok=True)
    os.makedirs(base + '/preview', exist_ok=True)
    # copy this script into source/
    try:
        import shutil
        shutil.copy('/tmp/rebuild_B.py', base + '/source/' + mid + '.py')
    except Exception as e:
        print('COPY_SCRIPT_FAIL', e)
    bpy.ops.wm.save_as_mainfile(filepath=base + '/source/' + mid + '.blend')
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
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
    with open(base + '/README.md', 'w') as f:
        f.write('# %s (재제작 v2 — 새 최종 기준, 2026-12-17)\n\n' % mid)
        f.write('## 개요\n%s\n\n' % notes)
        f.write('## 제작\n')
        f.write('- 제작 도구: Blender 4.2.16 LTS (헤드리스, `~/blender/blender`), Blender Python(bpy) 스크립트로 신규 모델링\n')
        f.write('- 생성 스크립트: `source/%s.py` (공유 빌드 스크립트 `rebuild_B.py`, 6종 통합)\n' % mid)
        f.write('- 사용한 소스: 외부 소스 없음. 기존 게임의 캐릭터·마크·무기·지도를 베끼거나 추출하지 않았고, 전부 새로 모델링했다. 이용 조건 문제 없음.\n')
        f.write('- 새 최종 기준: 삼각형 예산 상한 폐기(약 10배 수준으로 형태 재구성), 꼭짓점 색 폐기 → PBR 텍스처 사용, 스무스 셰이딩·서브디비전·베벨 적극 사용, Eevee 미리보기(조명·그림자).\n')
        f.write('- 고정 문자·숫자·실존 로고·워터마크 없음. 작은 나사 수십 개는 생략.\n\n')
        f.write('## 실측\n')
        f.write('- 지정 치수: %.2f x %.2f x %.2f m (폭 x 깊이 x 높이)\n' % dims)
        f.write('- 실제 치수: %.3f x %.3f x %.3f m (오차 %.1f%% / %.1f%% / %.1f%%)\n' % (
            b[0], b[1], b[2],
            abs(b[0] - dims[0]) / dims[0] * 100,
            abs(b[1] - dims[1]) / dims[1] * 100,
            abs(b[2] - dims[2]) / dims[2] * 100))
        f.write('- 삼각형 수: %d (목표 수준 ~%d, 구 예산의 약 10배)\n' % (tris, target))
        f.write('- 메시 수: 1 (Body, 단일 메시·복수 재질 슬롯)\n')
        f.write('- 재질: %s\n' % ', '.join(mats.keys()))
        f.write('- 텍스처 (`export/textures/`): %s\n' % ', '.join(texfiles))
        f.write('- UV: UVMap 1세트. 텍스처는 절차적 생성(numpy fbm 노이즈 → PNG) 후 이미지 텍스처로 적용(알베도 sRGB, 러프니스·메탈릭·노멀 Non-Color).\n')
        f.write('- 원점: %s (루트 Body 위치 (0,0,0), 회전 (0,0,0), 스케일 (1,1,1)). Unity Y-up, +Z 정면.\n\n' % anchor)
        f.write('## 소켓 (Unity 기준 위치)\n없음.\n\n')
        f.write('## 가동부\n없음. 전부 정지 장식이라 가동 각도·간섭 없음.\n\n')
        f.write('## 파일\n')
        f.write('- `source/%s.blend` (+ 생성 스크립트 `source/%s.py`)\n' % (mid, mid))
        f.write('- `export/%s.fbx` (지정 내보내기 설정: use_selection, MESH/EMPTY, axis_forward \'-Z\', axis_up \'Y\', FBX_SCALE_ALL, use_triangles, colors LINEAR, mesh_smooth_type FACE)\n' % mid)
        f.write('- `export/textures/` PBR 텍스처 PNG (알베도·러프니스·메탈릭·노멀, 재질별 4장)\n')
        f.write('- `preview/%s.png` (1200x800, Eevee, 정면·측면·뒤 3/4·96px 축소 모습, 배경 중간 명도 청회색 #6E7F92)\n\n' % mid)
        f.write('## 검수 (FBX 재가져오기, 빈 씬)\n')
        f.write('- 방법: `~/jellydrift/scripts/verify_B2.py` 로 내보낸 FBX를 새 빈 씬에 다시 가져와 확인(검수 스크립트 실행 후 결과 반영).\n')
        f.write('- 미검증: Unity 에디터에서의 최종 가져오기 표시는 이 VM에 Unity가 없어 확인하지 못했다.\n')
    RESULTS.append({'id': mid, 'dims_spec': list(dims),
                    'dims_meas': [round(v, 3) for v in b],
                    'tris': tris, 'target': target,
                    'mats': list(mats.keys()), 'textures': texfiles,
                    'anchor': anchor, 'repeat': repeat})
    print('DELIVER', mid, 'tris', tris, 'target', target,
          'bounds', [round(v, 3) for v in b], 'min', [round(v, 3) for v in mn],
          'max', [round(v, 3) for v in mx])

for (mid, dims, target, build, matspec, anchor, repeat, notes) in MODELS:
    deliver(mid, dims, target, build, matspec, anchor, repeat, notes)

with open('/tmp/results_rebuild_B.json', 'w') as f:
    json.dump(RESULTS, f, indent=2, ensure_ascii=False)
print('REBUILD_B_DONE', json.dumps(RESULTS, ensure_ascii=False))
