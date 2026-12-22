"""Clean hard-surface versions of the torn arena props, written in the supplier format for Dock.py.
Tools/Tide/props.ps1 [ID ...]   ->  IncomingRemade/<ID>/export
"""
import bpy, bmesh, math, sys, random
import numpy as np
from pathlib import Path
from mathutils import Matrix, Vector, Euler
root = Path(__file__).resolve().parents[2]
dest = root / 'IncomingRemade'
SIZE = 1024
def rgb(h): return tuple(((h >> s & 255) / 255) for s in (16, 8, 0))
# colour, metal, rough
PAINT = {'navy': (0x2c3d5c, .1, .5), 'steel': (0x4d6d92, .15, .5), 'teal': (0x1f9b96, .1, .45), 'cream': (0xf4ead6, .0, .5),
         'dark': (0x1d2636, .2, .55), 'rubber': (0x141925, .0, .8), 'metal': (0xaebccb, .75, .35), 'yellow': (0xffc42c, .0, .45),
         'orange': (0xff8347, .0, .5), 'red': (0xd94434, .0, .45), 'glass': (0x74c6e6, .1, .12), 'void': (0x10151f, .0, .9),
         'team': (0xf6f6f6, .0, .42), 'lamp': (0xfff2cc, .0, .3), 'teamlamp': (0xffffff, .0, .3)}
FLAG = {'team': 'Sheet_team', 'lamp': 'Sheet_signal', 'teamlamp': 'Sheet_team_signal'}

class Build:
    def __init__(s):
        s.bm = bmesh.new(); s.mats = list(PAINT); s.part = s.bm.faces.layers.int.new('part')
        s.parts = ['Body']; s.pivot = {'Body': (0, 0, 0)}; s.now = 0
    def on(s, name, at=(0, 0, 0)):
        if name not in s.parts: s.parts.append(name); s.pivot[name] = at
        s.now = s.parts.index(name)
    def add(s, bm, mat, m=None):
        if m is not None: bm.transform(m)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free()
        n = len(s.bm.faces); s.bm.from_mesh(me); bpy.data.meshes.remove(me); s.bm.faces.ensure_lookup_table()
        for f in s.bm.faces[n:]:
            f.material_index = s.mats.index(mat); f[s.part] = s.now; f.smooth = True
    def box(s, mat, c, size, bevel=.02, rot=(0, 0, 0), seg=2, taper=1.):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            v.co = Vector((v.co[i] * size[i] for i in range(3)))
            if v.co.z > 0: v.co.x *= taper; v.co.y *= taper
        if bevel: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(size) * .45), segments=seg, profile=.6, affect='EDGES', clamp_overlap=True)
        s.add(bm, mat, Matrix.Translation(c) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4())
    def lathe(s, mat, profile, n=24, c=(0, 0, 0), axis='Z', cap=True, arc=None):
        bm = bmesh.new(); rows = []; full = arc is None; k = n if full else n + 1
        for r, z in profile:
            rows.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for a in
                         ((2 * math.pi * i / n) if full else math.radians(arc[0] + (arc[1] - arc[0]) * i / n) for i in range(k))])
        for a, b in zip(rows, rows[1:]):
            for i in range(n if full else n): bm.faces.new((a[i], a[(i + 1) % k], b[(i + 1) % k], b[i]))
        if cap:
            for row in (rows[0], rows[-1]):
                if full: bm.faces.new(row)
        if not full:
            for i in (0, -1): bm.faces.new([row[i] for row in rows])
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
        turn = {'Z': Matrix.Identity(4), 'Y': Matrix.Rotation(math.pi / 2, 4, 'X'), 'X': Matrix.Rotation(math.pi / 2, 4, 'Y')}[axis]
        s.add(bm, mat, Matrix.Translation(c) @ turn)
    def ringblock(s, mat, r0, r1, z0, z1, a0, a1, n=5, bevel=.015):
        bm = bmesh.new(); L = []
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            L.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
        for a, b in zip(L, L[1:]):
            for j in range(4): bm.faces.new((a[j], b[j], b[(j + 1) % 4], a[(j + 1) % 4]))
        bm.faces.new(L[0]); bm.faces.new(L[-1])
        e = [e for e in bm.edges if e.calc_face_angle(0) > .7]
        bmesh.ops.bevel(bm, geom=e, offset=bevel, segments=2, profile=.6, affect='EDGES')
        s.add(bm, mat)
    def prism(s, mat, pts, depth, m=None, bevel=0.):
        """Polygon in XZ, thickness along Y, centred."""
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, -depth / 2, z)) for x, z in pts])
        r = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=(0, depth, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
        if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .6], offset=bevel, segments=2, profile=.6, affect='EDGES', clamp_overlap=True)
        s.add(bm, mat, m)
    def sweep(s, mat, path, half, y, deep):
        """Rectangular band along a path in XZ, outside the path by 'half'."""
        bm = bmesh.new(); rows = []; P = [Vector((x, z)) for x, z in path]
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = Vector((-d.y, d.x))
            a, b = p + n * half[0], p + n * half[1]
            rows.append([bm.verts.new((q.x, yy, q.y)) for q, yy in ((a, y - deep), (b, y - deep), (b, y + deep), (a, y + deep))])
        for a, b in zip(rows, rows[1:]):
            for j in range(4): bm.faces.new((a[j], b[j], b[(j + 1) % 4], a[(j + 1) % 4]))
        bm.faces.new(rows[0]); bm.faces.new(rows[-1])
        s.add(bm, mat)
    def cloth(s, mat, f, nu, nv, thick=.014, pick=None):
        bm = bmesh.new(); G = [[f(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]
        A = [[bm.verts.new(Vector(p) - Vector((0, thick / 2, 0))) for p in row] for row in G]
        B = [[bm.verts.new(Vector(p) + Vector((0, thick / 2, 0))) for p in row] for row in G]
        for i in range(nu):
            for j in range(nv):
                bm.faces.new((A[i][j], A[i + 1][j], A[i + 1][j + 1], A[i][j + 1])); bm.faces.new((B[i][j], B[i][j + 1], B[i + 1][j + 1], B[i + 1][j]))
        edge = [(i, 0) for i in range(nu + 1)] + [(nu, j) for j in range(1, nv + 1)] + [(i, nv) for i in range(nu - 1, -1, -1)] + [(0, j) for j in range(nv - 1, 0, -1)]
        for (a, b), (c, d) in zip(edge, edge[1:] + edge[:1]):
            try: bm.faces.new((A[a][b], B[a][b], B[c][d], A[c][d]))
            except ValueError: pass
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-4)
        s.add(bm, mat)
    def text(s, mat, words, c, height, depth=.03, rz=0):
        cu = bpy.data.curves.new('w', 'FONT'); cu.body = words; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = height; cu.extrude = depth / 2; cu.offset = height * .018; cu.resolution_u = 2
        ob = bpy.data.objects.new('w', cu); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.update()
        me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-4)
        s.add(bm, mat, Matrix.Translation(c) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')); bpy.data.objects.remove(ob)

def chevron(b, mat, c, w, t, depth, m=None, flip=1):
    x, z = c; p = [(-w, -w * flip), (0, 0), (w, -w * flip), (w, (-w - t) * flip), (0, -t * flip), (-w, (-w - t) * flip)]
    b.prism(mat, [(x + u, z + v) for u, v in p], depth, m, .006)

def spawn(b):
    b.lathe('dark', [(0, 0), (1., 0), (1., .045), (.965, .07), (.69, .07), (.655, .035), (0, .035)], 64, cap=False)
    for i in range(8):
        a = i * 45
        b.ringblock('team', .71, .95, .05, .13, a + 3.4, a + 41.6, 8, .022)
        b.ringblock('cream', .795, .865, .1, .137, a + 9, a + 36, 6, .006)
        b.box('metal', (.83 * math.cos(math.radians(a)), .83 * math.sin(math.radians(a)), .085), (.2, .045, .05), .012, (0, 0, a))
    b.lathe('metal', [(.69, .06), (.69, .105), (.675, .115), (.645, .115), (.63, .1), (.63, .03)], 64, cap=False)
    for r in (.33, .49): b.lathe('steel', [(r, .03), (r, .058), (r + .028, .058), (r + .028, .03)], 48, cap=False)
    for i in range(16):
        a = math.radians(i * 22.5); b.box('steel', (.43 * math.cos(a), .43 * math.sin(a), .042), (.42, .022, .022), .005, (0, 0, i * 22.5), 1)
    b.lathe('dark', [(0, .03), (.235, .03), (.225, .075), (.17, .09), (0, .09)], 40, cap=False)
    b.lathe('teamlamp', [(0, .08), (.155, .08), (.15, .1), (.1, .122), (.04, .131), (0, .131)], 40, cap=False)
    for i in range(4):
        a = i * 90 + 45; c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        b.box('navy', (.965 * c, .965 * d, .055), (.1, .3, .11), .02, (0, 0, a)); b.box('yellow', (.975 * c, .975 * d, .105), (.05, .22, .025), .008, (0, 0, a))

def baffle(b):
    b.box('dark', (0, 0, .11), (4., .34, .22), .03)
    for i in range(12): b.prism('yellow', [(-.09, -.06), (.03, -.06), (.09, .06), (-.03, .06)], .02, Matrix.Translation((-1.815 + i * .33, -.172, .115)))
    for x in (-1.91, 0, 1.91):
        b.box('navy', (x, 0, 1.03), (.17, .24, 1.72), .025); b.box('cream', (x, 0, 1.93), (.2, .28, .11), .03)
        for z in (.36, 1.1, 1.7): b.lathe('metal', [(0, 0), (.032, 0), (.028, .02), (0, .024)], 10, (x, -.118, z), 'Y', cap=False)
    b.box('teal', (0, 0, 1.8), (3.8, .17, .15), .05); b.box('teal', (0, 0, 1.22), (3.8, .15, .12), .04)
    for s in (-.955, .955):
        b.box('steel', (s, .02, .72), (1.75, .06, .92), .01)
        for i in range(8): b.box('steel', (s - .77 + i * .22, -.02, .72), (.11, .06, .9), .022)
        b.box('team', (s, -.05, .86), (1.72, .05, .3), .015)
        for i in range(3): chevron(b, 'cream', (0, 0), .085, .075, .03, Matrix.Translation((s - .2 + i * .2, -.085, .86)) @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation((0, 0, .06)))
        for i in range(9): b.lathe('metal', [(.024, 1.25), (.024, 1.76)], 10, (s - .76 + i * .19, 0, 0))

def speaker(b):
    b.box('navy', (0, .06, .92), (1.36, .66, 1.68), .09, seg=3)
    b.box('cream', (0, -.27, .92), (1.4, .1, 1.72), .05, seg=3); b.box('dark', (0, -.3, .92), (1.24, .09, 1.56), .04)
    for x in (-.57, .57):
        for y in (-.2, .3): b.lathe('rubber', [(0, 0), (.075, 0), (.085, .05), (.07, .1), (0, .1)], 14, (x, y, 0), cap=False)
        for z in (.13, 1.71):
            b.box('metal', (x * 1.12, -.3, z), (.17, .12, .17), .03)
        b.box('team', (x * 1.205, .08, .92), (.04, .3, 1.3), .015)
        b.box('dark', (x * 1.21, .3, 1.2), (.06, .12, .34), .02)
        b.lathe('teamlamp', [(0, 0), (.05, 0), (.045, .025), (0, .035)], 14, (x * .86, -.335, .9), 'Y', cap=False)
    b.box('dark', (0, .39, .9), (.9, .04, 1.1), .015)
    for i in range(6): b.box('metal', (0, .405, .55 + i * .14), (.7, .03, .05), .01)
    b.box('metal', (0, -.02, 1.785), (.6, .07, .05), .02)
    for x in (-.28, .28): b.box('metal', (x, -.02, 1.76), (.07, .07, .06), .015)
    for k, z in ((0, 1.3), (1, .5)):
        b.lathe('metal', [(.375, 0), (.4, .015), (.4, .05), (.37, .06), (.33, .06), (.33, 0)], 40, (0, -.33, z), 'Y', cap=False)
        for i in range(8):
            a = math.radians(i * 45 + 22.5); b.lathe('dark', [(0, 0), (.016, 0), (.014, .012), (0, .014)], 8, (.366 * math.cos(a), -.388, z + .366 * math.sin(a)), 'Y', cap=False)
    for k, z in ((0, 1.3), (1, .5)):
        b.on('Cone%d' % k, (0, -.35, z))
        b.lathe('rubber', [(.335, -.03), (.33, .015), (.31, .04), (.285, .03), (.27, .0)], 36, (0, -.35, z), 'Y', cap=False)
        b.lathe('steel', [(.275, .005), (.2, -.05), (.12, -.1), (0, -.1)], 36, (0, -.35, z), 'Y', cap=False)
        b.lathe('team', [(.135, -.1), (.13, -.06), (.1, -.025), (.05, -.005), (0, 0)], 28, (0, -.35, z), 'Y', cap=False)

def flag(b):
    b.lathe('rubber', [(0, 0), (.148, 0), (.15, .03), (.14, .06), (.07, .085), (0, .085)], 28, cap=False)
    b.lathe('team', [(.12, .05), (.123, .078), (.085, .09), (.07, .085)], 28, cap=False)
    b.lathe('metal', [(.024, .06), (.024, 2.5)], 12); b.lathe('dark', [(.036, .3), (.04, .32), (.04, .5), (.036, .52)], 12)
    b.on('Vane', (0, 0, 1.))
    b.lathe('yellow', [(0, 2.5), (.035, 2.5), (.045, 2.535), (.03, 2.575), (0, 2.585)], 14, cap=False)
    for z in (.72, 2.46): b.lathe('dark', [(.034, z - .03), (.042, z - .02), (.042, z + .02), (.034, z + .03)], 12, cap=False)
    def edge(v): return .30 + .36 * math.sin(math.pi * min(1, v * .62 + .2)) - .52 * max(0, v - .72) ** 1.6 * 3.1
    def surf(u0, u1, v0, v1, lift=0):
        def f(u, v):
            u = u0 + (u1 - u0) * u; v = v0 + (v1 - v0) * v; w = max(.05, edge(v))
            return (.03 + w * u, .045 * math.sin(4.2 * u * w * 2 + v * 5) * u + lift, .72 + 1.74 * v - .1 * u * (1 - v))
        return f
    b.cloth('team', surf(0, 1, 0, 1), 10, 26)
    b.cloth('navy', surf(0, .11, 0, 1), 2, 26, .024)
    for v in (.12, .2, .28): b.cloth('cream', surf(.14, .98, v, v + .045), 9, 2, .022)
    b.cloth('cream', surf(.3, .82, .47, .73), 7, 7, .022)
    b.cloth('navy', surf(.4, .72, .52, .68), 6, 6, .03)

def zone(b):
    b.lathe('dark', [(0, 0), (.223, 0), (.225, .025), (.2, .045), (.1, .06), (0, .06)], 32, cap=False)
    b.lathe('team', [(.205, .03), (.2, .056), (.15, .064), (.14, .05)], 32, cap=False)
    b.lathe('metal', [(.014, .04), (.014, .84)], 12, (-.16, 0, 0))
    b.lathe('dark', [(.03, .04), (.03, .1), (.02, .115)], 12, (-.16, 0, 0))
    b.on('Flag', (-.16, 0, .6))
    b.lathe('teamlamp', [(0, .83), (.024, .838), (.032, .86), (.024, .884), (0, .892)], 14, (-.16, 0, 0), cap=False)
    def tri(u0, u1, k, lift=0):
        def f(u, v):
            u = u0 + (u1 - u0) * u; h = .175 * (1 - u) * k + .004
            return (-.152 + .37 * u, .022 * math.sin(u * 7) * u, .645 + (v * 2 - 1) * h - .02 * u)
        return f
    b.cloth('team', tri(0, 1, 1), 14, 6, .012); b.cloth('navy', tri(0, .09, 1.02), 2, 6, .02); b.cloth('cream', tri(.16, .62, .5), 7, 3, .019)

def mast(b):
    b.box('dark', (0, 0, .06), (.52, .52, .12), .03); b.box('yellow', (0, 0, .135), (.42, .42, .05), .015)
    for x in (-.19, .19):
        for y in (-.19, .19): b.lathe('metal', [(0, .1), (.032, .1), (.032, .16), (.02, .175), (0, .175)], 8, (x, y, 0), cap=False)
    b.lathe('teal', [(.15, .14), (.125, .6), (.082, 4.55), (.07, 4.62), (0, 4.62)], 20, cap=False)
    for z in (1.5, 1.86, 3.3): b.lathe('cream', [(.155 - .0165 * z - .02, z), (.158 - .0165 * z, z + .01), (.156 - .0165 * z, z + .2), (.153 - .0165 * z - .02, z + .21)], 20, cap=False)
    b.box('navy', (0, -.13, .82), (.2, .12, .4), .025); b.box('yellow', (0, -.193, .88), (.09, .015, .11), .004)
    for i in range(9):
        z = 1.25 + i * .34; b.box('metal', (0, .1 + .05, z), (.24, .03, .03), .01)
        for x in (-.11, .11): b.box('metal', (x, .1, z), (.028, .12, .028), .008)
    b.box('navy', (0, .02, 4.6), (1.28, .12, .12), .03)
    for x in (-.62, .62): b.lathe('yellow', [(0, -.02), (.05, -.02), (.05, .02), (0, .02)], 12, (x, .02, 4.6), 'X', cap=False)
    b.lathe('metal', [(.012, 4.62), (.008, 5.18)], 8); b.lathe('teamlamp', [(0, 5.12), (.028, 5.13), (.035, 5.16), (.02, 5.19), (0, 5.195)], 12, cap=False)
    for i, x in enumerate((-.45, 0, .45)):
        b.on('Head%d' % i, (x, 0, 4.6))
        t = Matrix.Translation((x, 0, 4.6)) @ Matrix.Rotation(math.radians(16), 4, 'X') @ Matrix.Rotation(math.radians((-1, 0, 1)[i] * 14), 4, 'Z')
        def put(mat, c, size, bev=.03, taper=1.):
            k = len(b.bm.verts); b.box(mat, c, size, bev, taper=taper); b.bm.verts.ensure_lookup_table()
            for v in b.bm.verts[k:]: v.co = t @ v.co
        put('navy', (0, -.17, .06), (.38, .28, .46), .06); put('cream', (0, -.31, .06), (.41, .07, .49), .025)
        put('lamp', (0, -.335, .06), (.32, .05, .4), .02); put('teal', (0, -.37, .32), (.42, .2, .035), .012)
        for k in range(4): put('dark', (0, -.04, -.08 + k * .09), (.3, .05, .03), .008)
        put('metal', (0, -.02, .02), (.1, .12, .16), .02)

def hangar(b):
    W, H, R = 4.18, 2.5, 3.62
    arch = [(-W, .2), (-W, H)] + [(-W * math.cos(math.pi * i / 28), H + R * math.sin(math.pi * i / 28)) for i in range(1, 28)] + [(W, H), (W, .2)]
    b.box('dark', (0, 0, .11), (8.96, 5.98, .22), .05); b.box('yellow', (0, -2.98, .2), (8.7, .05, .07), .012)
    b.sweep('steel', arch, (-.08, .06), 0, 2.86)
    for i in range(17): b.sweep('steel' if i % 4 else 'navy', arch, (.03, .15 if i % 4 else .19), -2.56 + i * .32, .07)
    for y in (-2.86, 2.86): b.sweep('teal', arch, (-.16, .24), y, .14)
    dw, dh = 2.36, 3.5
    b.prism('cream', [(-W, .2), (-dw, .2), (-dw, dh), (dw, dh), (dw, .2), (W, .2)] + arch[::-1][1:-1], .12, Matrix.Translation((0, -2.78, 0)))
    b.prism('cream', arch, .12, Matrix.Translation((0, 2.78, 0)))
    for s in (-1, 1):
        b.box('navy', (s * (dw + .12), -2.88, 1.9), (.28, .22, 3.4), .04)
        b.box('orange', (s * 3.45, -2.86, 1.35), (1.1, .06, 2.1), .02)
        for k in range(5): b.box('cream', (s * 3.45, -2.9, .62 + k * .36), (.94, .04, .12), .012)
        b.box('dark', (s * 1.75, -3., 4.1), (.1, .3, .1), .02); b.lathe('teal', [(.05, .16), (.1, .12), (.2, 0), (.19, -.02)], 18, (s * 1.75, -3.12, 3.98)); b.lathe('lamp', [(0, -.06), (.08, -.05), (.12, .01), (0, .02)], 16, (s * 1.75, -3.12, 3.98), cap=False)
    b.box('navy', (0, -2.92, dh + .1), (5.2, .26, .26), .04); b.box('metal', (.5, -3.0, dh - .05), (6.1, .06, .08), .015)
    b.box('navy', (0, -2.9, 4.62), (2.9, .16, .74), .06); b.box('team', (0, -2.95, 4.62), (2.74, .12, .6), .04); b.text('cream', 'DOCK 04', (0, -3.02, 4.6), .46, .05)
    b.lathe('navy', [(.42, 0), (.46, .02), (.46, .12), (.4, .14), (.36, .1)], 32, (0, -2.84, 5.5), 'Y', cap=False); b.lathe('dark', [(0, .03), (.4, .03)], 24, (0, -2.84, 5.5), 'Y', cap=False)
    for i in range(5):
        b.box('metal', (0, -2.9, 5.5), (.74, .03, .09), .012, (0, i * 36, 0), 1)
    b.lathe('yellow', [(0, .06), (.09, .06), (.08, .12), (0, .13)], 14, (0, -2.84, 5.5), 'Y', cap=False)
    b.box('void', (0, -1.95, 1.9), (4.9, .1, 3.5), 0); b.box('void', (0, -2.4, .25), (4.9, .9, .04), 0); b.box('lamp', (-1.5, -2.02, 2.9), (1.1, .06, .1), .02)
    b.box('orange', (-1.75, -2.25, .62), (.75, .5, .74), .04); b.box('steel', (-1.75, -2.25, 1.2), (.6, .45, .42), .04)
    for s in (-1, 1):
        for i in range(4):
            y = -1.75 + i * 1.12
            if s > 0 and i == 0: continue
            b.box('navy', (s * 4.28, y, 1.55), (.16, .72, 1.2), .03); b.box('glass', (s * 4.33, y, 1.55), (.1, .56, 1.04), .015); b.box('navy', (s * 4.37, y, 1.6), (.05, .6, .05), .01)
        b.box('team', (s * 4.26, 0, .55), (.1, 5.6, .26), .02)
        b.box('metal', (s * 4.36, 2.55, 1.4), (.1, .1, 2.5), .03)
    for y in (-1.3, 1.3):
        b.lathe('navy', [(.3, 5.95), (.3, 6.2), (.27, 6.22)], 20, (0, y, 0)); b.lathe('teal', [(.44, 6.2), (.44, 6.27), (.3, 6.42), (.08, 6.48), (0, 6.48)], 20, (0, y, 0), cap=False)
    b.box('navy', (4.32, -2., 1.6), (.12, .5, .5), .03)
    b.box('navy', (-3.2, 2.86, 1.2), (1.1, .1, 2.2), .03); b.box('team', (1.2, 2.86, 1.7), (3.2, .08, 1.3), .03); b.text('cream', '04', (1.2, 2.93, 1.68), 1.05, .06, 180)
    b.on('HoseReel', (4.45, -2., 1.6))
    b.lathe('red', [(.3, -.09), (.33, -.09), (.33, -.06), (.2, -.05), (.2, .05), (.33, .06), (.33, .09), (.3, .09), (0, .07)], 28, (4.46, -2., 1.6), 'X', cap=False)
    b.lathe('rubber', [(.2, -.05), (.27, -.045), (.29, 0), (.27, .045), (.2, .05)], 28, (4.46, -2., 1.6), 'X', cap=False); b.box('metal', (4.57, -2., 1.72), (.05, .04, .2), .012)
    b.on('PersonDoor', (-2.75, 2.95, 0))
    b.box('teal', (-3.2, 2.95, 1.2), (.88, .07, 1.96), .02); b.box('glass', (-3.2, 2.99, 1.72), (.5, .03, .5), .015); b.box('metal', (-3.54, 3., 1.15), (.06, .05, .2), .015)
    b.on('DoorMain', (0, -2.95, 0))
    b.box('metal', (0, -2.97, 1.85), (4.78, .1, 3.26), .02)
    for i in range(9): b.box('steel', (0, -3.0, .42 + i * .355), (4.7, .08, .3), .03)
    for i in range(6): b.box('navy', (-1.85 + i * .74, -3.04, 2.55), (.6, .05, .42), .03); b.box('glass', (-1.85 + i * .74, -3.055, 2.55), (.48, .05, .3), .015)
    b.box('dark', (0, -3.04, .5), (4.7, .05, .36), .01)
    for i in range(13): b.prism('yellow', [(-.17, -.16), (.03, -.16), (.17, .16), (-.03, .16)], .03, Matrix.Translation((-2.2 + i * .366, -3.07, .5)))
    b.box('team', (0, -3.04, 1.5), (4.7, .05, .62), .015); b.box('dark', (-2.1, -3.09, 1.9), (.08, .08, .5), .02)

def finish(b, key, sockets):
    out = dest / key / 'export'; (out / 'textures').mkdir(parents=True, exist_ok=True)
    bmesh.ops.triangulate(b.bm, faces=list(b.bm.faces), quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.dissolve_degenerate(b.bm, dist=1e-5, edges=list(b.bm.edges))
    bmesh.ops.triangulate(b.bm, faces=list(b.bm.faces))
    for e in b.bm.edges: e.smooth = e.calc_face_angle(0) < math.radians(52)
    me = bpy.data.meshes.new(key); b.bm.to_mesh(me)
    ob = bpy.data.objects.new(key, me); sc = bpy.context.scene; sc.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    img = {k: bpy.data.images.new(k, SIZE, SIZE, alpha=False, float_buffer=True) for k in ('BaseColor', 'Roughness', 'Metallic')}
    size = max(ob.dimensions)
    trees = []
    for name in b.mats:
        c, metal, rough = PAINT[name]; m = bpy.data.materials.new(name); m.use_nodes = True; me.materials.append(m)
        t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
        o = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission'); L(em.outputs[0], o.inputs[0])
        tex = N('ShaderNodeTexImage'); t.nodes.active = tex
        lin = [((v + .055) / 1.055) ** 2.4 if v > .04 else v / 12.92 for v in rgb(c)]
        def math_(op, a, d):
            n = N('ShaderNodeMath'); n.operation = op
            for i, v in enumerate((a, d)):
                if isinstance(v, (int, float)): n.inputs[i].default_value = v
                else: L(v, n.inputs[i])
            return n.outputs[0]
        def mix(f, a, d):
            n = N('ShaderNodeMix'); n.data_type = 'RGBA'; L(f, n.inputs[0])
            for i, v in ((6, a), (7, d)):
                if isinstance(v, (tuple, list)): n.inputs[i].default_value = (*v, 1)
                else: L(v, n.inputs[i])
            return n.outputs[2]
        def ramp(v, a, d):
            n = N('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; L(v, n.inputs[0]); n.inputs[1].default_value = a; n.inputs[2].default_value = d; return n.outputs[0]
        geo = N('ShaderNodeNewGeometry'); ao = N('ShaderNodeAmbientOcclusion'); ao.samples = 12; ao.inputs['Distance'].default_value = min(.9, size * .11)
        near = N('ShaderNodeAmbientOcclusion'); near.samples = 12; near.inputs['Distance'].default_value = min(.12, size * .03)
        bev = N('ShaderNodeBevel'); bev.samples = 8; bev.inputs[0].default_value = min(.03, size * .012)
        dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; L(bev.outputs[0], dot.inputs[0]); L(geo.outputs['Normal'], dot.inputs[1])
        noise = N('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 9 / max(.6, size ** .7); noise.inputs['Detail'].default_value = 4; L(geo.outputs['Position'], noise.inputs['Vector'])
        big = N('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = 2.4 / size; big.inputs['Detail'].default_value = 2; L(geo.outputs['Position'], big.inputs['Vector'])
        glow = name in ('lamp', 'teamlamp')
        base = tuple(lin); pale = tuple(min(1, v * 1.35 + .05) for v in lin); low = tuple(v * k for v, k in zip(lin, (.34, .38, .5))); soft = tuple(v * k for v, k in zip(lin, (.8, .83, .9)))
        col = mix(ramp(big.outputs[0], .35, .65), soft, base)
        occ = math_('MULTIPLY', math_('POWER', ao.outputs['AO'], .8), math_('POWER', near.outputs['AO'], .7))
        col = mix(ramp(occ, .12, .86), low, col)
        wear = math_('MULTIPLY', ramp(math_('SUBTRACT', 1, dot.outputs['Value']), .01, .12), ramp(noise.outputs[0], .36, .58))
        col = mix(math_('MULTIPLY', wear, 0 if glow else .75), col, pale)
        if glow: col = mix(ramp(occ, 0, 1), tuple(v * .8 for v in lin), base)
        gray = N('ShaderNodeRGB'); trees.append((em, tex, col, gray, metal, rough, wear))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); me.uv_layers.new(name='Coordinates')
    bpy.ops.uv.smart_project(angle_limit=1.1, island_margin=.004, area_weight=.3, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.empty(2 * len(me.loops), 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = .003 + .994 * uv; me.uv_layers[0].data.foreach_set('uv', uv)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.bake.margin = 6; sc.view_settings.view_transform = 'Standard'
    for kind in img:
        for (em, tex, col, gray, metal, rough, wear), m in zip(trees, me.materials):
            tex.image = img[kind]
            for l in list(em.inputs[0].links): m.node_tree.links.remove(l)
            if kind == 'BaseColor': m.node_tree.links.new(col, em.inputs[0])
            else: em.inputs[0].default_value = (*[metal if kind == 'Metallic' else rough] * 3, 1)
        sc.cycles.samples = 24 if kind == 'BaseColor' else 1
        assert 'FINISHED' in bpy.ops.object.bake(type='EMIT')
        a = np.empty(SIZE * SIZE * 4, 'f'); img[kind].pixels.foreach_get(a); a = a.reshape(SIZE, SIZE, 4)
        if kind == 'BaseColor': a[..., :3] = np.where(a[..., :3] <= .0031308, a[..., :3] * 12.92, 1.055 * np.maximum(a[..., :3], 1e-6) ** (1 / 2.4) - .055)
        a[..., 3] = 1
        im = bpy.data.images.new('o', SIZE, SIZE, alpha=False); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.clip(a, 0, 1).ravel())
        im.filepath_raw = str(out / 'textures' / f'{key}_Sheet_{kind}.png'); im.file_format = 'PNG'; im.save(); img[kind] = im
    ids = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('material_index', ids)
    final = []; index = {}
    for name in ('Sheet', 'Sheet_team', 'Sheet_signal', 'Sheet_team_signal'):
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
        for kind, slot in (('BaseColor', 'Base Color'), ('Roughness', 'Roughness'), ('Metallic', 'Metallic')):
            n = t.nodes.new('ShaderNodeTexImage'); n.image = img[kind]; t.links.new(n.outputs[0], p.inputs[slot])
        index[name] = len(final); final.append(m)
    me.materials.clear()
    for m in final: me.materials.append(m)
    me.polygons.foreach_set('material_index', np.array([index[FLAG.get(b.mats[i], 'Sheet')] for i in ids], 'i'))
    mod = ob.modifiers.new('n', 'WEIGHTED_NORMAL'); mod.keep_sharp = True; mod.weight = 60
    bpy.ops.object.modifier_apply(modifier='n')
    tag = np.empty(len(me.polygons), 'i'); me.attributes['part'].data.foreach_get('value', tag)
    objects = []
    for i, name in enumerate(b.parts):
        o = ob.copy(); o.data = me.copy(); sc.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(o.data); layer = bm.faces.layers.int['part']
        keep = o.data
        normals = None
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[layer] != i], context='FACES'); bm.to_mesh(keep); bm.free()
        keep.attributes.remove(keep.attributes['part'])
        at = Vector(b.pivot[name]); keep.transform(Matrix.Translation(-at)); o.location = at; o.name = name; objects.append(o)
        used = sorted({p.material_index for p in keep.polygons}); print('PART', key, name, len(keep.polygons), used)
    bpy.data.objects.remove(ob); objects[0].name = 'Body'
    for n, at in sockets.items():
        e = bpy.data.objects.new(n, None); e.location = at; sc.collection.objects.link(e); objects.append(e)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(out / (key + '.fbx')), use_selection=True, axis_forward='-Z', axis_up='Y', bake_anim=False, path_mode='RELATIVE', mesh_smooth_type='FACE', object_types={'MESH', 'EMPTY'})
    lo = np.min([[(o.matrix_world @ v.co)[k] for k in range(3)] for o in objects if o.type == 'MESH' for v in o.data.vertices], 0); hi = np.max([[(o.matrix_world @ v.co)[k] for k in range(3)] for o in objects if o.type == 'MESH' for v in o.data.vertices], 0)
    print('PROP', key, sum(len(o.data.polygons) for o in objects if o.type == 'MESH'), 'size', (hi - lo).round(3), flush=True)

ALL = {'ARN_Spawn_A': (spawn, {}), 'ARN_Baffle_A': (baffle, {}), 'ARN_Speaker_A': (speaker, {}), 'ARN_Flag_A': (flag, {}),
       'ARN_Zone_A': (zone, {'Signal': (0, 0, .9)}), 'ARN_Mast_A': (mast, {}), 'ARN_Hangar_A': (hangar, {})}
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for key, (make, sockets) in ALL.items():
    if want and key not in want: continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    b = Build(); make(b); finish(b, key, sockets)
