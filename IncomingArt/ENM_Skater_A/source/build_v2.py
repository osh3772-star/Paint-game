# JellyDrift v2.1 — v2 cleanup + rigging-friendly pass (2026-12-17)
# Same v2 rebuild, plus: (a) moving parts keep IDENTITY rest rotation so a
# Unity/Blender animator can spin them about one clean local axis (wheels:
# Blender X = Unity X; rotor: Blender Z = Unity Y); the old wheel build
# rotation (Y 90deg) is baked into the mesh verts instead. (b) Skater wheel
# wells are boolean-cut into the dome shell so the tread no longer pierces
# it; liner + back wall + lip finish the opening. (c)# liner + back wall + lip finish the opening. (c) Relay rotor blades extend
# into the hub + a collar/cap closes the root gap. (d) Body pivot = model
# root (0,0,0); all parts parented under a root empty named <MODEL_ID> and
# sorted into <MODEL_ID>_Geo / <MODEL_ID>_Sockets collections. (e) Small
# quality adds: wheel sidewall rings + hub rivets, bigger Team plates,
# relay dome-base ring + mast trim + low Team ring. Dimensions, sockets,
# pivots and FBX name are unchanged from v2 (see README rigging notes).
# Quality-first rebuild from scratch. High tri budget, procedural PBR textures
# baked to PNG (BaseColor + Roughness + Metallic), smooth shading, bevels.
# Blender 4.2.16 LTS headless. Coordinates: Blender Z-up, -Y front.
# Unity mapping: Unity(x,y,z) = Blender(x, -z, y) i.e. Blender(x,y,z) -> Unity(x, z, -y).
import sys, os, math, json
import bpy
import bmesh
from mathutils import Vector

MODEL = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'ENM_Skater_A'
ROOT = '/home/hatch/jellydrift/IncomingArt'
BASE = os.path.join(ROOT, MODEL)
SRC = os.path.join(BASE, 'source')
EXP = os.path.join(BASE, 'export')
os.makedirs(SRC, exist_ok=True)
os.makedirs(EXP, exist_ok=True)

PAL = {
    'teal':   (0x35/255, 0x77/255, 0x84/255, 1.0),  # #357784 corroded metal
    'rubber': (0x18/255, 0x25/255, 0x3B/255, 1.0),  # #18253B
    'cream':  (0xF4/255, 0xF8/255, 0xE8/255, 1.0),  # #F4F8E8 shell
    'signal': (0xD1/255, 0xFF/255, 0x48/255, 1.0),  # #D1FF48
    'gold':   (0xFF/255, 0xCE/255, 0x47/255, 1.0),  # #FFCE47 collectible
    'team':   (1.0, 1.0, 1.0, 1.0),                  # white base, Unity tints orange/blue
    'dark':   (0x10/255, 0x18/255, 0x28/255, 1.0),  # near-black steel
}
# (base color, roughness, metallic, bake size)
MATDEF = {
    'ShellTeal': ('teal',   0.42, 0.55, 1024),
    'Rubber':    ('rubber', 0.92, 0.02, 1024),
    'Cream':     ('cream',  0.55, 0.05, 1024),
    'Signal':    ('signal', 0.32, 0.10, 512),
    'Team':      ('team',   0.50, 0.10, 512),
    'DarkSteel': ('dark',   0.38, 0.85, 512),
    'Gold':      ('gold',   0.30, 0.70, 512),
}

def deselect():
    bpy.ops.object.select_all(action='DESELECT')

def activate(o):
    deselect()
    o.select_set(True)
    bpy.context.view_layer.objects.active = o

def apply_mods(o):
    activate(o)
    for m in list(o.modifiers):
        try:
            bpy.ops.object.modifier_apply(modifier=m.name)
        except RuntimeError as e:
            print('MODAPPLY FAIL', o.name, m.name, e)

def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True

def bevel(o, width, seg=2):
    mod = o.modifiers.new('Bevel', 'BEVEL')
    mod.width = width
    mod.segments = seg
    mod.limit_method = 'ANGLE'
    return mod

def finish(o, matname, bevel_w=0.0):
    if matname:
        o.data.materials.append(MATS[matname])
    smooth(o)
    if bevel_w:
        bevel(o, bevel_w)
    return o

def box(name, loc, dims, mat, bevel_w=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, mat, bevel_w)

def cyl(name, loc, radius, depth, mat, verts=32, rot=(0, 0, 0), bevel_w=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish(o, mat, bevel_w)

def cone(name, loc, r1, r2, depth, mat, verts=24, rot=(0, 0, 0), bevel_w=0.0):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth,
                                    location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish(o, mat, bevel_w)

def sphere(name, loc, radius, mat, seg=32, rings=16, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=radius, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, mat)

def torus(name, loc, major, minor, mat, major_seg=48, minor_seg=12, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
                                     major_segments=major_seg, minor_segments=minor_seg,
                                     location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, mat)

def tube(name, p1, p2, r, mat, verts=24):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length,
                                        location=(p1 + p2) / 2)
    o = bpy.context.active_object
    o.name = name
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    activate(o)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    return finish(o, mat)

def curved_finger(name, pts, radius, mat):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    cu.resolution_u = 10
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = 'AUTO'
        bp.handle_right_type = 'AUTO'
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(MATS[mat])
    activate(ob)
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.active_object
    smooth(o)
    return o

def join_into(name, parts, active):
    for o in parts:
        apply_mods(o)
    deselect()
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    return o

def origin_to(obj, loc):
    activate(obj)
    bpy.context.scene.cursor.location = loc
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

def bake_rotation(o):
    """Bake object rotation into the mesh so rest rotation is identity.
    Rigging: a spinning part must spin about its local axis == world axis,
    so the rest rotation must be (0,0,0) with the pivot at the spin centre.
    Call AFTER origin_to() so verts rotate around the pivot, not the origin."""
    activate(o)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)

def delete_faces_below(o, z0):
    """Delete faces whose world centre is below z0 (keeps upper half of a
    shell/arch). Used for wheel-well liners and arch lips."""
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    doomed = [f for f in bm.faces
              if (o.matrix_world @ f.calc_center_median()).z < z0 - 0.001]
    if doomed:
        bmesh.ops.delete(bm, geom=doomed, context='FACES')
    bm.to_mesh(me)
    bm.free()

def join_more(base, extras, name):
    """Join extra parts into an already-joined mesh; keeps base origin."""
    for o in extras:
        apply_mods(o)
    deselect()
    base.select_set(True)
    for o in extras:
        o.select_set(True)
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    return o

def cut_wheel_arch(target, px):
    """Boolean-cut one wheel-arch pocket into a CLEAN closed part (the dome
    shell). Cutter radius 0.235 = wheel outer 0.22 + 0.015 clearance, so the
    wheel at max pose (60 deg) never touches the shell. Must run on the dome
    alone: the same cut on the joined Body left a spurious skirt of cutter
    surface hanging to z=-0.015 (self-intersecting target confuses the
    exact solver). NOTE: claw shoulders were raised clear of the cutter
    (see build_skater)."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.235, depth=0.20,
                                        location=(px, 0, 0.22), rotation=(0, math.radians(90), 0))
    cut = bpy.context.active_object
    cut.name = 'WheelWellCutter'
    cut.data.materials.append(MATS['DarkSteel'])  # tunnel walls = wheel-well interior
    mod = target.modifiers.new('WheelWell', 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.solver = 'EXACT'
    mod.object = cut
    activate(target)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cut, do_unlink=True)

def well_finish(px):
    """Finish pieces for one wheel arch (joined into Body after the join):
    a liner shell just proud of the cut, an inboard back wall so you cannot
    see into the hollow dome, and a lip covering the cut edge."""
    s = 1 if px > 0 else -1
    # liner: open half-cylinder shell just proud of the cut (hides boolean edges)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.238, depth=0.17,
                                        end_fill_type='NOTHING', location=(px, 0, 0.22),
                                        rotation=(0, math.radians(90), 0))
    liner = bpy.context.active_object
    liner.name = 'WheelWellLiner'
    activate(liner)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    finish(liner, 'DarkSteel')
    delete_faces_below(liner, 0.22)
    # back wall: disc inboard of the wheel so you cannot see into the hollow dome
    wall = cyl('WheelWellWall', (px - s*0.085, 0, 0.22), 0.22, 0.012, 'DarkSteel',
               verts=48, rot=(0, math.radians(90), 0))
    # arch lip: upper-half torus covering the cut edge around the opening
    lip = torus('WheelArchLip', (px, 0, 0.22), 0.235, 0.022, 'Rubber',
                major_seg=48, minor_seg=10, rot=(0, math.radians(90), 0))
    delete_faces_below(lip, 0.22)
    return [liner, wall, lip]

def add_uv(o):
    activate(o)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=66, island_margin=0.02)
    bpy.ops.object.mode_set(mode='OBJECT')

# ---------------- materials: procedural PBR ----------------
def make_material(name, base_key, rough, metal):
    base = PAL[base_key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = base
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    # BaseColor variation: noise -> color ramp -> mix with base
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 6.0
    noise.inputs['Detail'].default_value = 3.0
    noise.inputs['Roughness'].default_value = 0.7
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.82, 0.82, 0.82, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (1.08, 1.08, 1.08, 1)
    mix = nt.nodes.new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1.0
    mix.inputs[1].default_value = base
    nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], mix.inputs[2])
    nt.links.new(mix.outputs['Color'], bsdf.inputs['Base Color'])
    # Roughness variation
    noise2 = nt.nodes.new('ShaderNodeTexNoise')
    noise2.inputs['Scale'].default_value = 9.0
    noise2.inputs['Detail'].default_value = 2.0
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.0
    mr.inputs['From Max'].default_value = 1.0
    mr.inputs['To Min'].default_value = max(0.0, rough - 0.12)
    mr.inputs['To Max'].default_value = min(1.0, rough + 0.12)
    nt.links.new(noise2.outputs['Fac'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], bsdf.inputs['Roughness'])
    # Metallic variation (small)
    noise3 = nt.nodes.new('ShaderNodeTexNoise')
    noise3.inputs['Scale'].default_value = 12.0
    noise3.inputs['Detail'].default_value = 2.0
    mr3 = nt.nodes.new('ShaderNodeMapRange')
    mr3.inputs['To Min'].default_value = max(0.0, metal - 0.06)
    mr3.inputs['To Max'].default_value = min(1.0, metal + 0.06)
    nt.links.new(noise3.outputs['Fac'], mr3.inputs['Value'])
    nt.links.new(mr3.outputs['Result'], bsdf.inputs['Metallic'])
    # Bump for surface feel
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.18
    bump.inputs['Distance'].default_value = 0.015
    nt.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    # BAKE target node (unlinked)
    bake_node = nt.nodes.new('ShaderNodeTexImage')
    bake_node.name = 'BAKE'
    bake_node.location = (-600, -400)
    return m

def bake_all_maps():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 4
    deselect()
    for o in sc.objects:
        if o.type == 'MESH':
            o.select_set(True)
    bake = sc.render.bake
    bake.use_pass_direct = False
    bake.use_pass_indirect = False
    bake.use_pass_color = True
    bake.margin = 8
    # --- BaseColor (diffuse color only) ---
    for name in MATS:
        size = MATDEF[name][3]
        img = bpy.data.images.new(name + '_BaseColor', size, size, alpha=False)
        img.colorspace_settings.name = 'sRGB'
        MATS[name].node_tree.nodes['BAKE'].image = img
        MATS[name].node_tree.nodes.active = MATS[name].node_tree.nodes['BAKE']
    bpy.ops.object.bake(type='DIFFUSE')
    # --- Roughness ---
    for name in MATS:
        size = MATDEF[name][3]
        img = bpy.data.images.new(name + '_Roughness', size, size, alpha=False)
        img.colorspace_settings.name = 'Non-Color'
        MATS[name].node_tree.nodes['BAKE'].image = img
        MATS[name].node_tree.nodes.active = MATS[name].node_tree.nodes['BAKE']
    bpy.ops.object.bake(type='ROUGHNESS')
    # --- Metallic via EMIT swap (constant gray = metallic value) ---
    swaps = []
    for name in MATS:
        nt = MATS[name].node_tree
        bsdf = nt.nodes.get('Principled BSDF')
        out = nt.nodes.get('Material Output')
        emit = nt.nodes.new('ShaderNodeEmission')
        mv = MATDEF[name][2]
        emit.inputs['Color'].default_value = (mv, mv, mv, 1.0)
        emit.inputs['Strength'].default_value = 1.0
        old = None
        for l in list(nt.links):
            if l.to_node == out:
                old = (l.from_node, l.from_socket.name, l.to_socket.name)
                nt.links.remove(l)
        nt.links.new(emit.outputs['Emission'], out.inputs['Surface'])
        size = MATDEF[name][3]
        img = bpy.data.images.new(name + '_Metallic', size, size, alpha=False)
        img.colorspace_settings.name = 'Non-Color'
        nt.nodes['BAKE'].image = img
        nt.nodes.active = nt.nodes['BAKE']
        swaps.append((name, nt, bsdf, out, emit, old))
    bpy.ops.object.bake(type='EMIT')
    for name, nt, bsdf, out, emit, old in swaps:
        for l in list(emit.outputs['Emission'].links):
            nt.links.remove(l)
        nt.nodes.remove(emit)
        if old is not None:
            nt.links.new(old[0].outputs[old[1]], out.inputs[old[2]])
    # --- save images, rebuild materials with image textures ---
    for name in MATS:
        for suffix, cs in (('BaseColor', 'sRGB'), ('Roughness', 'Non-Color'), ('Metallic', 'Non-Color')):
            img = bpy.data.images.get(name + '_' + suffix)
            path = os.path.join(EXP, name + '_' + suffix + '.png')
            img.filepath_raw = path
            img.file_format = 'PNG'
            img.save()
    for name in MATS:
        m = MATS[name]
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
        for suffix, socket, cs in (('BaseColor', 'Base Color', 'sRGB'),
                                   ('Roughness', 'Roughness', 'Non-Color'),
                                   ('Metallic', 'Metallic', 'Non-Color')):
            img = bpy.data.images.load(os.path.join(EXP, name + '_' + suffix + '.png'))
            img.colorspace_settings.name = cs
            tex = nt.nodes.new('ShaderNodeTexImage')
            tex.image = img
            nt.links.new(tex.outputs['Color'], bsdf.inputs[socket])
        nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    print('BAKE DONE')

def tri_count():
    total = 0
    per = {}
    dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            me.calc_loop_triangles()
            per[o.name] = len(me.loop_triangles)
            total += len(me.loop_triangles)
            ev.to_mesh_clear()
    return total, per

def bounds():
    mn = [1e9]*3; mx = [-1e9]*3
    for o in bpy.context.scene.objects:
        if o.type != 'MESH':
            continue
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            for i in range(3):
                mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    return [mx[i]-mn[i] for i in range(3)], mn, mx

# ---------------- SKATER ----------------
def build_skater():
    # --- shell dome: curved, panelled ---
    dome = sphere('ShellDome', (0, 0.02, 0.55), 1.0, 'ShellTeal', seg=48, rings=32, scale=(0.58, 0.52, 0.40))
    # v2.1: cut the wheel-arch pockets into the dome ALONE (clean closed
    # manifold — boolean on the joined Body left a spurious skirt below
    # ground). The wheel top no longer pierces the shell.
    for s in (-1, 1):
        cut_wheel_arch(dome, s * 0.50)
    # panel rings around dome
    rib1 = torus('ShellRib1', (0, 0.02, 0.70), 0.52, 0.028, 'DarkSteel', major_seg=64, minor_seg=10, scale=(1.03, 0.93, 1))
    rib2 = torus('ShellRib2', (0, 0.02, 0.84), 0.40, 0.026, 'DarkSteel', major_seg=64, minor_seg=10, scale=(1.02, 0.92, 1))
    rim = torus('ShellRim', (0, 0.02, 0.32), 0.52, 0.05, 'Rubber', major_seg=64, minor_seg=12, scale=(1.0, 0.92, 1))
    # dorsal keel + fin (top, reaches ~1.04)
    keel = sphere('DorsalKeel', (0, 0.02, 0.90), 1.0, 'ShellTeal', seg=32, rings=16, scale=(0.07, 0.42, 0.10))
    fin = cone('DorsalFin', (0, 0.05, 0.99), 0.10, 0.02, 0.12, 'Signal', verts=24, rot=(math.radians(12), 0, 0))
    # team dorsal band
    team_band = torus('TeamBand', (0, 0.02, 0.86), 0.34, 0.05, 'Team', major_seg=48, minor_seg=10, scale=(1.08, 0.97, 1))
    # belly pan (cream)
    belly = box('Belly', (0, 0.0, 0.28), (0.85, 0.75, 0.20), 'Cream', bevel_w=0.05)
    # eye bar + eyes + signal rims
    eyebar = cyl('EyeBar', (0, -0.40, 0.62), 0.085, 0.52, 'DarkSteel', verts=32, rot=(0, math.radians(90), 0))
    eye_parts = [dome, rib1, rib2, rim, keel, fin, team_band, belly, eyebar]
    for s in (-1, 1):
        eye = sphere('Eye%s' % ('L' if s < 0 else 'R'), (s*0.15, -0.46, 0.62), 0.07, 'DarkSteel', seg=24, rings=16)
        rim_e = torus('EyeRim%s' % ('L' if s < 0 else 'R'), (s*0.15, -0.475, 0.62), 0.075, 0.015, 'Signal',
                      major_seg=32, minor_seg=8, rot=(math.radians(90), 0, 0))
        eye_parts += [eye, rim_e]
        # team side plate
        plate = sphere('TeamPlate%s' % ('L' if s < 0 else 'R'), (s*0.56, 0.10, 0.55), 1.0, 'Team', seg=24, rings=12, scale=(0.035, 0.13, 0.08))
        eye_parts.append(plate)
        # side spikes
        sp = cone('SpikeSide%s' % ('L' if s < 0 else 'R'), (s*0.54, 0.15, 0.55), 0.015, 0.045, 0.12, 'DarkSteel',
                  verts=16, rot=(0, math.radians(-90*s), 0))
        eye_parts.append(sp)
        sp2 = cone('SpikeRear%s' % ('L' if s < 0 else 'R'), (s*0.44, 0.46, 0.52), 0.015, 0.04, 0.12, 'DarkSteel',
                   verts=16, rot=(math.radians(105), 0, 0))
        eye_parts.append(sp2)
    # grill bars under eyes
    for i, z in enumerate((0.50, 0.45, 0.40)):
        eye_parts.append(box('Grill%d' % i, (0, -0.47, z), (0.34, 0.02, 0.022), 'DarkSteel', bevel_w=0.008))
    # teeth along front bottom edge
    for i, x in enumerate((-0.16, -0.08, 0.0, 0.08, 0.16)):
        eye_parts.append(cone('Tooth%d' % i, (x, -0.48, 0.14), 0.012, 0.038, 0.09, 'Cream',
                              verts=12, rot=(math.radians(150), 0, 0)))
    # claws: shoulder + arm + two curved pincer fingers + tip cones
    for s in (-1, 1):
        tag = 'L' if s < 0 else 'R'
        # v2.1: shoulder raised (was z 0.40 / y -0.08) so the wheel-well
        # boolean cutter (r 0.235 about the wheel axle) does not bite it.
        sh = sphere('ClawShoulder' + tag, (s*0.48, -0.12, 0.46), 0.10, 'ShellTeal', seg=24, rings=16)
        arm = tube('ClawArm' + tag, (s*0.48, -0.12, 0.46), (s*0.55, -0.30, 0.38), 0.055, 'ShellTeal')
        joint = sphere('ClawJoint' + tag, (s*0.55, -0.30, 0.38), 0.07, 'DarkSteel', seg=24, rings=16)
        f_up = curved_finger('ClawFingerUp' + tag,
                             [(s*0.55, -0.30, 0.38), (s*0.58, -0.44, 0.44), (s*0.57, -0.54, 0.50)],
                             0.034, 'ShellTeal')
        f_lo = curved_finger('ClawFingerLo' + tag,
                             [(s*0.55, -0.30, 0.38), (s*0.58, -0.44, 0.32), (s*0.57, -0.54, 0.26)],
                             0.034, 'ShellTeal')
        tip_u = cone('ClawTipUp' + tag, (s*0.57, -0.55, 0.51), 0.008, 0.032, 0.07, 'Gold',
                     verts=12, rot=(math.radians(120), 0, 0))
        tip_l = cone('ClawTipLo' + tag, (s*0.57, -0.55, 0.25), 0.008, 0.032, 0.07, 'Gold',
                     verts=12, rot=(math.radians(60), 0, 0))
        eye_parts += [sh, arm, joint, f_up, f_lo, tip_u, tip_l]
    body = join_into('Body', eye_parts, eye_parts[0])
    # v2.1: wheel-well finish — liner + back wall + lip close the arch
    # openings cut into the dome (see cut_wheel_arch above).
    _well = []
    for s in (-1, 1):
        _well += well_finish(s * 0.50)
    body = join_more(body, _well, 'Body')
    origin_to(body, (0, 0, 0))  # Body pivot = model root (ground centre)
    # --- wheels (separate, pivot at (+-0.50, 0, 0.22)) ---
    wheels = {}
    for s, tag in ((-1, 'WheelL'), (1, 'WheelR')):
        px = s * 0.50
        tire = torus('Tire' + tag, (px, 0, 0.22), 0.15, 0.07, 'Rubber',
                     major_seg=48, minor_seg=16, rot=(0, math.radians(90), 0))
        hub = cyl('Hub' + tag, (px, 0, 0.22), 0.105, 0.10, 'DarkSteel', verts=32, rot=(0, math.radians(90), 0))
        cap = cyl('HubCap' + tag, (px + s*0.055, 0, 0.22), 0.045, 0.02, 'Gold', verts=24, rot=(0, math.radians(90), 0))
        parts = [tire, hub, cap]
        # v2.1: sidewall ring + hub rivets (spin with the wheel)
        sw = torus('Sidewall' + tag, (px + s*0.072, 0, 0.22), 0.11, 0.012, 'DarkSteel',
                   major_seg=48, minor_seg=8, rot=(0, math.radians(90), 0))
        parts.append(sw)
        for i in range(6):
            a2 = math.radians(i * 60)
            rv = sphere('Rivet%s%d' % (tag, i), (px + s*0.058, math.sin(a2)*0.07, 0.22 + math.cos(a2)*0.07),
                        0.013, 'Gold', seg=12, rings=8)
            parts.append(rv)
        for i in range(5):
            a = math.radians(i * 72)
            sp = box('Spoke%s%d' % (tag, i), (px, math.sin(a)*0.075, 0.22 + math.cos(a)*0.075),
                     (0.09, 0.05, 0.16), 'DarkSteel', bevel_w=0.01, rot=(math.radians(math.degrees(a)), 0, 0))
            parts.append(sp)
        for i in range(14):
            a = math.radians(i * (360.0/14))
            tr = box('Tread%s%d' % (tag, i),
                     (px, math.sin(a)*0.21, 0.22 + math.cos(a)*0.21),
                     (0.10, 0.04, 0.02), 'Rubber', bevel_w=0.006, rot=(math.radians(math.degrees(a)), 0, 0))
            parts.append(tr)
        w = join_into(tag, parts, parts[0])
        origin_to(w, (px, 0, 0.22))
        # v2.1: bake the Y90 build rotation into the mesh — rest rotation
        # is now (0,0,0), so spinning = local X rotation about the pivot.
        bake_rotation(w)
        wheels[tag] = w
    # muzzle empty: front teeth tip (Blender coords)
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, -0.50, 0.095))
    mz = bpy.context.active_object
    mz.name = 'Muzzle'
    mz.empty_display_size = 0.15
    return {'sockets_unity': {'Muzzle': [0.0, 0.095, 0.5]},
            'pivots_unity': {'WheelL': [-0.5, 0.22, 0.0], 'WheelR': [0.5, 0.22, 0.0]},
            'spec': [1.20, 1.10, 1.05]}

# ---------------- RELAY ----------------
def build_relay():
    parts = []
    # base: rubber ring + base cylinder + squashed dome
    ring = torus('BaseRing', (0, 0, 0.12), 0.53, 0.12, 'Rubber', major_seg=64, minor_seg=16)
    base = cyl('Base', (0, 0, 0.06), 0.56, 0.12, 'DarkSteel', verts=64)
    bdome = sphere('BaseDome', (0, 0, 0.14), 1.0, 'ShellTeal', seg=48, rings=24, scale=(0.50, 0.50, 0.14))
    parts += [ring, base, bdome]
    # lower tapered tower + joint rings
    tower = cone('TowerLow', (0, 0, 0.55), 0.42, 0.34, 0.70, 'ShellTeal', verts=64)
    jr1 = torus('JointRing1', (0, 0, 0.35), 0.40, 0.035, 'DarkSteel', major_seg=64, minor_seg=10)
    jr2 = torus('JointRing2', (0, 0, 0.85), 0.35, 0.035, 'DarkSteel', major_seg=64, minor_seg=10)
    parts += [tower, jr1, jr2]
    # mid buoy sphere + vertical panel ribs
    buoy = sphere('Buoy', (0, 0, 1.15), 1.0, 'Cream', seg=64, rings=32, scale=(0.42, 0.42, 0.38))
    parts.append(buoy)
    for i in range(6):
        a = math.radians(i * 60)
        rib = box('BuoyRib%d' % i, (math.sin(a)*0.40, math.cos(a)*0.40, 1.15),
                  (0.05, 0.025, 0.52), 'ShellTeal', bevel_w=0.01, rot=(0, 0, a))
        parts.append(rib)
    # eyes + base marker lights
    for s in (-1, 1):
        eye = sphere('BuoyEye%s' % ('L' if s < 0 else 'R'), (s*0.15, -0.385, 1.25), 0.055, 'Signal', seg=24, rings=16)
        parts.append(eye)
        mk = sphere('BaseMark%s' % ('L' if s < 0 else 'R'), (s*0.30, -0.46, 0.16), 0.045, 'Gold', seg=20, rings=12)
        parts.append(mk)
    # team band + upper mast
    team_band = cyl('TeamBand', (0, 0, 1.55), 0.45, 0.22, 'Team', verts=64)
    mast = cone('Mast', (0, 0, 1.85), 0.30, 0.22, 0.50, 'ShellTeal', verts=64)
    mast_ring = torus('MastRing', (0, 0, 1.98), 0.26, 0.03, 'DarkSteel', major_seg=48, minor_seg=10)
    parts += [team_band, mast, mast_ring]
    # v2.1: second Team accent low on the tower + gold trim on the mast
    team_ring = torus('TeamRingLow', (0, 0, 0.42), 0.385, 0.02, 'Team', major_seg=64, minor_seg=10)
    gold_trim = torus('MastTrimGold', (0, 0, 1.72), 0.265, 0.015, 'Gold', major_seg=64, minor_seg=8)
    parts += [team_ring, gold_trim]
    # signal dome (glass signal) + antenna
    dome = sphere('SignalDome', (0, 0, 2.12), 0.15, 'Signal', seg=32, rings=24)
    # v2.1: signal collar ring around the dome base (sits on mast top face)
    dome_ring = torus('SignalDomeRing', (0, 0, 2.10), 0.17, 0.02, 'Signal', major_seg=48, minor_seg=10)
    ant = cyl('Antenna', (0, 0, 2.335), 0.012, 0.13, 'DarkSteel', verts=12)
    tip = sphere('AntennaTip', (0, 0, 2.40), 0.02, 'Gold', seg=12, rings=8)
    parts += [dome, dome_ring, ant, tip]
    body = join_into('Body', parts, parts[0])
    origin_to(body, (0, 0, 0))  # v2.1: Body pivot = model root (ground centre)
    # --- rotor: hub + 3 blades, pivot (0,0,2.28), rotates about Blender Z ---
    rparts = []
    hub = cyl('RotorHub', (0, 0, 2.28), 0.09, 0.10, 'DarkSteel', verts=32)
    rparts.append(hub)
    # v2.1: collar + cap close the blade-root gap (blades were 10mm proud
    # of the hub and read as detached from the rear 3/4 view).
    collar = cyl('RotorCollar', (0, 0, 2.28), 0.13, 0.07, 'DarkSteel', verts=32)
    cap = sphere('RotorCap', (0, 0, 2.335), 0.05, 'Gold', seg=24, rings=12, scale=(1, 1, 0.6))
    rparts += [collar, cap]
    for i in range(3):
        a = math.radians(i * 120)
        # v2.1: blade root now starts at r 0.02 (was 0.10) so it is embedded
        # 70mm inside the hub/collar; slightly thicker (0.03) — less 'thin box'.
        cx, cy = math.sin(a)*0.33, math.cos(a)*0.33
        blade = box('RotorBlade%d' % i, (cx, cy, 2.28), (0.13, 0.62, 0.03), 'ShellTeal',
                    bevel_w=0.01, rot=(0, 0, a))
        # pitch tilt: rotate blade about its long axis (local Y after Z rot) — approximate
        # by rotating around the radial axis via extra rotation on the object is complex;
        # instead tilt whole blade slightly about its long axis using rotation_euler order trick:
        blade.rotation_euler = (math.radians(12)*math.cos(a), math.radians(-12)*math.sin(a), a)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
        tipf = box('RotorTip%d' % i, (math.sin(a)*0.63, math.cos(a)*0.63, 2.30),
                   (0.13, 0.06, 0.03), 'Signal', bevel_w=0.008, rot=(0, 0, a))
        rparts += [blade, tipf]
    rotor = join_into('Rotor', rparts, rparts[0])
    origin_to(rotor, (0, 0, 2.28))
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 2.2))
    sg = bpy.context.active_object
    sg.name = 'Signal'
    sg.empty_display_size = 0.15
    return {'sockets_unity': {'Signal': [0.0, 2.2, 0.0]},
            'pivots_unity': {'Rotor': [0.0, 2.28, 0.0]},
            'spec': [1.30, 1.30, 2.40]}

# ---------------- organise: collections + rig root ----------------
def organize(model):
    """Rigging-friendly scene layout (v2.1):
    - root empty named <MODEL_ID> at (0,0,0), parent of every mesh + socket;
      local == world for all children, so FBX/Unity pivots read cleanly.
    - meshes -> <MODEL_ID>_Geo collection, socket empties -> _Sockets.
    No geometry, dimensions or pivots change here."""
    geo = bpy.data.collections.new(model + '_Geo')
    sock = bpy.data.collections.new(model + '_Sockets')
    bpy.context.scene.collection.children.link(geo)
    bpy.context.scene.collection.children.link(sock)
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0))
    root = bpy.context.active_object
    root.name = model
    root.empty_display_size = 0.2
    for o in list(bpy.context.scene.objects):
        if o is root:
            continue
        if o.type == 'MESH':
            geo.objects.link(o)
            bpy.context.scene.collection.objects.unlink(o)
        elif o.type == 'EMPTY':
            sock.objects.link(o)
            bpy.context.scene.collection.objects.unlink(o)
        o.parent = root  # root is identity: local transform == world transform

# ---------------- main ----------------
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    global MATS
    MATS = {}
    for name, (base, rough, metal, size) in MATDEF.items():
        MATS[name] = make_material(name, base, rough, metal)
    info = build_skater() if MODEL == 'ENM_Skater_A' else build_relay()
    organize(MODEL)
    # UVs before bake
    for o in list(bpy.context.scene.objects):
        if o.type == 'MESH':
            add_uv(o)
    bake_all_maps()
    total, per = tri_count()
    dims, mn, mx = bounds()
    print('TRIS', total, per)
    print('DIMS', dims, 'MIN', mn, 'MAX', mx)
    blend_path = os.path.join(SRC, MODEL + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    fbx_path = os.path.join(EXP, MODEL + '.fbx')
    deselect()
    for o in bpy.context.scene.objects:
        if o.type in ('MESH', 'EMPTY'):
            o.select_set(True)
    bpy.context.view_layer.objects.active = None
    bpy.ops.export_scene.fbx(filepath=fbx_path, use_selection=True,
                             object_types={'MESH', 'EMPTY'},
                             axis_forward='-Z', axis_up='Y',
                             apply_scale_options='FBX_SCALE_ALL',
                             use_space_transform=True, bake_space_transform=True,
                             use_triangles=True, bake_anim=False, add_leaf_bones=False,
                             colors_type='LINEAR', mesh_smooth_type='FACE',
                             path_mode='COPY')
    result = {
        'id': MODEL,
        'dims_spec': info['spec'],
        'dims_meas': [round(d, 3) for d in dims],
        'dims_min': [round(v, 3) for v in mn],
        'dims_max': [round(v, 3) for v in mx],
        'tris': total,
        'tris_per_mesh': per,
        'meshes': sorted([o.name for o in bpy.context.scene.objects if o.type == 'MESH']),
        'materials': sorted(MATS.keys()),
        'textures': sorted([f for f in os.listdir(EXP) if f.endswith('.png')]),
        'sockets_unity': info['sockets_unity'],
        'pivots_unity': info['pivots_unity'],
    }
    with open(os.path.join(SRC, 'results_v2.json'), 'w') as f:
        json.dump(result, f, indent=2)
    print('RESULT', json.dumps(result))

main()
