"""Fits the supplied body, crest and hoodie to the crew skeleton (Blender axes, metres)."""
import sys; from pathlib import Path
root = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(root / 'Tools/Neoul')]
from preview import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
DATA = root / 'QA/Popo'
# transitions in proportion to the bones, so short limbs never overlap their own zones
LIMBS['arm'] = (LIMBS['arm'][0], lambda a, b, c: [(a - .24 * (b - a), 'CollarL'), (a + .03 * (b - a), 'DeltoidL'), (a + .34 * (b - a), 'ArmL'), (b - .22 * (b - a), 'ArmL'), (b, 'ElbowL'),
                                                  (b + .23 * (c - b), 'ForeL'), (b + .55 * (c - b), 'TwistL'), (c - .03 * (c - b), 'WristL'), (c + .12 * (c - b), 'HandL')])
LIMBS['leg'] = (LIMBS['leg'][0], lambda a, b, c: [(a - .02, 'Hips'), (a + .34 * (b - a), 'ThighL'), (b - .24 * (b - a), 'ThighL'), (b, 'KneeL'), (b + .24 * (c - b), 'ShinL'), (c - .25 * (c - b), 'ShinL'), (c, 'FootL')])
SEED = dict(CHR_Popo_Body=3, CRS_Popo=1, TOP_Hoodie=1)
DROP, ARM = .135, .93            # shorter legs and arms than the other crew
J['Neck'] = V(0, 0, 1.055); J['Head'] = V(0, 0, 1.290)
HIP0 = float(J['Hips'][2])
for k in J:
    if k[:4] in ('Thig', 'Shin', 'Knee', 'Foot'): J[k] = V(J[k][0], J[k][1], .112 + (J[k][2] - .112) * (HIP0 - DROP - .112) / (HIP0 - .112))
    elif k not in ('Root', 'ToeL', 'ToeR'): J[k] = J[k] - V(0, 0, DROP)
for s in 'LR':
    a = J['Arm' + s].copy()
    for k in ('Fore', 'Elbow', 'Twist', 'Hand', 'Wrist'): J[k + s] = a + (J[k + s] - a) * ARM
TARGET = {k: v.copy() for k, v in J.items()}
AIM = {'Collar': 'Arm', 'Arm': 'Fore', 'Fore': 'Hand', 'Thigh': 'Shin', 'Shin': 'Foot', 'Deltoid': 'Fore', 'Elbow': 'Hand', 'Twist': 'Hand', 'Knee': 'Foot'}

def raw(key):
    d = np.load(DATA / f'{key}_{SEED[key]}.npz'); return d['v'].astype(F), d['f'], d['uv'], d['tex']
def turn(a, b):
    a, b = unit(a), unit(b); v = np.cross(a, b); c = float(a @ b); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def mirrored(j): return {**j, **{k[:-1] + 'R': p * V(-1, 1, 1) for k, p in j.items() if k[-1] == 'L'}}
def swap(w): return {k[:-1] + 'R' if k[-1] == 'L' else k: x for k, x in w.items()}
def pose(kind):
    J.clear(); J.update(kind)

def arm_weight(p, joints, girth):
    """0 on the trunk, 1 on the left arm."""
    a, b, c = joints['ArmL'], joints['ForeL'], joints['HandL']; ax = unit(c - a); s = (p - a) @ ax
    line = a + np.clip(s, 0, 9)[:, None] * ax; r = norm(p - line)
    return step(-.05, .05, s) * step(1.45, 1., r / (girth * (1 + np.clip(s, 0, 1) * 4))) * step(.04, .10, p[:, 0])
def warp(v, w, src, dst, scale, local):
    """Blend one similarity per bone. Bones keep their girth and stretch only along their length."""
    out = np.zeros_like(v); tot = np.zeros(len(v), F)
    for k, x in w.items():
        if not x.any(): continue
        s, t = src[k], dst[k]; base = k[:-1] if k[-1] in 'LR' else k; sc = local.get(base, scale)
        if base in AIM and base not in ('Hand', 'Foot', 'Wrist'):
            n = AIM[base] + k[-1]; a, b = src[n] - s, dst[n] - t; R = turn(a, b); u = unit(a); q = (v - s) * sc; q = q + (q @ u)[:, None] * u * (norm(b) / (norm(a) * sc) - 1); q = q @ R.T
        else: q = (v - s) * sc
        out += x[:, None] * (t + q); tot += x
    return (out / tot[:, None]).astype(F)

def full_weights(p, joints, girth=.075, coat=False, split=None):
    pose(joints); z = lambda k: float(joints[k][2]); h, sp, ch, nk = z('Hips'), z('Spine'), z('Chest'), z('Neck')
    w = hats(p[:, 2], [(h + .01, 'Hips'), (sp, 'Spine'), (ch - .02, 'Chest'), (nk - .01, 'Chest'), (nk + .035, 'Neck')])
    for side in (1, -1):
        q = p * V(side, 1, 1)
        if not coat:
            _, l = limb(q, 'leg'); t = step(h + .035, h - .085, p[:, 2]) * step(-.004, .012, q[:, 0]); w = blend(w, l if side > 0 else swap(l), t)
        _, a = limb(q, 'arm'); w = blend(w, a if side > 0 else swap(a), split(q) if split else arm_weight(q, joints, girth) * np.where((q - joints['ArmL'])[:, 2] < -.06, step(.160, .176, q[:, 0]), 1))
    return w

def soften(v, f, at, r, rounds):
    """Relaxes a small area. Removes the supplied nose bead, which reads as a blemish under a drawn face."""
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.vstack([e, e[:, ::-1]]); near = norm(v - at) < r * 1.4; e = e[near[e[:, 0]]]; k = np.maximum(np.bincount(e[:, 0], minlength=len(v)), 1); t = step(r, r * .55, norm(v - at)); v = v.copy()
    for _ in range(rounds): m = np.stack([np.bincount(e[:, 0], v[e[:, 1], i], len(v)) for i in range(3)], 1) / k[:, None]; v = np.where(t[:, None] > 0, v + (m - v) * t[:, None] * .8, v).astype(F)
    return v
# ---- measured joints of the supplied meshes, scaled to metres first
BS = .72
def body():
    v, f, uv, tex = raw('CHR_Popo_Body'); c = (v.min(0) + v.max(0)) / 2; v = soften(v - V(c[0], 0, 0), f, V(0, -.348, .419), .085, 60); m = v * BS
    P = lambda x, y, z: V(x, y, z) * BS
    src = mirrored({'Root': P(0, 0, -1), 'Hips': P(0, .01, -.38), 'Spine': P(0, .01, -.24), 'Chest': P(0, .01, -.08), 'Neck': P(0, .01, .135), 'Head': P(0, 0, .56),
        'CollarL': P(.07, .005, .05), 'ArmL': P(.215, .004, .025), 'ForeL': P(.344, -.004, -.080), 'HandL': P(.478, -.030, -.203),
        'ThighL': P(.121, -.012, -.38), 'ShinL': P(.146, -.018, -.61), 'FootL': P(.163, .010, -.855), 'ToeL': P(.205, -.12, -.95)})
    for s in 'LR':
        for a, b in (('Deltoid', 'Arm'), ('Elbow', 'Fore'), ('Twist', 'Fore'), ('Wrist', 'Hand'), ('Knee', 'Shin')): src[a + s] = src[b + s]
    w = full_weights(m, src); t = step(.150 * BS, .225 * BS, m[:, 2]); w = blend(w, {'Head': np.ones(len(m), F)}, t)
    dst = {**TARGET, 'Head': V(0, .004, 1.217)}
    out = warp(m, w, src, dst, 1., {'Head': HEADS / BS, 'Hand': .70, 'Wrist': .9, 'Foot': .9}); pose(TARGET)
    k = w['Head'][:, None]; c = V(0, 0, 1.215); low = step(1.24, 1.06, out[:, 2]); S = np.stack([1.13 + .11 * low, 1.09 + .03 * low, np.full(len(out), 1.02)], 1); out = (out + k * (out - c) * (S - 1)).astype(F)
    return out, f, uv, tex, w, v
HEADS = .70
def slim(v, w):
    """Sleeves narrower than the arm is long, or a bent elbow turns them inside out."""
    v = v.copy()
    for s, x in (('L', 1), ('R', -1)):
        a, e, h = (J[k + s] for k in ('Arm', 'Fore', 'Hand')); k = sum(w[n + s] for n in ('Arm', 'Elbow', 'Fore', 'Twist', 'Wrist', 'Hand') if n + s in w); L1, L2 = float(norm(e - a)), float(norm(h - e))
        t1 = np.clip((v - a) @ unit(e - a), 0, L1); t2 = np.clip((v - e) @ unit(h - e), 0, L2 * 1.2); c1 = a + t1[:, None] * unit(e - a); c2 = e + t2[:, None] * unit(h - e); far = norm(v - c2) < norm(v - c1); c = np.where(far[:, None], c2, c1); t = np.where(far, L1 + t2, t1); d = v - c; r = norm(d)
        cap = np.interp(t, [0, .07, .16, .24, .31, .37, .45], [.20, .105, .070, .070, .072, .056, .054]); soft = np.where(r > cap * .75, cap * .75 + cap * .25 * np.tanh((r - cap * .75) / (cap * .25)), r)
        g = step(.35, .85, k) * step(.02, .09, t); v = v + d * ((soft / np.maximum(r, 1e-6) - 1) * g)[:, None]
    return v.astype(F)
def hoodie(scale=.462):
    v, f, uv, tex = raw('TOP_Hoodie'); m = v * scale; P = lambda x, y, z: V(x, y, z) * scale
    src = mirrored({'Hips': P(0, .02, -.52), 'Spine': P(0, .02, -.30), 'Chest': P(0, .02, .0), 'Neck': P(0, .02, .30),
        'CollarL': P(.10, .02, .19), 'ArmL': P(.34, .02, .165), 'ForeL': P(.66, .0, -.12), 'HandL': P(.945, -.02, -.44)})
    for s in 'LR':
        for a, b in (('Deltoid', 'Arm'), ('Elbow', 'Fore'), ('Twist', 'Fore'), ('Wrist', 'Hand')): src[a + s] = src[b + s]
    full = {**TARGET, **src}; 
    def split(q):       # the seam between sleeve and side panel: tight at the armpit, wide over the shoulder
        x, z = q[:, 0] / scale, q[:, 2] / scale; at = np.interp(z, [-.25, 0, .2, .32], [.455, .47, .40, .35]); half = np.interp(z, [-.26, -.16, .05, .25], [.010, .075, .12, .15]); return step(at - half, at + half, x)
    w = full_weights(m, full, coat=True, split=split)
    dst = {**TARGET, 'Hips': TARGET['Spine'] - V(0, 0, .055 + .0), 'Spine': TARGET['Spine'] + V(0, 0, .035), 'Neck': TARGET['Neck'] - V(0, 0, .0)}
    out = warp(m, w, src, dst, 1., {}); pose(TARGET)
    return slim(out, w), f, uv, tex, w, v
def crest(scale=.455 * V(1.135, 1.08, 1.03), at=(0, .045, 1.252)):
    v, f, uv, tex = raw('CRS_Popo'); c = (v.min(0) + v.max(0)) / 2; return bob(v * scale - V(c[0] * scale[0], 0, 0) + V(*at)), f, uv, tex, v
def bob(p):
    """Short at the back and sides, so that the player, who sees her from behind, sees the arms and the tool."""
    ramp = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    x, y, z = p[:, 0], p[:, 1] - .03, p[:, 2]; r = np.hypot(x, y); w = ramp(38, 92, np.degrees(np.abs(np.arctan2(x, -y))))
    k = 1 - .42 * w * ramp(1.52, 1.18, z); q = np.where(r > .25, .25 + (r - .25) * k, r) / np.maximum(r, 1e-6)
    return np.stack([x * q, y * q + .03, np.where(z < 1.2, 1.2 - (1.2 - z) * (1 - .32 * w), z)], 1).astype(p.dtype)

def colour(f, uv, tex, n):
    """Vertex colour picked from the supplied texture."""
    h, w = tex.shape[:2]; q = uv.reshape(-1, 2); c = tex[np.clip((q[:, 1] * h).astype(int), 0, h - 1), np.clip((q[:, 0] * w).astype(int), 0, w - 1)] / 255.
    out = np.zeros((n, 3)); k = np.zeros(n); np.add.at(out, f.ravel(), c); np.add.at(k, f.ravel(), 1); return (out / np.maximum(k, 1)[:, None]).astype(F)
def show(v, f, c, name):
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    a = me.color_attributes.new(name='c', type='FLOAT_COLOR', domain='POINT'); a.data.foreach_set('color', np.column_stack([np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), np.ones(len(c))]).astype(F).ravel()); me.shade_smooth()
    m = bpy.data.materials.new(name); t = m.node_tree; n = t.nodes.new('ShaderNodeVertexColor'); n.layer_name = 'c'; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); t.links.new(n.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55; me.materials.append(m); return o
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    v, f, uv, tex, w, _ = body(); show(v, f, colour(f, uv, tex, len(v)), 'body'); print('BODY', v.min(0), v.max(0))
    v, f, uv, tex, w, _ = hoodie(); show(v, f, colour(f, uv, tex, len(v)), 'hoodie'); print('HOOD', v.min(0), v.max(0))
    v, f, uv, tex, _ = crest(); show(v, f, colour(f, uv, tex, len(v)) * V(1, .5, .35), 'crest'); print('CREST', v.min(0), v.max(0))
    cam = studio(); o = DATA
    for i, (d, t, h) in enumerate((((0, -1, .04), (0, 0, .83), 1.75), ((.65, -1, .1), (0, 0, .83), 1.75), ((1, 0, .02), (0, 0, .83), 1.75), ((-.4, 1, .2), (0, 0, .83), 1.75))): shoot(cam, o / f'fit{i}.png', t, d, h, (480, 720))
    bpy.data.objects['crest'].hide_render = True; bpy.data.objects['hoodie'].hide_render = True
    shoot(cam, o / 'fit4.png', (0, 0, .83), (0, -1, .04), 1.75, (480, 720)); shoot(cam, o / 'fit5.png', (0, 0, .83), (1, 0, .04), 1.75, (480, 720))
