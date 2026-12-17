# OBJ_Cell_A — recovery capsule, all-new modelling (Blender 4.2.16 LTS, headless)
# Spec: 0.66 x 0.66 x 0.84 m, <=620 tris. White shell, two wide bands,
# leaf-shaped handle, round bottom on the ground. No sockets.
# Blender: metric, Z up, -Y front. Origin = ground centre.
import sys, os, math
sys.path.insert(0, '/home/hatch/jellydrift/scripts')
import jelly as J
import bpy, bmesh
from mathutils import Vector

MID = 'OBJ_Cell_A'
BASE = '/home/hatch/jellydrift/IncomingArt/' + MID
BUDGET = 620
P = J.PALETTE

# ---------- custom-mesh helpers ----------
def add_uv_planar(obj):
    me = obj.data
    uv = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        ua, va = [i for i in range(3) if i != ax]
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (v[ua], v[va])

def finish_custom(obj, mat, smooth=False):
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    if mat is not None:
        me.materials.append(mat)
    add_uv_planar(obj)
    return obj

def new_mesh(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj

def lathe(name, profile, sides, axis, row_colors, mat, smooth=False, close=False):
    """profile: list of (r, axial). Spin around axis ('Z' or 'Y').
    row_colors: one palette colour per profile point (POINT domain).
    Pole rows (r==0) use ONE shared centre vertex, so the mesh is manifold."""
    n = len(profile)
    verts = []
    row_of_vert = []
    idx = []
    for i, (r, a) in enumerate(profile):
        if r == 0:
            verts.append((0.0, 0.0, a) if axis == 'Z' else (0.0, a, 0.0))
            row_of_vert.append(i)
            idx.append([len(verts) - 1])
        else:
            base = len(verts)
            for s in range(sides):
                th = 2.0 * math.pi * s / sides
                if axis == 'Z':
                    verts.append((r * math.cos(th), r * math.sin(th), a))
                else:  # 'Y'
                    verts.append((r * math.cos(th), a, r * math.sin(th)))
                row_of_vert.append(i)
            idx.append(list(range(base, base + sides)))
    segs = [(i, i + 1) for i in range(n - 1)]
    if close:
        segs.append((n - 1, 0))
    faces = []
    for (i, j) in segs:
        ri, rj = profile[i][0], profile[j][0]
        for s in range(sides):
            s2 = (s + 1) % sides
            if ri == 0 and rj == 0:
                continue
            if ri == 0:
                faces.append((idx[i][0], idx[j][s2], idx[j][s]))
            elif rj == 0:
                faces.append((idx[i][s], idx[i][s2], idx[j][0]))
            else:
                faces.append((idx[i][s], idx[i][s2], idx[j][s2], idx[j][s]))
    obj = new_mesh(name, verts, faces)
    finish_custom(obj, mat, smooth=smooth)
    me = obj.data
    attr = me.color_attributes.new(name='Paint', type='BYTE_COLOR', domain='POINT')
    for vi, row in enumerate(row_of_vert):
        attr.data[vi].color = row_colors[row]
    return obj

def extrude_poly(name, outline, y_back, y_front, mat, color):
    """outline: list of (x, z), extruded along Y. Closed solid."""
    n = len(outline)
    verts = []
    for (x, z) in outline:
        verts.append((x, y_back, z))
    for (x, z) in outline:
        verts.append((x, y_front, z))
    cf_b, cf_f = 2 * n, 2 * n + 1
    verts.append((0.0, y_back, sum(z for _, z in outline) / n))
    verts.append((0.0, y_front, sum(z for _, z in outline) / n))
    # centroid x: outline is symmetric about x=0 here; use mean x too
    cx = sum(x for x, _ in outline) / n
    verts[cf_b] = (cx, y_back, verts[cf_b][2])
    verts[cf_f] = (cx, y_front, verts[cf_f][2])
    faces = []
    for s in range(n):
        s2 = (s + 1) % n
        faces.append((cf_b, s2, s))            # back fan
        faces.append((cf_f, n + s, n + s2))    # front fan
        faces.append((s, s2, n + s2, n + s))   # side
    obj = new_mesh(name, verts, faces)
    finish_custom(obj, mat, smooth=False)
    J.paint_vertices(obj, color)
    return obj

def fan_disc(name, centre, radius, mat, color, seg=8):
    """Single-sided flat disc facing -Y (front). Decal-like glint."""
    cx, cy, cz = centre
    verts = [(cx, cy, cz)]
    for s in range(seg):
        th = 2.0 * math.pi * s / seg
        verts.append((cx + radius * math.cos(th), cy, cz + radius * math.sin(th)))
    faces = [(0, 1 + s, 1 + (s + 1) % seg) for s in range(seg)]
    obj = new_mesh(name, verts, faces)
    # keep winding as built (faces -Y); do not recalc (single face fan)
    obj.data.materials.append(mat)
    add_uv_planar(obj)
    J.paint_vertices(obj, color)
    return obj

def rounded_rect_outline(hw, hh, r, seg):
    """Rounded rectangle in X-Z plane, centred on origin. CCW."""
    pts = []
    for (sx, sz, a0) in ((1, 1, 0.0), (-1, 1, 90.0), (-1, -1, 180.0), (1, -1, 270.0)):
        cx, cz = sx * (hw - r), sz * (hh - r)
        for k in range(seg + 1):
            a = math.radians(a0 + 90.0 * k / seg)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts

# ---------- build ----------
J.new_scene()
mats = J.materials()

# Body: two-tone capsule lathe, 20 sides. Bottom tip z=0 (ground), top z=0.84.
# Dark rubber base cup (foot) + white upper shell. The seam at z=0.18 is a
# panel line; each half is capped (caps offset by 2mm so no coplanar faces).
# Colour split this way: shell ~62% / dark ~25% / accent ~9%.
base_profile = [
    (0.000, 0.000), (0.180, 0.018), (0.275, 0.070), (0.330, 0.180),
    (0.000, 0.178),
]
lathe('BodyBase', base_profile, 20, 'Z', [P['rubber']] * len(base_profile),
      mats['Enamel'], smooth=True)
body_profile = [
    (0.000, 0.182), (0.330, 0.180), (0.330, 0.360), (0.330, 0.660),
    (0.200, 0.825), (0.000, 0.840),
]
lathe('Body', body_profile, 20, 'Z', [P['shell']] * len(body_profile),
      mats['Enamel'], smooth=True)

# Two wide bands: closed rectangular rings, 16 sides, on the cylinder section.
for name, z0, z1, col in (('BandDark', 0.26, 0.34, P['rubber']),
                          ('BandSignal', 0.36, 0.44, P['signal'])):
    prof = [(0.329, z0), (0.338, z0), (0.338, z1), (0.329, z1)]
    lathe(name, prof, 16, 'Z', [col] * 4, mats['Enamel'], close=True)

# Leaf-shaped handle (Team): flat leaf plate on the front, embedded in the shell.
leaf = [(0.000, 0.650), (0.035, 0.635), (0.055, 0.590), (0.050, 0.540),
        (0.030, 0.490), (0.000, 0.470), (-0.030, 0.490), (-0.050, 0.540),
        (-0.055, 0.590), (-0.035, 0.635)]
extrude_poly('LeafHandle', leaf, -0.316, -0.340, mats['Team'], P['team_w'])

# Diamond target marker (collectible gold) on the leaf front.
diamond = [(0.000, 0.605), (0.032, 0.560), (0.000, 0.515), (-0.032, 0.560)]
extrude_poly('Diamond', diamond, -0.337, -0.345, mats['Enamel'], P['gold'])

# White glint dot on the diamond (lens highlight rule).
fan_disc('Glint', (0.0, -0.3465, 0.560), 0.008, mats['Enamel'], P['white'], seg=8)

# Leaf centre vein (gold rib on the Team leaf front, passes behind the diamond).
J.box('LeafVein', (0, -0.3395, 0.560), (0.012, 0.005, 0.150),
      mats['Enamel'], P['gold'])


# ---------- measure / deliver ----------
bpy.context.view_layer.update()
for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.calc_loop_triangles()
        print('MESH', o.name, 'tris', len(o.data.loop_triangles),
              'mats', [m.name for m in o.data.materials],
              'paint', 'Paint' in o.data.color_attributes,
              'uv', len(o.data.uv_layers))
tris = J.tri_count()
b, mn, mx = J.bounds()
print('TRIS', tris, 'BUDGET', BUDGET)
print('BOUNDS', [round(v, 3) for v in b], 'MIN', [round(v, 3) for v in mn],
      'MAX', [round(v, 3) for v in mx])
assert tris <= BUDGET, 'tri budget exceeded'

os.makedirs(BASE + '/source', exist_ok=True)
os.makedirs(BASE + '/export', exist_ok=True)
os.makedirs(BASE + '/preview', exist_ok=True)
J.save_blend(BASE + '/source/' + MID + '.blend')
J.export_fbx(BASE + '/export/' + MID + '.fbx')

J.add_lights()
vdir = BASE + '/preview/views'
os.makedirs(vdir, exist_ok=True)
cx, cy, cz = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, (mn[2] + mx[2]) / 2
size = max(b[0], b[1], b[2])
d = size * 2.0

def render_ortho(path, cam_loc, target, res=(600, 400)):
    """Orthographic view fitted to the model (whole model visible)."""
    bpy.context.view_layer.update()
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = path
    bpy.ops.object.camera_add(location=cam_loc)
    cam = bpy.context.active_object
    dv = Vector(target) - Vector(cam_loc)
    cam.rotation_euler = dv.to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO'
    bpy.context.view_layer.update()
    inv = cam.matrix_world.inverted()
    hx = hy = 0.0
    for o in bpy.context.scene.objects:
        if o.type != 'MESH':
            continue
        for c in o.bound_box:
            p = inv @ (o.matrix_world @ Vector(c))
            hx = max(hx, abs(p.x)); hy = max(hy, abs(p.y))
    aspect = res[0] / res[1]
    cam.data.ortho_scale = max(hx * 2 * 1.15, hy * 2 * 1.15 * aspect)
    sc.camera = cam
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

render_ortho(vdir + '/front.png', (cx, cy - d, cz), (cx, cy, cz))
render_ortho(vdir + '/side.png', (cx + d, cy, cz), (cx, cy, cz))
render_ortho(vdir + '/back34.png', (cx + d * 0.7, cy + d * 0.7, cz + d * 0.5), (cx, cy, cz))
render_ortho(vdir + '/thumb.png', (cx, cy - d, cz), (cx, cy, cz), res=(96, 64))
print('DELIVER', MID, 'tris', tris, 'bounds', [round(v, 3) for v in b])
