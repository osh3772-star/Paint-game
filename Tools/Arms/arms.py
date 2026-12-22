"""Eleven hand tools and five throwables for JellyDrift. run.ps1 arms.py [--dry] [names]
Shapes come only from this file. Grip, pivot and support points are the ones CrewPilot and ArmMotion use."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def guard(p, z0=30, z1=92, y=-34, top=46, r=7, sw='navy'):
    p.tube([(0, top, z0 - 6), (0, y + 14, z0 + 4), (0, y, z0 + 24), (0, y + 4, z1 - 16), (0, top, z1)], r, sw, 10, 5)


def trigger(p, z=44, y=22, sw='lime'):
    p.slab([(z - 8, y + 26), (z + 10, y + 26), (z + 8, y - 4), (z + 16, y - 24), (z + 4, y - 26), (z - 6, y - 4)], -7, 7, sw, 3, 2, corner=4)


def inkgun():
    """Twin tank pressure pump: yellow shell, two clear pods, a sliding front sleeve."""
    t = Tool('InkGun', (0, 52, 170)); b = t.part(); c = (0, 117, 0)
    b.loft([(-66, 0, 117, 40, 38, .7), (-52, 0, 117, 54, 50, .7), (-20, 0, 117, 62, 58, .62), (110, 0, 117, 64, 60, .6), (200, 0, 117, 62, 58, .7), (246, 0, 117, 56, 54, .85)], ['navy', 'navy', 'lemon', 'lemon', 'navy'], 28, bevel=3)
    b.ring(c, Z, -72, -58, 50, 'ivory', 4); b.ring(c, Z, -90, -70, 27, 'lime', 5, 18); b.ring(c, Z, -96, -86, 14, 'navy', 3, 14)
    for s in (-1, 1):
        q = (s * 93, 143, 0)
        b.lathe(q, Z, [(-92, 0), (-92, 30), (-80, 44), (-46, 55), (-34, 56), (-34, 0)], 'lemon', 28, bevel=4)
        b.lathe(q, Z, [(130, 0), (130, 56), (150, 55), (180, 44), (200, 26), (200, 0)], 'lemon', 28, bevel=4)
        for a, e, r, sw in [(-46, -26, 59, 'navy'), (-39, -33, 60.5, 'ivory'), (118, 142, 59, 'navy'), (127, 133, 60.5, 'ivory'), (-104, -88, 33, 'navy'), (-112, -100, 23, 'lime'), (196, 212, 20, 'navy')]: b.ring(q, Z, a, e, r, sw, min(5, (e - a) * .3), 28)
        for z in (-36, 130): b.bolt((s * 151, 143, z), (s, 0, 0), 9, 6, 'steel')
        b.tube([(s * 60, 176, 150), (s * 58, 206, 178), (s * 30, 206, 196), (s * 20, 172, 210)], 7, 'rubber', 8, 5)
    b.ring((0, 114, 37), X, -94, 94, 27, 'navy', 6, 16, ratio=.9, power=.7); b.ring((0, 114, 118), X, -94, 94, 20, 'navy', 5, 16, ratio=.9, power=.7)
    b.lathe((0, 192, 0), Z, [(-20, 0), (-20, 26), (-6, 32), (120, 32), (136, 22), (136, 0)], 'dye', 22, bevel=4)
    for a, e, r, sw in [(-10, 10, 37, 'navy'), (98, 118, 37, 'navy'), (-30, -18, 15, 'steel'), (40, 46, 34, 'ivory'), (56, 62, 34, 'ivory')]: b.ring((0, 192, 0), Z, a, e, r, sw, 3, 22)
    b.box((0, 170, 54), (46, 26, 130), 'navy', 6)
    b.handle((0, 0, 0), 132, 26, 6, cap='dye'); b.handle((0, -3, 192), 128, 26, -3, cap='ivory')
    b.box((0, 62, 100), (50, 34, 250), 'navy', 9, 3, corner=8); guard(b, 22, 102); trigger(b)
    p = t.part('Pump', (0, 117, 246)); jac = around((0, 117, 0), Z, 124, 266, up=Y)
    p.lathe(c, Z, [(242, 0), (242, 66), (262, 66), (262, 0)], 'navy', 28, bevel=4)
    p.lathe(c, Z, [(262, 0), (262, 74), (394, 74), (394, 0)], 'print', 32, bevel=5, uv=jac)
    p.ring(c, Z, 254, 270, 78, 'navy', 4, 32); p.ring(c, Z, 386, 408, 78, 'navy', 5, 32); p.ring(c, Z, 394, 400, 80, 'lime', 2, 32)
    p.lathe(c, Z, [(400, 0), (400, 68), (500, 54), (500, 0)], 'slate', 28, bevel=4)
    for z, r in [(418, 72), (442, 69), (466, 65), (490, 61)]: p.ring(c, Z, z, z + 13, r, 'navy', 4, 28)
    p.pipe(c, Z, [(498, 36), (498, 56), (556, 58), (556, 36)], 'dye', 28, 4); p.pipe(c, Z, [(508, 40), (508, 62), (520, 62), (520, 40)], 'ivory', 28, 3)
    p.pipe(c, Z, [(550, 34), (550, 62), (588, 56), (590, 40), (560, 34)], 'hot', 28, 3); p.lathe(c, Z, [(498, 0), (498, 37), (540, 37), (540, 0)], 'ink', 20)
    t.vial('Vial', (0, 143, 48), 51, 88, twin=93, rings=[(-86, 51), (86, 51)], n=28)
    return t


def foghorn():
    """Coral Pop, second look: a hand foghorn that coughs ink. Bellows in the middle, flared bell in front."""
    t = Tool('shooter', (0, 78, 212)); b = t.part(); q = (0, 122, 0)
    b.slab([(-74, 66), (-86, 120), (-52, 164), (60, 172), (232, 172), (258, 150), (258, 92), (226, 62), (90, 46), (-20, 44)], -50, 50, 'ivory', 15, 4, corner=26)
    b.slab([(-46, 86), (-52, 122), (-30, 140), (214, 140), (232, 124), (214, 90), (60, 74)], -57, 57, 'navy', 6, 3, corner=14)
    for s in (-1, 1): b.label('a', s * 57, 107, 60, 128, 46, s); b.bolt((s * 57, 108, 178), (s, 0, 0), 12, 8, 'lime'); b.bolt((s * 57, 108, -22), (s, 0, 0), 8, 6)
    b.box((0, 182, 40), (58, 34, 178), 'navy', 8, 3, corner=12)
    for z in (-34, 98): b.torus((0, 222, z), Z, 54, 8, 'navy', 30, 10, 1.5); b.box((0, 280, z), (26, 12, 22), 'lime', 3)
    b.lathe((0, 222, 0), Z, [(120, 0), (120, 50), (134, 50), (150, 32), (150, 0)], 'dye', 26, bevel=4); b.ring((0, 222, 0), Z, 146, 162, 17, 'navy', 3, 14)
    b.handle((0, 0, 0), 132, 26, 9, cap='dye'); guard(b, 24, 96); trigger(b)
    b.lathe((-8, -4, 0), Z, [(120, 0), (120, 24), (128, 28), (280, 26), (292, 20), (292, 0)], 'rubber', 20, bevel=4)
    for z in range(142, 280, 22): b.ring((-8, -4, 0), Z, z, z + 10, 29.5, 'ink', 3, 20)
    b.slab([(130, 14), (286, 14), (262, 60), (150, 60)], -20, 16, 'navy', 6, 2, corner=8); b.ring((-8, -4, 0), Z, 286, 298, 22, 'lime', 4, 18)
    w = t.part('Bellows', (0, 122, 256)); ring = []
    for k in range(5): z = 256 + k * 21; ring += [(z, 50), (z + 10.5, 72)]
    w.lathe(q, Z, [(256, 0)] + ring + [(361, 50), (361, 0)], ['rubber' if k % 2 == 0 else 'slate' for k in range(len(ring) + 2)], 28, bevel=3)
    p = t.part('Pump', (0, 122, 361)); fl = lambda x, y, z: (x, y, z) if z < 560 else (lambda a, k: (x * k, 122 + (y - 122) * k, z + 7 * (z - 560) / 60 * cos(8 * a)))(atan2(x, y - 122), 1 + .05 * (z - 560) / 60 * cos(8 * atan2(x, y - 122)))
    p.ring(q, Z, 356, 384, 66, 'navy', 6, 28); p.ring(q, Z, 366, 374, 69, 'lime', 2.4, 28)
    out_ = [(380, 50), (440, 53), (500, 64), (552, 84), (590, 112), (612, 134)]; in_ = [(616, 124), (594, 98), (556, 70), (500, 50), (440, 40), (420, 38)]
    p.solid(*_bell(q, out_ + [(622, 135)] + in_, 48), bevel=2.5, warp=fl)
    p.lathe(q, Z, [(380, 0), (380, 42), (432, 42), (432, 0)], 'ink', 20); p.ring(q, Z, 436, 450, 58, 'ivory', 4, 28); p.pipe(q, Z, [(488, 58), (488, 70), (500, 72), (500, 58)], 'hot', 32, 3)
    t.vial('Vial', (0, 222, 38), 47, 98, n=28)
    return t


def _bell(at, loop, n):
    P, F, C = [], [], []; m = len(loop); sw = ['dye'] * 5 + ['ivory'] * 2 + ['dyedeep'] * 5 + ['ink']
    for z, r in loop:
        for k in range(n): a = tau * k / n; P.append((at[0] + r * sin(a), at[1] + r * cos(a), z))
    for j in range(m):
        i = (j + 1) % m
        for k in range(n): l = (k + 1) % n; F.append([j * n + k, j * n + l, i * n + l, i * n + k]); C.append(sw[min(j, len(sw) - 1)])
    return P, F, C


def shaft(p, a, b, r=19, sw='ivory'):
    p.lathe((0, 0, 0), Z, [(a, 0), (a, r), (b, r), (b, 0)], sw, 20, bevel=3)
    for c, d in [(-70, 66), (86, 212)]:
        p.lathe((0, 0, 0), Z, [(c, 0), (c, r + 3), (c + 10, r + 6.5), (d - 10, r + 6.5), (d, r + 3), (d, 0)], 'rubber', 20, bevel=3)
        for k in range(6): z = c + 18 + k * (d - c - 44) / 5; p.ring((0, 0, 0), Z, z, z + 9, r + 8.2, 'ink', 2.6, 20)
    p.ring((0, 0, 0), Z, 68, 84, r + 7, 'dye', 4, 20)


def jar(t, p, z, half, r, cap='dye', name='Vial'):
    p.lathe((0, 0, 0), Z, [(z - half - 34, 0), (z - half - 34, r * .5), (z - half - 14, r * .92), (z - half + 8, r + 5), (z - half + 8, 0)], cap, 26, bevel=5)
    p.ring((0, 0, 0), Z, z - half - 6, z - half + 12, r + 9, 'navy', 5, 26); p.ring((0, 0, 0), Z, z - half + 1, z - half + 6, r + 10.5, 'lime', 1.8, 26)
    p.lathe((0, 0, 0), Z, [(z + half - 8, 0), (z + half - 8, r + 5), (z + half + 14, r * .92), (z + half + 40, r * .5), (z + half + 40, 0)], 'ivory', 26, bevel=5)
    p.ring((0, 0, 0), Z, z + half - 12, z + half + 6, r + 9, 'navy', 5, 26)
    for k in range(3): a = tau * k / 3 + .5; p.tube([((r + 5) * sin(a), (r + 5) * cos(a), z - half), ((r + 5) * sin(a), (r + 5) * cos(a), z + half)], 5, 'navy', 8, 1)
    t.vial(name, (0, 0, z), r, half, rings=[(-half, r), (half, r)], n=26)


def roller():
    """Picnic Wheel: a wide drum in a gingham cover, fed from a thermos on the handle."""
    t = Tool('roller', (54, 0, 440)); b = t.part(); R = 165; H = 418; a = (0, -35, 908)
    shaft(b, -140, 330); b.torus((0, 0, -164), X, 22, 7, 'lime', 24, 8); b.ring((0, 0, 0), Z, -150, -134, 24, 'navy', 4, 20)
    jar(t, b, 390, 84, 60)
    b.lathe((0, 0, 0), Z, [(500, 0), (500, 30), (620, 24), (620, 0)], 'navy', 20, bevel=4); b.ring((0, 0, 0), Z, 540, 556, 34, 'dye', 4, 20)
    b.loft([(596, 0, 0, 30, 26, .7), (640, 0, -2, 84, 30, .6), (690, 0, -4, 92, 28, .6), (706, 0, -5, 74, 20, .7)], 'ivory', 24, bevel=5); b.box((0, 25, 652), (92, 10, 40), 'navy', 4, corner=8)
    for s in (-1, 1):
        b.tube([(0, -3, 672), (s * 150, -4, 672), (s * 330, -6, 680), (s * 432, -12, 716), (s * 462, -24, 800), (s * 462, -35, 908)], 15, 'steel', 12, 6)
        b.ring(a, X, *sorted((s * 436, s * 480)), 40, 'navy', 7, 20); b.ring(a, X, *sorted((s * 474, s * 488)), 26, 'lime', 4, 18); b.bolt((s * 486, -35, 908), (s, 0, 0), 11, 7)
        b.ring((s * 210, -5, 674), X, -22, 22, 22, 'dye', 4, 16)
    arc = [(908 + r * cos(radians(d)), -35 + r * sin(radians(d))) for r, seq in ((178, range(92, 190, 8)), (190, range(188, 90, -8))) for d in seq]
    b.slab(arc, -150, 150, 'ivory', 4, 2); b.slab([(720, -6), (764, 60), (752, 66), (700, 6)], -26, 26, 'navy', 4, 2, corner=4)
    d = t.part('Drum', a); wrap = around(a, X, 2 * H, -H)
    d.lathe(a, X, [(-H, 0), (-H, R), (H, R), (H, 0)], 'dye', 48, bevel=10, seg=3, uv=wrap)
    for s in (-1, 1):
        d.pipe(a, X, [(s * (H - 30), R - 20), (s * (H - 30), R + 1.5), (s * (H - 6), R + 1.5), (s * (H + 4), R - 8), (s * (H + 4), R - 40), (s * (H - 6), R - 40)], 'ivory', 48, 3)
        d.ring(a, X, *sorted((s * (H - 8), s * (H + 8))), 70, 'navy', 5, 24)
        for k in range(6): g = tau * k / 6; d.ring((s * (H + 2), -35 + 98 * cos(g), 908 + 98 * sin(g)), X, -7, 7, 21, 'ivory', 4, 14)
    return t


def pen():
    """Prism Pen: a giant drafting pen. The clear prism holds the ink, the colour wheel turns while it charges."""
    t = Tool('charger', (20, 84, 290)); b = t.part(); c = (0, 142, 0)
    b.lathe(c, Z, [(-262, 0), (-262, 22), (-250, 33), (-40, 38), (-40, 0)], 'dye', 28, bevel=6, seg=3); b.ring(c, Z, -236, -224, 38, 'ivory', 4, 28); b.ring(c, Z, -276, -258, 20, 'lime', 6, 20)
    b.slab([(-210, 182), (-196, 196), (-20, 196), (-12, 176), (-30, 180), (-180, 184), (-196, 172), (-210, 170)], -10, 10, 'lime', 4, 2, corner=5)
    b.ring(c, Z, -44, -14, 47, 'navy', 7, 28); b.ring(c, Z, -34, -26, 49, 'ivory', 2, 28)
    b.slab([(-52, 58), (-58, 96), (-24, 112), (252, 112), (280, 92), (262, 62), (120, 46), (10, 44)], -29, 29, 'ivory', 11, 3, corner=16)
    b.slab([(-20, 66), (-26, 88), (170, 90), (180, 72), (60, 58)], -34, 34, 'navy', 5, 2, corner=9)
    for s in (-1, 1): b.label('a', s * 34, 77, 70, 100, 26, s, corner=6); b.bolt((s * 29, 86, 222), (s, 0, 0), 10, 7, 'lime')
    b.handle((0, 0, 0), 130, 24, 14, cap='dye'); guard(b, 24, 92, -30); trigger(b, 42, 20)
    b.loft([(106, -5, 20, 20, 18, .75), (120, -5, 20, 25, 23, .75), (262, -5, 22, 24, 22, .75), (278, -5, 24, 17, 15, .8)], 'rubber', 22, bevel=4)
    for z in range(136, 260, 20): b.loft([(z, -5, 20.5, 27, 25, .75), (z + 9, -5, 20.5, 27, 25, .75)], 'ink', 22, bevel=2)
    b.box((0, 46, 190), (30, 22, 120), 'navy', 5)
    b.ring(c, Z, 196, 226, 50, 'navy', 7, 28); b.ring(c, Z, 206, 214, 52, 'ivory', 2, 28)
    oct_ = dict(n=8, phase=.5, bevel=3, angle=20)
    b.lathe(c, Z, [(300, 0), (300, 45), (470, 41), (640, 31), (640, 0)], 'ivory', **oct_); b.lathe(c, Z, [(388, 0), (388, 46.5), (430, 45.5), (430, 0)], 'dye', **oct_); b.lathe(c, Z, [(440, 0), (440, 45), (450, 44.6), (450, 0)], 'navy', **oct_)
    b.lathe(c, Z, [(636, 0), (636, 34), (650, 36), (742, 28), (752, 22), (752, 0)], 'navy', 24, bevel=4)
    for k in range(5): z = 658 + k * 17; b.ring(c, Z, z, z + 8, 37.5 - 1.6 * k, 'slate', 2.4, 24)
    b.torus((0, 214, 70), Z, 21, 5, 'navy', 26, 8, 1.6); b.box((0, 192, 70), (12, 14, 20), 'navy', 3); b.ring((0, 214, 70), Z, -3, 3, 5, 'lime', 1.5, 12)
    w = t.part('Spin', (0, 142, 262)); w.ring(c, Z, 226, 300, 47, 'ivory', 4, 24); w.ring(c, Z, 236, 290, 54, 'navy', 6, 24)
    for k, s in enumerate(['cherry', 'amber', 'lemon', 'leaf', 'mint', 'sky', 'plum', 'pink']): g = tau * k / 8; w.lathe((55 * sin(g), 142 + 55 * cos(g), 0), Z, [(242, 0), (242, 15), (284, 15), (284, 0)], s, 14, bevel=5)
    p = t.part('Pump', (0, 142, 752))
    p.loft([(738, 0, 142, 19, 19, 1), (760, 0, 142, 25, 20, .95), (810, 0, 144, 30, 14, .9), (880, 0, 145, 17, 8, .9), (934, 0, 146, 4, 3.5, 1)], ['brass', 'brass', 'brass', 'hot'], 20, bevel=2)
    p.box((0, 156, 850), (3, 12, 110), 'ink', 1); p.ring((0, 157, 800), Y, -3, 3.4, 8, 'ink', 1, 14); p.ring(c, Z, 744, 756, 24, 'lime', 3, 24)
    t.vial('Vial', (0, 142, 91), 46, 112, rings=[(-112, 46), (112, 46)], n=6)
    return t


def pot():
    """Bubble Pot: an enamel kettle with a clear waist. The bail stays in the hand while the pot swings."""
    t = Tool('bucket', (163, -268, 46)); b = t.part(); cx, cz = 45, 34; top = -156
    b.lathe((0, 0, 0), X, [(-64, 0), (-64, 20), (-54, 25), (60, 25), (70, 20), (70, 0)], 'rubber', 20, bevel=4)
    for x in range(-44, 60, 18): b.ring((0, 0, 0), X, x, x + 9, 26.5, 'ink', 2.6, 20)
    for s in (-1, 1): b.tube([(-2 + s * 66 + (4 if s > 0 else 0), 0, 0), (cx + s * 100 - 20, -6, 4), (cx + s * 148, -52, 18), (cx + s * 166, -120, 30), (cx + s * 166, -170, cz)], 9.5, 'steel', 10, 7); b.ring((s * 66 + 2, 0, 0), X, -8, 8, 24, 'lime', 4, 18)
    p = t.part('Pot', (cx, -170, cz)); at = (cx, 0, cz); lip = lambda x, y, z: (x, y + 16 * max(0, (z - cz) / 160) ** 3, z + (22 * max(0, (y + 210) / 50) * max(0, (z - cz) / 160) ** 4))
    p.lathe(at, Y, [(-388, 0), (-388, 96), (-372, 118), (-338, 134), (-304, 140), (-304, 0)], ['navy', 'navy', 'dye', 'dye', 'dye'], 36, bevel=5)
    p.ring(at, Y, -312, -296, 148, 'navy', 5, 36); p.pipe(at, Y, [(-222, 128), (-222, 148), (-206, 148), (-206, 128)], 'navy', 36, 5)
    wall = [(-212, 143), (-184, 148), (top, 156), (top, 143), (-184, 136), (-212, 130)]; P, F, C = [], [], []
    p.lathe(at, Y, [(-300, 0), (-300, 128), (-296, 128), (-296, 0)], 'ink', 30)
    q = Part('w'); q.pipe(at, Y, wall, ['ivory', 'ivory', 'ivory', 'dyedeep', 'dyedeep', 'dyedeep'], 40, 2)
    p.v += [np.array([lip(*x) for x in v]) for v in q.v]; base = sum(len(v) for v in p.v[:-len(q.v)]); p.f += [[i + base for i in f] for f in q.f]; p.sw += q.sw; p.uv += q.uv
    q = Part('w'); q.torus((cx, top, cz), Y, 151, 10, 'dye', 40, 10); base = sum(len(v) for v in p.v); p.v += [np.array([lip(*x) for x in v]) for v in q.v]; p.f += [[i + base for i in f] for f in q.f]; p.sw += q.sw; p.uv += q.uv
    for k in range(4): g = tau * (k + .5) / 4; p.ball((cx + 84 * sin(g), -390, cz + 84 * cos(g)), 17, 'lime', 14, 8)
    for s in (-1, 1): p.ring((cx, -172, cz), X, *sorted((s * 140, s * 160)), 30, 'navy', 5, 20); p.bolt((cx + s * 174, -172, cz), (s, 0, 0), 13, 8, 'lime')
    for k in range(4): g = tau * (k + .5) / 4; p.tube([(cx + 147 * sin(g), -306, cz + 147 * cos(g)), (cx + 147 * sin(g), -212, cz + 147 * cos(g))], 7, 'navy', 8, 1)
    s = t.part('Ink', (cx, -222, cz)); s.lathe((cx, -222, cz), Y, [(-4, 0), (-4, 126), (0, 129), (3, 122), (1, 60), (0, 0)], 'dye', 32)
    t.vial('Vial', (cx, -259, cz), 142, 44, 'y', rings=[(-46, 141), (0, 143), (46, 141)], n=36)
    return t


def turbine():
    """Rhythm Turbine: a drum machine with a six pipe rattle in front. The pads on its back flash with the beat."""
    t = Tool('gatling', (27, 77, 165)); b = t.part(); c = (0, 0, 0)
    b.lathe(c, Z, [(84, 0), (84, 116), (232, 116), (232, 0)], 'dye', 36, bevel=5)
    for z in (78, 214): b.pipe(c, Z, [(z, 100), (z, 126), (z + 24, 126), (z + 24, 100)], 'navy', 36, 5); b.pipe(c, Z, [(z + 9, 120), (z + 9, 128), (z + 15, 128), (z + 15, 120)], 'ivory', 36, 1.6)
    b.lathe(c, Z, [(70, 0), (70, 96), (80, 108), (80, 0)], 'ivory', 32, bevel=4); b.lathe(c, Z, [(232, 0), (232, 108), (250, 84), (284, 76), (284, 0)], 'navy', 30, bevel=5)
    for k in range(6): g = tau * (k + .5) / 6; x, y = 124 * sin(g), 124 * cos(g); b.tube([(x, y, 96), (x, y, 222)], 6.5, 'steel', 8, 1); b.box((x * .97, y * .97, 158), (18, 18, 40), 'navy', 5)
    for k, s in enumerate(['hot', 'hot', 'hot', 'hot']): g = tau * (k + .5) / 4; b.box((58 * np.sign(sin(g)), 50 * np.sign(cos(g)), 68), (50, 44, 14), s, 5, 3, corner=0)
    b.tube([(0, 88, 82), (0, 96, 30), (0, 78, 0)], [20, 18, 21], 'navy', 14, 6); b.tube([(0, -90, 82), (0, -98, 34), (0, -80, -4)], [18, 15, 18], 'navy', 14, 6)
    b.handle((0, 0, 0), 142, 27, 0, cap='dye'); b.box((0, 40, 30), (14, 18, 24), 'lime', 4)
    q = (-122, -76, 0); b.lathe(q, Z, [(92, 0), (92, 24), (102, 29), (232, 29), (242, 24), (242, 0)], 'rubber', 20, bevel=4); b.ring(q, Z, 238, 252, 24, 'lime', 4, 18); b.ring(q, Z, 82, 96, 24, 'lime', 4, 18)
    for z in range(116, 230, 20): b.ring(q, Z, z, z + 10, 30.5, 'ink', 3, 20)
    for z in (98, 226): b.tube([(-120, -76, z), (-100, -62, z), (-76, -46, z)], 13, 'navy', 10, 4)
    b.box((0, 126, 160), (66, 34, 156), 'navy', 9, 3, corner=12)
    for z in (106, 214): b.torus((0, 176, z), Z, 57, 8, 'navy', 30, 10, 1.5); b.box((0, 236, z), (24, 12, 20), 'lime', 3)
    b.lathe((0, 176, 0), Z, [(238, 0), (238, 52), (254, 50), (268, 30), (268, 0)], 'ivory', 26, bevel=4)
    r = t.part('Spin', (0, 0, 300)); r.lathe(c, Z, [(276, 0), (276, 84), (300, 88), (312, 80), (312, 0)], 'ivory', 30, bevel=5); r.lathe(c, Z, [(300, 0), (300, 22), (610, 18), (632, 0)], 'dye', 20, bevel=4)
    for k in range(6):
        g = tau * k / 6; x, y = 57 * sin(g), 57 * cos(g); q = (x, y, 0)
        r.lathe(q, Z, [(300, 0), (300, 24), (560, 22), (560, 0)], 'slate', 16, bevel=3); r.pipe(q, Z, [(552, 13), (552, 26), (600, 25), (602, 15)], 'hot', 16, 2.4); r.lathe(q, Z, [(540, 0), (540, 14), (572, 14), (572, 0)], 'ink', 12)
        h = g + tau / 12; r.lathe((92 * sin(h), 92 * cos(h), 0), Z, [(452, 0), (452, 21), (457, 23), (462, 21), (462, 0)], 'brass', 16, bevel=1.4); r.lathe((92 * sin(h), 92 * cos(h), 0), Z, [(468, 0), (468, 21), (473, 23), (478, 21), (478, 0)], 'brass', 16, bevel=1.4); r.tube([(92 * sin(h), 92 * cos(h), 436), (92 * sin(h), 92 * cos(h), 494)], 4, 'navy', 6, 1)
    for z, w, s in [(380, 90, 'dye'), (428, 100, 'navy'), (490, 100, 'navy'), (532, 90, 'dye')]: r.ring(c, Z, z, z + 14, w, s, 4, 36)
    t.vial('Vial', (0, 176, 160), 50, 84, n=28)
    return t


def bow():
    """Fanfare: a brass band bow. Three small bells for three arrows, flexing limbs that end in horns."""
    t = Tool('bow', (0, 18, 5)); b = t.part()
    b.lathe((0, 0, 0), Y, [(-66, 0), (-66, 21), (-56, 24), (0, 22), (56, 24), (66, 21), (66, 0)], 'rubber', 20, bevel=3)
    for y in range(-46, 50, 18): b.ring((0, 0, 0), Y, y, y + 9, 25, 'ink', 2.6, 20)
    for s in (-1, 1):
        b.slab([(-24, s * 62), (-26, s * 108), (6, s * 128), (52, s * 116), (74, s * 82), (62, s * 56), (34, s * 66)], -21, 21, 'ivory', 8, 3, corner=11); b.ring((0, 0, 0), Y, *sorted((s * 58, s * 72)), 28, 'dye', 4, 20)
        for x in (-1, 1): b.bolt((x * 21, s * 94, 22), (x, 0, 0), 11, 7, 'lime')
    b.tube([(0, 78, 58), (0, 50, 92), (0, 0, 104), (0, -50, 92), (0, -78, 58)], 11, 'navy', 12, 6)
    b.lathe((0, 0, 72), Y, [(-60, 0), (-60, 30), (-48, 36), (-40, 36), (-40, 0)], 'navy', 22, bevel=4); b.lathe((0, 0, 72), Y, [(40, 0), (40, 36), (48, 36), (60, 30), (60, 0)], 'navy', 22, bevel=4)
    for x in (-52, 0, 52):
        d = unit((x * .28, 0, 100)); q = (x * .7, 84, 66); b.pipe(q, d, [(0, 7), (0, 13), (44, 14), (70, 22), (88, 38), (94, 38), (72, 15), (46, 8)], ['brass'] * 5 + ['dyedeep'] * 3, 24, 1.4); b.ring(q, d, 14, 24, 17, 'navy', 3, 18)
    b.box((0, 84, 62), (112, 22, 22), 'navy', 6)
    for s, name in ((1, 'LimbT'), (-1, 'LimbB')):
        p = t.part(name, (0, s * 104, 22)); path = [(0, s * 100, 18), (0, s * 180, 78), (0, s * 290, 84), (0, s * 390, 22), (0, s * 452, -76)]
        p.tube(path, [40, 47, 41, 31, 19], lambda m: 'dye', 14, 7, .62, up=(1, 0, 0)); sp = spline(np.array(path, float), 20)
        for u, r, w in [(14, 48, 'navy'), (40, 47, 'ivory'), (60, 39, 'ivory')]: d = unit(sp[u + 1] - sp[u - 1]); p.tube([sp[u] - d * 11, sp[u] + d * 11], r * 1.02, w, 16, 1, .72, up=(1, 0, 0), caps=False)
        d = unit(np.array([0, s * .74, -.68])); q = np.array([0, s * 446, -70.]); p.pipe(q, d, [(-8, 8), (-8, 21), (24, 22), (46, 37), (60, 60), (66, 60), (48, 26), (26, 12)], ['brass'] * 5 + ['dyedeep'] * 3, 26, 1.6); p.ring(q, d, -2, 10, 25, 'navy', 3, 18)
        k = t.part('StringT' if s > 0 else 'StringB', (0, s * 440, -84)); k.tube([(0, s * 440, -84), (0, 0, -84)], 4, 'lime', 8, 1); p.ball((0, s * 440, -84), 10, 'navy', 12, 8)
    t.vial('Vial', (0, 0, 72), 32, 42, 'y', rings=[(-42, 32), (42, 32)], n=22)
    return t


def parasol():
    """Fanfare, second look: a beach parasol with a trumpet at the tip."""
    t = Tool('umbrella-shield', (-138, 7, 336)); b = t.part(); c = (0, 0, 0)
    b.lathe(c, Z, [(-78, 0), (-78, 20), (-68, 25), (66, 24), (76, 20), (76, 0)], 'rubber', 20, bevel=4)
    for z in range(-54, 60, 19): b.ring(c, Z, z, z + 10, 26, 'ink', 2.6, 20)
    b.tube([(0, 0, -70), (0, -4, -106), (0, -34, -142), (0, -82, -140), (0, -100, -100)], [20, 21, 21, 20, 18], 'dye', 16, 7); b.ring(c, Z, -92, -74, 26, 'ivory', 4, 20)
    b.lathe(c, Z, [(76, 0), (76, 30), (92, 38), (196, 38), (216, 24), (216, 0)], ['navy', 'ivory', 'ivory', 'navy', 'navy'], 26, bevel=5); b.ring(c, Z, 78, 92, 34, 'lime', 4, 22); trigger(b, 92, -30)
    b.box((0, 40, 146), (34, 26, 96), 'navy', 6); b.ring((0, 66, 0), Z, 74, 92, 33, 'navy', 5, 22); b.ring((0, 66, 0), Z, 198, 218, 33, 'navy', 5, 22); b.ring((0, 66, 0), Z, 214, 226, 17, 'lime', 4, 16)
    b.lathe(c, Z, [(210, 0), (210, 12), (800, 12), (800, 0)], 'steel', 16)
    b.pipe(c, Z, [(770, 10), (770, 22), (806, 20), (836, 30), (858, 52), (866, 52), (842, 22), (810, 10)], ['navy', 'brass', 'brass', 'brass', 'hot', 'dyedeep', 'dyedeep', 'dyedeep'], 28, 1.6)
    p = t.part('Canopy', (0, 0, 780)); n, m, R = 64, 9, 430; P, F, C = [], [], []
    def spot(s, a, lift):
        rib = abs(cos(4 * a)); r = R * s * (1 - .085 * (1 - rib) * s ** 2); z = 786 - 250 * s ** 1.75 + 20 * (1 - rib) * s; return (r * sin(a), r * cos(a), z - lift)
    for lift in (0, 7):
        for j in range(m + 1):
            for k in range(n): P.append(spot(max(j / m, .04), tau * k / n, lift))
    N = (m + 1) * n
    for j in range(m):
        for k in range(n):
            l = (k + 1) % n; col = 'dye' if int(((k + .5) / n * 8 + .5) % 8) % 2 == 0 else 'ivory'
            F += [[j * n + k, j * n + l, (j + 1) * n + l, (j + 1) * n + k], [N + j * n + k, N + (j + 1) * n + k, N + (j + 1) * n + l, N + j * n + l]]; C += [col, 'dyedeep' if col == 'dye' else 'fog']
    for k in range(n): l = (k + 1) % n; F += [[k, N + k, N + l, l], [m * n + k, m * n + l, N + m * n + l, N + m * n + k]]; C += ['navy', 'navy']
    p.solid(P, F, C)
    p.tube([spot(1, tau * k / 64, 3.5) for k in range(64)], 7, 'navy', 8, 1, closed=True)
    for k in range(8):
        a = tau * (k + .0) / 8; p.tube([spot(s, a, 9) for s in (.05, .3, .55, .8, 1)], 5, 'navy', 8, 3); p.ball(spot(1.0, a, 2), 13, 'lime', 12, 8)
        x = spot(.58, a, 12); p.tube([(14 * sin(a), 14 * cos(a), 610), x], 4, 'steel', 6, 1)
    p.ring(c, Z, 596, 622, 22, 'navy', 5, 18); p.ring(c, Z, 768, 792, 34, 'navy', 6, 22)
    t.vial('Vial', (0, 66, 145), 28, 60, rings=[(-60, 28), (60, 28)], n=22)
    return t


def citrus(name, side, pivot):
    """Citrus Pop: a hand juicer. A slice on the flank turns with every shot, a leaf works as the hammer."""
    t = Tool(name, pivot, True); b = t.part(); c = (0, 116, 0)
    b.slab([(-58, 58), (-70, 112), (-34, 160), (150, 166), (232, 150), (244, 110), (214, 66), (70, 48)], -37, 37, 'ivory', 14, 4, corner=26)
    b.slab([(-40, 62), (-46, 92), (190, 96), (208, 78), (190, 62), (70, 52)], -41, 41, 'leaf', 6, 2, corner=10)
    b.handle((0, 0, 0), 122, 24, 10, cap='dye'); guard(b, 24, 92, -30, 46, 6.5); trigger(b, 42, 20)
    b.box((0, 166, 44), (44, 24, 130), 'navy', 7, 2, corner=9)
    for z in (-14, 100): b.torus((0, 196, z), Z, 39, 6.5, 'navy', 26, 8, 1.4)
    b.lathe((0, 196, 0), Z, [(104, 0), (104, 34), (116, 32), (126, 20), (126, 0)], 'leaf', 22, bevel=3)
    b.ring(c, Z, 236, 262, 54, 'navy', 6, 26); b.ring(c, Z, 244, 252, 56, 'ivory', 2, 26)
    x0 = side * 37; b.ring((0, 112, 92), X, *sorted((x0, x0 + side * 12)), 60, 'navy', 3, 24)
    b.label('a', -side * 41, 78, 92, 120, 26, -side, corner=6); b.bolt((-side * 37, 126, 40), (-side, 0, 0), 11, 7, 'lime')
    w = t.part('Wheel', (side * 58, 112, 92)); o = (0, 112, 92); lo, hi = side * 46, side * 74
    w.lathe(o, X, [(lo, 0), (lo, 72), (lo + side * 8, 80), (hi - side * 6, 80), (hi, 74), (hi, 0)], 'amber', 36, bevel=3)
    w.ring(o, X, *sorted((hi - side * 6, hi + side * 1.6)), 71, 'cream', 1.4, 36)
    for k in range(8):
        g = tau * k / 8; pie = [(9, .0), (62, -.30), (65, 0), (62, .30)]; q = [(92 + r * sin(g + a), 112 + r * cos(g + a)) for r, a in [(12, -.05), (60, -.31), (64, -.15), (64, .15), (60, .31), (12, .05)]]
        w.slab(q, min(hi - side * 2, hi + side * 7), max(hi - side * 2, hi + side * 7), 'dye', 3, 2, corner=4)
    w.ring(o, X, *sorted((hi, hi + side * 11)), 11, 'lime', 3, 14)
    p = t.part('Pump', (0, 116, 262)); fl = lambda x, y, z: (lambda a, k: (x * k, 116 + (y - 116) * k, z))(atan2(x, y - 116), 1 + .085 * cos(10 * atan2(x, y - 116)) * min(1, max(0, (z - 262) / 24)) * max(0, min(1, (430 - z) / 40)))
    p.lathe(c, Z, [(258, 0), (258, 48), (272, 56), (310, 54), (350, 46), (390, 35), (424, 27), (424, 0)], 'dye', 60, warp=fl); p.ring(c, Z, 258, 270, 60, 'leaf', 4, 30)
    p.pipe(c, Z, [(416, 14), (416, 32), (470, 30), (474, 18)], 'hot', 24, 3); p.pipe(c, Z, [(426, 24), (426, 35), (436, 35), (436, 24)], 'ivory', 24, 2); p.lathe(c, Z, [(416, 0), (416, 15), (440, 15), (440, 0)], 'ink', 14)
    h = t.part('Hammer', (0, 152, -44)); h.slab([(-40, 150), (-62, 172), (-92, 232), (-58, 222), (-30, 190), (-26, 160)], -8, 8, 'leaf', 4, 2, corner=9); h.ring((0, 156, -42), X, -14, 14, 12, 'navy', 3, 14)
    h.tube([(0, 160, -44), (0, 190, -58), (0, 222, -80)], 9.4, 'lime', 6, 3, .3, up=(0, 0, 1))
    t.vial('Vial', (0, 196, 44), 34, 72, n=24)
    return t


def brush():
    """Mini Wheel: a sign painter's flat brush, wet with ink."""
    t = Tool('brush', (-12, 0, 433)); b = t.part()
    shaft(b, -150, 330, 18, 'cream'); b.torus((0, 0, -176), X, 24, 7, 'lime', 24, 8); b.lathe((0, 0, 0), Z, [(-166, 0), (-166, 12), (-140, 22), (-126, 22), (-126, 0)], 'dye', 20, bevel=4)
    jar(t, b, 392, 80, 54)
    b.loft([(500, 0, 0, 30, 30, 1), (540, 0, 0, 44, 32, .9), (610, 0, 0, 142, 42, .6), (640, 0, 0, 168, 44, .5), (716, 0, 0, 170, 42, .5), (724, 0, 0, 160, 34, .5)], ['navy', 'steel', 'steel', 'steel', 'steel'], 36, bevel=4)
    for z in (646, 690): b.loft([(z, 0, 0, 174, 48, .5), (z + 16, 0, 0, 174, 48, .5)], 'navy', 36, bevel=4)
    b.loft([(664, 0, 0, 171.5, 45.5, .5), (688, 0, 0, 171.5, 45.5, .5)], 'lime', 36, bevel=2)
    for x in (-110, -40, 40, 110): b.bolt((x, 45, 676), Y, 9, 5)
    p = t.part('Bristles', (0, 0, 716)); rng = np.random.default_rng(4)
    for row, (y0, m) in enumerate(((-17, 8), (15, 9))):
        for k in range(m):
            u = (k + .5) / m * 2 - 1; x = u * 146; l = 1 + .035 * rng.normal() - .05 * abs(u); wave = rng.uniform(-9, 9)
            path = [(x, y0, 708), (x * 1.05, y0 + 6, 790), (x * 1.10 + wave, y0 - 6, 868), (x * 1.08 + wave, -50 + y0 * .3, 868 + 78 * l), (x * 1.05 + wave * 1.5, -76 + y0 * .2, 868 + 104 * l)]
            line = 800 + 16 * sin(k * 2.1 + row); p.tube(path, [22, 27, 27, 17, 4], (lambda L: lambda c: 'dye' if c[2] > L + 26 else 'dyepale' if c[2] > L - 6 else 'ivory')(line), 10, 6, .86, up=(1, 0, 0))
    p.loft([(706, 0, 0, 154, 32, .5), (800, 0, 2, 152, 24, .6), (860, 0, -8, 130, 10, .8)], 'dyedeep', 28)
    return t


def blade():
    """Mini Wheel, second look: a cutlass whose clear blade is the ink tank."""
    t = Tool('sword', (0, -45, 420)); b = t.part(); c = (0, 0, 0)
    b.lathe(c, Z, [(-82, 0), (-82, 21), (-72, 25), (70, 24), (80, 21), (80, 0)], 'rubber', 20, 1.12, bevel=4)
    for z in range(-56, 62, 19): b.ring(c, Z, z, z + 10, 26, 'ink', 2.6, 20, ratio=1.12)
    b.lathe(c, Z, [(-122, 0), (-122, 16), (-110, 30), (-92, 32), (-78, 25), (-78, 0)], 'dye', 22, bevel=4); b.torus((0, 0, -132), X, 15, 5, 'lime', 20, 8)
    b.loft([(82, 0, 6, 40, 70, .75), (98, 0, 8, 52, 92, .75), (118, 0, 10, 46, 86, .75), (142, 0, 12, 32, 72, .7)], ['navy', 'navy', 'dye'], 30, bevel=6)
    b.tube([(0, -78, 104), (0, -96, 60), (0, -84, 0), (0, -52, -62), (0, -20, -96)], [13, 14, 13, 12, 10], 'ivory', 12, 7, .8)
    up = lambda z: 8 + 64 * max(0, (z - 140) / 820) ** 1.7; half = lambda z: np.interp(z, [130, 220, 480, 700, 820, 900, 960], [56, 66, 78, 84, 74, 50, 8])
    zs = [136, 180, 260, 360, 470, 580, 680, 760, 820, 870, 910, 944]
    topl = [(z, up(z) + half(z)) for z in zs]; low = [(z, up(z) - half(z)) for z in zs]; tip = [(966, up(966) + 22)]
    ins = 17; o = [(z, y - ins) for z, y in topl if z < 925] + [(938, up(938) + 10)] + [(z, y + ins + 6) for z, y in low[::-1] if z < 900]
    v = t.part('Vial', (0, 44, 530)); v.slab(o, -20, 20, 'vial', 12, 3); v.size = (.074, .41, 0)
    b.tube([(0, y - 4, z) for z, y in topl] + [(0, up(966) + 18, 968)], [17, 17, 16, 16, 16, 15, 15, 14, 13, 12, 11, 9, 6], 'ivory', 12, 3, 1.25, up=(0, 1, 0))
    edge = [(z, y + 20) for z, y in low] + [(960, up(960) + 24), (978, up(960) + 12)] + [(z, y - 10) for z, y in low[::-1]]; b.slab(edge, -13, 13, 'dye', 9, 3)
    for z in (232, 470, 690): h = half(z); b.slab([(z - 13, up(z) - h - 4), (z + 13, up(z) - h - 4), (z + 13, up(z) + h + 8), (z - 13, up(z) + h + 8)], -25, 25, 'navy', 5, 2, corner=6); b.ring((0, up(z) + h - 4, z), X, -28, 28, 8, 'lime', 2, 14)
    return t


def seed():
    t = Tool('bomb'); p = t.part(); p.size = (.36, .36, 0)
    p.ball((0, -20, 0), 360, 'flask', 30, 18); p.torus((0, -20, 0), Y, 356, 34, 'navy', 40, 10, 1.7); p.torus((0, -20, 0), Y, 380, 14, 'ivory', 40, 8, 1)
    p.lathe((0, 0, 0), Y, [(270, 0), (270, 210), (330, 206), (380, 130), (380, 0)], 'dye', 30, bevel=16); p.lathe((0, 0, 0), Y, [(370, 0), (370, 78), (430, 78), (430, 0)], 'navy', 22, bevel=12); p.torus((0, 496, 0), X, 66, 17, 'lime', 26, 10)
    p.lathe((0, 0, 0), Y, [(-440, 0), (-440, 120), (-390, 200), (-330, 210), (-330, 0)], 'navy', 28, bevel=14)
    for k in range(4): a = tau * k / 4; p.tube([(372 * sin(a), 0, 372 * cos(a)), (330 * sin(a), 180, 330 * cos(a)), (196 * sin(a), 312, 196 * cos(a))], 22, 'navy', 8, 5)
    return t


def bounce():
    t = Tool('bounce-bomb'); p = t.part(); p.size = (.29, .29, 0)
    p.ball((0, 0, 0), 290, 'flask', 28, 16); p.torus((0, 0, 0), Y, 288, 30, 'dye', 36, 10, 1.8)
    for s in (-1, 1):
        for k, (y, r) in enumerate(((300, 178), (352, 196), (404, 178))): p.torus((0, s * y, 0), Y, r, 23, 'lime' if k == 1 else 'ivory', 30, 10)
        p.lathe((0, 0, 0), (0, s, 0), [(246, 0), (246, 170), (300, 150), (420, 150), (420, 0)], 'navy', 26, bevel=12); p.lathe((0, 0, 0), (0, s, 0), [(414, 0), (414, 206), (446, 206), (470, 170), (470, 0)], 'dye', 28, bevel=12)
    return t


def sticky():
    t = Tool('sticky-bomb'); p = t.part(); p.size = (.30, .30, 0)
    p.ball((0, 0, 0), 300, 'flask', 28, 16)
    for d in [X, Y, Z, (-1, 0, 0), (0, -1, 0), (0, 0, -1)]:
        d = np.array(d, float); p.lathe((0, 0, 0), d, [(262, 0), (262, 150), (312, 120), (352, 84), (352, 0)], 'dye', 24, bevel=9); p.pipe((0, 0, 0), d, [(340, 50), (340, 80), (400, 100), (438, 150), (446, 140), (410, 74)], ['navy', 'navy', 'navy', 'lime', 'ivory', 'ivory'], 24, 5); p.lathe((0, 0, 0), d, [(340, 0), (340, 66), (408, 66), (408, 0)], 'ivory', 18)
    return t


def mine():
    t = Tool('mine'); p = t.part(); p.size = (.24, .18, 0); y0 = -150
    p.lathe((0, y0, 0), Y, [(0, 0), (0, 380), (40, 440), (96, 440), (150, 350), (150, 0)], ['navy', 'navy', 'navy', 'dye', 'dye'], 44, bevel=16); p.torus((0, y0 + 68, 0), Y, 442, 20, 'ivory', 44, 10)
    p.ball((0, 0, 0), (240, 190, 240), 'flask', 28, 14); p.torus((0, 6, 0), Y, 246, 26, 'navy', 36, 10)
    p.lathe((0, 0, 0), Y, [(160, 0), (160, 90), (206, 80), (226, 50), (226, 0)], 'hot', 22, bevel=10)
    for k in range(8): a = tau * k / 8; p.lathe((356 * sin(a), y0 + 104, 356 * cos(a)), (.35 * sin(a), 1, .35 * cos(a)), [(0, 0), (0, 46), (56, 38), (78, 20), (78, 0)], 'lime', 14, bevel=8)
    return t


def canister():
    """The shower: a rain can that drops from the sky, spout first."""
    t = Tool('smoke-canister'); p = t.part(); p.size = (.31, .20, 0)
    p.lathe((0, 0, 0), Y, [(-206, 310), (206, 310)], 'flask', 36)
    p.lathe((0, 0, 0), Y, [(196, 0), (196, 330), (290, 318), (340, 230), (340, 0)], 'dye', 36, bevel=20); p.torus((0, 200, 0), Y, 324, 28, 'navy', 40, 10, 1.4); p.torus((0, -200, 0), Y, 324, 28, 'navy', 40, 10, 1.4)
    p.lathe((0, 0, 0), Y, [(-330, 0), (-330, 200), (-290, 316), (-196, 330), (-196, 0)], 'ivory', 36, bevel=20); p.lathe((0, 0, 0), Y, [(-430, 0), (-430, 210), (-400, 226), (-322, 130), (-322, 0)], 'navy', 32, bevel=10)
    for k in range(6): a = tau * k / 6; p.ball((130 * sin(a), -432, 130 * cos(a)), 22, 'lime', 10, 6); p.tube([(322 * sin(a), -190, 322 * cos(a)), (322 * sin(a), 190, 322 * cos(a))], 17, 'navy', 8, 1)
    p.tube([(-170, 330, 0), (-176, 440, 0), (0, 500, 0), (176, 440, 0), (170, 330, 0)], 26, 'lime', 12, 7)
    return t


TOOLS = {'InkGun': inkgun, 'shooter': foghorn, 'roller': roller, 'charger': pen, 'bucket': pot, 'gatling': turbine, 'bow': bow, 'umbrella-shield': parasol,
         'dual-pistols': lambda: citrus('dual-pistols', 1, (-44, 112, 224)), 'second-pistol': lambda: citrus('second-pistol', -1, (0, 112, 224)), 'brush': brush, 'sword': blade,
         'bomb': seed, 'bounce-bomb': bounce, 'sticky-bomb': sticky, 'mine': mine, 'smoke-canister': canister}

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; dry = '--dry' in args; look = '--look' in args; names = [a for a in args if a[0] != '-'] or list(TOOLS)
    for n in names:
        clear(); tool = TOOLS[n](); obs = finish(tool, not dry)
        if look: preview(n, obs, tool.turn)
