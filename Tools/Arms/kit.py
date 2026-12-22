"""Shape kit for the hand tools. Everything is authored in the grip frame of the game, in millimetres:
x right, y up, z towards the muzzle, origin in the middle of the closed right hand."""
import bpy, bmesh, sys
import numpy as np
from math import pi, sin, cos, tau, radians, sqrt, atan2
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[2]
qa = root / 'QA/Arms'
cast = root / 'Assets/Resources/Cast'

# kind: 0 enamel, 1 team dye, 2 ink chamber along z, 3 ink chamber along y, 4 glows when hot, 5 metal
SW = {
    'navy': ((26, 30, 58), .55, 0), 'ink': ((14, 16, 32), .3, 0), 'slate': ((62, 68, 104), .5, 0),
    'rubber': ((38, 39, 62), .10, 0), 'ivory': ((250, 246, 226), .62, 0), 'fog': ((206, 214, 222), .5, 0),
    'lime': ((208, 255, 48), .62, 0), 'lemon': ((255, 222, 36), .7, 0), 'amber': ((255, 168, 28), .66, 0),
    'cherry': ((238, 52, 78), .66, 0), 'mint': ((94, 232, 206), .6, 0), 'sky': ((92, 190, 255), .6, 0),
    'plum': ((104, 62, 168), .6, 0), 'pink': ((255, 138, 176), .6, 0), 'leaf': ((88, 204, 74), .62, 0),
    'wood': ((226, 160, 92), .35, 0), 'cream': ((255, 233, 190), .45, 0),
    'steel': ((188, 200, 216), .9, 5), 'brass': ((255, 196, 74), .9, 5), 'iron': ((96, 104, 136), .8, 5),
    'dye': ((255, 255, 255), .72, 1), 'dyesoft': ((255, 255, 255), .16, 1), 'dyedeep': ((176, 170, 196), .6, 1),
    'eye': ((20, 18, 44), .95, 0), 'white': ((255, 255, 255), .2, 0), 'blush': ((255, 138, 150), .25, 0), 'mouth': ((150, 34, 62), .5, 0), 'belly': ((255, 246, 224), .42, 0),
    'print': ((255, 255, 255), .6, 0), 'dyepale': ((255, 255, 255), .5, 6), 'hot': ((70, 74, 108), .55, 4), 'vial': ((255, 255, 255), 0, 2), 'flask': ((255, 255, 255), 0, 3),
}
NAMES = list(SW)
PLAIN = (.5, .06)
LABEL = {'a': (0, .125, .5, .375), 'b': (.5, .125, 1, .375)}
WRAP = (0, .375, 1, 1)


def out(p):
    p = np.asarray(p, float).reshape(-1, 3)
    return np.column_stack([-p[:, 0], -p[:, 2], p[:, 1]]) * .001


def back(p):
    p = np.asarray(p, float).reshape(-1, 3) * 1000
    return np.column_stack([-p[:, 0], p[:, 2], -p[:, 1]])


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def frame(axis):
    w = unit(axis)
    u = np.array([1., 0, 0]) if abs(w[0]) < .9 else np.array([0, 0, 1.])
    v = unit(np.cross(w, u)); u = np.cross(v, w)
    return u, v, w


class Part:
    def __init__(s, name, origin=(0, 0, 0)):
        s.name, s.origin, s.v, s.f, s.sw, s.uv, s.n = name, np.array(origin, float), [], [], [], [], 0

    def solid(s, v, f, sw, bevel=0, seg=2, angle=32, uv=None, warp=None):
        """Closed polygon mesh. sw is one swatch, or one per face. uv maps (positions, face centre) to texture space."""
        me = bpy.data.meshes.new('t'); me.from_pydata([tuple(p) for p in np.asarray(v, float)], [], [tuple(int(i) for i in q) for q in f]); me.update()
        if callable(sw): sw = [sw(np.mean([v[i] for i in q], 0)) for q in f]
        names = [sw] * len(f) if isinstance(sw, str) else list(sw)
        for n in dict.fromkeys(names): me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
        order = list(dict.fromkeys(names)); me.polygons.foreach_set('material_index', [order.index(n) for n in names])
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(ob)
        if bevel and bevel <= 5: seg = 1
        if bevel:
            m = ob.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = radians(angle); m.use_clamp_overlap = True; m.miter_outer = 'MITER_ARC'; m.profile = .5
        e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); g = e.to_mesh()
        bm = bmesh.new(); bm.from_mesh(g); e.to_mesh_clear()
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.02)
        big = [q for q in bm.faces if len(q.verts) > 4]
        if big: bmesh.ops.triangulate(bm, faces=big, quad_method='BEAUTY', ngon_method='EAR_CLIP')
        bm.verts.index_update()
        p = np.array([x.co for x in bm.verts])
        if warp is not None: p = np.array([warp(*x) for x in p])
        base = sum(len(x) for x in s.v)
        for q in bm.faces:
            i = [x.index for x in q.verts]; s.f.append([base + k for k in i]); s.sw.append(order[min(q.material_index, len(order) - 1)])
            s.uv.append([PLAIN] * len(i) if uv is None else uv(p[i], p[i].mean(0)))
        s.v.append(p); bm.free(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
        return s

    # ---- revolved shapes
    def lathe(s, at, axis, rings, sw, n=24, ratio=1, power=1, bevel=0, seg=2, angle=32, phase=0, uv=None, warp=None, up=None):
        """rings: (t, r) along the axis. sw may be a list, one per band between rings, or a single name."""
        u, v, w = frame(axis); at = np.array(at, float); n = trim(n, max(q[1] for q in rings))
        if up is not None: v = unit(np.array(up, float) - w * np.dot(up, w)); u = np.cross(v, w)
        P, F, C = [], [], []; q = lambda x: abs(x) ** power * (1 if x >= 0 else -1); loops = []
        band = [sw] * (len(rings) - 1) if isinstance(sw, str) or callable(sw) else list(sw); fine, wide = [rings[0]], []
        for a, b, c in zip(rings, rings[1:], band):                      # long bands get a loop near each end, so contact shade stays at the ends
            l = b[0] - a[0]; cut = [16 / abs(l), 1 - 16 / abs(l)] if abs(l) > 52 and min(a[1], b[1]) > 28 and warp is None else []
            for k in cut: fine.append((a[0] + l * k, a[1] + (b[1] - a[1]) * k)); wide.append(c)
            fine.append(b); wide.append(c)
        rings = fine
        for t, r, *_ in rings:
            if r < 1e-6: loops.append([len(P)] * n); P.append(at + w * t); continue
            loops.append(list(range(len(P), len(P) + n)))
            for k in range(n):
                a = tau * (k + phase) / n; P.append(at + w * t + u * r * q(sin(a)) + v * r * ratio * q(cos(a)))
        band = wide
        if loops[0][0] != loops[0][-1]: F.append(loops[0][::-1]); C.append(band[0])
        if loops[-1][0] != loops[-1][-1]: F.append(loops[-1]); C.append(band[-1])
        for j in range(1, len(loops)):
            a, b = loops[j - 1], loops[j]
            for k in range(n):
                m = (k + 1) % n; q4 = list(dict.fromkeys([a[k], a[m], b[m], b[k]]))
                if len(q4) > 2: F.append(q4); C.append(band[j - 1])
        return s.solid(P, F, sw if callable(sw) else C, bevel, seg, angle, uv, warp)

    def ring(s, at, axis, a, b, r, sw, bevel=3, n=24, inner=0, **k):
        """Collar from a to b. With an inner radius it is a tube."""
        rings = [(a, inner), (a, r), (b, r), (b, inner)] if inner else [(a, 0), (a, r), (b, r), (b, 0)]
        if inner: rings.append((a, inner))
        return s.lathe(at, axis, rings, sw, n, bevel=bevel, **k) if not inner else s.pipe(at, axis, rings, sw, n, bevel, **k)

    def pipe(s, at, axis, loop, sw, n=24, bevel=0, seg=2, angle=32, uv=None, ratio=1, power=1):
        """Closed cross-section (t, r) revolved around the axis, open in the middle."""
        n = trim(n, max(q[1] for q in loop)); u, v, w = frame(axis); at = np.array(at, float); pts = loop[:-1] if loop[0] == loop[-1] else loop; m = len(pts); P, F, C = [], [], []
        band = [sw] * m if isinstance(sw, str) else list(sw); q = lambda x: abs(x) ** power * (1 if x >= 0 else -1)
        for t, r in pts:
            for k in range(n): a = tau * k / n; P.append(at + w * t + u * r * q(sin(a)) + v * r * ratio * q(cos(a)))
        for j in range(m):
            i = (j + 1) % m
            for k in range(n): l = (k + 1) % n; F.append([j * n + k, j * n + l, i * n + l, i * n + k]); C.append(band[j])
        return s.solid(P, F, C, bevel, seg, angle, uv)

    def torus(s, at, axis, R, r, sw, n=32, m=10, flat=1):
        return s.pipe(at, axis, [(r * flat * sin(tau * j / m), R + r * cos(tau * j / m)) for j in range(m)], sw, n)

    def ball(s, at, r, sw, n=24, m=12, axis=(0, 1, 0), power=1, warp=None, uv=None):
        r = np.array([r, r, r] if np.isscalar(r) else r, float); at = np.array(at, float); u, v, w = frame(axis); P, F = [at + w * r * 1.0], []
        P = []; loops = []; q = lambda x: abs(x) ** power * (1 if x >= 0 else -1)
        for j in range(m + 1):
            a = pi * j / m
            if j in (0, m): loops.append([len(P)] * n); P.append(at + r * (w * (1 if j == 0 else -1))); continue
            loops.append(list(range(len(P), len(P) + n)))
            for k in range(n): b = tau * k / n; P.append(at + r * (w * q(cos(a)) + (u * q(sin(b)) + v * q(cos(b))) * q(sin(a))))
        for j in range(1, m + 1):
            a, b = loops[j - 1], loops[j]
            for k in range(n):
                l = (k + 1) % n; q4 = list(dict.fromkeys([a[k], a[l], b[l], b[k]]))
                if len(q4) > 2: F.append(q4)
        return s.solid(P, F, sw, warp=warp, uv=uv)

    def loft(s, sections, sw, n=28, bevel=0, seg=2, angle=32, uv=None, warp=None):
        """Rounded-box sections along z: (z, x, y, half width, half height, power)."""
        P, F, C = [], [], []; q = lambda x, e: abs(x) ** e * (1 if x >= 0 else -1)
        for z, x, y, a, b, e in sections:
            for k in range(n): t = tau * (k + .5) / n; P.append((x + a * q(sin(t), e), y + b * q(cos(t), e), z))
        m = len(sections); band = sw if callable(sw) or isinstance(sw, str) else list(sw); F = [list(range(n))[::-1]]; C = [band[0]] if isinstance(band, list) else band
        for j in range(1, m):
            for k in range(n): l = (k + 1) % n; F.append([(j - 1) * n + k, (j - 1) * n + l, j * n + l, j * n + k])
            if isinstance(band, list): C += [band[j - 1]] * n
        F.append([(m - 1) * n + k for k in range(n)])
        if isinstance(band, list): C.append(band[-1])
        return s.solid(P, F, C, bevel, seg, angle, uv, warp)

    # ---- extruded shapes
    def slab(s, outline, lo, hi, sw, bevel=6, seg=3, plane='x', corner=0, uv=None, warp=None, angle=32):
        """Outline given in (z, y) for plane x, (x, y) for plane z, (x, z) for plane y; extruded from lo to hi."""
        q = rounded(outline, corner) if corner else [tuple(p) for p in outline]; n = len(q)
        put = {'x': lambda a, b, t: (t, b, a), 'z': lambda a, b, t: (a, b, t), 'y': lambda a, b, t: (a, t, b)}[plane]
        P = [put(a, b, lo) for a, b in q] + [put(a, b, hi) for a, b in q]
        F = [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)]
        return s.solid(P, F, sw, bevel, seg, angle, uv, warp)

    def box(s, at, size, sw, bevel=5, seg=2, corner=0, **k):
        x, y, z = at; a, b, c = np.array(size, float) / 2
        return s.slab([(z - c, y - b), (z + c, y - b), (z + c, y + b), (z - c, y + b)], x - a, x + a, sw, bevel, seg, corner=corner, **k)

    def tube(s, points, r, sw, n=12, steps=6, flat=1, caps=True, closed=False, up=None, uv=None):
        """Sweep along a smooth curve. r is a radius or one radius per control point."""
        pts = np.array(points, float); rr = np.full(len(pts), r, float) if np.isscalar(r) else np.array(r, float)
        if steps > 1: pts, rr = spline(np.column_stack([pts, rr]), steps, closed)[:, :3], spline(np.column_stack([pts, rr]), steps, closed)[:, 3]
        m = len(pts); d = unit(np.roll(pts, -1, 0) - np.roll(pts, 1, 0)) if closed else unit(np.gradient(pts, axis=0))
        u = np.array(up, float) if up is not None else frame(d[0])[0]; P, F, loops = [], [], []
        def ringat(c, dirn, rad):
            nonlocal u
            u = unit(u - dirn * np.dot(u, dirn)); v = np.cross(dirn, u); i = len(P)
            for k in range(n): a = tau * k / n; P.append(c + u * rad * cos(a) + v * rad * flat * sin(a))
            return list(range(i, i + n))
        if caps and not closed:
            for t in (.0, .5): loops.append(ringat(pts[0] - d[0] * rr[0] * cos(t * pi / 2) * min(1, flat), d[0], max(rr[0] * sin(t * pi / 2), rr[0] * .3)))
        for i in range(m): loops.append(ringat(pts[i], d[i], rr[i]))
        if caps and not closed:
            for t in (.5, .0): loops.append(ringat(pts[-1] + d[-1] * rr[-1] * cos(t * pi / 2) * min(1, flat), d[-1], max(rr[-1] * sin(t * pi / 2), rr[-1] * .3)))
        for j in range(1, len(loops)): F += [[loops[j - 1][k], loops[j - 1][(k + 1) % n], loops[j][(k + 1) % n], loops[j][k]] for k in range(n)]
        if closed: F += [[loops[-1][k], loops[-1][(k + 1) % n], loops[0][(k + 1) % n], loops[0][k]] for k in range(n)]
        else: F += [loops[0][::-1], loops[-1]]
        return s.solid(P, F, sw, uv=uv)

    # ---- things every tool has
    def handle(s, at=(0, 0, 0), h=126, r=25, rake=8, sw='rubber', cap='lime', n=18):
        """Moulded pistol grip around the y axis, wide enough for the closed hand."""
        x, y, z = at; k = np.tan(radians(rake)); lean = lambda a, b, c: (a, b, c - (y - b) * k)
        s.lathe(at, (0, 1, 0), [(-h * .52, r * .86), (-h * .46, r), (-h * .1, r * .93), (h * .28, r * .9), (h * .56, r * 1.12)], sw, n, 1.24, .86, bevel=3, warp=lean)
        for j in range(4): s.lathe((x, y - h * .36 + j * h * .17, z), (0, 1, 0), [(-4, r * .9), (-2.4, r * 1.045), (2.4, r * 1.045), (4, r * .9)], 'ink', n, 1.24, .86, warp=lean)
        s.lathe(at, (0, 1, 0), [(-h * .62, r * .96), (-h * .6, r * 1.14), (-h * .5, r * 1.14), (-h * .48, r * .96)], cap, n, 1.24, .86, bevel=2, warp=lean)

    def bolt(s, at, axis, r=8, h=5, sw='steel', n=6, base='navy'):
        s.lathe(at, axis, [(-1, r * 1.5), (h * .45, r * 1.5)], base, 16, bevel=1.4); s.lathe(at, axis, [(0, r), (h, r)], sw, n, bevel=1.3)

    def label(s, cell, x, y, z, w, h, side=1, sw='ivory', thick=2.2, corner=8, tilt=0):
        """Printed plate on the +x (side=1) or -x flank. The print always reads the right way round."""
        a, b, c, d = LABEL[cell]; t = radians(tilt)
        def uv(p, _):
            q = []
            for _, py, pz in p:
                dz, dy = pz - z, py - y; e, f = dz * cos(t) + dy * sin(t), dy * cos(t) - dz * sin(t)
                q.append((a + (c - a) * min(.985, max(.015, .5 + side * -e / w * -1)), b + (d - b) * min(.97, max(.03, .5 + f / h))))
            return q
        o = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; o = [(z + p * cos(t) - q * sin(t), y + p * sin(t) + q * cos(t)) for p, q in o]
        return s.slab(o, min(x, x + side * thick), max(x, x + side * thick), sw, .8, 1, corner=corner, uv=uv)


def trim(n, r):
    return n if n <= 8 or n >= 40 else min(n, 2 * int(5 + .2 * r))


def spline(p, steps, closed=False):
    p = np.asarray(p, float); n = len(p); q = []
    if n == 2 and not closed: return p
    for i in range(n if closed else n - 1):
        a, b, c, d = (p[(i + k) % n] if closed else p[min(max(i + k, 0), n - 1)] for k in (-1, 0, 1, 2))
        if not closed and i == 0: a = 2 * b - c
        if not closed and i == n - 2: d = 2 * c - b
        for j in range(steps): t = j / steps; q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: q.append(p[-1])
    return np.array(q)


def rounded(outline, corner, steps=4):
    """Replace every corner with an arc. A third value on a point overrides the radius."""
    pts = [np.array(p[:2], float) for p in outline]; rad = [p[2] if len(p) > 2 else corner for p in outline]; n = len(pts); q = []
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]; u, v = unit(a - b), unit(c - b); ang = np.arccos(np.clip(np.dot(u, v), -1, 1))
        d = min(rad[i] / max(np.tan(ang / 2), 1e-3), .49 * np.linalg.norm(a - b), .49 * np.linalg.norm(c - b)); r = d * np.tan(ang / 2)
        if r < .3 or ang > pi - .05: q.append(tuple(b)); continue
        m = b + unit(u + v) * r / sin(ang / 2); s, e = b + u * d - m, b + v * d - m; t0 = atan2(s[1], s[0]); dt = (atan2(e[1], e[0]) - t0 + pi) % tau - pi
        k = max(2, int(steps * abs(dt) / (pi / 2) + .5))
        q += [tuple(m + r * np.array([cos(t0 + dt * j / k), sin(t0 + dt * j / k)])) for j in range(k + 1)]
    return q


def around(at, axis, length, start=0, region=WRAP, up=None):
    """Unrolled mapping for a revolved surface: u runs around, v along the axis."""
    u, v, w = frame(axis); at = np.array(at, float); a, b, c, d = region
    if up is not None: v = unit(np.array(up, float) - w * np.dot(up, w)); u = np.cross(v, w)
    def uv(p, m):
        mid = atan2(np.dot(m - at, u), np.dot(m - at, v)); q = []
        for x in p:
            ang = atan2(np.dot(x - at, u), np.dot(x - at, v)); ang = mid + (ang - mid + pi) % tau - pi
            q.append((a + (c - a) * np.clip(ang / tau + .5, .004, .996), b + (d - b) * np.clip((np.dot(x - at, w) - start) / length, .01, .99)))
        return q
    return uv


class Tool:
    def __init__(s, name, pivot=(0, 0, 0), turn=False):
        s.name, s.pivot, s.turn, s.parts = name, np.array(pivot, float), turn, {}

    def part(s, name='Body', origin=(0, 0, 0)):
        if name not in s.parts: s.parts[name] = Part(name, origin)
        return s.parts[name]

    def vial(s, name, at, r, half, axis='z', sw=None, twin=0, n=24, rings=None, power=1):
        """Ink chamber. The shader reads radius, half length and pod offset from the texture coordinates."""
        p = s.part(name, at); a = (0, 0, 1) if axis == 'z' else (0, 1, 0); c = r * .62
        rings = rings or [(-half, r * .55), (-half + c * .16, r * .8), (-half + c * .5, r * .95), (-half + c, r), (half - c, r), (half - c * .5, r * .95), (half - c * .16, r * .8), (half, r * .55)]
        for x in ([-twin, twin] if twin else [0]): p.lathe((at[0] + x, at[1], at[2]), a, rings, 'vial' if axis == 'z' else 'flask', n, power=power)
        p.size = (r * .001, half * .001, twin * .001); return p


def ambient(p, n, tree, reach, count=44):
    i = np.arange(count) + .5; z = np.sqrt(1 - i / count); a = i * 2.399963; r = np.sqrt(1 - z * z); d = np.column_stack([r * np.cos(a), r * np.sin(a), z]); o = np.ones(len(p))
    for k in range(len(p)):
        u, v, w = frame(n[k]); q = d @ np.stack([u, v, w]); s = 0
        for x in q:
            h = tree.ray_cast(Vector(p[k] + n[k] * .0012), Vector(x), reach)
            if h[0] is not None: s += 1 - h[3] / reach
        o[k] = 1 - s / count
    return o


def finish(tool, export=True, reach=.07):
    """Join, shade and export. Vertex colour carries paint, occlusion and lit edges."""
    obs = []; every = []
    for p in tool.parts.values():
        if not p.f: continue
        v = np.concatenate(p.v); me = bpy.data.meshes.new(p.name)
        q = v - (p.origin if p.name != 'Body' else 0); q = q if p.name != 'Body' else v - tool.pivot
        if tool.turn: q = q * np.array([-1, 1, -1])
        me.from_pydata(out(q).tolist(), [], p.f); me.update()
        at = np.zeros(3) if p.name == 'Body' else p.origin - tool.pivot
        if tool.turn: at = at * np.array([-1, 1, -1])
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        want = [SW[x][2] for x in p.sw]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < .7
        for f in bm.faces: f.smooth = True
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(p.name, me); bpy.context.scene.collection.objects.link(ob); ob.location = out(at)[0]
        m = ob.modifiers.new('n', 'WEIGHTED_NORMAL'); m.keep_sharp = True; m.weight = 50
        obs.append((p, ob)); every.append((np.array([ob.location + x.co for x in me.vertices]), [list(f.vertices) for f in me.polygons]))
    base = 0; V, F = [], []
    for (p, ob), (v, f) in zip(obs, every):
        V.append(v); F += [[base + i for i in q] for q, w in zip(f, p.sw) if SW[w][2] not in (2, 3)]; base += len(v)
    tree = BVHTree.FromPolygons(np.concatenate(V).tolist(), F); tris = 0
    for (p, ob), (v, f) in zip(obs, every):
        me = ob.data; nrm = np.array([x.vector for x in me.vertex_normals]); ao = ambient(v, nrm, tree, reach)
        near = [[] for _ in v]
        for e in me.edges: a, b = e.vertices; near[a].append(b); near[b].append(a)
        bend = np.array([-np.mean([2 * np.dot(v[j] - v[i], nrm[i]) / max(np.dot(v[j] - v[i], v[j] - v[i]), 1e-9) for j in near[i]]) if near[i] else 0 for i in range(len(v))]) * .001
        lit = np.clip((bend - .07) / .22, 0, 1); dark = np.clip((-bend - .05) / .3, 0, 1); ao = np.where(ao < .2, .5, ao); shade = (.50 + .50 * ao) * (1 - .16 * dark)
        uv, two, col = [], [], []
        for q, sw, t, was in zip(f, p.sw, p.uv, p.f):
            t = [dict(zip(was, t))[i] for i in q]                     # turning a face round changes its corner order
            rgb, gloss, kind = SW[sw]; rgb = np.array(rgb) / 255
            for i, w in zip(q, t):
                if kind in (2, 3): uv.append((p.size[0], p.size[1])); two.append((kind, p.size[2])); col.append((ao[i],) * 3 + (1,)); continue
                c = rgb * shade[i]; c = c + (np.minimum(1, c * 1.25 + .16) - c) * lit[i] * .62; uv.append(w); two.append((kind, gloss)); col.append((*np.clip(c, 0, 1), 1))
        for name, data in (('Project', uv), ('Influence', two)): l = me.uv_layers.new(name=name); l.data.foreach_set('uv', np.array(data, 'f').ravel())
        c = me.color_attributes.new(name='Pigment', type='FLOAT_COLOR', domain='CORNER'); c.data.foreach_set('color', np.array(col, 'f').ravel()); me.color_attributes.active_color = c
        me.materials.clear(); me.calc_loop_triangles(); tris += len(me.loop_triangles)
    lo = np.concatenate([back(v) for v, _ in every]).min(0) + tool.pivot; hi = np.concatenate([back(v) for v, _ in every]).max(0) + tool.pivot
    print('TOOL', tool.name, 'triangles', tris, 'parts', [p.name for p, _ in obs], 'min', lo.round(), 'max', hi.round())
    if export:
        bpy.ops.object.select_all(action='DESELECT')
        for _, ob in obs: ob.select_set(True)
        bpy.context.view_layer.objects.active = obs[0][1]
        bpy.ops.export_scene.fbx(filepath=str(cast / (tool.name + '.fbx')), use_selection=True, axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True,
            bake_anim=False, add_leaf_bones=False, colors_type='LINEAR', prioritize_active_color=True, mesh_smooth_type='FACE', use_mesh_modifiers=True)
    return [ob for _, ob in obs]


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version = 0


def preview(name, obs, turn=False, team=(1., .40, .10), size=(620, 460), front=False):
    """Flat studio sheet: outer flank, front quarter, the player's own view, inner flank."""
    sc = bpy.context.scene; img = bpy.data.images.load(str(cast / (name + '.png')), check_existing=True) if (cast / (name + '.png')).exists() and not front else None
    if img: w, h = img.size; px = np.array(img.pixels[:]).reshape(h, w, 4)
    for ob in obs:
        me = ob.data; col = np.empty(4 * len(me.loops), 'f'); a = me.color_attributes['Pigment']; a.data.foreach_get('color', col); col = col.reshape(-1, 4)
        k = np.empty(2 * len(me.loops), 'f'); me.uv_layers['Influence'].data.foreach_get('uv', k); k = k.reshape(-1, 2)[:, 0]; u = np.empty(2 * len(me.loops), 'f'); me.uv_layers['Project'].data.foreach_get('uv', u); u = u.reshape(-1, 2)
        t = np.array(team); c = col.copy(); dye = np.isin(k.round(), (1,)); c[dye, :3] *= t; pale = k.round() == 6; c[pale, :3] *= .55 * t + .45; hot = k.round() == 4; c[hot, :3] = c[hot, :3] * .6 + t * .3
        glass = np.isin(k.round(), (2, 3)); c[glass, :3] = t * .75 + .22
        if img:
            s = ~glass; c[s, :3] *= px[np.clip((u[s, 1] * h).astype(int), 0, h - 1), np.clip((u[s, 0] * w).astype(int), 0, w - 1), :3]
        b = me.color_attributes.new(name='Look', type='FLOAT_COLOR', domain='CORNER'); b.data.foreach_set('color', (np.where(c <= .04045, c / 12.92, ((np.clip(c, 0, 1) + .055) / 1.055) ** 2.4)).astype('f').ravel()); me.color_attributes.active_color = b
        ob.show_wire = False
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'VERTEX'; sh.show_cavity = False; sh.show_specular_highlight = True; sh.show_shadows = False
    sc.display.render_aa = '8'; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.film_transparent = False; sc.view_settings.view_transform = 'Standard'
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.color = (.10, .17, .26); sh.background_type = 'WORLD'
    box = np.concatenate([np.array([ob.matrix_world @ x.co for x in ob.data.vertices]) for ob in obs]); mid = (box.min(0) + box.max(0)) / 2; span = np.linalg.norm(box.max(0) - box.min(0))
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = span * 1.22; files = []
    f = -1 if turn else 1
    for j, d in enumerate([(0, -1, .1), (-.75, -.75, .3), (-.42, .9, .42), (1, .12, .1)] if front else [(-1, 0, .12), (-.75, -.75, .45), (-.42, .9, .42), (1, .12, .1)]):
        d = Vector((d[0] * f, d[1] * f, d[2])).normalized(); cam.location = Vector(mid) + d * 3; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sc.render.filepath = str(qa / f'pre-{name}-{j}.png'); files.append(sc.render.filepath); bpy.ops.render.render(write_still=True)
    return files
