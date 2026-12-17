"""JellyDrift HQ build helpers (Blender 4.2, bpy) — v2 rebuild.

Replaces the v1 vertex-color-only pipeline (jd_common.py):
- Real PBR materials: procedural node trees baked to PNG textures
  (BaseColor + Roughness + Metallic + Normal-from-detail, one PNG each,
  wired straight into Principled so the FBX exporter references them).
- Smooth shading (shade_smooth_by_angle), bevel + subdivision modifiers.
- Smart-project UVs, per-face material assignment by rule.
- FBX export with path_mode='COPY' so texture PNGs sit next to the FBX.
- Metric units, scale 1, Z up, -Y front (Blender) / Unity Y up +Z front.

Palette (sRGB hex, kept from v1):
  rubber #18253B, shell #F4F8E8, signal #D1FF48, metal #357784,
  gold #FFCE47, team orange #FF6129 / blue #245AFF (Unity multiplies).
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector

C_RUBBER = (0x18/255, 0x25/255, 0x3B/255)
C_SHELL  = (0xF4/255, 0xF8/255, 0xE8/255)
C_SIGNAL = (0xD1/255, 0xFF/255, 0x48/255)
C_METAL  = (0x35/255, 0x77/255, 0x84/255)
C_GOLD   = (0xFF/255, 0xCE/255, 0x47/255)
C_GOLD_D = (0xE8/255, 0xA9/255, 0x3B/255)   # darker gold for variation
C_GOLD_L = (0xFF/255, 0xE2/255, 0x7A/255)   # lighter gold for variation
C_METAL_D = (0x2A/255, 0x5E/255, 0x6A/255)  # darkened corroded metal
C_SHELL_D = (0xD8/255, 0xE2/255, 0xC8/255)  # shell shadow tone
C_WHITE  = (1.0, 1.0, 1.0)
C_TEAM_O = (0xFF/255, 0x61/255, 0x29/255)
C_TEAM_B = (0x24/255, 0x5A/255, 0xFF/255)

TARGETS = {
    "COL_Star_A":   (0.46, 0.32, 0.54, (3200, 6400)),
    "OBJ_Coffer_A": (1.16, 0.82, 0.90, (13000, 26000)),
    "OBJ_Exit_A":   (2.80, 2.80, 0.48, (10000, 20000)),
}


# ---------------------------------------------------------------- scene
def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    return sc


def select_only(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    if objs:
        bpy.context.view_layer.objects.active = objs[0]


# ---------------------------------------------------------------- geometry
def recalc_normals(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()


def _evaluated_mesh(obj):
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
    """Replace object data with the evaluated (modifier-applied) mesh.
    The evaluated mesh is renamed to the object name so the .blend stays
    readable for later rigging/editing (no 'Body_eval' datablocks)."""
    me = _evaluated_mesh(obj)
    old = obj.data
    obj.data = me
    if old is not None and old.users == 0:
        bpy.data.meshes.remove(old)
    me.name = obj.name
    obj.modifiers.clear()
    return obj


def paint(obj, materials, idx):
    """Assign one material (slot idx) to every face of obj."""
    obj.data.materials.clear()
    for m in materials:
        obj.data.materials.append(m)
    for p in obj.data.polygons:
        p.material_index = idx
    return obj


def collect_asset(asset_id, objs):
    """Move the asset's objects into a collection named after the asset
    (child of the scene collection) so the rig is findable at a glance."""
    coll = bpy.data.collections.new(asset_id)
    bpy.context.scene.collection.children.link(coll)
    scene_coll = bpy.context.scene.collection
    for o in objs:
        if o.name not in coll.objects:
            coll.objects.link(o)
        if o.name in scene_coll.objects:
            scene_coll.objects.unlink(o)
    return coll


def box_mesh(name, center, dims):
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


def add_bevel(obj, width, segments=3, angle_deg=30):
    m = obj.modifiers.new("bevel", 'BEVEL')
    m.width = width
    m.segments = segments
    m.limit_method = 'ANGLE'
    m.angle_limit = math.radians(angle_deg)
    return m


def add_subsurf(obj, levels=1):
    m = obj.modifiers.new("subsurf", 'SUBSURF')
    m.subdivision_type = 'CATMULL_CLARK'
    m.levels = levels
    m.render_levels = levels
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


def add_sphere(name, center, radius, seg=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings,
                                         radius=radius, location=center)
    obj = bpy.context.active_object
    obj.name = name
    return obj


def add_torus(name, center, major, minor, major_seg=48, minor_seg=12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
                                     major_segments=major_seg, minor_segments=minor_seg,
                                     location=center, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    return obj


def add_cone(name, center, r1, r2, depth, vertices=24, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r1, radius2=r2,
                                    depth=depth, location=center, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    return obj


def oriented_box(name, center, dims, rot_z_deg=0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center)
    b = bpy.context.active_object
    b.name = name
    b.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b.rotation_euler = (0, 0, math.radians(rot_z_deg))
    return b


def annular_sector(name, r_in, r_out, z0, z1, a0_deg, a1_deg, seg):
    """Closed annular sector (horseshoe) solid, angles deg from +X, CCW in XY."""
    verts = []
    for i in range(seg + 1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * i / seg)
        ca, sa = math.cos(a), math.sin(a)
        verts.append((r_in*ca, r_in*sa, z0))
        verts.append((r_out*ca, r_out*sa, z0))
        verts.append((r_in*ca, r_in*sa, z1))
        verts.append((r_out*ca, r_out*sa, z1))
    faces = []
    for i in range(seg):
        b0, b1 = 4*i, 4*(i+1)
        faces.append((b0+2, b0+3, b1+3, b1+2))
        faces.append((b0+0, b1+0, b1+1, b0+1))
        faces.append((b0+1, b1+1, b1+3, b0+3))
        faces.append((b1+0, b0+0, b0+2, b1+2))
    faces.append((0, 2, 3, 1))
    e = 4*seg
    faces.append((e+0, e+1, e+3, e+2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    recalc_normals(obj)
    return obj


def boolean_difference(obj, cutter):
    """Boolean DIFFERENCE. FAST solver: Blender 4.2's EXACT solver collapses
    dense subdivided meshes (measured: 4908 -> 256 tris on the Coffer shell)."""
    mod = obj.modifiers.new("bool", 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.solver = 'FAST'
    mod.object = cutter
    return mod


def join_objects(active, others):
    select_only([active] + list(others))
    bpy.ops.object.join()
    return active


def add_empty(name, location):
    """Socket empty. Rotation is IDENTITY on purpose: measured FBX round-trip
    (these exact export settings) adds +90deg X on re-import, so identity
    here re-imports as X +90deg whose local +Z is Blender -Y = Unity +Z.
    A +90deg source rotation round-trips to -180deg (forward = down)."""
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = (0, 0, 0)
    obj.empty_display_size = 0.12
    return obj


def set_origin_to(obj, loc):
    bpy.context.scene.cursor.location = loc
    select_only([obj])
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')


def smooth_by_angle(obj, angle_deg=40):
    select_only([obj])
    bpy.ops.object.shade_smooth_by_angle()


def smart_uv(obj, angle_deg=66):
    select_only([obj])
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle_deg),
                             island_margin=0.02, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    # ensure the UV layer is named UVMap
    if obj.data.uv_layers:
        obj.data.uv_layers[0].name = "UVMap"


def assign_materials(obj, materials, mat_fn):
    """Assign per-face material index by rule.
    mat_fn(center Vector, normal Vector) -> index into materials.
    Materials are appended to the mesh in order; returns nothing."""
    me = obj.data
    for m in materials:
        me.materials.append(m)
    for poly in me.polygons:
        c = poly.center
        mi = mat_fn(Vector(c), Vector(poly.normal))
        poly.material_index = max(0, min(mi, len(materials) - 1))
    me.update()


def tri_count(obj):
    me = obj.data
    me.calc_loop_triangles()
    return len(me.loop_triangles)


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


def snap_to_ground_z(obj):
    minz = min(v.co.z for v in obj.data.vertices)
    if abs(minz) < 1e-9:
        return 0.0
    for v in obj.data.vertices:
        v.co.z -= minz
    obj.data.update()
    return minz


def srgb2lin(c):
    """sRGB 0..1 value -> linear (node colors are linear; the bake save
    converts linear -> sRGB, so feeding sRGB hex straight in would bake
    back brighter than the palette)."""
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def srgb2lin_rgb(rgb):
    return tuple(srgb2lin(c) for c in rgb)


# ---------------------------------------------------------------- PBR materials
# spec: name -> dict(base, base_var, rough, rough_var, metal, metal_var,
#                    detail_scale, detail_amt, tex_size, emissive)
MAT_SPECS = {
    "Gold":   dict(base=C_GOLD,   base_var=C_GOLD_D, rough=0.26, rough_var=0.10,
                   metal=0.95, metal_var=0.05, detail_scale=45, detail_amt=0.35,
                   tex_size=1024, emissive=0.0),
    "GoldDeep": dict(base=C_GOLD_D, base_var=C_GOLD, rough=0.32, rough_var=0.10,
                   metal=0.90, metal_var=0.05, detail_scale=45, detail_amt=0.35,
                   tex_size=512, emissive=0.0),
    "Navy":   dict(base=C_RUBBER, base_var=(0x22/255, 0x33/255, 0x52/255),
                   rough=0.45, rough_var=0.12, metal=0.15, metal_var=0.10,
                   detail_scale=30, detail_amt=0.4, tex_size=512, emissive=0.0),
    "Shell":  dict(base=C_SHELL,  base_var=C_SHELL_D, rough=0.50, rough_var=0.12,
                   metal=0.05, metal_var=0.03, detail_scale=25, detail_amt=0.45,
                   tex_size=1024, emissive=0.0),
    "Metal":  dict(base=C_METAL,  base_var=C_METAL_D, rough=0.42, rough_var=0.18,
                   metal=0.75, metal_var=0.15, detail_scale=18, detail_amt=0.6,
                   tex_size=1024, emissive=0.0),
    "Rubber": dict(base=C_RUBBER, base_var=(0x10/255, 0x18/255, 0x28/255),
                   rough=0.85, rough_var=0.08, metal=0.0, metal_var=0.0,
                   detail_scale=60, detail_amt=0.5, tex_size=512, emissive=0.0),
    "Signal": dict(base=C_SIGNAL, base_var=(0xB8/255, 0xF0/255, 0x2E/255),
                   rough=0.35, rough_var=0.10, metal=0.10, metal_var=0.05,
                   detail_scale=40, detail_amt=0.3, tex_size=512, emissive=0.18),
    "Team":   dict(base=(0.93, 0.93, 0.93), base_var=(0.99, 0.99, 0.99),
                   rough=0.45, rough_var=0.10, metal=0.10, metal_var=0.05,
                   detail_scale=25, detail_amt=0.4, tex_size=1024, emissive=0.0),
}


def _noise_node(tree, name, scale, detail=2, roughness=0.7):
    n = tree.nodes.new('ShaderNodeTexNoise')
    n.name = name
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = roughness
    return n


def _map_range(tree, name, vmin, vmax):
    m = tree.nodes.new('ShaderNodeMapRange')
    m.name = name
    m.inputs['From Min'].default_value = 0.0
    m.inputs['From Max'].default_value = 1.0
    m.inputs['To Min'].default_value = vmin
    m.inputs['To Max'].default_value = vmax
    m.clamp = True
    return m


def make_bake_material(name, spec):
    """Procedural material used for baking. Four (unconnected) Image Texture
    nodes are the bake targets: 'BC', 'ROUGH', 'METAL', 'DETAIL'.
    Four Emission nodes hold the four bake sources; set_bake_pass() links
    one of them to the output. All bakes use type EMIT (exact values —
    a DIFFUSE/COLOR bake would scale albedo by (1-metallic)).
    Detail height is converted to a tangent-space normal map after baking."""
    mat = bpy.data.materials.new(name + "_bake")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    out = tree.nodes.new('ShaderNodeOutputMaterial')
    out.name = "Output"
    # --- base color: noise between base and base_var ---
    nc = _noise_node(tree, "NoiseColor", 6.0)
    ramp = tree.nodes.new('ShaderNodeValToRGB')
    ramp.name = "ColorRamp"
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (*srgb2lin_rgb(spec['base']), 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (*srgb2lin_rgb(spec['base_var']), 1.0)
    tree.links.new(nc.outputs['Fac'], ramp.inputs['Fac'])
    emis_bc = tree.nodes.new('ShaderNodeEmission')
    emis_bc.name = "EmissionBC"
    emis_bc.inputs['Strength'].default_value = 1.0
    tree.links.new(ramp.outputs['Color'], emis_bc.inputs['Color'])
    # --- roughness: noise -> map range (gray) ---
    nr = _noise_node(tree, "NoiseRough", 12.0)
    mr = _map_range(tree, "MapRough", spec['rough'] - spec['rough_var'],
                    spec['rough'] + spec['rough_var'])
    tree.links.new(nr.outputs['Fac'], mr.inputs['Value'])
    emis_r = tree.nodes.new('ShaderNodeEmission')
    emis_r.name = "EmissionRough"
    emis_r.inputs['Strength'].default_value = 1.0
    tree.links.new(mr.outputs['Result'], emis_r.inputs['Color'])
    # --- metallic: noise -> map range (gray) ---
    nm = _noise_node(tree, "NoiseMetal", 8.0)
    mm = _map_range(tree, "MapMetal", spec['metal'] - spec['metal_var'],
                    spec['metal'] + spec['metal_var'])
    tree.links.new(nm.outputs['Fac'], mm.inputs['Value'])
    emis_m = tree.nodes.new('ShaderNodeEmission')
    emis_m.name = "EmissionMetal"
    emis_m.inputs['Strength'].default_value = 1.0
    tree.links.new(mm.outputs['Result'], emis_m.inputs['Color'])
    # --- detail height: noise -> map range (gray) ---
    nd = _noise_node(tree, "NoiseDetail", spec['detail_scale'], detail=3)
    md = _map_range(tree, "MapDetail", 0.5 - spec['detail_amt'] / 2,
                    0.5 + spec['detail_amt'] / 2)
    tree.links.new(nd.outputs['Fac'], md.inputs['Value'])
    emis_d = tree.nodes.new('ShaderNodeEmission')
    emis_d.name = "EmissionDetail"
    emis_d.inputs['Strength'].default_value = 1.0
    tree.links.new(md.outputs['Result'], emis_d.inputs['Color'])
    # --- bake target image nodes (unconnected) ---
    for tag in ("BC", "ROUGH", "METAL", "DETAIL"):
        node = tree.nodes.new('ShaderNodeTexImage')
        node.name = tag
    tree.links.new(emis_bc.outputs['Emission'], out.inputs['Surface'])
    tree.nodes.active = tree.nodes["BC"]
    return mat


_BAKE_PASS = {
    'BC': ("EmissionBC", "BC"),
    'ROUGH': ("EmissionRough", "ROUGH"),
    'METAL': ("EmissionMetal", "METAL"),
    'DETAIL': ("EmissionDetail", "DETAIL"),
}


def set_bake_pass(mat, kind):
    """Link the pass's Emission node to the output and activate its image."""
    tree = mat.node_tree
    out = tree.nodes["Output"]
    for link in list(out.inputs['Surface'].links):
        tree.links.remove(link)
    emis_name, img_name = _BAKE_PASS[kind]
    tree.links.new(tree.nodes[emis_name].outputs['Emission'],
                   out.inputs['Surface'])
    node = tree.nodes[img_name]
    node.select = True
    tree.nodes.active = node


def _height_to_normal(detail_path, normal_path, strength=2.0):
    """Convert a baked grayscale height PNG to an OpenGL tangent-space
    normal map via the system python3 (Blender's own pixel assignment +
    save() writes black for generated images, so the conversion runs
    outside Blender). Returns the loaded Blender image."""
    import subprocess
    conv = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "height2normal.py")
    subprocess.run(["/usr/bin/python3", conv, detail_path, normal_path,
                    str(strength)], check=True)
    nim = bpy.data.images.load(normal_path)
    nim.colorspace_settings.name = 'Non-Color'
    nim.filepath_raw = normal_path
    return nim


def make_final_material(name, spec, tex):
    """Game material: baked textures wired straight into Principled inputs
    (direct links, so the FBX exporter references every texture).
    tex = dict with keys BC, ROUGH, METAL, NORMAL (bpy images)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    out = tree.nodes.new('ShaderNodeOutputMaterial')
    bsdf = tree.nodes.new('ShaderNodeBsdfPrincipled')
    tex_bc = tree.nodes.new('ShaderNodeTexImage')
    tex_bc.name = "BaseColor"
    tex_bc.image = tex['BC']
    tex_bc.image.colorspace_settings.name = 'sRGB'
    tex_r = tree.nodes.new('ShaderNodeTexImage')
    tex_r.name = "Roughness"
    tex_r.image = tex['ROUGH']
    tex_r.image.colorspace_settings.name = 'Non-Color'
    tex_m = tree.nodes.new('ShaderNodeTexImage')
    tex_m.name = "Metallic"
    tex_m.image = tex['METAL']
    tex_m.image.colorspace_settings.name = 'Non-Color'
    tex_n = tree.nodes.new('ShaderNodeTexImage')
    tex_n.name = "Normal"
    tex_n.image = tex['NORMAL']
    tex_n.image.colorspace_settings.name = 'Non-Color'
    nmap = tree.nodes.new('ShaderNodeNormalMap')
    nmap.inputs['Strength'].default_value = 1.0
    tree.links.new(tex_bc.outputs['Color'], bsdf.inputs['Base Color'])
    tree.links.new(tex_r.outputs['Color'], bsdf.inputs['Roughness'])
    tree.links.new(tex_m.outputs['Color'], bsdf.inputs['Metallic'])
    tree.links.new(tex_n.outputs['Color'], nmap.inputs['Color'])
    tree.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    if spec.get('emissive', 0.0) > 0:
        # subtle self-glow via the Principled emission inputs (keeps the
        # Principled node directly on the output, so FBX still finds it)
        tree.links.new(tex_bc.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = spec['emissive']
    tree.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return mat


def bake_textures(objs, bake_mats, export_dir):
    """Bake 4 EMIT passes (BC / ROUGH / METAL / DETAIL) for each bake
    material, save PNGs into export_dir, derive Normal maps from DETAIL.
    Returns {name: {'BC': img, 'ROUGH': img, 'METAL': img, 'NORMAL': img}}.
    objs must already have the bake materials assigned in slots."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 1
    sc.cycles.use_denoising = False
    images = {}
    for mat in bake_mats:
        name = mat.name.replace("_bake", "")
        spec = MAT_SPECS[name]
        size = spec['tex_size']
        entry = {}
        for tag, suffix in (("BC", "BaseColor"), ("ROUGH", "Roughness"),
                            ("METAL", "Metallic"), ("DETAIL", "Detail")):
            im = bpy.data.images.new("%s_%s" % (name, suffix), width=size,
                                     height=size, alpha=False, float_buffer=False)
            im.filepath_raw = os.path.join(export_dir, "%s_%s.png" % (name, suffix))
            im.file_format = 'PNG'
            if tag != "BC":
                im.colorspace_settings.name = 'Non-Color'
            mat.node_tree.nodes[tag].image = im
            entry[tag] = im
        images[name] = entry
    select_only([o for o in objs if o.type == 'MESH'])
    for kind in ('BC', 'ROUGH', 'METAL', 'DETAIL'):
        for mat in bake_mats:
            set_bake_pass(mat, kind)
        bpy.ops.object.bake(type='EMIT', use_selected_to_active=False,
                            margin=8, use_clear=True)
        print("BAKED", kind)
    out = {}
    for name, entry in images.items():
        for tag, im in entry.items():
            im.save()
            print("SAVED TEX", im.filepath_raw)
        # normal map from the detail height (system python3 conversion)
        detail_path = entry['DETAIL'].filepath_raw
        normal_path = os.path.join(export_dir, "%s_Normal.png" % name)
        nim = _height_to_normal(detail_path, normal_path)
        out[name] = {'BC': entry['BC'], 'ROUGH': entry['ROUGH'],
                     'METAL': entry['METAL'], 'NORMAL': nim}
        # the raw detail height is a build intermediate, not a game texture
        os.remove(entry['DETAIL'].filepath_raw)
        bpy.data.images.remove(entry['DETAIL'])
    return out


def swap_to_final_materials(objs, bake_mats, images):
    """Replace bake materials in all object slots with final PBR materials."""
    final = {}
    for mat in bake_mats:
        name = mat.name.replace("_bake", "")
        final[name] = make_final_material(name, MAT_SPECS[name], images[name])
    for o in objs:
        if o.type != 'MESH':
            continue
        for i, slot in enumerate(o.data.materials):
            if slot and slot.name.endswith("_bake"):
                o.data.materials[i] = final[slot.name.replace("_bake", "")]
    for mat in bake_mats:
        bpy.data.materials.remove(mat)
    return final


# ---------------------------------------------------------------- export/report
def export_fbx(path, objs):
    select_only(objs)
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True,
        object_types={'MESH', 'EMPTY'},
        axis_forward='-Z', axis_up='Y',
        apply_scale_options='FBX_SCALE_ALL',
        use_space_transform=True, bake_space_transform=True,
        use_triangles=True, bake_anim=False, add_leaf_bones=False,
        colors_type='LINEAR', mesh_smooth_type='FACE',
        path_mode='COPY')
    print("EXPORTED", path)


def report(asset_id, objs):
    tw, td, th, (tlo, thi) = TARGETS[asset_id]
    total = 0
    for o in objs:
        if o.type == 'MESH':
            n = tri_count(o)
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
    ok = (tlo <= total <= thi and abs(d[0]-tw)/tw <= 0.05
          and abs(d[1]-td)/td <= 0.05 and abs(d[2]-th)/th <= 0.05)
    print("ASSET %s dims W=%.3f D=%.3f H=%.3f target=%.2fx%.2fx%.2f tris=%d target=%d..%d %s" % (
        asset_id, d[0], d[1], d[2], tw, td, th, total, tlo, thi,
        "OK" if ok else "OUT-OF-SPEC"))
    return total, d
