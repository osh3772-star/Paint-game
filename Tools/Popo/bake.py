"""Atlases, vertex channels and FBX files for the game. run.ps1 bake.py [fresh] [export]"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import *
from face import face as draw_face
from mathutils import Quaternion
SKELETON = [(k, p, tuple(map(float, TARGET[k]))) for k, p, _ in JOINTS]      # the joints the mesh was fitted to
LUM = V(.28, .53, .19); EYE_Z, HEAD_R, AXIS, FACE = 1.158, .266, .005, 1.15
def lin(c): c = np.asarray(c, F); return np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def blur(img, k, r):
    a, w = img * k[..., None], k.astype(F)
    for ax in (0, 1):
        a = sum(np.roll(a, i, ax) for i in range(-r, r + 1)); w = sum(np.roll(w, i, ax) for i in range(-r, r + 1))
    return a / np.maximum(w, 1e-6)[..., None]
def texture(m, uv, size, paint):
    tri, bary = raster(m, uv, size); T = texels(m, tri, bary); c, a = paint(T); img = np.zeros((size, size, 4), F); img[T['y'], T['x'], :3] = c; img[T['y'], T['x'], 3] = a; k = tri >= 0; return fill(img, k, 12), k
def detail(c, base):
    """Fold shading of the supplied texture without its hue."""
    return np.clip((lin(c) @ LUM) / max(np.median(lin(c)[base] @ LUM), 1e-4), .55, 1.18)
def field(f, uvs, tex, n, rule, rounds=14):
    """Region of the supplied texture as a smooth per-vertex field, so that its border is clean. Zero is the border."""
    q = uvs.mean(1); h, w = tex.shape[:2]; c = tex[np.clip((q[:, 1] * h).astype(int), 0, h - 1), np.clip((q[:, 0] * w).astype(int), 0, w - 1)] / 255.; k = rule(c).astype(F); x = np.zeros(n); m = np.zeros(n)
    for i in range(3): np.add.at(x, f[:, i], k); np.add.at(m, f[:, i], 1)
    return relax(f, (x / np.maximum(m, 1))[:, None], rounds)[:, 0] * 2 - 1
def shoe_paint(hi, uvs, tex):
    """Flat colours of the supplied texture as clean regions: cream leather, navy, white laces, team panels."""
    grey = lambda c: (c.max(1) - c.min(1)) / np.maximum(c.max(1), .02); near_lace = lambda c: (grey(c) < .11) & (c.max(1) > .62)
    x = {k: field(hi.f, uvs, tex, len(hi.v), r, n) for k, r, n in (('dye', lambda c: (c[:, 0] - c[:, 1]) / np.maximum(c[:, 0], .02) > .55, 26), ('navy', lambda c: (c.max(1) < .40) & ((c[:, 0] - c[:, 1]) < .12) | (c[:, 2] > c[:, 0] * 1.04) & (c.max(1) < .62), 26), ('lace', near_lace, 12))}
    under = step(-.55, -.80, hi.n[:, 2]) * step(.034, .022, hi.v[:, 2]); x['navy'] = np.maximum(x['navy'], under * 2 - 1); x['dye'] = np.minimum(x['dye'], 1 - under * 2)
    def f(p):
        hit = hi.near(mirror(p)); e = {k: step(-.10, .10, hi.pick(a, hit)) for k, a in x.items()}; c = np.tile(rgb('fff3df'), (len(p), 1)); c = over(c, rgb('fffdf8'), e['lace']); c = over(c, rgb('22336b'), e['navy']); return c, e['dye'] * (1 - e['navy'])
    return f
def sock_paint(p):
    z = p[:, 2]; rib = 1 - .07 * step(.2, .9, np.cos(np.arctan2(np.abs(p[:, 0]) - .114, p[:, 1] + .0025) * 26)) * step(.216, .224, z); c = np.tile(rgb('fffaf0'), (len(p), 1)) * rib[:, None]; return c, step(.186, .188, z) * step(.206, .204, z)
def paint_body(hi, uvs, tex, leather):
    navy = field(hi.f, uvs, tex, len(hi.v), lambda c: c[:, 2] > c[:, 0] * .95); navy = np.where((hi.v[:, 2] > .40) & (hi.v[:, 2] < .83) & (np.abs(hi.v[:, 0]) < .27), navy, -1)
    def f(T):
        p, part = T['p'], T['part']; c, a = np.zeros((len(p), 3), F), np.zeros(len(p), F); dyed = srgb(np.full((1, 3), .80, F))
        for s, look in ((part == SHOE, lambda s: leather(p[s])), (part == SOCK, lambda s: sock_paint(p[s]))): sc, sd = look(s); c[s] = over(sc, dyed, sd); a[s] = sd
        b = part < SHOE; hit = hi.near(p[b]); x = hi.pick(navy, hit); q = p[b]; leg = (np.abs(q[:, 0]) < .27) & (q[:, 2] < .60); hem = np.where(leg, (q[:, 2] - .436) / .012, -9); blue = np.maximum(step(-.06, .06, x), step(-.15, .15, hem)); band = step(.4, .65, hem) * step(1.75, 1.5, hem); l = lin(sample(tex, uvs, hit)) @ LUM; d = np.where(x > .5, np.clip(l / max(np.median(l[x > .5]), 1e-4), .6, 1.35), 1)[:, None]; cuff = 1 - .30 * step(.34, .24, np.abs(x - .30))
        c[b] = over(np.tile(SKIN_C, (len(x), 1)), over(srgb(lin(NAVY) * 1.15 * d * cuff[:, None]), np.tile(rgb('fff0dc'), (len(x), 1)), band), blue); a[b] = 1 - blue; return c, a
    return f
def paint_hood(hi, uvs, tex, m):
    ink = field(hi.f, uvs, tex, len(hi.v), lambda c: (c[:, 0] - c[:, 1]) / np.maximum(c[:, 0], .02) > .52, 70); v = hi.v
    cord = (norm(relax(hi.f, v, 60) - v) > .0035) & (v[:, 1] < -.10) & (np.abs(v[:, 0]) < .13) & (np.abs(v[:, 0]) > .03) & (v[:, 2] > .70) & (v[:, 2] < .93); ink = np.where(cord, -1, ink)
    arm = sum(x for k, x in m.w.items() if k[:-1] in ('Arm', 'Elbow', 'Fore', 'Twist', 'Wrist')) / sum(m.w.values()); on = np.clip(hi.pick(ink, hi.near(m.v)), -1, 1); on = np.where(arm > np.where((m.v[:, 2] < .785) | (m.v[:, 2] < .85) & (np.abs(m.v[:, 0]) > .135), .10, .38), 1, np.where((arm < .06) & (m.v[:, 2] < .80), -1, on)); ax = V(.7417, 0, -.6707); q = np.column_stack([np.abs(m.v[:, 0]), m.v[:, 1], m.v[:, 2]]) - V(.163, 0, .861); sleeve = norm(q - np.outer(q @ ax, ax)) / .080; trunk = np.hypot(m.v[:, 0] / (.195 - .23 * np.clip(m.v[:, 2] - .70, 0, .1)), (m.v[:, 1] + .042) / .17); on = np.where(m.v[:, 2] < .785, np.where(sleeve < trunk, 1, -1), on); raglan = np.abs(m.v[:, 0]) - (.150 - .62 * np.clip(m.v[:, 2] - .800, 0, .12)); on = np.where((m.v[:, 2] > .795) & (raglan > 0), 1, on); m.on = relax(m.f, on[:, None], 14)[:, 0]
    def f(T):
        hit = hi.near(T['p']); raw = sample(tex, uvs, hit); x = T['on']; dye = step(-.07, .07, x); d1, d0 = detail(raw, x > .5), detail(raw, x < -.5); c = over(srgb(lin(rgb('fff0dc')) * np.clip(d0, .72, 1.05)[:, None]), srgb(np.repeat((.80 * np.clip(d1, .72, 1.12))[:, None], 3, 1)), dye); return c, dye
    return f
def paint_crest(hi, uvs, tex, M):
    def f(T):
        hit = hi.near(T['p']); raw = sample(tex, uvs, hit); cream = np.clip(hi.pick(M['cream'].astype(F), hit), 0, 1); d = np.clip(detail(raw, cream < .5) ** .8, .6, 1.12); c = over(srgb(np.repeat((.80 * d)[:, None], 3, 1)), srgb(lin(rgb('ffe9c6')) * np.minimum(d, 1.05)[:, None]), cream); return c, 1 - cream
    return f
def shade(p, n, trees, reach, floor):
    a = ambient(p, n, trees, reach); return np.clip(floor + (1 - floor) * np.clip(a * 1.18, 0, 1) ** 1.1, 0, 1)
def tint(a): return np.stack([1 - (1 - a) * .80, 1 - (1 - a) * 1.0, 1 - (1 - a) * .92], 1)
def corner(ob, name, data): l = ob.data.uv_layers.new(name=name); l.data.foreach_set('uv', np.ascontiguousarray(data.reshape(-1), F))
def finish(m, uv, title, rig, keys, flags, extra, ao):
    """uv0 atlas, uv1 flags (-1 skin, +1 dye; gloss), uv2 face or sway, colour = occlusion."""
    m.face = flags; ob = build_object(m, uv, title, rig, keys); corner(ob, 'Extra', extra); c = ob.data.color_attributes[0]; c.name = 'Pigment'; rgba = np.column_stack([tint(ao), np.ones(len(ao))]).astype(F); c.data.foreach_set('color', rgba[m.f].ravel()); return ob
def face_uv(m):
    p = m.v; u = HEAD_R * np.arctan2(p[:, 0], -(p[:, 1] - AXIS)); e = np.stack([u, p[:, 2] - EYE_Z], 1)[m.f] / FACE; seam = np.ptp(e[..., 0], 1) > .5; e[seam, :, 0] = 9; return e.astype(F)
def apart(m):
    """Sleeves and trunk get separate charts, so that no texel is shared between dyed and white cloth."""
    side = m.on[m.f].mean(1) > 0; return Mesh(np.vstack([m.v, m.v]), np.where(side[:, None], m.f + len(m.v), m.f), np.vstack([m.n, m.n]), 0)
RAISED = ((-45, 30, -30), (-30, 25, 45)), ((-5, 25, 25), (-20, 20, 30)), ((-15, -20, 5), (-25, 25, 30))
def unfold(m):
    """The armpit is hidden at rest and opens as the arm rises, so its normals are averaged over the game's arm poses (RAISED: left, right, degrees) as level cameras see them."""
    at = TARGET; tot = sum(m.w.values()); share = lambda *ks: sum(m.w[k] for k in ks if k in m.w) / tot; limb = lambda t: share(*(k + t for k in ('Arm', 'Elbow', 'Fore', 'Twist', 'Wrist', 'Hand'))); g = smooth_normals(m.v, m.f) * 1e-3
    for arms in RAISED:
        p = m.v.copy(); B = np.tile(np.eye(3), (len(p), 1, 1))
        for t, r in zip('LR', arms):
            for w, k in ((limb(t), 1), (share('Deltoid' + t), .54)): R = np.array(Quaternion((V(*r) * np.radians(k)).tolist()).to_matrix()); d = m.v - at['Arm' + t]; p = p + w[:, None] * (d @ R.T - d); B = B + w[:, None, None] * (R - np.eye(3))
        n = smooth_normals(p, m.f); tree = BVHTree.FromPolygons(p.tolist(), m.f.tolist()); back = np.einsum('nji,nj->ni', B, n); eye = (p + n * .004).tolist()
        for i in range(12): d = unit(V(np.sin(i * np.pi / 6), np.cos(i * np.pi / 6), (.14, .47)[i % 2])); c = n @ d; ray = Vector(d.tolist()); g = g + np.array([x if x > 0 and tree.ray_cast(Vector(o), ray)[0] is None else 0. for x, o in zip(c, eye)])[:, None] * back
    fold = (limb('L') + limb('R') > .002) & (share('Hips', 'Spine', 'Chest', 'Neck', 'Head', 'CollarL', 'CollarR') > .002); m.n = np.where(fold[:, None], unit(g), m.n).astype(F)
def full():
    P = assemble('fresh' not in sys.argv); b, h, c = P['body'], P['hoodie'], P['crest']; s, hs, look = make_shoes(5200); print('SHOES', len(s.f)); T = lambda m: BVHTree.FromPolygons(m.v.tolist(), m.f.tolist()); tb, th, tc, ts = map(T, (b, h, c, s))
    bs = Mesh.join([b, s]); keys = {k: np.vstack([x, s.v]).astype(F) for k, x in P['keys'].items()}; B, C, H = body(), crest(), hoodie(); M = np.load(DATA / 'crest_mask.npz'); out = {}
    for name, m, trees, floor, size, mk in (('Popo', bs, (tb, th, tc, ts), .50, 2048, lambda: paint_body(Source(B[0], B[1]), B[2], B[3], shoe_paint(hs, *look))), ('locks-popo', c, (tc, tb), .42, 2048, lambda: paint_crest(Source(C[0], C[1]), C[2], C[3], M)), ('outfit-popo', h, (th, tb, tc), .45, 2048, lambda: paint_hood(Source(H[0], H[1]), H[2], H[3], h))):
        paint = mk(); uv = unwrap(apart(m) if m is h else m, size, angle=1.38); img, _ = texture(m, uv, size, paint); ao = shade(m.v, m.n, trees, .20, floor); ao = relax(m.f, ao[:, None], 2)[:, 0]; print('BAKED', name, len(m.f), flush=True); out[name] = (m, uv, img, ao)
    unfold(h); return P, keys, out
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); P, keys, out = full(); import pickle; print('GRIP', P['grip'])
    (DATA / 'baked.pkl').write_bytes(pickle.dumps((keys, out)))
    for n, (m, uv, img, ao) in out.items(): save_png(DATA / f'atlas-{n}.png', img[..., :3], img[..., 3])

def corner_uv(m, a): return np.asarray(a, F)[m.f]
def curl_flat(m):
    """Under a hat the top curl lies down inside the crest."""
    c = m.mask['curl']; v = m.v.copy(); k = c > .02; top = np.percentile(v[(c < .02) & (m.mask['feel'] < .02), 2], 99.8); z = v[:, 2]; v[:, 2] = np.where(k & (z > top - .03), top - .03 - .1 * (z - top + .03), z); return v
def cords(m):
    """Free length of the drawstrings, 0 at the knot and 1 at the tip."""
    v = m.v; hv, hf, *_ = hoodie(); hi = Source(hv, hf); on = (norm(relax(hf, hv, 60) - hv) > .0035) & (hv[:, 1] < -.10) & (np.abs(hv[:, 0]) < .13) & (np.abs(hv[:, 0]) > .03) & (hv[:, 2] > .765) & (hv[:, 2] < .93); z = np.clip((.885 - hv[:, 2]) / (.885 - hv[on, 2].min()), 0, 1) * on; return hi.pick(relax(hf, z[:, None], 3)[:, 0], hi.near(v))
def export(keys, out):
    def scene(): bpy.ops.wm.read_factory_settings(use_empty=True)
    flag = lambda m, a, g: np.column_stack([np.broadcast_to(a, len(m.v)), np.broadcast_to(g, len(m.v))]).astype(F)
    m, uv, img, ao = out['Popo']; scene(); rig = armature(SKELETON, 'Popo_Rig'); s = m.part == SHOE; ob = finish(m, uv, 'PopoSkin', rig, keys, flag(m, np.where(m.part < SHOE, -1., 1.), np.where(s, .35, 0.)), face_uv(m), ao); export_fbx(OUT / 'Popo.fbx', [rig, ob], False)
    m, uv, img, ao = out['outfit-popo']; scene(); rig = armature(SKELETON, 'Popo_Rig'); c = cords(m); print('CORDS', (c > .1).sum()); ob = finish(m, uv, 'Hoodie', rig, None, flag(m, 1., 0.), corner_uv(m, np.column_stack([c, c * 0])), ao); export_fbx(OUT / 'outfit-popo.fbx', [rig, ob], False)
    m, uv, img, ao = out['locks-popo']; scene(); obs = []; k = m.mask; organ = np.where(k['feel'] > k['curl'], k['feel'], -k['curl']); base = m.v
    for cut, v in (('Bare', base), ('Hat', curl_flat(m))):
        m.v = (v - J['Head']).astype(F); obs.append(finish(m, uv, 'Cut_' + cut, None, None, flag(m, 1., .5), corner_uv(m, np.column_stack([k['loose'], organ])), ao))
    f = k['feel'] > .5; q = base[f & (base[:, 0] > 0)] - J['Head']; t = k['feel'][f & (base[:, 0] > 0)]; print('FEELER base', q[t < .6].mean(0).round(3), 'tip', q[t > .93].mean(0).round(3), 'BOUNDS', (base.min(0) - J['Head']).round(3), (base.max(0) - J['Head']).round(3)); export_fbx(OUT / 'locks-popo.fbx', obs, True)
    for n, (_, _, img, _) in out.items(): save_png(OUT / f'{n}.png', img[..., :3], img[..., 3])
if __name__ == '__main__' and 'export' in sys.argv: export(keys, out); print('EXPORTED')
