# KIT_Sonar_A — foldable listening device (sonar), all-new modelling
# (Blender 4.2.16 LTS, headless). Spec: 0.62 x 0.40 x 0.54 m, <=850 tris.
# Origin = centre of the back panel (Y=0 back face, X/Z centred), model
# protrudes forward (-Y Blender = +Z Unity).
# Required parts: Dish (origin at dish neck, rotates about Unity Y
# = Blender Z, vertical axis), Empty Signal (dish focus, on centre axis).
import sys, os, math
sys.path.insert(0, '/home/hatch/jellydrift/scripts')
import jelly as J
import bpy, bmesh
from mathutils import Vector

MID = 'KIT_Sonar_A'
BASE = '/home/hatch/jellydrift/IncomingArt/' + MID
BUDGET = 850
P = J.PALETTE

# ---------- custom-mesh helpers (same conventions as OBJ_Cell_A) ----------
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
    cx = sum(x for x, _ in outline) / n
    cz = sum(z for _, z in outline) / n
    verts = [(x, y_back, z) for (x, z) in outline]
    verts += [(x, y_front, z) for (x, z) in outline]
    verts.append((cx, y_back, cz))
    verts.append((cx, y_front, cz))
    cf_b, cf_f = 2 * n, 2 * n + 1
    faces = []
    for s in range(n):
        s2 = (s + 1) % n
        faces.append((cf_b, s2, s))
        faces.append((cf_f, n + s, n + s2))
        faces.append((s, s2, n + s2, n + s))
    obj = new_mesh(name, verts, faces)
    finish_custom(obj, mat, smooth=False)
    J.paint_vertices(obj, color)
    return obj

def fan_disc(name, centre, radius, mat, color, seg=16):
    """Single-sided flat disc facing -Y (front)."""
    cx, cy, cz = centre
    verts = [(cx, cy, cz)]
    for s in range(seg):
        th = 2.0 * math.pi * s / seg
        verts.append((cx + radius * math.cos(th), cy, cz + radius * math.sin(th)))
    faces = [(0, 1 + s, 1 + (s + 1) % seg) for s in range(seg)]
    obj = new_mesh(name, verts, faces)
    obj.data.materials.append(mat)
    add_uv_planar(obj)
    J.paint_vertices(obj, color)
    return obj

def rounded_rect_outline(hw, hh, r, seg):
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

# Body: rounded-rect back panel slab, 0.62 x 0.54, depth 0.14 (Y 0 .. -0.14).
body_out = rounded_rect_outline(0.31, 0.27, 0.06, 3)
extrude_poly('Body', body_out, 0.0, -0.14, mats['Enamel'], P['shell'])

# Housing: dark front bump where the arm mounts. Centre Z +0.05.
house_out = [(x, z + 0.05) for (x, z) in rounded_rect_outline(0.17, 0.13, 0.04, 2)]
extrude_poly('Housing', house_out, -0.14, -0.19, mats['Enamel'], P['rubber'])

# Arm: metal cylinder along Y, housing front -> embedded in dish back.
J.cyl('Arm', (0, -0.227, 0.05), 0.035, 0.074, mats['Enamel'], P['metal'],
      verts=12, rot=(math.radians(90), 0, 0))

# Dish: paraboloid lathe around Y, origin at neck. Local coords: y forward < 0.
# Outer shell white, inner bowl + rim dark rubber (sound-absorbing lining).
dish_profile = [
    (0.000, +0.012), (0.090, +0.002), (0.150, -0.030), (0.180, -0.100),
    (0.186, -0.112), (0.194, -0.114), (0.178, -0.116), (0.150, -0.058),
    (0.090, -0.020), (0.000, -0.006),
]
dish_colors = [P['shell']] * 6 + [P['rubber']] * 4
dish = lathe('Dish', dish_profile, 20, 'Y', dish_colors, mats['Enamel'], smooth=True)
dish.location = (0, -0.27, 0.05)

# DishHub: thin solid signal disc at the bowl inner centre (on the yaw axis,
# so it stays put when Dish yaws). Signal green, with white glint dot.
hub_out = []
for s in range(16):
    th = 2.0 * math.pi * s / 16
    hub_out.append((0.045 * math.cos(th), 0.05 + 0.045 * math.sin(th)))
extrude_poly('DishHub', hub_out, -0.276, -0.280, mats['Enamel'], P['signal'])
fan_disc('HubDot', (0.0, -0.2815, 0.05), 0.012, mats['Enamel'], P['white'], seg=8)

# Two Team dots (ally "two points" marker) on the body front.
for name, sx in (('DotL', -1), ('DotR', 1)):
    J.cyl(name, (sx * 0.22, -0.145, 0.18), 0.03, 0.02, mats['Team'], P['team_w'],
          verts=8, rot=(math.radians(90), 0, 0))

# Carry grip: horizontal bar + two mounts, lower front.
# Carry grip in signal green: the functional accent handle.
J.cyl('Grip', (0, -0.20, -0.19), 0.025, 0.24, mats['Enamel'], P['signal'],
      verts=12, rot=(0, math.radians(90), 0))
for name, sx in (('GripMountL', -1), ('GripMountR', 1)):
    J.box(name, (sx * 0.10, -0.165, -0.19), (0.04, 0.05, 0.04),
          mats['Enamel'], P['rubber'])

# Hinge blocks flanking the arm base.
for name, sx in (('HingeL', -1), ('HingeR', 1)):
    J.box(name, (sx * 0.05, -0.19, 0.05), (0.03, 0.04, 0.05),
          mats['Enamel'], P['metal'])

# Neck joint collar around the arm at the dish neck (fold joint).
J.cyl('NeckCollar', (0, -0.26, 0.05), 0.05, 0.02, mats['Enamel'], P['metal'],
      verts=12, rot=(math.radians(90), 0, 0))

# Panel-line trim strips across the body front (top / bottom).
for name, z in (('PanelLineTop', 0.235), ('PanelLineBot', -0.235)):
    J.box(name, (0, -0.141, z), (0.50, 0.006, 0.020),
          mats['Enamel'], P['rubber'])

# Vent slats on both body sides.
for name, sx, z in (('VentL0', -1, -0.12), ('VentL1', -1, -0.17),
                    ('VentR0', 1, -0.12), ('VentR1', 1, -0.17)):
    J.box(name, (sx * 0.312, -0.07, z), (0.008, 0.10, 0.018),
          mats['Enamel'], P['rubber'])

# Signal empty at the dish focus (on the dish centre axis).
# Focus: parabola vertex y_local -0.006, f=0.072 -> y_local -0.078,
# world Y = -0.27 - 0.078 = -0.348.
# Rotation MUST be (0,0,0): the FBX file stores rotations in Unity space
# (Y-up, +Z front, file GlobalSettings UpAxis=1/FrontAxis=2), where identity
# already means local +Z = forward. A Blender-side +90deg X rotation would
# store as (90,0,0) in the file and point Unity -Y (down) -- verified by
# parsing the exported FBX (fbxparse.py) and by reimport.
J.empty('Signal', (0, -0.348, 0.05))

# ---------- measure / deliver ----------
bpy.context.view_layer.update()
for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        o.data.calc_loop_triangles()
        print('MESH', o.name, 'tris', len(o.data.loop_triangles),
              'mats', [m.name for m in o.data.materials],
              'paint', 'Paint' in o.data.color_attributes,
              'uv', len(o.data.uv_layers))
    else:
        print('EMPTY', o.name, tuple(round(v, 3) for v in o.location),
              'rot', tuple(round(math.degrees(v), 1) for v in o.rotation_euler))
tris = J.tri_count()
b, mn, mx = J.bounds()
print('TRIS', tris, 'BUDGET', BUDGET)
print('BOUNDS', [round(v, 3) for v in b], 'MIN', [round(v, 3) for v in mn],
      'MAX', [round(v, 3) for v in mx])
print('DISH_ORIGIN', tuple(round(v, 3) for v in dish.location))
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
# max pose: Dish yaw +40deg about local Z (Unity Y)
dish.rotation_euler = (0, 0, math.radians(40))
bpy.context.view_layer.update()
render_ortho(vdir + '/front_max.png', (cx, cy - d, cz), (cx, cy, cz))
dish.rotation_euler = (0, 0, 0)
bpy.context.view_layer.update()
render_ortho(vdir + '/side.png', (cx + d, cy, cz), (cx, cy, cz))
render_ortho(vdir + '/back34.png', (cx + d * 0.7, cy + d * 0.7, cz + d * 0.5), (cx, cy, cz))
render_ortho(vdir + '/thumb.png', (cx, cy - d, cz), (cx, cy, cz), res=(96, 64))
print('DELIVER', MID, 'tris', tris, 'bounds', [round(v, 3) for v in b])
