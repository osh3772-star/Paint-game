"""Clean versions of the torn harbour props, built with the tools in props.py.
Tools/Tide/harbour.ps1 ID ...   ->  IncomingRemade/<ID>/export
"""
import sys, math, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy, bmesh, props
from props import Build, PAINT, FLAG, finish, chevron
from mathutils import Matrix, Vector
PAINT.update({'leaf': (0x37a86b, .0, .55), 'lime': (0x9fd64a, .0, .5), 'pink': (0xff7fa6, .0, .5), 'terra': (0xe2794a, .0, .6), 'pane': (0x2f8fa0, .1, .16), 'glow': (0xffd98a, .0, .3),
              'sun': (0xffb52a, .0, .4), 'rope': (0xd9b27a, .0, .8), 'wood': (0xb9794a, .0, .7), 'bark': (0xc79a68, .0, .75), 'sand': (0xf0d59c, .0, .8), 'blue': (0x3a7bd5, .1, .4),
              'net': (0x24485e, .0, .8), 'shell': (0xffe9d6, .0, .4), 'neon': (0xd1ff48, .0, .35), 'grass': (0x2c8f6b, .0, .6),
              'rose': (0xd9527f, .0, .5), 'blush': (0xffb3c4, .0, .5), 'ember': (0xe2592f, .0, .5), 'peach': (0xffb483, .0, .5), 'deep': (0x146f78, .0, .5), 'mint': (0x7fdcc8, .0, .5), 'ember_glow': (0xff5a36, .0, .35)})
FLAG.update({'glow': 'Sheet_signal', 'neon': 'Sheet_signal', 'ember_glow': 'Sheet_signal'})
T = Matrix.Translation
def R(deg, axis): return Matrix.Rotation(math.radians(deg), 4, axis)
def polar(r, a, z=0): return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)

def wheel(b, c, r, w, side):
    x, y, z = c
    b.lathe('rubber', [(r * .55, -w / 2), (r * .93, -w / 2), (r, -w * .32), (r, w * .32), (r * .93, w / 2), (r * .55, w / 2), (r * .55, -w / 2)], 26, c, 'X', cap=False)
    b.lathe('metal', [(0, -w * .3), (r * .62, -w * .3), (r * .62, w * .3), (0, w * .3)], 22, c, 'X', cap=False)
    b.lathe('yellow', [(0, 0), (r * .2, 0), (r * .16, w * .12), (0, w * .14)], 12, (x + side * w * .3, y, z), 'X', cap=False) if side > 0 else b.lathe('yellow', [(0, -w * .14), (r * .16, -w * .12), (r * .2, 0), (0, 0)], 12, (x + side * w * .3, y, z), 'X', cap=False)
    for i in range(5):
        a = math.radians(i * 72); b.box('navy', (x + side * w * .3, y + r * .4 * math.cos(a), z + r * .4 * math.sin(a)), (w * .1, r * .2, r * .2), r * .05, (i * 72, 0, 0), 1)

def rounded(w, d, r, n=6):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for i in range(n + 1): a = math.radians(a0 + 90 * i / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def stack(b, mat, rings, m=None):
    """Closed skin through (outline, height) rings; every outline has the same number of points."""
    bm = bmesh.new(); rows = [[bm.verts.new((x, y, z)) for x, y in pts] for pts, z in rings]; n = len(rows[0])
    for p, q in zip(rows, rows[1:]):
        for i in range(n): bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1]); b.add(bm, mat, m)

def tube(b, mat, path, r, n=10, closed=False, taper=None):
    bm = bmesh.new(); P = [Vector(p) for p in path]; rows = []; up = Vector((0, 0, 1)); k = len(P)
    for i, p in enumerate(P):
        d = (P[(i + 1) % k] - P[i - 1]) if closed else (P[min(i + 1, k - 1)] - P[max(i - 1, 0)]); d.normalize()
        s = d.cross(up); s = s.normalized() if s.length > 1e-3 else Vector((1, 0, 0)); up = s.cross(d).normalized()
        q = r * (taper(i / (k - 1)) if taper else 1)
        rows.append([bm.verts.new(p + (s * math.cos(2 * math.pi * j / n) + up * math.sin(2 * math.pi * j / n)) * q) for j in range(n)])
    pairs = list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if closed else [])
    for a, c in pairs:
        for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], c[(j + 1) % n], c[j]))
    if not closed: bm.faces.new(rows[0]); bm.faces.new(rows[-1])
    b.add(bm, mat)

def ball(b, mat, c, size, u=14, v=9, m=None, dent=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=.5)
    for x in bm.verts:
        if dent: x.co *= dent(x.co.normalized())
        x.co = Vector((x.co.x * size[0], x.co.y * size[1], x.co.z * size[2]))
    b.add(bm, mat, T(c) @ (m or Matrix.Identity(4)))

def ribbon(b, mat, top, low, n, depth, m):
    """Flat band whose edges are functions of 0..1 giving (x, z)."""
    pts = [top(i / n) for i in range(n + 1)] + [low(i / n) for i in range(n, -1, -1)]; bm = bmesh.new()
    A = [bm.verts.new((x, -depth / 2, z)) for x, z in pts]; B = [bm.verts.new((x, depth / 2, z)) for x, z in pts]; k = len(pts)
    for i in range(n):
        j = k - 1 - i; bm.faces.new((A[i], A[i + 1], A[j - 1], A[j])); bm.faces.new((B[i], B[j], B[j - 1], B[i + 1]))
    for i in range(k): bm.faces.new((A[i], B[i], B[(i + 1) % k], A[(i + 1) % k]))
    b.add(bm, mat, m)

def bush(b, c, s, seed, flower='pink'):
    rng = random.Random(seed)
    for i in range(5):
        a = i * 72 + rng.uniform(-20, 20); q = polar(s * .32, a, s * rng.uniform(.2, .34)); k = s * rng.uniform(.6, .78)
        ball(b, 'leaf' if i % 2 else 'grass', (c[0] + q[0], c[1] + q[1], c[2] + q[2]), (k, k, k * .9), 9, 6)
    ball(b, 'lime', (c[0], c[1], c[2] + s * .5), (s * .7, s * .7, s * .62), 10, 7)
    for i in range(4):
        a = i * 90 + rng.uniform(-30, 30); q = polar(s * .44, a, s * rng.uniform(.42, .66)); ball(b, flower, (c[0] + q[0], c[1] + q[1], c[2] + q[2]), (s * .2,) * 3, 7, 5)

def tram(b):
    b.box('navy', (0, 0, .8), (2.8, 7.7, .5), .14, seg=3)
    b.box('cream', (0, 0, 1.72), (2.9, 7.96, 2.0), .44, seg=5)
    b.box('dark', (0, 0, 1.98), (2.93, 6.95, .92), .2, seg=3)
    b.box('teal', (0, 0, 2.72), (2.5, 7.3, .26), .11, seg=3); b.box('cream', (0, 0, 2.86), (1.9, 6.5, .1), .04)
    for s in (-1, 1):
        m = R(90, 'Z')
        for y0, y1, yes in ((-3.52, -3.1, 0), (-1.86, 1.86, 1), (3.1, 3.52, 0)):
            w = lambda t, k, y0=y0, y1=y1: (y0 + (y1 - y0) * t, k + (.1 * math.sin((y0 + (y1 - y0) * t) * 3.38) if yes else 0))
            if yes:
                ribbon(b, 'team', lambda t: w(t, 1.42), lambda t: w(t, 1.1), 28, .05, T((s * 1.452, 0, 0)) @ m)
                ribbon(b, 'yellow', lambda t: w(t, 1.045), lambda t: w(t, .985), 28, .05, T((s * 1.45, 0, 0)) @ m)
        for i in range(4): b.box('glass', (s * 1.462, -1.38 + i * .92, 1.98), (.05, .76, .7), .06, seg=2); b.box('cream', (s * 1.478, -1.62 + i * .92, 2.1), (.03, .05, .34), .012, (22, 0, 0), 1)
        for y in (-2.5, 2.5):
            b.box('teal', (s * 1.44, y, 1.62), (.08, 1.3, 1.62), .05); b.box('void', (s * 1.462, y, 1.6), (.06, 1.1, 1.44), .02); b.box('yellow', (s * 1.475, y, .78), (.17, 1.14, .09), .03)
        b.box('metal', (s * 1.47, 0, 2.52), (.06, 6.2, .05), .015)
        for y in (-3.3, 3.3): b.box('yellow', (s * 1.455, y, 1.26), (.05, .3, .12), .03)
        b.box('dark', (0, s * 3.86, 1.98), (2.32, .34, .96), .16, seg=4); b.box('glass', (0, s * 3.9, 1.99), (2.08, .3, .74), .13, seg=4)
        for x, w in ((-.62, .1), (-.42, .05)): b.box('cream', (x, s * 4.045, 2.0), (w, .03, .5), .012, (0, 26, 0), 1)
        b.box('dark', (.0, s * 4.05, 1.86), (.05, .03, .46), .01, (0, 34 * s, 0), 1)
        b.box('team', (0, s * 3.92, 1.27), (2.0, .16, .2), .06); b.box('orange', (0, s * 3.86, .74), (2.5, .42, .26), .1, seg=3)
        b.box('navy', (0, s * 3.55, 2.86), (1.66, .5, .4), .1, seg=3); b.box('lamp', (0, s * 3.79, 2.88), (1.4, .06, .26), .025)
        for i in range(3): chevron(b, 'navy', (0, 0), .07, .07, .04, T((-.22 + i * .2 + .1, s * 3.82, 2.88)) @ R(90, 'Y') @ T((0, 0, .06)))
        for x in (-.84, .84):
            q = T((x, s * 3.94, 1.06)) @ (R(90, 'X') if s < 0 else R(-90, 'X')); c = len(b.bm.verts)
            b.lathe('teal', [(0, -.1), (.21, -.1), (.21, .05), (.17, .09), (0, .09)], 22, cap=False); b.lathe('lamp', [(0, .02), (.15, .02), (.14, .1), (.08, .135), (0, .145)], 20, cap=False)
            b.bm.verts.ensure_lookup_table()
            for v in b.bm.verts[c:]: v.co = q @ v.co
            b.box('red' if s > 0 else 'yellow', (x * 1.0, s * 3.95, 1.5), (.26, .12, .09), .035)
        b.box('navy', (0, s * 2, 2.95), (1.5, 1.5, .22), .07, seg=3); b.lathe('metal', [(.56, .0), (.62, .0), (.62, .05), (.56, .05), (.56, 0)], 28, (0, s * 2, 3.04), cap=False); b.lathe('void', [(0, 0), (.57, 0), (.57, .012), (0, .012)], 24, (0, s * 2, 3.055), cap=False)
        b.on('FanRotor_' + 'FB'[s > 0], (0, s * 2, 3.0))
        b.lathe('yellow', [(0, 3.05), (.13, 3.05), (.11, 3.12), (0, 3.13)], 14, (0, s * 2, 0), cap=False)
        for i in range(4):
            a = i * 90; q = polar(.32, a); b.box('cream', (q[0], q[1] + s * 2, 3.085), (.44, .17, .022), .008, (14, 0, a), 1)
        b.on('Body')
    b.box('cream', (0, 0, 2.95), (1.1, 1.3, .16), .06); b.box('orange', (0, 0, 3.02), (.9, .16, .06), .02)
    for k, (tag, y0) in enumerate((('F', -2.6), ('B', 2.6))):
        b.on('Bogie_' + tag, (0, y0, .9)); b.box('dark', (0, y0, .6), (1.9, 2.2, .24), .06)
        for i, y in enumerate((y0 - .7, y0 + .7)):
            b.on(f'Axle_{tag}{i}', (0, y, .395)); b.lathe('metal', [(.07, -1.1), (.07, 1.1)], 12, (0, y, .395), 'X')
            for side, x in (('L', -1.25), ('R', 1.25)):
                s = -1 if x < 0 else 1
                b.on(f'Wheel_{tag}{i}_{side}', (x, y, .395)); wheel(b, (x, y, .395), .39, .24, s)
                b.on(f'Suspension_{tag}{i}_{side}', (x, y, .95)); b.lathe('metal', [(.045, .44), (.045, .93)], 10, (s * 1.03, y, 0))
                for j in range(4): b.lathe('yellow', [(.05, .5 + j * .1), (.085, .52 + j * .1), (.085, .55 + j * .1), (.05, .57 + j * .1)], 12, (s * 1.03, y, 0))
    for side, x in (('L', -1.45), ('R', 1.45)):
        s = -1 if x < 0 else 1
        b.on('Mirror_' + side, (x, -3.7, 2.4)); tube(b, 'navy', [(x - s * .2, -3.62, 2.44), (x + s * .02, -3.76, 2.5), (x + s * .07, -3.84, 2.4)], .028, 8); b.box('teal', (x + s * .06, -3.86, 2.2), (.09, .13, .36), .04, seg=3); b.box('glass', (x + s * .06, -3.8, 2.2), (.06, .04, .28), .015)
        for tag, y in (('F', -2.5), ('B', 2.5)):
            b.on(f'Door_{side}_{tag}', (x, y, 1.7)); b.box('cream', (x + s * .05, y, 1.6), (.07, 1.12, 1.46), .05, seg=3); b.box('team', (x + s * .08, y, 1.2), (.03, 1.0, .42), .03)
            for j in (-.27, .27): b.box('dark', (x + s * .078, y + j, 1.93), (.03, .48, .66), .06, seg=3); b.box('glass', (x + s * .088, y + j, 1.93), (.03, .4, .57), .05, seg=3)
            b.box('navy', (x + s * .086, y, 1.6), (.03, .035, 1.4), .008, seg=1); b.box('yellow', (x + s * .1, y - .1, 1.45), (.04, .04, .3), .015); b.box('yellow', (x + s * .1, y + .1, 1.45), (.04, .04, .3), .015)

def garden(b):
    W, H, top = 3.42, 2.7, 6.3
    def arch(k=1., n=12):
        half = [(-W * k, .7), (-W * k, H)]
        for i in range(1, n + 1): t = i / n; half.append((-W * k * math.cos(t * math.pi / 2) ** .8, H + (top - H) * k * math.sin(t * math.pi / 2) ** .92))
        return half + [(-x, z) for x, z in half[-2::-1]]
    a = arch()
    b.box('cream', (0, 0, .35), (7.3, 5.3, .7), .09, seg=3); b.box('teal', (0, 0, .72), (7.36, 5.36, .13), .05)
    for y in (-2.35, 2.35): b.prism('pane', a, .1, T((0, y, 0)))
    b.sweep('pane', a, (-.1, .0), 0, 2.36)
    for y in (-2.4, -1.2, 0, 1.2, 2.4): b.sweep('teal' if abs(y) < 2 else 'cream', a, (-.06, .1) if abs(y) < 2 else (-.12, .17), y, .055 if abs(y) < 2 else .16)
    for x, z, w in [(q[0], q[1], .05) for q in (a[1], a[5], a[8], a[-9], a[-6], a[-2])]: b.box('teal', (x * 1.01, 0, z + .03), (.12, 4.7, .12), .03, (0, 0, 0))
    b.box('cream', (0, 0, top + .06), (.32, 5.1, .2), .07, seg=3)
    side = [(a[i], a[i + 1]) for i in range(len(a) - 1)]
    for i, y in ((0, -1.8), (0, .6), (2, -.6), (4, 1.8), (25, -.6), (25, 1.8), (23, .6), (21, -1.8)):
        if i >= len(side): continue
        p, q = Vector(side[i][0]), Vector(side[i][1]); c = (p + q) / 2; d = q - p; n = Vector((-d.y, d.x)).normalized(); ang = -math.degrees(math.atan2(d.y, d.x))
        b.box('glow', (c.x + n.x * .012, y, c.y + n.y * .012), (d.length * .9, .96, .05), .02, (0, ang, 0))
    for y, s in ((-2.42, -1), (2.42, 1)):
        b.box('cream', (0, y, 4.2), (.17, .14, 4.1), .05)
        for i, (z, dx, dz) in enumerate(((2.75, 2.9, .75), (3.45, 2.45, 1.0), (4.2, 1.8, .95), (4.95, 1.05, .7))):
            for k in (-1, 1): tube(b, 'cream', [(k * dx * t, y, z + dz * (t ** .75)) for t in (0, .25, .5, .75, 1)], .055, 8, taper=lambda t: 1.1 - .45 * t)
        b.box('cream', (0, y, H - .02), (6.9, .15, .16), .05)
        for x in (-2.3, 2.3) + ((-.75, .75) if s > 0 else ()): b.box('teal', (x, y, 1.7), (.1, .13, 1.95), .03)
        for x, w in ((-2.86, .84), (2.86, .84)) + (((0, 1.2),) if s > 0 else ()): b.box('glow' if (x > 0) == (s < 0) or not x else 'glass', (x, y - s * .02, 1.72), (w, .08, 1.5), .04); b.box('teal', (x, y, 1.72), (w, .1, .06), .02)
        for k in (-1, 1): b.box('pane' if s > 0 else 'glass', (k * 1.52, y - s * .02, 1.72), (1.26, .08, 1.5), .04); b.box('teal', (k * 1.52, y, 1.72), (1.26, .1, .06), .02)
        ball(b, 'glow', (0, y + s * .02, 5.62), (.5, .16, .5), 18, 10); b.lathe('cream', [(.24, -.05), (.33, -.05), (.33, .05), (.24, .05), (.24, -.05)], 26, (0, y + s * .04, 5.62), 'Y', cap=False)
    b.box('dark', (0, -2.62, 1.3), (1.62, .5, 2.6), .03); b.box('lamp', (0, -2.85, 1.45), (1.36, .06, 2.1), .01)
    for k in (-1, 1): b.box('cream', (k * .83, -2.74, 1.36), (.2, .34, 2.62), .05); 
    b.box('cream', (0, -2.74, 2.66), (2.0, .36, .22), .07); b.box('sand', (0, -2.95, .1), (2.3, 1.0, .2), .06); b.box('cream', (0, -2.84, .24), (1.9, .7, .12), .04)
    for i in range(7):
        x = -1.08 + i * .36
        b.cloth('team' if i % 2 == 0 else 'cream', lambda u, v, x=x: (x - .18 + .36 * u, -2.74 - .72 * v, 3.16 - .42 * v - .1 * v * v - .05 * math.sin(math.pi * u) * v), 3, 5, .05)
    for k in (-1, 1): b.prism('teal', [(-2.86, 3.02), (-3.4, 2.68), (-3.4, 2.62), (-2.86, 2.72)], .05, T((k * 1.24, 0, 0)) @ R(90, 'Z') )
    b.box('navy', (0, -2.8, 3.42), (1.5, .16, .5), .08, seg=3); b.box('team', (0, -2.86, 3.42), (1.34, .1, .36), .05, seg=3)
    for k in (-1, 0, 1):
        for j in range(5): q = polar(.07, j * 72 + 18); ball(b, 'cream', (k * .4 + q[0], -2.93, 3.42 + q[1]), (.1, .05, .1), 8, 5)
        ball(b, 'yellow', (k * .4, -2.94, 3.42), (.08, .06, .08), 8, 5)
    for s in (-1, 1):
        b.box('terra', (s * 3.56, -.1, .3), (.4, 3.9, .5), .07, seg=3); b.box('cream', (s * 3.56, -.1, .54), (.45, 3.96, .1), .03)
        for i in range(5): bush(b, (s * 3.54, -1.7 + i * .8, .5), .58 + .1 * (i % 2), i + 7 * s, 'pink' if i % 2 else 'yellow')
        x = s * 1.5; b.lathe('terra', [(0, 0), (.2, 0), (.27, .34), (.31, .34), (.31, .44), (.24, .44), (0, .42)], 16, (x, -2.98, .0), cap=False); bush(b, (x, -2.98, .4), .56, 30 + s, 'pink')
        b.lathe('teal', [(0, 0), (.15, 0), (.2, .26), (.23, .26), (.23, .33), (0, .33)], 14, (s * 2.15, -2.86, 0), cap=False)
        for j in range(5): q = polar(.13, j * 72 + 10); tube(b, 'leaf', [(s * 2.15, -2.86, .3), (s * 2.15 + q[0], -2.86 + q[1], .62), (s * 2.15 + q[0] * 2.1, -2.86 + q[1] * 1.6, .74)], .05, 6, taper=lambda t: 1.1 - .8 * t)
        y = s * 2.4; b.lathe('yellow', [(0, top + .1), (.12, top + .1), (.09, top + .22), (.15, top + .3), (.12, top + .42), (0, top + .5)], 14, (0, y, 0), cap=False)
        for j in range(5): q = polar(1, j * 72); ball(b, 'pink', (q[0] * .13, y + q[1] * .13, top + .42), (.2, .2, .3), 8, 6)
    b.box('cream', (0, 0, top + .24), (.9, 1.5, .34), .1, seg=3); b.box('teal', (0, 0, top + .44), (1.1, 1.7, .12), .05)
    for k in range(4): b.box('dark', (.455, -.51 + k * .34, top + .24), (.03, .24, .18), .01, seg=1); b.box('dark', (-.455, -.51 + k * .34, top + .24), (.03, .24, .18), .01, seg=1)
    for n, s in (('L', -1), ('R', 1)):
        b.on('DoorLeaf_' + n, (s * .72, -2.8, 0)); x = s * .36
        b.box('teal', (x, -2.93, 1.36), (.7, .09, 2.24), .035); b.box('dark', (x, -2.95, 1.68), (.5, .08, 1.3), .04); b.box('glow', (x, -2.965, 1.68), (.44, .08, 1.22), .04)
        b.box('teal', (x, -2.975, 1.68), (.46, .08, .05), .015); b.box('teal', (x, -2.975, 1.68), (.05, .08, 1.24), .015)
        b.box('team', (x, -2.955, .64), (.5, .07, .5), .04); b.box('yellow', (s * .09, -3.0, 1.2), (.05, .07, .3), .02)

def sheet(b, mat, f, nu, nv, thick, m=None):
    """Closed curved plate over f(u, v), thickened along its own normals."""
    P = [[Vector(f(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]; bm = bmesh.new()
    def nrm(i, j):
        a = P[min(i + 1, nu)][j] - P[max(i - 1, 0)][j]; c = P[i][min(j + 1, nv)] - P[i][max(j - 1, 0)]; n = a.cross(c); return n.normalized() if n.length > 1e-9 else Vector((0, 0, 1))
    A = [[bm.verts.new(P[i][j] + nrm(i, j) * thick / 2) for j in range(nv + 1)] for i in range(nu + 1)]; B = [[bm.verts.new(P[i][j] - nrm(i, j) * thick / 2) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv): bm.faces.new((A[i][j], A[i + 1][j], A[i + 1][j + 1], A[i][j + 1])); bm.faces.new((B[i][j], B[i][j + 1], B[i + 1][j + 1], B[i + 1][j]))
    edge = [(i, 0) for i in range(nu + 1)] + [(nu, j) for j in range(1, nv + 1)] + [(i, nv) for i in range(nu - 1, -1, -1)] + [(0, j) for j in range(nv - 1, 0, -1)]
    for (p, q), (r, t) in zip(edge, edge[1:] + edge[:1]): bm.faces.new((A[p][q], B[p][q], B[r][t], A[r][t]))
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-4); b.add(bm, mat, m)

def ring(b, mat, R0, r, c=(0, 0, 0), axis='Z', n=28, k=10, arc=None):
    p = [(R0 + r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k)) for i in range(k)]
    if arc is None: b.lathe(mat, p + p[:1], n, c, axis, cap=False)
    else: b.lathe(mat, p + p[:1], n, c, axis, cap=False, arc=arc)

def disc(b, mat, r, y0, y1, c, n=24, soft=.012, axis='Y'):
    s = min(soft, abs(y1 - y0) * .45); b.lathe(mat, [(0, y0), (r, y0), (r, y1 - s), (r - s, y1), (0, y1)], n, c, axis, cap=False)

HEART = [(16 * math.sin(t) ** 3 / 17, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 2) / 17) for t in [2 * math.pi * i / 28 for i in range(28)]]
def icon(b, mat, pts, c, s, deep=.02, m=None): b.prism(mat, [(x * s, z * s) for x, z in pts], deep, T(c) @ (m or Matrix.Identity(4)), 0)

def star(b):
    tip = [.33, .262, .262, .262, .262]; low = .045
    def r(a):
        k = (a - 90) / 72; i = round(k); t = abs(k - i) * 2; return .138 + (tip[i % 5] - .138) * (.5 + .5 * math.cos(math.pi * t)) ** 1.6
    bm = bmesh.new(); n, m = 100, 9; sides = []
    for s in (-1, 1):
        rows = []
        for j in range(m):
            q = j / (m - 1) * .985; rows.append([bm.verts.new((r(360 * i / n) * q * math.cos(2 * math.pi * i / n), s * .135 * (1 - q ** 2.6) ** .62 * (1 - .35 * (q * r(360 * i / n) / .33) ** 1.2), r(360 * i / n) * q * math.sin(2 * math.pi * i / n) - low)) for i in range(n)])
        sides.append(rows)
        for p, q in zip(rows, rows[1:]):
            for i in range(n): bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]))
    for i in range(n): bm.faces.new((sides[0][-1][i], sides[0][-1][(i + 1) % n], sides[1][-1][(i + 1) % n], sides[1][-1][i]))
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5); b.add(bm, 'sun')
    for s in (-1, 1):
        ring(b, 'cream', .082, .02, (0, s * .128, -low), 'Y', 28, 8); ball(b, 'neon', (0, s * .118, -low), (.145, .085, .145), 20, 10)
        for i in range(5): q = polar(.17 if i else .19, 90 + i * 72); ball(b, 'cream', (q[0], s * .114, q[1] - low), (.034, .02, .034), 10, 6)

def cell(b):
    b.lathe('cream', [(0, .02), (.22, .02), (.3, .07), (.322, .17), (.322, .52), (.3, .62), (.22, .69), (.1, .72), (0, .725)], 36, cap=False)
    b.lathe('navy', [(0, 0), (.2, 0), (.3, .035), (.335, .12), (.335, .165), (.315, .185), (0, .185)], 36, cap=False)
    for z in (.235, .5): b.lathe('neon', [(.31, z - .03), (.334, z - .024), (.334, z + .024), (.31, z + .03)], 36, cap=False)
    b.lathe('teal', [(0, .66), (.17, .66), (.18, .7), (.15, .735), (0, .745)], 28, cap=False)
    for s in (-1, 1):
        a = R(180, 'Z') if s > 0 else None
        disc(b, 'team', .118, .285, .345, (0, 0, .37), 28) if s < 0 else b.lathe('team', [(0, -.345), (.106, -.345), (.118, -.333), (.118, -.285), (0, -.285)], 28, (0, 0, .37), 'Y', cap=False)
        icon(b, 'cream', HEART, (0, s * .345, .372), .082, .03)
        q = R(0 if s > 0 else 180, 'Z') @ R(-28, 'Y')
        def leaf(u, v): w = .078 * math.sin(math.pi * min(1, u * .94 + .04)) ** .7; return (.02 + .24 * u, (v * 2 - 1) * w, .02 + .1 * math.sin(u * 2.4) - .03 * (v * 2 - 1) ** 2 + .012 * abs(v * 2 - 1))
        sheet(b, 'leaf' if s > 0 else 'lime', leaf, 9, 4, .026, T((0, 0, .73)) @ q)
    for x in (-1, 1): b.box('navy', (x * .325, 0, .37), (.05, .12, .3), .02, seg=2); b.box('yellow', (x * .345, 0, .37), (.03, .07, .16), .012)
    tube(b, 'leaf', [(0, 0, .72), (0, 0, .77)], .03, 8)

def coffer(b):
    w, d, h = .54, .37, .6
    for s in (-1, 1): b.box('teal', (0, s * d, .32), (1.04, .075, .56), .02); b.box('teal', (s * w, 0, .32), (.075, .74, .56), .02)
    b.box('dark', (0, 0, .07), (1.06, .74, .08), .02); b.box('void', (0, 0, .125), (1.0, .68, .05), .01); b.box('sand', (0, 0, .165), (.98, .66, .05), .02)
    for x in (-1, 1):
        for y in (-1, 1): b.box('cream', (x * .53, y * .36, .3), (.13, .13, .58), .035, seg=3); b.lathe('rubber', [(0, 0), (.07, 0), (.075, .03), (0, .04)], 14, (x * .46, y * .3, 0), cap=False)
    for s in (-1, 1): b.box('navy', (0, s * d, .59), (1.14, .1, .05), .018); b.box('navy', (s * w, 0, .59), (.1, .8, .05), .018)
    for turn in (0, 180):
        k = len(b.bm.verts)
        b.box('team', (0, -d - .035, .3), (.92, .05, .18), .02); b.box('cream', (0, -d - .052, .3), (.3, .05, .26), .03, seg=3); disc(b, 'yellow', .09, 0, .035, (0, -d - .07, .3), 22)
        icon(b, 'navy', [(-.18, -.6), (.18, -.6), (.12, 0)] + [(.3 * math.cos(math.radians(a)), .3 + .3 * math.sin(math.radians(a))) for a in range(-50, 231, 28)] + [(-.12, 0)], (0, -d - .107, .3), .062, .015)
        moved(b, k, R(turn, 'Z'))
    for x in (-1, 1): b.box('navy', (x * .585, 0, .36), (.04, .3, .14), .02); tube(b, 'yellow', [(x * .6, -.11, .4), (x * .63, -.09, .36), (x * .63, .09, .36), (x * .6, .11, .4)], .018, 8); b.box('yellow', (x * .34, -d - .05, .53), (.12, .05, .09), .02)
    b.on('Lid', (0, .4, .622))
    b.box('teal', (0, -.005, .725), (1.12, .8, .2), .075, seg=4); b.box('cream', (0, -.005, .635), (.98, .66, .05), .02); b.box('team', (0, -.005, .73), (.3, .82, .222), .078, seg=4); b.box('navy', (0, -.005, .645), (1.13, .81, .045), .02)
    for x in (-1, 1):
        for y in (-1, 1): b.box('cream', (x * .515, y * .35 - .005, .72), (.15, .15, .215), .055, seg=3)
        b.box('yellow', (x * .34, -.42, .655), (.15, .05, .16), .025, seg=2); b.lathe('metal', [(.03, -.09), (.03, .09)], 12, (x * .34, .4, .622), 'X')
        b.box('navy', (x * .17, -.005, .84), (.07, .1, .05), .018)
    tube(b, 'navy', [(-.17, -.005, .85), (-.13, -.005, .895), (0, -.005, .905), (.13, -.005, .895), (.17, -.005, .85)], .024, 10)
    ball(b, 'cream', (0, -.415, .72), (.12, .05, .12), 14, 8)

def exitpad(b):
    r = lambda k: rounded(k, k, .46 * k / 2.8, 6)
    stack(b, 'dark', [(r(2.8), 0), (r(2.8), .05), (r(2.72), .09)]); stack(b, 'cream', [(r(2.7), .05), (r(2.7), .1), (r(2.62), .13)])
    b.lathe('steel', [(0, .06), (.99, .06), (.99, .142), (.97, .15), (0, .15)], 48, cap=False)
    for k in (.36, .6, .84): b.lathe('navy', [(k, .13), (k, .157), (k + .02, .157), (k + .02, .13)], 40, cap=False)
    for i in range(3):
        a = i * 120 + 90
        b.ringblock('team', 1.0, 1.24, .1, .41, a - 46, a + 46, 14, .045); b.ringblock('navy', .985, 1.255, .1, .17, a - 47.5, a + 47.5, 14, .015); b.ringblock('neon', 1.09, 1.15, .38, .428, a - 38, a + 38, 12, .012)
        for s in (-1, 1): b.ringblock('cream', .98, 1.26, .1, .46, a + s * 49 - 3.4, a + s * 49 + 3.4, 2, .03)
    for x in (-1, 1):
        for y in (-1, 1): b.lathe('yellow', [(0, .1), (.13, .1), (.13, .17), (.1, .2), (0, .2)], 18, (x * 1.13, y * 1.13, 0), cap=False); b.lathe('lamp', [(0, .19), (.075, .19), (.07, .24), (.03, .265), (0, .27)], 16, (x * 1.13, y * 1.13, 0), cap=False)
    b.on('Rotor', (0, 0, .155))
    b.lathe('navy', [(0, .15), (.2, .15), (.2, .18), (.17, .2), (0, .2)], 28, cap=False); b.lathe('neon', [(0, .19), (.12, .19), (.1, .225), (0, .235)], 24, cap=False)
    for i in range(3):
        c = len(b.bm.verts); 
        for k, z in ((.32, .19), (.52, .18)): [b.prism('yellow', [(0, k + .2), (0, k + .08), (x * .19, k - .11), (x * .19, k + .01)], .045, None, .005) for x in (-1, 1)]
        b.bm.verts.ensure_lookup_table(); q = R(i * 120, 'Z') @ T((0, 0, .178)) @ R(-90, 'X')
        for v in b.bm.verts[c:]: v.co = q @ v.co

def relay(b):
    ring(b, 'orange', .47, .17, (0, 0, .17), 'Z', 40, 14)
    for i in range(4): ring(b, 'cream', .47, .178, (0, 0, .17), 'Z', 5, 14, arc=(i * 90 + 32, i * 90 + 58))
    b.lathe('navy', [(0, .1), (.4, .1), (.42, .3), (.38, .4), (0, .4)], 32, cap=False)
    b.lathe('cream', [(0, .36), (.385, .36), (.37, .5), (.27, 1.24), (.25, 1.3), (0, 1.3)], 32, cap=False)
    b.lathe('team', [(.3, .66), (.362, .67), (.33, .95), (.27, .965)], 32, cap=False)
    for z, r in ((.64, .365), (.985, .325)): b.lathe('navy', [(r - .05, z - .022), (r + .008, z - .018), (r + .004, z + .018), (r - .05, z + .022)], 32, cap=False)
    for i in range(3):
        a = i * 120 + 90; q = polar(.36, a); b.box('teal', (q[0], q[1], .5), (.07, .16, .3), .03, (0, 0, a), 2)
    b.lathe('navy', [(0, 1.28), (.3, 1.28), (.34, 1.32), (.34, 1.37), (.28, 1.41), (0, 1.41)], 30, cap=False)
    ball(b, 'cream', (0, 0, 1.66), (.7, .7, .62), 30, 18)
    def visor(u, v): a = math.radians(-90 + (u - .5) * 108); z = (v - .5) * .27 * (1 - .5 * abs(u * 2 - 1) ** 4); k = .352 * math.sqrt(max(0, 1 - (z / .325) ** 2)); return (k * math.cos(a), k * math.sin(a), 1.68 + z)
    sheet(b, 'dark', visor, 18, 6, .035)
    for s in (-1, 1):
        a = math.radians(-90 + s * 21); q = (.352 * math.cos(a), .352 * math.sin(a), 1.69); ball(b, 'neon', q, (.05, .115, .145), 14, 9, R(-90 + s * 21, 'Z')); 
        ball(b, 'pink', (.345 * math.cos(math.radians(-90 + s * 47)), .345 * math.sin(math.radians(-90 + s * 47)), 1.52), (.03, .1, .06), 10, 6, R(-90 + s * 47, 'Z'))
        b.lathe('teal', [(0, -.05), (.1, -.05), (.1, .03), (.075, .055), (0, .055)] if s > 0 else [(0, -.055), (.075, -.055), (.1, -.03), (.1, .05), (0, .05)], 20, (s * .35, 0, 1.66), 'X', cap=False)
    b.lathe('teal', [(0, 1.93), (.2, 1.93), (.21, 1.97), (.13, 2.03), (.07, 2.1), (.055, 2.24), (0, 2.24)], 24, cap=False); b.lathe('yellow', [(.05, 2.12), (.085, 2.13), (.085, 2.17), (.05, 2.18)], 18, cap=False)
    b.on('Rotor', (0, 0, 2.28))
    b.lathe('navy', [(0, 2.23), (.09, 2.23), (.09, 2.31), (.05, 2.36), (0, 2.37)], 18, cap=False)
    for i in range(3):
        q = R(i * 120, 'Z'); f = lambda u, v: (.06 + .5 * u, (v - .5) * (.12 + .1 * u) * (1 if u < .9 else .75), 2.285 + (v - .5) * .07)
        sheet(b, 'cream', f, 6, 3, .03, q); sheet(b, 'team', lambda u, v: f(.7 + .31 * u, v * 1.06 - .03), 3, 3, .042, q)
    # The face looks at the players, who arrive from the other side.
    moved(b, 0, R(180, 'Z'))

def rail(b):
    for z, r, m in ((.95, .048, 'cream'), (.2, .032, 'teal')): b.lathe(m, [(r, -2), (r, 2)], 12, (0, 0, z), 'X')
    b.lathe('teal', [(.028, -2), (.028, 2)], 10, (0, 0, .78), 'X')
    for i in range(4):
        x = -1.5 + i; b.box('navy', (x, 0, .47), (.11, .1, .94), .025); b.box('dark', (x, 0, .035), (.24, .14, .07), .02); b.box('yellow', (x, 0, .95), (.15, .115, .115), .035, seg=2); b.lathe('metal', [(0, -.056), (.022, -.056), (.022, .056), (0, .056)], 8, (x, 0, .48), 'Y', cap=False)
    for x0, x1 in ((-1.44, -.56), (-.44, .44), (.56, 1.44), (-2., -1.56), (1.56, 2.)):
        n = max(8, int((x1 - x0) * 22)); g = lambda t, k, x0=x0, x1=x1: (x0 + (x1 - x0) * t, k + .055 * math.sin((x0 + (x1 - x0) * t) * 2 * math.pi))
        ribbon(b, 'cream', lambda t: g(t, .66), lambda t: g(t, .57), n, .05, None); ribbon(b, 'teal', lambda t: g(t, .5), lambda t: g(t, .41), n, .05, None); ribbon(b, 'steel', lambda t: g(t, .34), lambda t: g(t, .27), n, .05, None)

def pipe(b):
    b.lathe('teal', [(.235, -1.96), (.235, 1.96)], 28, axis='X')
    for s in (-1, 1):
        b.lathe('navy', [(.2, s * 1.9 - .1), (.31, s * 1.9 - .1), (.32, s * 1.9 - .085), (.32, s * 1.9 + .085), (.31, s * 1.9 + .1), (.2, s * 1.9 + .1), (.2, s * 1.9 - .1)], 28, axis='X', cap=False)
        b.lathe('void', [(0, s * 1.985 - .005), (.2, s * 1.985 - .005), (.2, s * 1.985 + .005), (0, s * 1.985 + .005)], 24, axis='X', cap=False)
        for i in range(8): a = math.radians(i * 45 + 22.5); b.lathe('yellow', [(0, s * 1.9 - .118), (.026, s * 1.9 - .118), (.026, s * 1.9 + .118), (0, s * 1.9 + .118)], 8, (0, .272 * math.cos(a), .272 * math.sin(a)), 'X', cap=False)
        b.lathe('cream', [(.22, s * 1.5 - .11), (.25, s * 1.5 - .1), (.25, s * 1.5 + .1), (.22, s * 1.5 + .11)], 28, axis='X', cap=False)
        b.lathe('navy', [(.22, s * .9 - .05), (.262, s * .9 - .04), (.262, s * .9 + .04), (.22, s * .9 + .05)], 28, axis='X', cap=False)
        for k in range(3):
            for y in (-1, 1): chevron(b, 'cream', (0, 0), .085, .07, .07, T((s * (.5 + k * .12), y * .215, 0)) @ R(90 if s > 0 else -90, 'Y'))
    b.lathe('steel', [(.2, -.3), (.275, -.28), (.29, -.2), (.29, .2), (.275, .28), (.2, .3)], 28, axis='X', cap=False)
    b.on('ValveHandle', (0, 0, 0))
    ring(b, 'yellow', .29, .03, (0, 0, 0), 'X', 36, 10); b.lathe('orange', [(.27, -.06), (.297, -.05), (.297, .05), (.27, .06)], 28, axis='X', cap=False)
    for i in range(5): q = polar(.312, i * 72 + 90); ball(b, 'orange', (0, q[0], q[1]), (.12, .08, .08), 12, 8)

def pylon(b):
    sq = lambda w, r=.09: rounded(w, w, r, 4)
    stack(b, 'cream', [(sq(.6), 0), (sq(.65), -.03), (sq(.65), -.13), (sq(.6), -.16)][::-1]); stack(b, 'navy', [(sq(.5), -.3), (sq(.57), -.2), (sq(.57), -.13)])
    stack(b, 'teal', [(sq(.46), -3.12), (sq(.44), -.2)]); stack(b, 'navy', [(sq(.6), -3.2), (sq(.62), -3.17), (sq(.62), -3.04), (sq(.5), -2.95)])
    for z in (-.75, -1.85): stack(b, 'navy', [(sq(.48), z - .06), (sq(.5), z - .05), (sq(.5), z + .05), (sq(.48), z + .06)])
    stack(b, 'yellow', [(sq(.47), -1.55), (sq(.485), -1.54), (sq(.485), -1.06), (sq(.47), -1.05)])
    for i in range(4):
        m = R(i * 90, 'Z')
        for k in range(3): chevron(b, 'navy', (0, -1.13 - k * .14), .15, .065, .02, m @ T((0, -.243, 0)))
    def moss(i): return -2.12 + .07 * math.sin(i * 1.9) + .05 * math.sin(i * 3.1 + 1)
    pts = sq(.475); n = len(pts); bm = bmesh.new(); A = [bm.verts.new((x, y, -2.98)) for x, y in pts]; B = [bm.verts.new((x, y, moss(i))) for i, (x, y) in enumerate(pts)]
    for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    C = [bm.verts.new((x * .84, y * .84, -2.4)) for x, y in pts]
    for i in range(n): bm.faces.new((B[i], B[(i + 1) % n], C[(i + 1) % n], C[i]))
    bm.faces.new(A); bm.faces.new(C); b.add(bm, 'grass')
    rng = random.Random(4)
    for i in range(22):
        a = i % 4; u = rng.uniform(-.2, .2); z = -2.92 + rng.random() ** 1.6 * .78; r = rng.uniform(.045, .085); m = R(a * 90, 'Z') @ T((u, -.23, z)) @ R(90, 'X')
        c = len(b.bm.verts); b.lathe('shell', [(0, -.02), (r, -.02), (r * .78, r * .55), (r * .5, r * .75), (r * .36, r * .74), (0, r * .4)], 9, cap=False); b.bm.verts.ensure_lookup_table()
        for v in b.bm.verts[c:]: v.co = m @ v.co

def fascia(b):
    b.box('steel', (0, -.06, -.4), (4., .1, .7), .012); b.box('cream', (0, -.11, -.075), (4., .22, .15), .035, seg=2); b.box('navy', (0, -.09, -.745), (4., .17, .11), .03)
    b.box('yellow', (0, -.21, -.075), (3.98, .04, .05), 0)
    for i in range(4):
        x = -1.5 + i; b.box('navy', (x, -.115, -.43), (.17, .17, .6), .03); b.box('rubber', (x, -.18, -.43), (.1, .07, .44), .03, seg=3)
        for z in (-.2, -.66): b.lathe('metal', [(0, .19), (.026, .19), (.022, .212), (0, .216)], 8, (x, 0, z), 'Y', cap=False)
    for x0, x1 in ((-1.4, -.6), (-.4, .4), (.6, 1.4), (-2., -1.6), (1.6, 2.)):
        n = max(8, int((x1 - x0) * 24)); g = lambda t, k, x0=x0, x1=x1: (x0 + (x1 - x0) * t, k + .04 * math.sin((x0 + (x1 - x0) * t) * 2 * math.pi))
        for k, m in ((-.27, 'teal'), (-.42, 'teal'), (-.57, 'teal')): ribbon(b, m, lambda t: g(t, k + .055), lambda t: g(t, k - .035), n, .05, T((0, -.115, 0)))

def barrel(b):
    n = 40; R1 = .365
    b.lathe('steel', [(0, .02), (R1, .02), (R1, .4), (R1 - .035, .42), (R1 - .035, .56), (R1, .58), (R1, .97), (R1 - .035, .97), (R1 - .035, .8), (0, .8)], n, cap=False); b.lathe('void', [(0, .79), (R1 - .036, .79), (R1 - .036, .812), (0, .812)], n, cap=False)
    for z in (.03, .33, .65, .965): b.lathe('navy', [(R1 - .03, z - .03), (R1 + .02, z - .024), (R1 + .032, z), (R1 + .02, z + .024), (R1 - .03, z + .03)], n, cap=False)
    b.lathe('yellow', [(R1 - .02, .385), (R1 + .01, .39), (R1 + .01, .59), (R1 - .02, .595)], n, cap=False)
    drop = [(.42 * math.cos(math.radians(a)), .42 * math.sin(math.radians(a)) - .25) for a in range(-200, 21, 20)] + [(.2, .35), (0, .8), (-.2, .35)]
    for i in range(3):
        m = R(i * 120, 'Z'); icon(b, 'navy', drop, tuple(m @ Vector((0, -R1 - .012, .485))), .115, .03, m)
    b.box('metal', (-.385, 0, .985), (.05, .16, .07), .015)
    b.on('Barrel_Lid', (-.395, 0, 1.005))
    b.lathe('teal', [(0, .975), (.37, .975), (.392, .985), (.392, 1.015), (.375, 1.025), (.34, 1.012), (0, 1.012)], n, cap=False); b.lathe('navy', [(.22, 1.0), (.23, 1.02), (.25, 1.02), (.26, 1.0)], 28, cap=False)
    b.lathe('orange', [(0, 1.0), (.05, 1.0), (.05, 1.035), (.035, 1.045), (0, 1.045)], 14, (.17, -.17, 0), cap=False)
    for s in (-1, 1): b.box('navy', (0, s * .13, 1.02), (.07, .05, .04), .012)
    b.on('Barrel_Handle', (0, 0, 1.02))
    tube(b, 'yellow', [(0, -.13, 1.015), (0, -.12, 1.045), (0, -.06, 1.058), (0, .06, 1.058), (0, .12, 1.045), (0, .13, 1.015)], .018, 10)

def buoy(b):
    b.lathe('red', [(0, -.3), (.16, -.285), (.32, -.2), (.42, -.06), (.44, .06), (.43, .12), (0, .12)], 34, cap=False); ring(b, 'navy', .4, .052, (0, 0, .13), 'Z', 34, 10)
    b.lathe('cream', [(0, .14), (.385, .14), (.36, .22), (.25, .62), (0, .62)], 32, cap=False); b.lathe('teal', [(.28, .33), (.338, .335), (.303, .46), (.25, .465)], 32, cap=False)
    for i in range(4):
        a = i * 90 + 45; q = polar(.45, a); r2 = polar(.4, a); b.box('dark', (r2[0], r2[1], .13), (.13, .15, .16), .03, (0, 0, a)); b.lathe('metal', [(0, .2), (.02, .2), (.02, .235), (0, .24)], 8, r2, cap=False)
    b.lathe('navy', [(0, .6), (.27, .6), (.28, .63), (.25, .67), (0, .67)], 28, cap=False)
    b.on('Float_Mast', (0, 0, .45))
    for i in range(3): a = i * 120 + 90; tube(b, 'teal', [polar(.21, a, .64), polar(.15, a, 1.0), polar(.075, a, 1.27)], .02, 8)
    b.lathe('metal', [(.018, .62), (.018, 1.28)], 10); b.lathe('teal', [(0, 1.235), (.11, 1.235), (.12, 1.26), (.1, 1.29), (0, 1.29)], 20, cap=False)
    b.on('Float_Beacon', (0, 0, 1.32)); b.lathe('lamp', [(0, 1.285), (.075, 1.285), (.078, 1.33), (.06, 1.375), (.025, 1.395), (0, 1.398)], 20, cap=False)
    for n, a in (('X', 0), ('Y', 90)):
        b.on('Float_Refl' + n, (0, 0, 1.0)); b.prism('cream' if n == 'X' else 'orange', [(.022, -.13), (.105, 0), (.022, .13)], .018, T((0, 0, 1.0)) @ R(a, 'Z'), .004); b.prism('cream' if n == 'X' else 'orange', [(-.022, -.13), (-.022, .13), (-.105, 0)], .018, T((0, 0, 1.0)) @ R(a, 'Z'), .004)
        b.lathe('navy', [(.016, .86 if n == 'X' else 1.11), (.032, .865 if n == 'X' else 1.115), (.032, .885 if n == 'X' else 1.135), (.016, .89 if n == 'X' else 1.14)], 12, cap=False)

def trap(b, c, L, r, yaw, roll=0):
    k = len(b.bm.verts)
    b.lathe('net', [(0, -L / 2 + .02), (r - .025, -L / 2 + .02), (r - .025, L / 2 - .02), (0, L / 2 - .02)], 22, axis='X', cap=False)
    for x in (-L / 2, -L / 6, L / 6, L / 2): ring(b, 'orange' if abs(x) == L / 2 else 'wood', r, .028, (x, 0, 0), 'X', 24, 8)
    for i in range(10): a = math.radians(i * 36); b.box('rope', (0, r * .985 * math.cos(a), r * .985 * math.sin(a)), (L, .035, .05), .012, (i * 36, 0, 0), 1)
    for s in (-1, 1): ring(b, 'rope', r * .42, .024, (s * (L / 2 - .012), 0, 0), 'X', 18, 8); b.lathe('void', [(0, s * (L / 2 - .014) - .006), (r * .42, s * (L / 2 - .014) - .006), (r * .42, s * (L / 2 - .014) + .006), (0, s * (L / 2 - .014) + .006)], 18, axis='X', cap=False)
    b.bm.verts.ensure_lookup_table(); m = T(c) @ R(yaw, 'Z') @ R(roll, 'Y')
    for v in b.bm.verts[k:]: v.co = m @ v.co

def nets(b):
    def heap(d): a = math.atan2(d.y, d.x); return 1 + .09 * math.sin(3 * a + .6) + .05 * math.sin(7 * a)
    ball(b, 'net', (0, .02, .03), (1.7, 1.26, .5), 40, 14, dent=heap)
    for i in range(7):
        a = i * 180 / 7 + 8
        def rope(t, a=a): e = (t - .5) * math.pi * .94; k = heap(Vector((math.cos(math.radians(a)) * (1 if e > 0 else -1), math.sin(math.radians(a)) * (1 if e > 0 else -1), 0))) * 1.012; return (.85 * math.sin(e) * math.cos(math.radians(a)) * k, .02 + .63 * math.sin(e) * math.sin(math.radians(a)) * k, .035 + .252 * math.cos(e) * k)
        tube(b, 'steel', [rope(t / 16) for t in range(17)], .018, 6)
    for z, k in ((.1, .97), (.2, .7)): tube(b, 'steel', [(.85 * k * math.cos(t) * heap(Vector((math.cos(t), math.sin(t), 0))), .02 + .63 * k * math.sin(t) * heap(Vector((math.cos(t), math.sin(t), 0))), z) for t in [2 * math.pi * i / 36 for i in range(36)]], .018, 6, True)
    for i in range(3): ring(b, 'rope', .24 - .035 * i, .034, (.56, -.42, .1 + .058 * i), 'Z', 26, 8)
    for x, y, z, s, m in ((-.68, -.4, .15, .26, 'orange'), (-.44, -.54, .12, .22, 'cream'), (.1, -.58, .12, .24, 'orange'), (.78, .1, .14, .22, 'cream'), (-.8, .16, .13, .22, 'orange')):
        ball(b, m, (x, y, z), (s, s, s), 16, 10); b.lathe('navy', [(s * .46, -.022), (s * .515, -.014), (s * .515, .014), (s * .46, .022)], 16, (x, y, z), cap=False)
    b.on('Net_TrapA_Body', (-.55, 0, 0)); trap(b, (-.34, .1, .43), .8, .26, 18)
    b.on('Net_TrapB_Body', (.55, 0, 0)); trap(b, (.3, .14, .675), .68, .225, -34, 26)

def toolbox(b):
    b.box('orange', (0, 0, .14), (.8, .4, .25), .04, seg=3); b.box('navy', (0, 0, .035), (.83, .43, .07), .025); b.box('cream', (0, 0, .305), (.82, .42, .1), .04, seg=3); b.box('navy', (0, 0, .255), (.825, .425, .025), .008)
    for x in (-1, 1):
        for y in (-1, 1): b.box('navy', (x * .385, y * .185, .16), (.07, .07, .2), .02)
        b.box('yellow', (x * .24, -.215, .255), (.09, .035, .12), .018); b.box('metal', (x * .24, -.235, .275), (.05, .02, .045), .008); b.box('navy', (x * .17, 0, .365), (.05, .09, .05), .015)
        b.box('metal', (x * .24, .213, .25), (.1, .03, .07), .01)
    tube(b, 'navy', [(-.17, 0, .37), (-.14, 0, .405), (.14, 0, .405), (.17, 0, .37)], .022, 10)
    w = [(-.115, -.018), (.1, -.018), (.13, -.05), (.18, -.055), (.215, -.03), (.17, -.018), (.17, .018), (.215, .03), (.18, .055), (.13, .05), (.1, .018), (-.115, .018), (-.14, .042), (-.185, .045), (-.215, .02), (-.215, -.02), (-.185, -.045), (-.14, -.042)]
    b.prism('teal', [(-.17, -.055), (.17, -.055), (.19, -.03), (.19, .03), (.17, .055), (-.17, .055), (-.19, .03), (-.19, -.03)], .02, T((0, -.202, .135)) @ Matrix.Scale(.9, 4), 0); b.prism('cream', w, .024, T((0, -.21, .135)) @ R(-7, 'Y') @ Matrix.Scale(.68, 4), .004); b.prism('cream', w, .024, T((0, .2, .14)) @ R(12, 'Y') @ Matrix.Scale(.9, 4), .004)

def palm(b):
    path = [Vector((.55 * (t ** 1.7) - .24 * math.sin(t * math.pi) - .1, .12 * math.sin(t * 2.2), 3.7 * t)) for t in [i / 10 for i in range(11)]]
    for i in range(10):
        p, q = path[i], path[i + 1]; r = .29 - .013 * i; m = T(p) @ (q - p).to_track_quat('Z', 'Y').to_matrix().to_4x4(); h = (q - p).length; k = len(b.bm.verts)
        b.lathe('bark' if i % 2 else 'rope', [(0, -.05), (r * .84, -.05), (r * .86, 0), (r * 1.1, h * .86), (r * 1.06, h * .98), (0, h * .98)], 14, cap=False); b.bm.verts.ensure_lookup_table()
        for v in b.bm.verts[k:]: v.co = m @ v.co
    b.lathe('sand', [(0, -.02), (.7, -.02), (.66, .06), (.42, .15), (.2, .19), (0, .2)], 24, (-.1, 0, 0), cap=False)
    for i, (a, s) in enumerate(((20, .32), (140, .26), (250, .3))): q = polar(.5, a, .08); ball(b, 'steel' if i else 'pink', (q[0] - .1, q[1], q[2] + .03), (s, s * .85, s * .8), 10, 7)
    top = path[-1] + Vector((0, 0, -.03)); ball(b, 'grass', tuple(top), (.5, .5, .42), 16, 10)
    for i in range(9):
        a = i * 40 + (8 if i % 2 else -4); inner = i % 3 == 2; L = 2.0 if not inner else 1.62; lift = 1.0 if inner else .74; drop = 1.0 if inner else 1.34
        def frond(u, v, L=L, lift=lift, drop=drop):
            w = .37 * math.sin(math.pi * min(1, .1 + u * .88)) ** .75; e = v * 2 - 1; cut = 1 - .2 * (abs(math.sin(u * math.pi * 5.5)) ** 3) * abs(e)
            return (L * u * (1 - .12 * u), e * w * cut, L * (lift * u - drop * u * u) + .5 * .3 * u - .19 * abs(e) ** 1.3 * w / .37)
        m = T(top) @ R(a, 'Z'); sheet(b, 'lime' if inner else 'leaf' if i % 2 else 'grass', frond, 13, 4, .05, m)
        tube(b, 'lime' if not inner else 'leaf', [frond(t / 9, .5) for t in range(1, 10)], .03, 6, taper=lambda t: 1.1 - .75 * t); b.bm.verts.ensure_lookup_table()
        for v in b.bm.verts[-54:]: v.co = m @ v.co
    for i in range(4): q = polar(.31, i * 90 + 25, -.27); ball(b, 'orange' if i % 2 else 'sun', tuple(top + Vector(q)), (.36, .36, .33), 14, 9)

def shield(b):
    disc(b, 'navy', .2, .0, .06, (0, 0, .0), 32); b.box('metal', (0, -.002, .0), (.26, .05, .2), .02); b.box('team', (0, .012, 0), (.26, .04, .06), .012)
    def fan(rad, n, a0, base, deep, mats, z0):
        for i in range(n):
            lo = -a0 + 2 * a0 * i / n; hi = lo + 2 * a0 / n
            def f(u, v):
                a = math.radians(lo + (hi - lo) * u); e = math.sin(math.pi * u) ** .6; q = .03 + (rad - .03) * v; q *= 1 + .06 * e * v ** 3
                return (q * math.sin(a) * 1.02, -(base + deep * math.sin(min(1, .12 + v * .95) * math.pi * .62) * (1 - .55 * v ** 3) + .024 * e * v), z0 + q * math.cos(a))
            sheet(b, mats[i % len(mats)], f, 6, 9, .028)
    fan(.4, 9, 58, .02, .09, ('teal',), -.13); fan(.385, 9, 54, .05, .1, ('cream', 'shell'), -.15); fan(.27, 7, 58, .13, .09, ('pink', 'shell'), -.16)
    for s in (-1, 1): b.box('teal', (s * .15, -.08, -.17), (.2, .09, .15), .04, (0, s * 24, 0), 3)
    b.box('navy', (0, -.13, -.2), (.34, .18, .15), .055, seg=3); b.box('yellow', (0, -.21, -.21), (.2, .06, .07), .02)
    b.lathe('navy', [(0, .2), (.105, .2), (.105, .26), (.09, .275), (0, .275)], 24, (0, 0, -.12), 'Y', cap=False); ball(b, 'team', (0, -.265, -.12), (.165, .1, .165), 20, 12)

def sonar(b):
    b.box('cream', (0, -.1, -.01), (.58, .2, .48), .075, seg=4); b.box('navy', (0, -.03, -.01), (.61, .07, .52), .03, seg=3); b.box('teal', (0, -.195, -.165), (.46, .03, .1), .025, seg=2)
    for i in range(5): b.lathe('dark', [(0, .2), (.02, .2), (.02, .216), (0, .218)], 10, (-.17 + i * .045, 0, -.165), 'Y', cap=False)
    for x, m in ((.12, 'yellow'), (.18, 'neon')): b.lathe(m, [(0, .2), (.024, .2), (.024, .225), (.016, .232), (0, .232)], 14, (x, 0, -.165), 'Y', cap=False)
    for s in (-1, 1): b.box('team', (s * .285, -.1, .02), (.04, .12, .26), .018); b.box('metal', (s * .2, -.1, .235), (.05, .06, .03), .01)
    tube(b, 'navy', [(-.2, -.1, .235), (-.16, -.1, .27), (.16, -.1, .27), (.2, -.1, .235)], .017, 8)
    b.lathe('navy', [(0, .18), (.09, .18), (.09, .205), (.05, .225), (0, .225)], 22, (0, 0, .06), 'Y', cap=False)
    b.box('cream', (0, .006, -.01), (.47, .03, .37), .012); b.box('team', (0, .016, .095), (.47, .03, .075), .01)
    for i in range(4): b.box('dark', (-.07, .018, .015 - i * .045), (.24, .02, .018), .006)
    b.lathe('navy', [(0, -.035), (.062, -.03), (.062, 0), (0, 0)], 20, (.15, 0, -.05), 'Y', cap=False); b.lathe('neon', [(0, -.042), (.035, -.038), (.038, -.02), (0, -.02)], 16, (.15, 0, -.05), 'Y', cap=False)
    for x in (-.262, .262):
        for z in (-.225, .205): b.lathe('yellow', [(0, -.02), (.02, -.018), (.022, 0), (0, 0)], 10, (x, 0, z), 'Y', cap=False)
    b.on('Dish', (0, -.2, .1))
    b.lathe('metal', [(0, .2), (.028, .2), (.028, .29), (0, .29)], 12, (0, 0, .06), 'Y', cap=False)
    b.lathe('cream', [(0, .26), (.07, .265), (.15, .3), (.2, .355), (.2, .37), (.185, .37), (.14, .325), (.07, .29), (0, .283)], 32, (0, 0, .06), 'Y', cap=False); ring(b, 'team', .197, .016, (0, -.364, .06), 'Y', 32, 8)
    b.lathe('teal', [(.075, .285), (.08, .306), (.115, .323), (.122, .31)], 28, (0, 0, .06), 'Y', cap=False); b.lathe('metal', [(.012, .28), (.012, .37)], 8, (0, 0, .06), 'Y'); ball(b, 'neon', (0, -.375, .06), (.06, .05, .06), 14, 9)

def pulse(b):
    b.lathe('navy', [(0, .0), (.25, .0), (.262, .02), (.262, .06), (0, .06)], 48, axis='Y', cap=False)
    b.lathe('cream', [(0, .05), (.25, .05), (.272, .1), (.272, .27), (.25, .33), (.235, .33), (.215, .29), (0, .29)], 48, axis='Y', cap=False)
    for y, m in ((.12, 'navy'), (.19, 'team'), (.26, 'navy')): b.lathe(m, [(.255, y - .024), (.282, y - .018), (.282, y + .018), (.255, y + .024)], 48, axis='Y', cap=False)
    ring(b, 'navy', .242, .022, (0, -.332, 0), 'Y', 48, 6); b.lathe('dark', [(0, .28), (.22, .28), (.22, .3), (0, .3)], 32, axis='Y', cap=False)
    for s in (-1, 1): b.box('navy', (s * .19, -.17, -.23), (.1, .22, .09), .03, seg=2); b.box('yellow', (s * .268, -.15, .0), (.05, .1, .12), .012, seg=1)
    b.lathe('cream', [(0, -.018), (.2, -.018), (.215, 0), (0, 0)], 32, axis='Y', cap=False); b.lathe('team', [(.115, -.01), (.12, -.032), (.165, -.032), (.17, -.01)], 30, axis='Y', cap=False); b.lathe('neon', [(0, -.036), (.05, -.034), (.062, -.012), (0, -.012)], 20, axis='Y', cap=False)
    for i in range(6): q = polar(.235, i * 60); b.lathe('yellow', [(0, -.018), (.015, -.016), (.016, .005), (0, .005)], 6, (q[0], 0, q[1]), 'Y', cap=False)
    b.on('Rotor', (0, -.37, 0))
    for r, y, m in ((.19, .335, 'teal'), (.135, .37, 'cream'), (.085, .4, 'teal')): b.lathe(m, [(r - .042, y - .045), (r, y - .045), (r + .006, y - .02), (r - .008, y), (r - .035, y), (r - .042, y - .045)], 32, axis='Y', cap=False)
    for i in range(4): a = i * 90; q = polar(.12, a); b.box('yellow', (q[0], -.345, q[1]), (.15, .03, .045), .014, (0, -a, 0), 2)
    b.lathe('neon', [(0, .33), (.055, .33), (.058, .42), (.046, .455), (.02, .475), (0, .478)], 22, axis='Y', cap=False)

def surf(b, mat, f, n, m, pick=None, ends=True):
    """Closed skin around f(turn, rise); pick(i, j) may name another paint for a cell."""
    bm = bmesh.new(); rows = [[bm.verts.new(f(i / n, j / m)) for i in range(n)] for j in range(m + 1)]; start = len(b.bm.faces)
    for p, q in zip(rows, rows[1:]):
        for i in range(n): bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]))
    if ends:
        for row in (rows[0], rows[-1]):
            c = bm.verts.new(sum((v.co for v in row), Vector()) / n)
            for i in range(n): bm.faces.new((row[i], row[(i + 1) % n], c))
    b.add(bm, mat)
    if pick:
        for k in range(n * m): b.bm.faces[start + k].material_index = b.mats.index(pick(k % n, k // n))

def moved(b, k, m):
    b.bm.verts.ensure_lookup_table()
    for v in b.bm.verts[k:]: v.co = m @ v.co

def rock(b, mat, c, size, seed, u=11, v=7):
    rng = random.Random(seed); cut = [(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, .8))).normalized(), rng.uniform(.68, .9)) for _ in range(9)]
    ball(b, mat, c, size, u, v, R(rng.uniform(0, 360), 'Z'), lambda d: min([1.] + [k / max(.2, d.dot(n)) for n, k in cut if d.dot(n) > k]))

def beacon(b):
    def rad(z): return .98 + .86 * max(0, 1 - z / 8.4) ** 1.45
    def wave(u, v):
        a = 2 * math.pi * u; front = math.exp(-((u - .75) / .062) ** 2); crest = (.98 + .36 * math.sin(5 * a) + .12 * math.sin(10 * a + .8)) * (1 - front) + .5 * front
        k = v * 7; P = [(2.2, 0), (2.46, .16), (2.44, .5), (2.36, .8 * crest), (2.42, 1.08 * crest), (2.2, 1.2 * crest), (2.02, .98 * crest), (1.7, .72)]
        i = min(6, int(k)); t = k - i; r, z = (P[i][q] + (P[i + 1][q] - P[i][q]) * t for q in (0, 1)); r += .05 * math.sin(5 * a + .9)
        return (r * math.cos(a), r * math.sin(a), z)
    surf(b, 'teal', wave, 80, 7, lambda i, j: 'navy' if j == 0 else 'cream' if j in (4, 5) else 'teal')
    turn = 1.45 * math.pi; n, m = 42, 34
    def skin(bulge):
        def f(u, v):
            z = .5 + 7.75 * v; a = 2 * math.pi * u + turn * v; return ((rad(z) + bulge) * math.cos(a), (rad(z) + bulge) * math.sin(a), z)
        return f
    surf(b, 'cream', skin(0), n, m)
    for k in range(3):
        bm = bmesh.new(); rows = []
        for j in range(m + 1):
            v = j / m; row = []
            for e, up in ((0, -.04), (.02, .06), (.33, .06), (.35, -.04)):
                for w in ([e] if up < 0 else [e, e + .1] if e < .1 else [e - .1, e]):
                    row.append(bm.verts.new(skin(up)((k + w) / 3, v)))
            rows.append(row)
        w = len(rows[0])
        for p, q in zip(rows, rows[1:]):
            for i in range(w): bm.faces.new((p[i], p[(i + 1) % w], q[(i + 1) % w], q[i]))
        bm.faces.new(rows[0]); bm.faces.new(rows[-1]); b.add(bm, 'orange')
    arch = lambda w, h: [(-w, 0), (w, 0)] + [(w * math.cos(math.radians(a)), h + w * math.sin(math.radians(a))) for a in range(0, 181, 18)]
    b.prism('cream', arch(.5, .95), .7, T((0, -1.62, .62)), .04); b.prism('navy', arch(.4, .92), .72, T((0, -1.64, .64)), .02); b.prism('teal', arch(.33, .9), .74, T((0, -1.655, .67)), .02)
    ball(b, 'yellow', (.2, -2.04, 1.2), (.09,) * 3, 10, 7); b.lathe('glow', [(0, 0), (.15, 0), (.14, .03), (0, .04)], 18, (0, -2.02, 1.62), 'Y', cap=False)
    for i in range(3): b.box('sand' if i % 2 else 'cream', (0, -1.98 - i * .13, .33 - i * .1), (1.1 + i * .16, .94, .66 - i * .2), .05)
    for a, z in ((-52, 2.9), (68, 3.6), (188, 4.3), (-80, 5.0), (40, 5.9), (160, 6.6), (-90, 7.1)):
        k = len(b.bm.verts); r = rad(z)
        b.lathe('navy', [(0, -.3), (.27, -.3), (.27, .07), (.2, .1), (.2, .03), (0, .03)], 22, axis='Y', cap=False); b.lathe('glow', [(0, -.1), (.205, -.1), (.205, .045), (0, .06)], 20, axis='Y', cap=False); b.box('navy', (0, -.06, 0), (.4, .03, .04), .008); b.box('navy', (0, -.06, 0), (.04, .03, .4), .008)
        moved(b, k, T((0, 0, z)) @ R(a + 90, 'Z') @ T((0, -r, 0)) @ R(-6, 'X'))
    b.lathe('navy', [(0, 7.9), (1.0, 7.9), (1.12, 8.1), (1.5, 8.32), (1.56, 8.4), (1.56, 8.54), (1.5, 8.6), (0, 8.6)], 44, cap=False)
    for i in range(12): a = i * 30; q = polar(1.24, a, 8.16); b.box('teal', q, (.42, .1, .3), .03, (0, -38, a))
    ring(b, 'teal', 1.44, .045, (0, 0, 9.24), 'Z', 48, 8); ring(b, 'cream', 1.44, .03, (0, 0, 8.93), 'Z', 48, 6)
    for i in range(16): b.lathe('teal', [(.032, 8.56), (.032, 9.24)], 8, polar(1.44, i * 22.5)); 
    for i in range(0, 16, 2): ball(b, 'cream', polar(1.44, i * 22.5, 9.29), (.13,) * 3, 10, 7)
    b.lathe('cream', [(0, 8.55), (1.02, 8.55), (1.04, 8.6), (1.04, 8.92), (.98, 8.98), (0, 8.98)], 36, cap=False)
    for i in range(8): b.lathe('navy', [(.05, 8.95), (.05, 10.62)], 8, polar(.95, i * 45 + 22.5))
    b.lathe('navy', [(.84, 10.55), (1.06, 10.55), (1.08, 10.62), (1.08, 10.7), (.84, 10.7), (.84, 10.55)], 36, cap=False)
    b.lathe('teal', [(0, 10.66), (1.34, 10.66), (1.4, 10.72), (1.34, 10.8), (.98, 10.98), (.62, 11.24), (.3, 11.4), (.16, 11.46), (0, 11.46)], 40, cap=False)
    for i in range(8):
        a = i * 45 + 22.5; tube(b, 'cream', [polar(r, a, z) for r, z in ((1.36, 10.78), (.98, 11.0), (.62, 11.26), (.22, 11.45))], .04, 8); ball(b, 'orange', polar(1.36, a, 10.76), (.15,) * 3, 10, 7)
    b.on('Rotor', (0, 0, 10.65))
    b.lathe('glow', [(0, 8.94), (.4, 8.94), (.52, 9.1), (.56, 9.5), (.56, 10.05), (.52, 10.42), (.4, 10.58), (0, 10.58)], 30, cap=False)
    for z in (9.2, 9.75, 10.3): ring(b, 'yellow', .54, .045, (0, 0, z), 'Z', 30, 8)
    for s in (0, 180):
        k = len(b.bm.verts); b.lathe('navy', [(0, .3), (.4, .3), (.44, .74), (.38, .76), (.36, .66), (0, .66)], 26, axis='Y', cap=False); b.lathe('lamp', [(0, .5), (.365, .5), (.33, .74), (.18, .8), (0, .82)], 24, axis='Y', cap=False); moved(b, k, R(s, 'Z') @ T((0, 0, 9.75)))
    b.lathe('yellow', [(0, 11.42), (.16, 11.42), (.19, 11.5), (.14, 11.58), (.035, 11.62), (.03, 11.78), (0, 11.78)], 18, cap=False)
    fish = [(-.42, .13), (-.3, 0), (-.42, -.13), (-.22, -.06), (0, -.15), (.22, -.12), (.4, 0), (.22, .12), (0, .15), (-.22, .06)]
    b.prism('yellow', fish, .07, T((0, 0, 11.86)), .018); b.box('navy', (.24, 0, 11.89), (.05, .085, .05), .015)

def crane(b):
    track = [(1.55 * s + .5 * math.cos(math.radians(a)), .525 + .5 * math.sin(math.radians(a))) for s, a0 in ((1, -90), (-1, 90)) for a in [a0 + i * 18 for i in range(11)]]
    for s in (-1, 1):
        m = T((s * 1.2, 0, 0)) @ R(90, 'Z'); b.prism('rubber', track, .62, m, .03); b.prism('navy', [(x * .86, .5 + (z - .5) * .66) for x, z in track], .7, m, .03)
        L = [Vector(p) for p in track]; k = len(L); step = [(L[i], L[(i + 1) % k]) for i in range(k)]; total = sum((q - p).length for p, q in step); n = 26
        for i in range(n):
            d = total * (i + .5) / n
            for p, q in step:
                if d <= (q - p).length: break
                d -= (q - p).length
            c = p + (q - p).normalized() * d; t = q - p; nrm = Vector((t.y, -t.x)).normalized(); c = c + nrm * .0
            b.box('dark', (s * 1.2, c.x, c.y), (.72, .2, .11), .025, (math.degrees(math.atan2(t.y, t.x)), 0, 0), 1)
        for y, r in ((-1.5, .33), (-.5, .26), (.5, .26), (1.5, .33)):
            k = len(b.bm.verts); b.lathe('orange', [(0, .3), (r, .3), (r, .38), (r - .05, .4), (0, .4)], 20, axis='X', cap=False); b.lathe('cream', [(0, .38), (r * .45, .38), (r * .4, .44), (0, .45)], 14, axis='X', cap=False); moved(b, k, T((s * 1.2, y, .5)) @ R(0 if s > 0 else 180, 'Z'))
        b.box('teal', (s * 1.2, 0, 1.03), (.5, 2.3, .08), .03)
    b.box('navy', (0, .1, .6), (1.9, 1.7, .5), .1, seg=3); b.lathe('steel', [(0, .8), (.88, .8), (.88, 1.0), (.8, 1.06), (0, 1.06)], 36, (0, .2, 0), cap=False)
    b.on('Turn', (0, .2, 1.1))
    b.lathe('dark', [(0, 1.04), (.74, 1.04), (.74, 1.2), (0, 1.2)], 32, (0, .2, 0), cap=False)
    b.box('navy', (0, .95, 1.3), (2.5, 3.6, .26), .08, seg=3); b.box('yellow', (0, 1.3, 2.0), (2.36, 2.3, 1.3), .2, seg=4)
    b.box('orange', (0, 2.86, 1.92), (2.46, .7, 1.2), .2, seg=4); b.box('cream', (0, 3.2, 1.92), (1.3, .06, .34), .02)
    for i in range(3): chevron(b, 'orange', (0, 0), .1, .08, .03, T((-.3 + i * .3, 3.23, 1.92)) @ R(90, 'Y') @ T((0, 0, .07)))
    for s in (-1, 1):
        ribbon(b, 'cream', lambda t: (2.3 * t - 1.15, 2.05 + .09 * math.sin(t * 9)), lambda t: (2.3 * t - 1.15, 1.72 + .09 * math.sin(t * 9)), 20, .05, T((s * 1.18, 1.32, 0)) @ R(90, 'Z'))
        for i in range(4): b.box('dark', (s * 1.18, 1.62 + i * .2, 2.36), (.05, .1, .26), .015)
        for y in (.42, 2.2): b.lathe('metal', [(0, 0), (.05, 0), (.045, .02), (0, .025)], 10, (s * 1.17 if s > 0 else -1.17, y, 1.5), 'X', cap=False) if s > 0 else b.lathe('metal', [(0, -.025), (.045, -.02), (.05, 0), (0, 0)], 10, (-1.17, y, 1.5), 'X', cap=False)
    b.box('navy', (0, 1.45, 2.66), (1.9, 1.9, .1), .04); b.lathe('steel', [(.1, 2.62), (.1, 3.2), (.13, 3.22), (.13, 3.32), (.08, 3.34)], 14, (.8, 2.0, 0)); b.lathe('void', [(0, 3.3), (.085, 3.3), (.085, 3.345), (0, 3.345)], 12, (.8, 2.0, 0), cap=False)
    b.box('cream', (-.72, -.42, 2.3), (1.06, 1.36, 1.86), .2, seg=4); b.box('dark', (-.72, -.46, 2.56), (1.09, 1.33, .98), .12, seg=3)
    b.box('glass', (-.72, -1.1, 2.56), (.86, .1, .84), .07, seg=3)
    for s in (-1, 1): b.box('glass', (-.72 + s * .53, -.46, 2.56), (.06, 1.08, .8), .07, seg=3)
    for x, w in ((-.95, .1), (-.78, .05)): b.box('cream', (x, -1.158, 2.6), (w, .02, .56), .008, (0, 24, 0), 1)
    b.box('teal', (-.72, -.48, 3.24), (1.2, 1.56, .16), .07, seg=3); b.box('orange', (-.72, -1.1, 1.72), (.9, .1, .16), .04)
    for x in (-1.06, -.38): b.lathe('navy', [(0, -.1), (.11, -.1), (.12, .06), (0, .06)], 16, (x, -1.12, 3.38), 'Y', cap=False); b.lathe('lamp', [(0, .02), (.095, .02), (.08, .09), (0, .1)], 14, (x, -1.12, 3.38), 'Y', cap=False)
    b.lathe('orange', [(0, 3.3), (.09, 3.3), (.09, 3.42), (.05, 3.48), (0, 3.49)], 14, (-.72, -.1, 0), cap=False)
    foot, tip = Vector((.42, -.45, 1.75)), Vector((0, -3.02, 6.48)); along = (tip - foot).normalized(); n = 7
    def rung(i):
        t = i / n; c = foot.lerp(tip, t); w = .4 * (1 - t) + .13 * t; d = .62 * math.sin(math.pi * (.16 + .72 * t)) + .06; out = Vector((0, along.z, -along.y)).normalized(); return c + Vector((-w, 0, 0)), c + Vector((w, 0, 0)), c + out * d
    P = [rung(i) for i in range(n + 1)]
    for k in range(3): tube(b, 'yellow', [p[k] for p in P], .075 if k < 2 else .085, 10)
    for i in range(n):
        p, q = P[i], P[i + 1]
        for a, c in ((p[0], q[2]), (p[1], q[2]), (p[0], q[1]) if i % 2 else (p[1], q[0])): tube(b, 'orange', [a, c], .042, 7)
        tube(b, 'yellow', [q[0], q[1]], .045, 7)
    b.box('navy', (.42, -.42, 1.72), (1.1, .4, .42), .1, seg=3)
    b.lathe('navy', [(0, -.2), (.3, -.2), (.3, -.13), (.22, -.09), (.22, .09), (.3, .13), (.3, .2), (0, .2)], 26, (0, -3.0, 6.5), 'X', cap=False); b.lathe('orange', [(0, -.24), (.12, -.24), (.12, .24), (0, .24)], 16, (0, -3.0, 6.5), 'X', cap=False)
    mast = [(.42 + s * .34, 1.3, 2.6) for s in (-1, 1)]
    for p in mast: tube(b, 'orange', [p, (.42, 1.55, 4.0)], .07, 9)
    tube(b, 'orange', [(.42, 2.4, 2.6), (.42, 1.55, 4.0)], .06, 9); ball(b, 'navy', (.42, 1.55, 4.02), (.26, .26, .26), 12, 8)
    for x in (-.07, .07): tube(b, 'dark', [(.42 + x, 1.55, 4.02), (x, -2.94, 6.7)], .024, 6)
    b.lathe('steel', [(0, -.34), (.24, -.34), (.24, -.28), (.16, -.26), (.16, .26), (.24, .28), (.24, .34), (0, .34)], 20, (.42, .02, 2.55), 'X', cap=False); b.box('navy', (.42, .1, 2.34), (.84, .5, .3), .05)
    for x in (-.06, .06): tube(b, 'dark', [(x, -3.22, 6.42), (x, -3.2, 3.35)], .02, 6)
    b.box('orange', (0, -3.2, 3.18), (.4, .24, .44), .09, seg=3); b.box('cream', (0, -3.2, 3.18), (.42, .26, .1), .03); b.lathe('navy', [(0, 2.86), (.06, 2.86), (.06, 3.0), (0, 3.0)], 12, (0, -3.2, 0), cap=False)
    tube(b, 'yellow', [(0, -3.2, 2.9), (0, -3.2, 2.76)] + [(.19 * math.cos(math.radians(a)), -3.2, 2.58 + .19 * math.sin(math.radians(a))) for a in range(80, -200, -28)], .058, 10, taper=lambda t: 1 - .5 * max(0, t - .6) / .4)

def ferry(b):
    def plan(u, w, l, back):
        a = 2 * math.pi * u; c, s = math.cos(a), math.sin(a); p = .42 if s > 0 else .86; q = .5 if s > 0 else .95
        return math.copysign(abs(c) ** p, c) * w, (abs(s) ** q * back if s > 0 else -abs(s) ** q * l)
    def rim(y): return 1.12 + .72 * max(0, -y / 4.9) ** 2 + .06 * max(0, y / 4.6) ** 2
    H = [(.52, -.6, 0), (.82, -.42, 0), (.94, -.05, 0), (.965, .1, 0), (.985, .42, .35), (1., .72, .7), (1.015, 1., 1), (.95, 1., 1), (.94, .74, 0)]
    def hull(u, v):
        k, z, f = H[round(v * 8)]; x, y = plan(u, 2.56 * k, 4.85 * (.8 + .2 * k), 4.72 * (.9 + .1 * k)); return (x, y, z * (1 - f) + f * (rim(y) if f == 1 else z / 1.0 * rim(y)))
    surf(b, 'orange', hull, 72, 8, lambda i, j: ('navy', 'navy', 'cream', 'orange', 'orange', 'orange', 'orange', 'orange')[j])
    b.bm.faces.ensure_lookup_table()
    for f in b.bm.faces[-72:]: f.material_index = b.mats.index('sand')
    def loop(k, dz, n=64): return [(x, y, rim(y) + dz) for x, y in (plan(i / n, 2.56 * k, 4.85 * (.8 + .2 * k), 4.72 * (.9 + .1 * k)) for i in range(n))]
    tube(b, 'rubber', loop(1.012, -.2), .14, 10, True); tube(b, 'cream', loop(.985, .02), .075, 8, True)
    for i in range(7): b.box('wood', (0, .9 + i * .52, .755), (4.1, .05, .03), .008, seg=1)
    for s in (-1, 1):
        for y in (-1.7, -.2, 1.3, 2.8): x = s * (2.72 - .02 * abs(y)); ring(b, 'rubber', .27, .105, (x, y, .62), 'X', 22, 9); b.box('rope', (x * .985, y, 1.02), (.05, .05, .5), .015)
        ribbon(b, 'cream', lambda t: (-1.5 + 3.0 * t, .52 + .07 * math.sin(t * 12)), lambda t: (-1.5 + 3.0 * t, .34 + .07 * math.sin(t * 12)), 24, .06, T((s * 2.545, .55, 0)) @ R(90, 'Z'))
    def skirt(u, z):
        for (k0, z0, _), (k1, z1, _) in zip(H[3:6], H[4:7]):
            if z <= z1: break
        t = min(1, max(0, (z - z0) / (z1 - z0))); k = k0 + (k1 - k0) * t + .012; x, y = plan(u, 2.56 * k, 4.85 * (.8 + .2 * k), 4.72 * (.9 + .1 * k))
        return (x, y, z * (1 + (rim(y) - 1) * z))
    sheet(b, 'cream', lambda u, v: skirt(.58 + .34 * u, .3 + .2 * v + .07 * math.sin(u * 25)), 60, 2, .04)
    sheet(b, 'teal', lambda u, v: skirt(.58 + .34 * u, .56 + .09 * v + .07 * math.sin(u * 25)), 60, 2, .04)
    m = T((0, -1.55, 0)); o = lambda w, d, r: rounded(w, d, r, 6)
    stack(b, 'cream', [(o(3.5, 3.5, 1.0), .7), (o(3.5, 3.5, 1.0), 1.52), (o(3.3, 3.3, .95), 1.58), (o(3.24, 3.24, .92), 1.66), (o(3.1, 3.1, .88), 2.5)], m)
    stack(b, 'dark', [(o(3.31, 3.31, .94), 1.72), (o(3.33, 3.33, .94), 1.74), (o(3.2, 3.2, .92), 2.36), (o(3.18, 3.18, .92), 2.38)], m)
    stack(b, 'teal', [(o(3.3, 3.3, .95), 2.46), (o(3.56, 3.62, 1.02), 2.5), (o(3.56, 3.62, 1.02), 2.6), (o(3.3, 3.36, .95), 2.7), (o(2.6, 2.7, .7), 2.76)], m)
    stack(b, 'orange', [(o(3.54, 3.54, 1.01), 1.2), (o(3.56, 3.56, 1.01), 1.22), (o(3.56, 3.56, 1.01), 1.4), (o(3.54, 3.54, 1.01), 1.42)], m)
    for x in (-.72, 0, .72): b.box('glass', (x, -3.19, 2.05), (.62, .06, .5), .05, (4, 0, 0), 3)
    for s in (-1, 1):
        for y in (-2.0, -1.1): b.box('glass', (s * 1.62, y, 2.05), (.06, .74, .5), .05, (0, -4 * s, 0), 3)
        b.box('glass', (s * 1.36, -2.92, 2.05), (.56, .06, .5), .05, (0, 0, s * 45), 3)
        q = T((s * 1.77, -.25, 1.12)); ring(b, 'orange', .24, .075, (s * 1.8, -1.55, 1.05), 'X', 24, 9)
        for a in range(45, 360, 90): b.box('cream', (s * 1.8, -1.55 + .24 * math.cos(math.radians(a)), 1.05 + .24 * math.sin(math.radians(a))), (.175, .1, .175), .03, (a, 0, 0))
        b.lathe('navy', [(0, 2.66), (.2, 2.66), (.2, 2.8), (0, 2.8)], 16, (s * 1.05, -2.75, 0), cap=False); b.lathe('navy', [(0, -.16), (.15, -.16), (.17, .1), (0, .1)], 18, (s * 1.05, -2.75, 2.94), 'Y', cap=False); b.lathe('lamp', [(0, .04), (.14, .04), (.12, .13), (0, .15)], 16, (s * 1.05, -2.75, 2.94), 'Y', cap=False)
    b.box('navy', (0, .2, 1.42), (.86, .1, 1.5), .06, seg=3); b.box('teal', (0, .235, 1.42), (.72, .1, 1.36), .05, seg=3); b.box('glass', (0, .27, 1.8), (.44, .06, .4), .05); ball(b, 'yellow', (.26, .31, 1.36), (.07,) * 3, 8, 6)
    disc(b, 'cream', .3, .02, .07, (0, -3.29, 1.22), 26); icon(b, 'orange', HEART, (0, -3.37, 1.22), .2, .04)
    b.lathe('navy', [(0, 2.72), (.46, 2.72), (.4, 2.86), (.16, 2.92), (.12, 3.0), (0, 3.0)], 24, (0, -1.95, 0), cap=False)
    b.on('Radar', (0, -1.95, 3.02)); b.lathe('metal', [(0, 2.96), (.1, 2.96), (.1, 3.08), (0, 3.08)], 14, (0, -1.95, 0), cap=False)
    b.box('cream', (0, -1.95, 3.16), (1.62, .26, .22), .09, seg=3); b.box('teal', (0, -2.07, 3.16), (1.3, .05, .1), .02)
    for s in (-1, 1): b.box('orange', (s * .74, -1.95, 3.16), (.2, .28, .24), .09, seg=3)
    b.lathe('metal', [(.03, 3.24), (.03, 3.5)], 8, (0, -1.95, 0)); ball(b, 'lamp', (0, -1.95, 3.52), (.15, .15, .15), 12, 8)
    b.on('Body')
    b.lathe('navy', [(0, 1.5), (.1, 1.5), (.05, 1.62), (.04, 2.26), (0, 2.26)], 12, (0, -4.62, 0), cap=False); b.lathe('orange', [(0, 2.24), (.11, 2.24), (.11, 2.3), (0, 2.3)], 14, (0, -4.62, 0), cap=False); b.lathe('lamp', [(0, 2.29), (.09, 2.29), (.09, 2.38), (.05, 2.45), (0, 2.46)], 14, (0, -4.62, 0), cap=False)
    b.box('navy', (0, -3.95, 1.0), (.5, .5, .6), .08); b.lathe('steel', [(0, -.42), (.2, -.42), (.2, -.34), (.13, -.32), (.13, .32), (.2, .34), (.2, .42), (0, .42)], 18, (0, -3.95, 1.34), 'X', cap=False)
    for s in (-1, 1): tube(b, 'yellow', [(s * 1.5, 3.7, .74), (s * 1.42, 3.8, 1.9), (s * 1.16, 3.92, 2.48), (s * .8, 3.96, 2.62), (0, 3.98, 2.64)], .1, 10); b.box('navy', (s * 1.5, 3.7, .82), (.36, .36, .16), .04)
    b.box('navy', (0, 3.98, 2.5), (.26, .2, .2), .05); tube(b, 'dark', [(0, 4.0, 2.44), (0, 4.0, 2.26)], .02, 6); tube(b, 'orange', [(0, 4.0, 2.28)] + [(.1 * math.cos(math.radians(a)), 4.0, 2.15 + .1 * math.sin(math.radians(a))) for a in range(80, -200, -30)], .032, 8)
    for s in (-1, 1): b.lathe('cream', [(0, -.6), (.2, -.58), (.3, -.45), (.3, .45), (.2, .58), (0, .6)], 20, (s * 1.62, 1.6, 1.12), 'Y', cap=False); [b.lathe('orange', [(.29, y - .05), (.32, y - .04), (.32, y + .04), (.29, y + .05), (.29, y - .05)], 20, (s * 1.62, 1.6, 1.12), 'Y', cap=False) for y in (-.28, .28)]; b.box('navy', (s * 1.62, 1.6, .84), (.4, .9, .2), .05)
    b.box('teal', (-.45, 2.1, .98), (.8, .7, .46), .07, seg=3); b.box('cream', (-.45, 2.1, 1.2), (.84, .74, .1), .04)
    for i in range(3): ring(b, 'rope', .3 - i * .02, .055, (.62, 2.75, .8 + i * .09), 'Z', 24, 8)
    for i in range(9):
        x, y = plan((8 + i * 16 / 8) / 64 if i < 9 else 0, 2.5, 4.8, 4.68); b.lathe('metal', [(.028, rim(y) - .05), (.028, rim(y) + .56)], 8, (x, y, 0))
    top = [plan((8 + i * .5) / 64, 2.5, 4.8, 4.68) for i in range(33)]; tube(b, 'metal', [(x, y, rim(y) + .56) for x, y in top], .036, 8); tube(b, 'metal', [(x, y, rim(y) + .28) for x, y in top], .022, 6)

def wreck(b):
    start = len(b.bm.verts); n = 26
    def line(t, w, bow, cut):
        x = cut + (bow - cut) * t; return x, w * (1 - max(0, (t - .3) / .7) ** 2.3) ** .72
    H = [(-.42, .78, -2.76, 2.72), (.1, .93, -3.0, 2.3), (.75, 1., -3.25, 2.62), (1.3, 1.03, -3.55, 2.2), (1.62, 1.04, -3.68, 2.5)]
    outer, inner = [], []
    for z, k, bow, cut in H:
        P = [line(i / n, 1.66 * k, bow, cut) for i in range(n + 1)]; lift = lambda x: .34 * max(0, -x / 3.6) ** 2 * max(0, (z + .6) / 2.2)
        ring_ = [(x, -y, z + lift(x)) for x, y in P] + [(x, y, z + lift(x)) for x, y in P[-2::-1]]; outer.append(ring_)
        Q = [line(i / n, 1.66 * k - .13, bow + .22, cut) for i in range(n + 1)]; inner.append([(x, -max(0, y), z + lift(x)) for x, y in Q] + [(x, max(0, y), z + lift(x)) for x, y in Q[-2::-1]])
    bm = bmesh.new(); rows = [[bm.verts.new(p) for p in a + c[::-1]] for a, c in zip(outer, inner)]; w = len(rows[0]); first = len(b.bm.faces); half = 2 * n + 1
    for p, q in zip(rows, rows[1:]):
        for i in range(w): bm.faces.new((p[i], p[(i + 1) % w], q[(i + 1) % w], q[i]))
    for row in (rows[0], rows[-1]):
        for i in range(half - 1): bm.faces.new((row[i], row[i + 1], row[w - 2 - i], row[w - 1 - i]))
    b.add(bm, 'terra')
    paint = ('terra', 'cream', 'teal', 'teal')
    for k in range(w * (len(H) - 1)): i, j = k % w, k // w; b.bm.faces[first + k].material_index = b.mats.index(paint[j] if i < half - 1 else 'void')
    deck = [line(i / n, 1.66 * 1.0 - .07, -3.2, 2.0) for i in range(n + 1)]; pts = [(x, -y) for x, y in deck] + [(x, y) for x, y in deck[-2::-1]]
    b.prism('wood', pts, .14, T((0, 0, 1.12)) @ R(-90, 'X') @ Matrix.Scale(1, 4)); b.box('void', (.6, 0, .42), (.12, 2.46, 1.3), .02)
    for x in (1.1, 1.6, 2.05):
        tube(b, 'orange', [(x, -1.42, 1.05), (x, -1.34, .1), (x, -1.1, -.3), (x, -.5, -.38), (x, .5, -.38), (x, 1.1, -.3), (x, 1.34, .1), (x, 1.42, 1.05)], .07, 8)
    for i in range(9): b.box('wood', (2.02 - (i % 3) * .16, -1.24 + i * .31, 1.14), (.7 + .24 * ((i * 5) % 3), .25, .1), .02, (0, 6 * ((i % 3) - 1), 0), 1)
    def rail_pts(d): return [(x, y, 1.62 + d + .34 * max(0, -x / 3.6) ** 2) for x, y in [line(i / 14, 1.66, -3.58, 2.1) for i in range(15)]]
    for s in (-1, 1):
        for i, (x, y, z) in enumerate(rail_pts(0)):
            if i % 2 == 0 and y > .1: b.lathe('metal', [(.03, z - .04), (.03, z + .42)], 7, (x, s * (y - .06), 0))
        tube(b, 'metal', [(x, s * max(0, y - .06), z + .42) for x, y, z in rail_pts(0)][(4 if s > 0 else 0):], .036, 7)
        for x in (-1.9, -.9, .1, 1.1):
            t = (2.45 - x) / 5.7; y = 1.66 * .985 * (1 - max(0, (t - .3) / .7) ** 2.3) ** .72; k = len(b.bm.verts); b.lathe('metal', [(0, -.08), (.21, -.08), (.21, .04), (.15, .07), (.15, .02), (0, .02)], 18, axis='Y', cap=False); b.lathe('void', [(0, -.04), (.155, -.04), (.155, .03), (0, .035)], 16, axis='Y', cap=False)
            slope = math.degrees(math.atan2(y - 1.66 * .985 * (1 - max(0, (t + .05 - .3) / .7) ** 2.3) ** .72, .05 * 5.7)); moved(b, k, T((x, -s * y, .58)) @ (R(0, 'Z') if s > 0 else R(180, 'Z')) @ R(-slope * s if s > 0 else slope, 'Z'))
    b.box('cream', (.35, 0, 1.72), (1.5, 1.7, 1.1), .16, seg=4); b.box('teal', (.35, 0, 2.3), (1.75, 1.95, .14), .06, seg=3)
    for y in (-.45, .45): b.box('navy', (-.41, y, 1.84), (.06, .62, .46), .06, seg=3); b.box('glass', (-.435, y, 1.84), (.04, .5, .35), .05, seg=3)
    for s in (-1, 1): b.box('navy', (.35, s * .86, 1.84), (.9, .06, .46), .06, seg=3); b.box('glass' if s < 0 else 'void', (.35, s * .885, 1.84), (.78, .04, .35), .05, seg=3)
    tube(b, 'orange', [(-1.5, 0, 1.1), (-1.46, .02, 1.9), (-1.38, .05, 2.5)], .09, 10); tube(b, 'orange', [(-1.4, .06, 2.45), (-1.1, .7, 2.4), (-.86, 1.2, 2.05)], .07, 9); ring(b, 'navy', .1, .04, (-1.47, .02, 2.1), 'Z', 14, 7)
    b.box('navy', (-1.5, 0, 1.24), (.44, .44, .16), .04); b.box('teal', (-2.2, .1, 1.3), (.6, .66, .16), .05); ring(b, 'yellow', .13, .028, (-2.2, .1, 1.4), 'Z', 16, 7)
    b.lathe('steel', [(0, -.3), (.2, -.3), (.2, -.23), (.12, -.2), (.12, .2), (.2, .23), (.2, .3), (0, .3)], 18, (-2.75, 0, 1.56), 'Y', cap=False)
    for s in (-1,):
        k = len(b.bm.verts); b.box('navy', (0, 0, 0), (.1, .08, .7), .03); ring(b, 'navy', .1, .03, (0, 0, .42), 'Y', 14, 7); tube(b, 'navy', [(-.3, 0, -.08), (-.24, 0, -.28), (0, 0, -.38), (.24, 0, -.28), (.3, 0, -.08)], .055, 8); moved(b, k, T((-2.58, s * 1.1, .72)) @ R(-33 * -s, 'Z') @ R(8, 'X'))
    moved(b, start, T((.2, 0, -.3)) @ R(7, 'X') @ R(6, 'Y'))
    for i, (x, y, s) in enumerate(((-1.9, -1.25, .9), (.6, -1.55, 1.1), (2.5, -1.0, .8), (2.75, .7, 1.0), (.9, 1.5, 1.0), (-1.4, 1.3, .8))): rock(b, 'steel' if i % 2 else 'navy', (x, y, -.36), (s, s * .8, s * .68), i + 4)
    for i, (x, y) in enumerate(((-1.55, -1.42), (.95, -1.6), (2.6, .55), (1.2, 1.55))):
        for k in range(3): a = k * 120 + i * 40; q = polar(.1, a); h = .2 + .11 * k; tube(b, 'pink' if i % 2 else 'yellow', [(x + q[0], y + q[1], -.35), (x + q[0] * 1.6, y + q[1] * 1.6, -.1 + h * .5), (x + q[0] * 2.6, y + q[1] * 2.6, -.1 + h)], .075, 8, taper=lambda t: 1 + .35 * t)

def coral(b):
    ball(b, 'steel', (0, 0, .1), (2.3, 1.5, .62), 26, 9, dent=lambda d: 1 + .06 * math.sin(4 * math.atan2(d.y, d.x) + 1) + .04 * math.sin(9 * math.atan2(d.y, d.x)))
    for i, (x, y, s) in enumerate(((-.86, -.36, .5), (.62, -.5, .56), (.95, .22, .42), (-.4, .56, .46))): rock(b, 'navy' if i % 2 else 'steel', (x, y, .2), (s, s * .86, s * .8), i + 1)
    tone = {'p': ('rose', 'pink', 'blush'), 'o': ('ember', 'orange', 'peach'), 't': ('deep', 'teal', 'mint')}
    for x, y, h, r, lean, k in ((-.5, .1, 2.02, .25, -9, 'p'), (.1, .24, 1.72, .22, 3, 't'), (.62, .08, 1.5, .235, 13, 'o'), (-.12, -.32, 1.24, .215, -5, 'o'), (.42, -.42, .86, .18, 12, 'p'), (-.86, -.12, 1.0, .17, -20, 't')):
        n, m = 18, 11; L = [(1.12, 0), (1.02, .1), (1., .3), (.96, .46), (1., .62), (1.04, .78), (1.14, .9), (1.24, .97), (1.17, 1.), (.98, .985), (.84, .9), (.74, .74)]
        def f(u, v, x=x, y=y, h=h, r=r, lean=lean):
            q, z = L[round(v * m)]; a = 2 * math.pi * u; q *= r * (1 + .045 * math.sin(5 * a + z * 4)); bend = math.tan(math.radians(lean)) * h * z ** 1.5
            return (x + q * math.cos(a) + bend, y + q * math.sin(a), .16 + (h - .1) * z)
        surf(b, tone[k][1], f, n, m, lambda i, j, k=k: tone[k][0] if j < 2 else tone[k][1] if j < 4 else tone[k][1] if j < 6 else tone[k][2] if j < 9 else 'void')
        rng = random.Random(int(h * 100))
        for i in range(4): a = rng.uniform(0, 360); z = rng.uniform(.25, .7); q = polar(r * 1.0, a); ball(b, tone[k][2], (x + q[0] + math.tan(math.radians(lean)) * h * z ** 1.5, y + q[1], .16 + (h - .1) * z), (.085,) * 3, 7, 5)
    for i, (x, y) in enumerate(((-.72, -.52), (.98, -.12), (.2, -.62))): ball(b, ('yellow', 'pink', 'mint')[i], (x, y, .42), (.24, .24, .2), 12, 8); ball(b, 'cream', (x, y, .5), (.09, .09, .07), 8, 5)

def carillon(b):
    c = (0, .35, 0); squash = T((0, .35, 0)) @ Matrix.Diagonal((1, .92, 1, 1))
    def hull(mat, profile, n=44):
        k = len(b.bm.verts); b.lathe(mat, profile, n, cap=False); moved(b, k, squash)
    skin = [(.62, 1.12), (.98, 1.3), (1.24, 1.62), (1.36, 2.0), (1.38, 2.36), (1.3, 2.72), (1.16, 3.02), (1.0, 3.24)]
    def rad(z):
        for (r0, z0), (r1, z1) in zip(skin, skin[1:]):
            if z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return skin[-1][0]
    band = lambda mat, z0, z1, d: hull(mat, [(rad(z0) - .06, z0 - .02), (rad(z0) + d, z0), (rad(z1) + d, z1), (rad(z1) - .06, z1 + .02), (rad(z0) - .06, z0 - .02)])
    hull('cream', [(0, 1.1)] + skin + [(0, 3.26)]); hull('navy', [(0, .98), (.6, .98), (.86, 1.1), (1.06, 1.34), (.9, 1.42), (0, 1.42)])
    band('team', 1.66, 1.86, .035); band('navy', 1.9, 1.95, .05); band('navy', 1.57, 1.62, .05); band('teal', 2.62, 2.7, .05)
    on = lambda a, z, d=0: Vector((math.cos(math.radians(a)) * (rad(z) + d), .35 + .92 * math.sin(math.radians(a)) * (rad(z) + d), z))
    for i in range(24): q = on(i * 15, 2.66, .055); ball(b, 'cream', q, (.075,) * 3, 7, 5)
    for s in (-1, 1):
        x = s * .78
        b.box('rubber', (x, .22, .13), (.86, 1.24, .26), .1, seg=3); b.box('navy', (x, .2, .34), (.78, 1.12, .32), .14, seg=3); b.box('orange', (x, -.26, .36), (.6, .34, .24), .1, seg=3)
        b.lathe('cream', [(0, .4), (.4, .4), (.44, .5), (.37, .98), (0, .98)], 26, (x, .34, 0), cap=False); b.lathe('teal', [(.36, .5), (.475, .51), (.46, .64), (.36, .65)], 26, (x, .34, 0), cap=False)
        ball(b, 'navy', (x * .98, .34, 1.08), (.74, .74, .58), 18, 10)
    k = len(b.bm.verts); b.ringblock('navy', .95, rad(2.98) + .09, 2.76, 3.18, -90 - 56, -90 + 56, 20, .05); b.ringblock('void', .95, rad(2.98) + .125, 2.82, 3.12, -90 - 50, -90 + 50, 18, .04); moved(b, k, squash)
    for s in (-1, 1):
        q = on(-90 + s * 22, 2.98, .14); m = T(q) @ R(s * 22, 'Z'); eye = [(-.19, -.09), (.17, -.09), (.2, 0), (.15, .02 if s < 0 else .11), (-.15, .11 if s < 0 else .02), (-.2, 0)]
        b.prism('ember_glow', eye, .06, m, .015); b.prism('sun', [(-.23, .15 if s < 0 else .04), (.23, .04 if s < 0 else .15), (.23, .12 if s < 0 else .24), (-.23, .24 if s < 0 else .12)], .1, m @ T((0, -.01, 0)), .02)
    q = on(-90, 2.32); k = len(b.bm.verts)
    b.lathe('navy', [(0, -.12), (.4, -.12), (.4, .05), (.36, .1), (.29, .1), (.29, .03), (0, .03)], 30, axis='Y', cap=False); b.lathe('sun', [(.33, .06), (.365, .07), (.35, .125), (.3, .125), (.29, .06)], 30, axis='Y', cap=False); b.lathe('neon', [(0, 0), (.29, 0), (.26, .08), (.15, .13), (0, .145)], 26, axis='Y', cap=False)
    for i in range(8): a = i * 45 + 22.5; ball(b, 'cream', (.345 * math.cos(math.radians(a)), -.12, .345 * math.sin(math.radians(a))), (.05,) * 3, 7, 5)
    moved(b, k, T((0, q.y, 2.4)) @ R(-3, 'X'))
    for a in (-158, -128, -52, -22, 22, 60, 120, 158):
        w = 11; f = lambda u, v, a=a: on(a - w + 2 * w * u, 2.06 + .44 * v, .07 + .05 * math.sin(math.pi * v)); sheet(b, 'sun', f, 6, 4, .07)
        for v in (.14, .86): ball(b, 'navy', on(a, 2.06 + .44 * v, .12 + .05 * math.sin(math.pi * v)), (.07,) * 3, 7, 5)
    k = len(b.bm.verts)
    b.lathe('navy', [(.7, 3.18), (1.03, 3.18), (1.08, 3.26), (1.03, 3.34), (.7, 3.34), (.7, 3.18)], 40, cap=False); b.lathe('void', [(0, 3.2), (.74, 3.2), (.74, 3.275), (0, 3.275)], 30, cap=False)
    b.lathe('sun', [(.76, 3.3), (.98, 3.3), (1.0, 3.36), (1.02, 3.6), (.94, 3.62), (.8, 3.62), (.76, 3.56), (.76, 3.3)], 40, cap=False); b.lathe('team', [(.97, 3.4), (1.03, 3.405), (1.045, 3.5), (.97, 3.505)], 40, cap=False)
    for i in range(8):
        a = i * 45 + 22.5; h = .26 if i % 2 else .34; m = R(a - 90, 'Z') @ T((0, .9, 3.6)); 
        b.prism('sun', [(-.24, -.06), (.24, -.06), (.13, h * .55), (0, h), (-.13, h * .55)], .12, m, .025); ball(b, 'orange', polar(.9, a, 3.6 + h + .01), (.13,) * 3, 10, 7)
    moved(b, k, squash)
    for s in (-1, 1): b.box('navy', (s * .4, -.98, 2.02), (.13, .72, .26), .05, (-14, 0, 0), 2)
    b.lathe('metal', [(.075, -.52), (.075, .52)], 14, (0, -1.15, 2.15), 'X')
    for s in (-1, 1): b.lathe('sun', [(0, -.05), (.14, -.05), (.14, .05), (0, .05)], 16, (s * .5, -1.15, 2.15), 'X', cap=False)
    b.lathe('steel', [(0, -.72), (.3, -.7), (.42, -.58), (.42, .58), (.3, .7), (0, .72)], 28, (0, 1.29, 2.2), 'X', cap=False)
    for x in (-.4, .4): b.lathe('sun', [(.4, x - .06), (.45, x - .05), (.45, x + .05), (.4, x + .06), (.4, x - .06)], 28, (0, 1.29, 2.2), 'X', cap=False)
    for s in (-1, 1): tube(b, 'navy', [(s * .55, 1.4, 2.5), (s * .55, 1.45, 2.9), (s * .55, 1.38, 3.12)], .1, 10); b.lathe('orange', [(0, 3.06), (.15, 3.06), (.16, 3.2), (.1, 3.2), (.1, 3.12), (0, 3.12)], 16, (s * .55, 1.37, 0), cap=False)
    b.lathe('cream', [(0, -.1), (.2, -.1), (.2, .02), (.16, .05), (0, .05)], 22, (0, 1.67, 2.2), 'Y', cap=False)
    for s, tag in ((-1, 'L'), (1, 'R')):
        b.on('Arm' + tag, (s * 1.6, 0, 2.9)); x = s * 1.6
        ball(b, 'teal', (x, 0, 2.9), (.78, .82, .82), 24, 14); b.lathe('navy', [(0, -.44), (.2, -.44), (.24, -.38), (.24, .38), (.2, .44), (0, .44)], 18, (x, 0, 2.9), 'X', cap=False); b.lathe('sun', [(0, -.47), (.12, -.47), (.12, .47), (0, .47)], 14, (x, 0, 2.9), 'X', cap=False)
        sheet(b, 'sun', lambda u, v, x=x, s=s: (x + s * .53 * math.sin(math.radians(-38 + 126 * v)), .56 * (u * 2 - 1) * (1 - .22 * v), 2.94 + .53 * math.cos(math.radians(-38 + 126 * v)) - .1 * (u * 2 - 1) ** 2), 10, 10, .07)
        e = Vector((s * 1.83, .02, 2.05)); h = Vector((s * 1.75, -.68, 1.42)); up = Vector((x, 0, 2.86))
        tube(b, 'cream', [up, up.lerp(e, .5), e], .25, 16); ball(b, 'navy', e, (.62, .62, .62), 18, 11)
        d = (h - e).normalized(); m = T(e) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); L = (h - e).length; k = len(b.bm.verts)
        b.lathe('cream', [(0, .1), (.27, .1), (.33, .2), (.42, L - .12), (.4, L), (0, L)], 28, cap=False); b.lathe('team', [(.3, .36), (.405, .37), (.44, .56), (.34, .57)], 28, cap=False); b.lathe('navy', [(0, L - .04), (.45, L - .04), (.47, L + .02), (.45, L + .1), (0, L + .1)], 28, cap=False)
        ball(b, 'teal', (0, 0, L + .22), (.74, .74, .6), 20, 12)
        for j in range(3):
            a = math.radians(j * 120 + 90); tube(b, 'orange', [(.3 * math.cos(a), .3 * math.sin(a), L + .24), (.4 * math.cos(a), .4 * math.sin(a), L + .46), (.26 * math.cos(a), .26 * math.sin(a), L + .68)], .115, 10, taper=lambda t: 1 - .3 * t)
        moved(b, k, m)
        for v in b.bm.verts[k:]: v.co.x = s * min(2.29, s * v.co.x)
    b.on('Bell', (0, -1.15, 2.15)); k = len(b.bm.verts)
    out = [(.0, .1), (.2, .09), (.34, .0), (.42, -.16), (.46, -.42), (.51, -.68), (.6, -.9), (.68, -1.08), (.74, -1.16), (.74, -1.24), (.69, -1.26)]
    b.lathe('sun', out + [(.62, -1.16), (.54, -.94), (.46, -.7), (.4, -.42), (.34, -.14), (.0, -.06)], 44, cap=False)
    b.lathe('void', [(0, -.2), (.345, -.2), (.41, -.44), (.47, -.7), (.44, -.72), (0, -.5)], 30, cap=False)
    for z, r in ((-.2, .43), (-.62, .5)): b.lathe('navy', [(r - .04, z + .03), (r + .035, z + .025), (r + .045, z - .025), (r - .04, z - .03)], 44, cap=False)
    b.lathe('team', [(.44, -.3), (.485, -.31), (.51, -.52), (.45, -.53)], 44, cap=False); ring(b, 'orange', .715, .045, (0, 0, -1.2), 'Z', 44, 8)
    for i in range(12): a = i * 30; ball(b, 'cream', polar(.635, a, -.96), (.09,) * 3, 8, 6)
    tube(b, 'navy', [(0, 0, -.3), (0, 0, -1.05)], .05, 8); ball(b, 'ember_glow', (0, 0, -1.14), (.36, .36, .36), 18, 11)
    moved(b, k, T((0, -1.15, 2.15)) @ R(-20, 'X') @ Matrix.Diagonal((.9, .9, 1, 1)))

def glare(b, r, gap, z, y, k):
    """Angry pair of eyes on an upright visor of radius r."""
    for s in (-1, 1):
        q = T((s * r * math.sin(math.radians(gap)), y - r * math.cos(math.radians(gap)), z)) @ R(s * gap, 'Z') @ Matrix.Scale(k, 4); lo, hi = (.02, .12) if s > 0 else (.12, .02)
        b.prism('ember_glow', [(-.19, -.1), (.19, -.1), (.21, 0), (.16, hi), (-.16, lo), (-.21, 0)], .1, q, .02); b.prism('sun', [(-.27, lo + .04), (.27, hi + .04), (.27, hi + .15), (-.27, lo + .15)], .18, q, .03)

def spike(b, mat, at, way, r, h, n=9):
    k = len(b.bm.verts); b.lathe(mat, [(0, -.02), (r, -.02), (r * .82, h * .18), (r * .16, h * .92), (0, h)], n, cap=False); moved(b, k, T(at) @ Vector(way).to_track_quat('Z', 'Y').to_matrix().to_4x4())

def skater(b):
    c = Vector((0, .04, .57)); rx, ry, rz = .47, .43, .32
    def dome(a, e, d=0): a, e = math.radians(a), math.radians(e); return c + Vector((math.cos(a) * math.cos(e) * (rx + d), math.sin(a) * math.cos(e) * (ry + d), math.sin(e) * (rz + d)))
    k = len(b.bm.verts); b.lathe('cream', [(0, -.02)] + [(math.cos(math.radians(e)), math.sin(math.radians(e))) for e in range(0, 90, 9)] + [(0, 1)], 40, cap=False); moved(b, k, T(c) @ Matrix.Diagonal((rx, ry, rz, 1)))
    k = len(b.bm.verts); b.lathe('navy', [(0, -.115), (.8, -.115), (.98, -.055), (1.045, 0), (1.045, .035), (.98, .065), (0, .065)], 40, cap=False); moved(b, k, T(c) @ Matrix.Diagonal((rx, ry, 1, 1)))
    b.box('navy', (0, .05, .34), (.42, .6, .26), .07, seg=3); b.box('dark', (0, .05, .2), (.34, .48, .1), .035); b.lathe('metal', [(0, -.3), (.05, -.3), (.05, .3), (0, .3)], 14, (0, .02, .22), 'X', cap=False)
    sheet(b, 'team', lambda u, v: Vector((-.09 + .18 * v, 0, 0)) + dome(90, 14 + 118 * u, .008), 18, 2, .022)
    for s in (-1, 1):
        for a, e, r in ((38, 40, .072), (-8, 32, .052)): a = a if s > 0 else 180 - a; k = len(b.bm.verts); q = dome(a, e); b.lathe('sun', [(0, -.024), (r, -.024), (r, .014), (r * .8, .026), (0, .026)], 16, cap=False); moved(b, k, T(q) @ (q - c + Vector((0, 0, .1))).to_track_quat('Z', 'Y').to_matrix().to_4x4())
        for a in (8, 36, 64): spike(b, 'sun', dome(a if s > 0 else 180 - a, 3, .01), dome(a if s > 0 else 180 - a, 0) - c, .056, .1)
    k = len(b.bm.verts); b.ringblock('navy', .33, .482, .585, .748, -90 - 47, -90 + 47, 14, .026); b.ringblock('void', .33, .496, .606, .727, -90 - 42, -90 + 42, 12, .016); moved(b, k, T((0, .04, 0)))
    glare(b, .496, 17.6, .66, .04, .43)
    k = len(b.bm.verts); b.ringblock('teal', .3, .478, .475, .555, -90 - 40, -90 + 40, 12, .024); moved(b, k, T((0, .02, 0)))
    for i in range(5): a = -90 + (i - 2) * 15.5; q = polar(.455, a, .54); spike(b, 'cream', (q[0], q[1] + .02, q[2]), (0, 0, -1), .048, .135, 7)
    for s in (-1, 1): q = dome(-90 + s * 30, 55, -.02); tube(b, 'navy', [q, (s * .175, -.215, .92), (s * .22, -.245, .995)], .022, 8); ball(b, 'ember_glow', (s * .225, -.248, 1.005), (.09,) * 3, 12, 8)
    b.lathe('metal', [(0, -.09), (.065, -.06), (.085, 0), (.065, .06), (0, .09)], 16, (0, .33, .085), 'X', cap=False); b.box('navy', (0, .33, .21), (.2, .15, .15), .035); b.box('ember_glow', (0, .47, .655), (.26, .05, .06), .018)
    for s in (-1, 1):
        tube(b, 'teal', [(s * .4, -.05, .56), (s * .51, -.05, .61), (s * .56, -.14, .6), (s * .53, -.26, .545)], .052, 10); ball(b, 'navy', (s * .53, -.07, .612), (.15, .15, .15), 14, 9)
        ball(b, 'cream', (s * .49, -.34, .515), (.225, .29, .23), 20, 12); k = len(b.bm.verts); ring(b, 'team', .1, .023, (0, 0, 0), 'Y', 20, 7); moved(b, k, T((s * .5, -.25, .525)))
        tube(b, 'sun', [(s * .53, -.395, .52), (s * .56, -.48, .525), (s * .53, -.56, .525), (s * .455, -.594, .52)], .06, 11, taper=lambda t: 1 - .72 * t ** 1.5); tube(b, 'sun', [(s * .43, -.41, .51), (s * .368, -.468, .505), (s * .356, -.532, .505), (s * .392, -.57, .505)], .05, 10, taper=lambda t: 1 - .7 * t ** 1.5)
    for s, tag in ((-1, 'L'), (1, 'R')): b.on('Wheel' + tag, (s * .34, .02, .22)); wheel(b, (s * .34, .02, .22), .22, .2, s)

def ray(b):
    k = len(b.bm.verts); b.lathe('cream', [(0, -.06), (.97, -.05), (1, 0), (.96, .2), (.84, .46), (.62, .74), (.34, .93), (0, 1)], 40, cap=False); moved(b, k, T((0, .02, .4)) @ Matrix.Diagonal((.43, .56, .215, 1)))
    k = len(b.bm.verts); b.lathe('teal', [(0, -1), (.4, -.93), (.72, -.7), (.92, -.36), (1, 0), (0, 0)], 36, cap=False); moved(b, k, T((0, .02, .395)) @ Matrix.Diagonal((.42, .55, .15, 1))); k = len(b.bm.verts); b.lathe('navy', [(.94, -.03), (1.03, -.025), (1.03, .025), (.94, .03), (.94, -.03)], 40, cap=False); moved(b, k, T((0, .02, .395)) @ Matrix.Diagonal((.43, .56, 1, 1)))
    top = lambda x, y, d=0: (x, y, .4 + (.215 + d) * math.sqrt(max(.02, 1 - (x / .43) ** 2 - ((y - .02) / .56) ** 2)))
    sheet(b, 'team', lambda u, v: top(-.09 + .18 * v, -.24 + .7 * u, .012), 14, 3, .024); 
    for s in (-1, 1):
        for i in range(3): sheet(b, 'navy', lambda u, v, s=s, i=i: top(s * (.17 + .13 * u), .1 + i * .1 - .03 * u + .045 * v, .01), 4, 1, .02)
        q = top(s * .23, -.1); k = len(b.bm.verts); b.lathe('sun', [(0, -.03), (.062, -.03), (.062, .014), (.05, .024), (0, .024)], 16, cap=False); moved(b, k, T(q) @ R(s * 24, 'Y'))
        tube(b, 'sun', [(s * .2, -.44, .41), (s * .235, -.545, .4), (s * .2, -.615, .375)], .062, 11, taper=lambda t: 1 - .55 * t)
    k = len(b.bm.verts); b.ringblock('navy', .3, .43, .395, .515, -90 - 40, -90 + 40, 14, .02); b.ringblock('void', .3, .442, .41, .5, -90 - 35, -90 + 35, 12, .012); moved(b, k, T((0, -.09, 0)))
    glare(b, .442, 15.5, .45, -.09, .33)
    tube(b, 'navy', [(0, .46, .42), (0, .52, .455), (0, .555, .51)], .045, 10, taper=lambda t: 1 - .4 * t); b.prism('sun', [(-.012, 0), (.012, 0), (.012, .15), (-.012, .1)], .11, T((0, .555, .495)) @ R(-24, 'X'), .005)
    b.lathe('navy', [(0, .3), (.16, .3), (.15, .24), (.1, .2), (0, .2)], 22, (0, -.15, 0), cap=False); ball(b, 'cream', (0, -.15, .16), (.26, .26, .22), 20, 12); b.lathe('navy', [(0, .035), (.085, .035), (.1, .06), (.1, .1), (0, .1)], 20, (0, -.15, 0), cap=False); b.lathe('neon', [(0, .02), (.045, .024), (.07, .042), (0, .05)], 18, (0, -.15, 0), cap=False)
    for i in range(3): a = i * 120 + 90; tube(b, 'sun', [(.12 * math.cos(math.radians(a)), -.15 + .12 * math.sin(math.radians(a)), .13), (.175 * math.cos(math.radians(a)), -.15 + .175 * math.sin(math.radians(a)), .075), (.12 * math.cos(math.radians(a)), -.15 + .12 * math.sin(math.radians(a)), .015)], .026, 8, taper=lambda t: 1 - .4 * t)
    for s, tag in ((-1, 'L'), (1, 'R')):
        b.on('Wing' + tag, (s * .4, 0, .4))
        def wing(d, u0=0, u1=1, v0=0, v1=1, s=s):
            def f(u, v):
                u = u0 + (u1 - u0) * u; v = v0 + (v1 - v0) * v; y0 = -.36 + .66 * u ** 1.35; y1 = .4 - .16 * math.sin(math.pi * min(1, u * 1.05)) + .02 * u; y1 = max(y0 + .02, y1 * (1 - u ** 6) + (y0 + .03) * u ** 6)
                return (s * (.36 + .74 * u), y0 + (y1 - y0) * v, .4 + .17 * u ** 1.8 + .055 * (1 - (2 * v - 1) ** 2) * (1 - u) + d)
            return f
        sheet(b, 'cream', wing(.012), 14, 7, .045); sheet(b, 'teal', wing(-.022), 14, 7, .03)
        sheet(b, 'team', wing(.034, .34, .52, .06, .93), 3, 6, .016); sheet(b, 'team', wing(.034, .6, .7, .08, .9), 2, 5, .016)
        edge = wing(0); tube(b, 'sun', [edge(i / 12, 0) for i in range(13)], .036, 9, taper=lambda t: 1 - .45 * t); ball(b, 'navy', (s * .4, 0, .4), (.2, .3, .16), 14, 9)

def puffer(b):
    b_ = lambda w, r: rounded(w, w, r, 5)
    stack(b, 'rubber', [(b_(1.3, .24), 0), (b_(1.36, .25), .03), (b_(1.36, .25), .09), (b_(1.3, .24), .12)]); stack(b, 'cream', [(b_(1.27, .24), .1), (b_(1.27, .24), .3), (b_(1.2, .24), .4), (b_(1.04, .24), .47)])
    stack(b, 'team', [(b_(1.25, .24), .17), (b_(1.295, .245), .175), (b_(1.295, .245), .255), (b_(1.25, .24), .26)])
    for i in range(4):
        q = polar(.735, i * 90 + 45); b.box('teal', (q[0] * .985, q[1] * .985, .235), (.2, .36, .27), .07, (0, 0, i * 90 + 45), 3); b.lathe('sun', [(0, .36), (.06, .36), (.06, .385), (.045, .4), (0, .4)], 14, (q[0] * .955, q[1] * .955, 0), cap=False)
        m = R(i * 90, 'Z'); k = len(b.bm.verts); b.box('navy', (0, -.63, .345), (.44, .08, .07), .02, (-28, 0, 0)); [chevron(b, 'sun', (0, 0), .03, .025, .03, T((-.1 + j * .1, -.652, .215)) @ R(90, 'Y') @ T((0, 0, .02))) for j in range(3)]; moved(b, k, m)
    b.lathe('navy', [(0, .44), (.5, .44), (.52, .48), (.5, .55), (0, .55)], 40, cap=False)
    b.on('Turret', (0, 0, .58))
    b.lathe('sun', [(0, .54), (.44, .54), (.46, .57), (.44, .62), (0, .62)], 40, cap=False); c = Vector((0, .04, 1.03))
    k = len(b.bm.verts); b.lathe('cream', [(math.cos(math.radians(e)), math.sin(math.radians(e))) for e in range(-20, 90, 10)] + [(0, 1)], 44, cap=False); b.lathe('teal', [(0, -.9)] + [(math.cos(math.radians(e)), math.sin(math.radians(e))) for e in range(-64, -11, 8)] + [(.9, -.1)], 44, cap=False); ring(b, 'navy', .985, .028, (0, 0, -.2), 'Z', 44, 8); moved(b, k, T(c) @ Matrix.Scale(.485, 4))
    k = len(b.bm.verts); b.ringblock('navy', .36, .495, 1.1, 1.29, -90 - 46, -90 + 46, 16, .03); b.ringblock('void', .36, .512, 1.125, 1.265, -90 - 41, -90 + 41, 14, .02); moved(b, k, T((0, .04, 0)))
    glare(b, .512, 18.8, 1.185, .04, .5)
    for s in (-1, 1):
        ball(b, 'pink', (s * .33, -.31, .95), (.13, .09, .1), 12, 8)
        k = len(b.bm.verts)
        for j in range(4): a = -28 + j * 24; tube(b, 'teal' if j % 2 else 'sun', [(.42, .04, 1.0), (.42 + .24 * math.cos(math.radians(a)), .1, 1.0 + .24 * math.sin(math.radians(a)))], .058, 9, taper=lambda t: .75 + .4 * t)
        moved(b, k, Matrix.Diagonal((s, 1, 1, 1)))
    b.lathe('cream', [(0, .3), (.21, .3), (.2, .56), (0, .56)], 28, (0, 0, .88), 'Y', cap=False); b.lathe('navy', [(.17, .5), (.225, .51), (.225, .56), (.17, .57)], 28, (0, 0, .88), 'Y', cap=False)
    b.lathe('orange', [(.13, .56), (.21, .56), (.25, .62), (.255, .69), (.22, .74), (.165, .745), (.14, .71), (.13, .56)], 32, (0, 0, .88), 'Y', cap=False); b.lathe('void', [(0, .56), (.15, .56), (.15, .66), (0, .62)], 24, (0, 0, .88), 'Y', cap=False)
    n = 58
    for i in range(n):
        z = 1 - (i + .5) / n * 1.42; a = i * 137.508; r = math.sqrt(1 - z * z); d = Vector((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z))
        if d.y < -.38 and d.z < .72 or abs(d.x) > .8 and -.35 < d.z < .35 or -.3 < d.z < -.12: continue
        k = len(b.bm.verts); b.lathe('teal' if d.z > -.2 else 'sun', [(0, -.02), (.05, -.02), (.05, .008), (.04, .016), (0, .016)], 10, cap=False); moved(b, k, T(c + d * .48) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); spike(b, 'sun', c + d * .49, d, .034, .1, 8)

ALL = {'ARN_Tram_A': (tram, {}), 'ARN_Garden_A': (garden, {}), 'COL_Star_A': (star, {}), 'OBJ_Cell_A': (cell, {}), 'OBJ_Coffer_A': (coffer, {'Dock': (0, 0, .31)}),
       'OBJ_Exit_A': (exitpad, {'Signal': (0, 0, .48)}), 'OBJ_Relay_A': (relay, {'Signal': (0, 0, 2.2)}), 'MOD_Rail_A': (rail, {}), 'MOD_Pipe_A': (pipe, {}), 'MOD_Pylon_A': (pylon, {}),
       'MOD_Fascia_A': (fascia, {}), 'PRP_Barrel_A': (barrel, {}), 'PRP_Float_A': (buoy, {'Signal': (0, 0, 1.4)}), 'PRP_Net_A': (nets, {}), 'PRP_Toolbox_A': (toolbox, {}), 'SEA_Palm_A': (palm, {}),
       'KIT_Shield_A': (shield, {'Signal': (0, -.32, 0)}), 'KIT_Sonar_A': (sonar, {'Signal': (0, -.348, .05)}), 'KIT_Pulse_A': (pulse, {'Muzzle': (0, -.48, 0)}),
       'SEA_Beacon_A': (beacon, {'Signal': (0, 0, 10.65)}), 'SEA_Crane_A': (crane, {'Dock': (0, -3.2, 2.45)}), 'SEA_Ferry_A': (ferry, {'Dock': (0, 4, 2.05), 'Signal': (0, -4.85, 2.45)}), 'SEA_Wreck_A': (wreck, {}), 'SEA_Coral_A': (coral, {}),
       'BOS_Carillon_A': (carillon, {'Core': (0, -.68, 2.3), 'Muzzle': (0, -1.6, 1.05)}), 'ENM_Skater_A': (skater, {'Muzzle': (0, -.5, .45)}), 'ENM_Ray_A': (ray, {'Muzzle': (0, -.15, .03)}), 'ENM_Puffer_A': (puffer, {'Muzzle': (0, -.74, .88)})}
FIT = {'SEA_Ferry_A': (.965, 1.01, 1), 'SEA_Coral_A': (.91, 1.01, .995), 'SEA_Crane_A': (.98, .985, 1), 'SEA_Wreck_A': (1.03, 1, 1), 'SEA_Palm_A': (1.045, 1.07, 1.02), 'OBJ_Cell_A': (.91, .91, .9), 'OBJ_Coffer_A': (.9, .868, .97),
       'KIT_Pulse_A': (.958, .96, .958), 'KIT_Shield_A': (.965, .94, 1.06), 'KIT_Sonar_A': (1, .93, 1), 'ARN_Garden_A': (.97, .94, 1), 'COL_Star_A': (.97, 1, 1), 'MOD_Pipe_A': (.991, .965, .965), 'PRP_Net_A': (.985, 1, 1)}
FIXED = {'OBJ_Coffer_A': (0, .4, .622), 'ARN_Garden_A': (0, -2.8, 0), 'KIT_Pulse_A': (0, -.625, 0), 'KIT_Shield_A': (0, -.467, 0), 'KIT_Sonar_A': (0, -.43, 0)}
FOOT = {'PRP_Net_A': -.03, 'SEA_Palm_A': -.035, 'SEA_Coral_A': -.035, 'SEA_Wreck_A': -.72}
def outward(bm):
    """recalc_face_normals leaves a few closed shells inside out."""
    left = set(bm.faces)
    while left:
        group = [left.pop()]
        for f in group:
            for e in f.edges:
                for g in e.link_faces:
                    if g in left: left.remove(g); group.append(g)
        if all(e.is_manifold for f in group for e in f.edges):
            o = group[0].verts[0].co; vol = 0
            for f in group:
                v = [x.co - o for x in f.verts]
                for i in range(1, len(v) - 1): vol += v[0].dot(v[i].cross(v[i + 1]))
            if vol < 0: bmesh.ops.reverse_faces(bm, faces=group)
def foot(b, z):
    """Cut off what reaches below z and close each piece again."""
    cut = bmesh.ops.bisect_plane(b.bm, geom=b.bm.verts[:] + b.bm.edges[:] + b.bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, -1), clear_outer=True)['geom_cut']
    rim = {e for e in cut if isinstance(e, bmesh.types.BMEdge) and e.is_boundary}
    while rim:
        f = next(iter(rim)).link_faces[0]; paint, part = f.material_index, f[b.part]; piece = [f]; seen = {f}
        for f in piece:
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); piece.append(g)
        own = [e for e in rim if e.link_faces[0] in seen]; rim -= set(own)
        for f in bmesh.ops.triangle_fill(b.bm, edges=own, normal=(0, 0, -1))['geom']:
            if isinstance(f, bmesh.types.BMFace): f.material_index = paint; f[b.part] = part; f.smooth = True
def fit(b, key):
    k = Vector(FIT.get(key, (1, 1, 1))); at = Vector(FIXED.get(key, (0, 0, 0)))
    for v in b.bm.verts: v.co = at + Vector((a * c for a, c in zip(v.co - at, k)))
    if key in FOOT: foot(b, FOOT[key])
    if key == 'OBJ_Coffer_A':
        low = min(v.co.z for v in b.bm.verts)
        for v in b.bm.verts: v.co.z -= low * max(0, 1 - v.co.z / .5)

if __name__ == '__main__':
    for key in sys.argv[sys.argv.index('--') + 1:]:
        make, sockets = ALL[key]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        b = Build(); make(b); fit(b, key); outward(b.bm)
        bmesh.ops.triangulate(b.bm, faces=[f for f in b.bm.faces if len(f.verts) > 4], ngon_method='EAR_CLIP'); finish(b, key, sockets)
