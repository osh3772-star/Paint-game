"""The game's joint solver (FieldMotion.Chain, CastRig.Joint) in numpy, for checking weights in extreme poses."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import *
from mathutils import Quaternion, Matrix
PARENT = {k: p for k, p, _ in JOINTS}; QI = Quaternion()
def qv(q, v): return V(*(q @ Vector([float(x) for x in v])))
def between(a, b): return Vector([float(x) for x in a]).rotation_difference(Vector([float(x) for x in b]))
def slerp(a, b, t): return a.slerp(b if a.dot(b) > 0 else -b, t)
def eul(x=0, y=0, z=0): return Quaternion((0, 0, 1), np.radians(z)) @ Quaternion((0, 1, 0), np.radians(y)) @ Quaternion((1, 0, 0), np.radians(x))
class Rig:
    def __init__(s): s.r = {k: QI.copy() for k in PARENT}; s.shift = V(0, 0, 0)
    def pos(s, k):
        p = PARENT[k]
        if p is None: return J[k] + s.shift
        return s.pos(p) + qv(s.r[p], J[k] - J[p])
    def orient(s, k, q):
        s.r[k] = q
        for c in PARENT:          # children follow until they are posed themselves
            if PARENT[c] == k: s.orient(c, q)
    def limb(s, names, tag, up, lo, end):
        a, b, c = (n + tag for n in names); arm = names[0] == 'Arm'; col = s.r['Collar' + tag] if arm else None
        s.orient(a, up); s.orient(b, lo); s.orient(c, end); s.r[('Elbow' if arm else 'Knee') + tag] = slerp(up, lo, .5)
        if not arm: s.r['Toe' + tag] = end; return
        s.r['Deltoid' + tag] = slerp(col, up, .54); ax = unit(J[c] - J[b]); d = lo.inverted() @ end; pr = d.x * ax[0] + d.y * ax[1] + d.z * ax[2]; tw = 2 * np.degrees(np.arctan2(pr * (-1 if d.w < 0 else 1), abs(d.w) + 1e-4)); x = min(abs(d.w) * 5, 1); am = np.clip(tw, -125, 125) * x * x * (3 - 2 * x)
        fore = lo @ Quaternion([float(q) for q in ax], np.radians(am * .61)); s.r['Twist' + tag] = fore; s.r['Wrist' + tag] = slerp(fore, end, .58)
    def reach(s, names, tag, target, pole, end, frame=QI):
        A, B, C = (J[n + tag] for n in names); a, b = B - A, C - B; U, L = float(norm(a)), float(norm(b)); o = s.pos(names[0] + tag); d = np.asarray(target, F) - o; D = np.clip(float(norm(d)), abs(U - L) + .014, U + L - .003); d = unit(d); p = np.asarray(pole, F); bend_ = unit(p - d * (p @ d)); al = (U * U - L * L + D * D) / (2 * D); h = d * al + bend_ * np.sqrt(max(0, U * U - al * al))
        up = between(qv(frame, a), h) @ frame; s.limb(names, tag, up, between(qv(up, b), d * D - h) @ up if names[0] == 'Arm' else between(qv(frame, b), d * D - h) @ frame, end)
    def skin(s, v, w):
        out = np.zeros_like(v); tot = np.zeros(len(v), F)
        for k, x in w.items():
            if x.max() < 1e-4: continue
            R = np.array(s.r[k].to_matrix(), F); out += x[:, None] * ((v - J[k]) @ R.T + s.pos(k)); tot += x
        return out / tot[:, None]
ARM, LEG = ('Arm', 'Fore', 'Hand'), ('Thigh', 'Shin', 'Foot')
def poses():
    out = {}
    def new(): return Rig()
    r = new(); out['rest'] = (r, 0)
    r = new()
    for s, t in ((1, 'L'), (-1, 'R')): o = r.pos('Arm' + t); r.reach(ARM, t, o + V(.19 * s, -.13, .30), (1.3 * s, .85, .15), eul(0, 0, 0) @ between(V(.616 * s, 0, -.788), V(.25 * s, -.3, .9)))
    out['cheer'] = (r, 0)
    r = new(); c = r.pos('Chest'); r.orient('CollarR', eul(0, 0, 6)); r.orient('CollarL', eul(0, 0, 6))
    r.reach(ARM, 'R', c + V(-.17, -.20, -.03), (-1.0, .73, -.93), eul(-58, 0, 25)); r.reach(ARM, 'L', c + V(-.10, -.36, .0), (.7, .6, -.7), eul(-70, 0, -30)); out['aim'] = (r, 1)
    r = new()
    for s, t in ((1, 'L'), (-1, 'R')): o = r.pos('Arm' + t); r.reach(ARM, t, o + V(.07 * s, -.03, -.39), (.85 * s, .73, -.93), eul(10, 28 * s, 0))
    out['relaxed'] = (r, 0)
    r = new()
    for s, t in ((1, 'L'), (-1, 'R')): o = r.pos('Arm' + t); r.reach(ARM, t, o + V(.02 * s, -.12, .03), (.6 * s, .5, -.9), eul(-120, 10 * s, 0))
    out['elbow'] = (r, 1)
    r = new(); r.shift = V(0, 0, 0); r.orient('Hips', eul(9, 0, 8)); r.orient('Spine', eul(14, 0, 0)); r.orient('Chest', eul(17, 0, -14)); r.orient('Neck', eul(9, 0, -4)); r.orient('Head', eul(4, 0, 0))
    h = r.pos('ThighL'); r.reach(LEG, 'L', h + V(.01, -.24, -.24), (.1, -1, 0), eul(-18)); h = r.pos('ThighR'); r.reach(LEG, 'R', h + V(-.01, .27, -.22), (-.1, -1, 0), eul(62))
    o = r.pos('ArmL'); r.reach(ARM, 'L', o + V(.05, .20, -.17), (.6, .9, -.6), eul(45, 20, 0)); o = r.pos('ArmR'); r.reach(ARM, 'R', o + V(-.02, -.26, -.09), (-.6, .9, -.9), eul(-80, -10, 0)); out['run'] = (r, .6)
    r = new(); r.shift = V(0, 0, -.13); r.orient('Hips', eul(14)); r.orient('Spine', eul(22)); r.orient('Chest', eul(26)); r.orient('Neck', eul(12)); r.orient('Head', eul(-14, 0, 20))
    for s, t in ((1, 'L'), (-1, 'R')): r.reach(LEG, t, V(.135 * s, -.02 * s, .115), (.25 * s, -1, 0), eul(0, 0, -8 * s))
    c = r.pos('Chest'); r.reach(ARM, 'R', c + V(-.19, -.16, -.13), (-1.0, .73, -.93), eul(-58, 0, 25)); r.reach(ARM, 'L', c + V(.0, -.30, -.13), (.7, .6, -.7), eul(-60, 0, -30)); out['land'] = (r, 1)
    r = new(); r.orient('Head', eul(28, 0, 0)); r.orient('Neck', eul(12, 0, 0)); h = r.pos('ThighL'); r.reach(LEG, 'L', h + V(.02, -.16, -.10), (.1, -1, .2), eul(-10)); h = r.pos('ThighR'); r.reach(LEG, 'R', h + V(-.02, .13, -.13), (-.1, -1, 0), eul(70))
    for s, t in ((1, 'L'), (-1, 'R')): o = r.pos('Arm' + t); r.reach(ARM, t, o + V(.40 * s, 0, .02), (0, .9, -.3), between(V(.616 * s, 0, -.788), V(1. * s, 0, .05)))
    out['tuck'] = (r, 0); return out
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); cam = studio(); P = assemble('fresh' not in a); b, h, c, sh = P['body'], P['hoodie'], P['crest'], P['shoes']; print('PARTS', *(len(P[k].f) for k in ('body', 'hoodie', 'crest', 'shoes')), 'grip', P['grip']); i = 0
    navy = b.v[:, 2] > .47; ncol = np.where((navy & (mirror(b.v)[:, 0] < .2) & (b.v[:, 2] < .8))[:, None], NAVY, SKIN_C)
    for name, (r, g) in poses().items():
        bv = b.v + (P['keys']['GripL'] - b.v) * g + (P['keys']['GripR'] - b.v) * g; objs = []; hr = np.array(r.r['Head'].to_matrix(), F)
        for m, v, col in ((b, bv, ncol), (h, h.v, np.tile(V(.93, .42, .5), (len(h.v), 1))), (sh, sh.v, np.tile(V(.95, .9, .8), (len(sh.v), 1))), (c, None, np.tile(V(.96, .45, .32), (len(c.v), 1)))):
            if m is c and 'nohair' in a: continue
            if m is h and 'nohood' in a: continue
            p = (m.v - J['Head']) @ hr.T + r.pos('Head') if v is None else r.skin(v, m.w)
            if v is not None:
                e = m.f[:, [0, 1]]; k = norm(p[e[:, 0]] - p[e[:, 1]]) / np.maximum(norm(v[e[:, 0]] - v[e[:, 1]]), 1e-6); n0 = np.cross(p[m.f[:, 1]] - p[m.f[:, 0]], p[m.f[:, 2]] - p[m.f[:, 0]]); print('STRETCH', name, len(m.f), np.percentile(k, [1, 50, 99, 99.9]).round(2))
            objs.append(show(p, m.f, col, name))
        for d in ((0, -1, .06), (.9, -1, .15), (0, 1, .1)): shoot(cam, DATA / f'pose{i}.png', (0, 0, .82), d, 1.8, (420, 500)); i += 1
        for o in objs: bpy.data.objects.remove(o)
