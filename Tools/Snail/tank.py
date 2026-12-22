"""Popo's ink tank: a snail shell on a back pad, and the straps that hold it. run.ps1 tank.py [preview]
popo-tank    rigid, origin at the chest joint. Flags: x = 0 enamel, 1 glass, 2 team dye, 3 lamp. y = gloss.
popo-harness skinned to the hoodie's bones, so the straps stay on the cloth in every pose. Their ends are weighted
to Root. Reservoir.cs swaps that bone for one on the shell, so they hold on to it when it swings."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from shape import *
P = np.load(WORK / 'popo.npz'); J.update({k: v for k, v in zip(P['joints'].tolist(), P['at'])}); CHEST = J['Chest'].copy()
SHELL = Coil(.140, growth=.46, turns=2.6, girth=.425, depth=.56, dome=.105, hand=1, tuck=.10, flare=.13); AT = V(-.021, .224, .640)
GLASS, RIDGE, LIP, DOOR, VALVE, PAD, COLLAR, LAMP, STUD = range(9)
def ring(coil, t, grow, wide, long, part, n=26, sides=8):
    """Rounded rim around the tube at angle t."""
    a, b = np.meshgrid(np.linspace(0, TAU, n, endpoint=False), np.linspace(0, TAU, sides, endpoint=False), indexing='ij'); d = unit(coil.at(V(t - .01), V(0)) - coil.at(V(t + .01), V(0)))[0]
    p = coil.at(np.full(a.shape, t, F), a, grow); q = coil.at(np.full(a.shape, t, F), a, grow + 1.); o = unit(q - p); X = p + o * (wide * np.cos(b))[..., None] + d * (long * np.sin(b))[..., None]
    return orient(sheet(X, part, closed_u=True, closed_v=True), (o * np.cos(b)[..., None] + d * np.sin(b)[..., None]).reshape(-1, 3)), d
def lid(coil, t, d, out, bulge, part, n=26, rows=6):
    r, y, a, b = coil.section(V(t)); c = (coil.frame(V(t)) * r[:, None])[0]; c[1] += y[0]; ang = np.linspace(0, TAU, n, endpoint=False); k = np.linspace(1, 0, rows) ** .8; e = coil.at(np.full(n, t, F), ang) - c
    X = c + d * out + e[None] * k[:, None, None] + d * (bulge * np.sqrt(1 - k * k))[:, None, None]; return strip_dead(orient(sheet(X, part, closed_v=True), np.tile(d, (n * rows, 1)))), c
def pad():
    f = lambda p: smax(box(p, (0, .150, .672), (.094, .034, .100), .030), -(p[..., 1] - .120 - .35 * p[..., 0] ** 2 * -1), .012); return solid(f, (-.13, .10, .55), (.13, .20, .83), .0045, 620, PAD)
def shell_parts():
    g = SHELL.tube(per=26, sides=18, part=GLASS); t, p = SHELL.groove(1, 52); w = SHELL.g ** (t / TAU * .60); out = np.tile(V(0, 1, 0), (len(p), 1)); r = sweep(p + out * (.0035 * w)[:, None], .0165 * w, .0115 * w, RIDGE, 8, normals=out)
    lip, d = ring(SHELL, .0, .001, .0135, .0165, LIP); door, c = lid(SHELL, .0, d, .002, .016, DOOR); hub = V(0, SHELL.h * .90, 0); end = SHELL.h * .90 + .016
    nozzle = turned([(.0, -.004), (.030, -.004), (.032, .004), (.032, .012), (.027, .017), (.018, .018), (.016, .022), (0, .0235)][::1], 16, VALVE, c + d * .013, d)
    collar = turned([(.030, -.022), (.031, -.006), (.029, .003), (.024, .007), (.019, .006), (.018, .001)], 20, COLLAR, (0, end, 0), (0, 1, 0)); lamp = turned([(.0195, 0), (.0185, .006), (.0145, .011), (.008, .0142), (0, .0152)], 16, LAMP, (0, end, 0), (0, 1, 0))
    m = moved(Mesh.join([g, r, lip, door, nozzle, collar, lamp]), at=AT)
    studs = [turned([(.0, -.02), (.027, -.02), (.027, .004), (.0235, .0085), (.0125, .0085), (.0105, .0055), (0, .0055)], 14, STUD, (s * .098, .158, .738), (s * .9, .45, .15)) for s in (1, -1)]
    return Mesh.join([m, pad()] + studs)

# ---------------------------------------------------------------- straps
WEB, BUCKLE, TAB = 20, 21, 22
class Cloth:
    def __init__(s): s.v, s.f, s.n = P['hoodie_v'], P['hoodie_f'], P['hoodie_n']; s.t = BVHTree.FromPolygons(s.v.tolist(), s.f.tolist()); s.names = P['hoodie_b'].tolist(); s.w = P['hoodie_w']
    def near(s, p):
        q, n, w = np.empty_like(p), np.empty_like(p), np.empty((len(p), len(s.names)), F)
        for i, x in enumerate(p.tolist()):
            h = s.t.find_nearest(x); q[i] = h[0]; f = s.f[h[2]]; k = 1 / np.maximum(norm(s.v[f] - q[i]), 1e-5); k /= k.sum(); n[i] = unit(k @ s.n[f]); w[i] = k @ s.w[f]
        return q, n, w
def smooth(x, rounds):
    x = x.copy()
    for _ in range(rounds): x[1:-1] = .25 * x[:-2] + .5 * x[1:-1] + .25 * x[2:]
    return x
def strap(cloth, side):
    pts = V(*[c for p in ((.084, .150, .762), (.098, .170, .840), (.112, .150, .925), (.116, .075, .955), (.117, -.02, .935), (.116, -.105, .875), (.122, -.165, .805), (.142, -.165, .735), (.176, -.105, .685), (.186, -.02, .660), (.168, .062, .652), (.122, .122, .650), (.080, .145, .648)) for c in p]).reshape(-1, 3) * V(side, 1, 1)
    path = spline(pts, 8); d = np.r_[0, np.cumsum(norm(np.diff(path, axis=0)))]; path = np.stack([np.interp(np.linspace(0, d[-1], 58), d, path[:, i]) for i in range(3)], 1).astype(F)
    q, n, w = cloth.near(path); n = unit(smooth(n, 10)); p = smooth(q + n * .0085, 5); arm = np.array([b[:-1] in ('Deltoid', 'Arm', 'Elbow', 'Fore', 'Twist', 'Wrist', 'Hand') for b in cloth.names])
    u = np.linspace(0, 1, len(p)); w = np.where(arm, w * step(.46, .32, u)[:, None], w); w = smooth(w / w.sum(1, keepdims=True), 8)      # below the shoulder the strap stays on the trunk
    end = np.maximum(step(.17, .03, u), step(.86, .975, u))[:, None]; return p, n, np.hstack([w * (1 - end), end])
def harness():
    cloth = Cloth(); parts = []; names = cloth.names + ['Root']
    for side in (1, -1):
        p, n, w = strap(cloth, side); s = np.linspace(0, 1, len(p)); wide = .0225 - .0055 * step(.46, .54, s); m = sweep(p, wide, .0072, WEB, 10, normals=n, power=.62); i = np.r_[np.repeat(np.arange(len(p)), 10), 0, len(p) - 1]; m.w = {k: w[i, j] for j, k in enumerate(names) if w[:, j].max() > .01}; parts.append(m)
        for at, part, rx, rz in ((29, BUCKLE, .0275, .020), (34, TAB, .0205, .0125)):
            d, u, x = frames(p, (0, 0, 1)); y = unit(n[at]); z = unit(d[at] - y * (d[at] @ y)); x = np.cross(z, y); b = turned([(1, -.010), (1.0, .004), (.88, .0095), (.0, .0115)], 18, part); sq = b.v[:, :2]; a = np.arctan2(sq[:, 1], sq[:, 0]); k = norm(sq); c, e = np.cos(a), np.sin(a); c, e = np.sign(c) * np.abs(c) ** .55, np.sign(e) * np.abs(e) ** .55
            b.v = p[at] + x * (c * k * rx)[:, None] + z * (e * k * rz)[:, None] + y * (b.v[:, 2:] + .0045); b = orient(Mesh.join([b]), np.tile(y, (len(b.v), 1)) + (b.v - p[at]) * 30); b.n = smooth_normals(b.v, b.f); b.w = {k_: np.full(len(b.v), w[at, j], F) for j, k_ in enumerate(names) if w[:, j].max() > .01}; parts.append(b)
    return Mesh.join(parts)

# ---------------------------------------------------------------- finish
#            glass ridge lip   door  valve pad   collar lamp stud  web  buckle tab
KIND  = dict(zip((*range(9), WEB, BUCKLE, TAB), (1, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0, 0)))
GLOSS = dict(zip((*range(9), WEB, BUCKLE, TAB), (.80, .46, .50, .55, .50, .16, .50, .30, .55, .10, .55, .50)))
PAINT = dict(zip((*range(9), WEB, BUCKLE, TAB), (V(1, 1, 1), CREAM, CREAM, NAVY, IVORY, NAVY * .92, CREAM, V(1, 1, 1), NAVY * 1.25, NAVY, CREAM, V(.92, .92, .92))))
def paint(T, ao):
    c = np.stack([PAINT[int(k)] for k in T['part']]).astype(F); a = np.clip(ao, 0, 1)[:, None]; warm = np.isin(T['part'], (RIDGE, LIP, VALVE, COLLAR, BUCKLE))[:, None]
    low = np.where(warm, V(.74, .56, .54), V(.50, .50, .58)); c = c * (low + (1 - low) * step(.25, .95, a)); u = T['uvw']
    seam = (T['part'] == WEB) * step(.10, .04, np.abs(np.abs(u[:, 1]) - .74)) * (u[:, 2] > 0) * step(.40, .55, np.modf(u[:, 0] * 46)[0]) * .5; return over(c, CREAM * .9, seam)
def over(a, b, t): return a + (b - a) * np.asarray(t, F)[:, None]
def finish(m, name, size, dye, trees, rig=None):
    ao = relax(m.f, ambient(m.v, m.n, trees, .07), 2); m.on = ao; uv = pack([m], [(0, 0, 1)], size) if rig is not None else coil_uv(m, m.part == GLASS, size); tri, bary = raster(m, uv, size); T = texels(m, tri, bary); img = np.zeros((size, size, 3), F); img[T['y'], T['x']] = paint(T, T['on']); save_png(CAST / f'{name}.png', fill(img, tri >= 0, 12))
    table = lambda d: np.array([d[int(k)] for k in m.part], F); flags = np.stack([table(dye), table(GLOSS)], 1); o = write(name, m, uv, flags, np.ones((len(m.v), 3), F), rig, title='Cut_Bare' if rig is None else name + 'Skin'); export(CAST / f'{name}.fbx', [o, vessel(m)] if rig is None else [o, rig], rig is None); print('WROTE', name, len(m.f)); return uv, flags
def vessel(m):
    """Box round the glass. The game reads the height of the ink column from it."""
    g = m.v[m.part == GLASS]; lo, hi = g.min(0), g.max(0); v = [[(lo, hi)[i >> k & 1][k] for k in range(3)] for i in range(8)]; me = bpy.data.meshes.new('Vessel'); me.from_pydata([list(map(float, p)) for p in v], [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]); o = bpy.data.objects.new('Vessel', me); bpy.context.scene.collection.objects.link(o); return o
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); m = shell_parts(); audit(m, 'shell'); h = harness(); audit(h, 'harness')
    np.savez(WORK / 'tank_raw.npz', v=m.v, f=m.f, n=m.n, part=m.part, uvw=m.uvw, hv=h.v, hf=h.f, hn=h.n, hpart=h.part, huvw=h.uvw, hb=np.array(sorted(h.w)), hw=np.stack([h.w[k] for k in sorted(h.w)], 1))
    trees = [tree(m)]; coat = BVHTree.FromPolygons(P['hoodie_v'].tolist(), P['hoodie_f'].tolist()); m.v -= CHEST; finish(m, 'popo-tank', 512, KIND, [tree(m)]); m.v += CHEST
    lens = m.v[m.part == GLASS] - CHEST; lo, hi = lens.min(0), lens.max(0); print('LENS centre (Unity)', np.round([-(lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2, -(lo[1] + hi[1]) / 2], 4), 'half size', np.round([(hi[0] - lo[0]) / 2, (hi[2] - lo[2]) / 2, (hi[1] - lo[1]) / 2], 4)); hub = m.v[m.part == LAMP].mean(0) - CHEST; print('HUB (Unity)', np.round([-hub[0], hub[2], -hub[1]], 4))
    rig = armature([(k, p, tuple(map(float, J[k]))) for k, p, _ in JOINTS], 'Popo_Rig'); finish(h, 'popo-harness', 256, {WEB: 0, BUCKLE: 0, TAB: 1}, [tree(h), coat], rig)
