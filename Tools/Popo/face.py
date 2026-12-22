"""Popo's drawn face. Mirrors PopoFace() in Assets/Resources/PopoFace.hlsl. Units are metres on the unrolled head."""
import numpy as np
H = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def st(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
PIX = .41 / 560
EYE = np.array([.128, 0.]); LINE = H('43201c')
def fw(d): return np.abs(np.gradient(d, axis=1)) + np.abs(np.gradient(d, axis=0))
def on(d): return np.clip(.5 - d / np.clip(fw(d), PIX * .5, PIX * 2.5), 0, 1)
def dome(u, a, b): return np.clip(1 - np.abs(u) ** a, 0, 1) ** b
def face(x, y, skin, gaze=(0, 0), lid=(0, 0), brow=0., smile=1., jaw=.4, resolve=0., worry=0., cheer=0.):
    c = np.broadcast_to(np.asarray(skin, float), x.shape + (3,)).copy()
    def put(col, a): nonlocal c; c = c + (np.asarray(col) - c) * a[..., None]
    sg = np.where(x < 0, -1., 1.); ax = abs(x)
    b = np.exp(-(((ax - .150) / .041) ** 2 + ((y + .080) / .025) ** 2) * 1.05); put(H('ff8a72'), b * (.60 + .14 * smile))
    ex, ey = ax - EYE[0], y; shut = np.where(x < 0, lid[0], lid[1]); A, B = .0525, .0555; ux = ex / A
    squeeze = resolve * (.17 - .20 * ux) + worry * (.08 + .15 * ux); close = np.clip(shut + (1 - shut) * np.clip(squeeze, 0, .5), 0, 1); mood = -.30 + .74 * np.clip(cheer + smile * .12, 0, 1)
    def lid_(u, h): return ((B + h) * dome(u, 2.5, .435) * (1 - .05 * u)) * (1 - close) + (mood * B * (1 - np.minimum(u * u, 1)) - .20 * B + h * dome(u, 2., .5)) * close
    top = lid_(ux, 0); bot = -B * .92 * dome(ux, 2.4, .455); low = bot + (top - bot) * st(.6, 1., close)
    open_ = on(np.maximum(np.maximum(ey - top, low - ey), ex * 0 + (np.abs(ux) - 1) * A)) * st(1., .9, close)
    put(mix(H('fffdf8'), H('d3bcb8'), (st(.022, -.004, top - ey) * .85)[..., None]), open_)
    gx, gy = gaze; k = 1 - .06 * resolve - .05 * worry + .04 * smile; ix = ex + .0060 - gx * sg; iy = ey + .0015 - gy; r = np.sqrt((ix / (.0405 * k)) ** 2 + (iy / (.0470 * k)) ** 2); iris = open_ * on(r - 1)
    t = st(.038, -.042, iy); body = mix(H('5b2410'), H('f79a1e'), (t ** 1.1)[..., None]); body = mix(body, H('ffce57'), (np.exp(-((ix / .021) ** 2 + ((iy + .028) / .0125) ** 2)) * .85)[..., None]); body = mix(H('4a1c10'), body, st(1., .86, r)[..., None])
    put(body, iris); pr = np.sqrt((ix / .0205) ** 2 + ((iy - .003) / .0250) ** 2); put(H('2a0f0d'), iris * on(pr - 1) * .96); put(H('2a0f0d'), iris * st(.030, -.002, top - ey) * .5)
    lx = x - sg * (EYE[0] - .0060) - gx; put([1, 1, 1], open_ * on(np.hypot(lx - .0135, (iy - .0215) / 1.12) - .0108)); put([1, .97, .9], open_ * on(np.hypot(lx + .0160, iy + .0205) - .0050) * .92)
    th = .0125 * (1 - .22 * close); uo = ex / (A + .0062); over = lid_(uo, th) + .0060 * st(.55, 1., uo) * dome(uo, 8., .5); put(LINE, on(np.maximum(np.maximum(ey - over, top - ey), (np.abs(uo) - 1) * A)))
    put(H('a9705a'), on(np.abs(ey - bot + .0008) - .0010) * st(.92, .60, np.abs(ux)) * st(.5, .1, close) * .7); put(H('d58f6e'), on(np.abs(ey - top - .0165) - .0009) * st(.8, .45, np.abs(ux)) * (1 - close) * .5)
    ang = -.06 + .42 * worry - .46 * resolve; bx = ax - .118 + .007 * resolve; by = y - (.0945 + .011 * brow - .015 * resolve + .006 * worry); qx, qy = bx * np.cos(ang) + by * np.sin(ang), by * np.cos(ang) - bx * np.sin(ang); qy = qy + 5.5 * qx ** 2; h = np.maximum(np.abs(qx) - .0140, 0); put(H('a8502c'), on(np.hypot(h, qy) - .0082 - .0012 * np.clip(-qx / .014, -1, 1)))
    happy = np.clip(smile - 1.7 * worry, -1, 1); my = y + .0760 - .004 * resolve; W = (.0215 + .0125 * np.clip(happy, 0, 1)) * (1 - .25 * resolve) * (1 - .22 * worry); m = np.clip(x / W, -1, 1); edge_ = np.abs(x) - W
    line = .0120 * happy * (1 - .45 * np.clip(jaw, 0, 1)) * (m * m - .5); deep = (.0025 + .034 * jaw) * dome(m, 2., .55); inside = np.maximum(np.maximum(my - line, line - deep - my), edge_); gate = st(.05, .16, jaw)
    put(H('7d1d24'), on(inside) * gate); put(H('ff7f78'), on(np.maximum(inside + .0008, (np.hypot(x / (W * .62), (my - line + deep * 1.02) / (deep * .52 + 1e-4)) - 1) * .012)) * gate); put(H('fff8ef'), on(np.maximum(inside + .0006, line - my - .0042 * st(.35, .8, jaw))) * gate * st(.4, .7, jaw))
    put(H('8a3a2c'), on(np.hypot(np.maximum(edge_, 0), my - line) - .0019)); put(H('8a3a2c'), on(np.maximum(np.abs(line - deep - my) - .0011, edge_)) * gate); return np.clip(c, 0, 1)
if __name__ == '__main__':
    from PIL import Image; from pathlib import Path
    root = Path(__file__).resolve().parents[2]; g = np.linspace(-.205, .205, 560); X, Y = np.meshgrid(g, g[::-1] + .000); skin = H('fbdfc6'); show = [dict(), dict(lid=(1, 1), smile=.8, jaw=.1), dict(lid=(1, 1), cheer=1, jaw=1., smile=1, brow=.6), dict(resolve=1, smile=.15, jaw=.0, gaze=(0, -.004)), dict(worry=1, smile=0, jaw=.45, brow=.3), dict(lid=(0, 1), smile=1, jaw=.55, gaze=(.004, 0), brow=.4)]
    W = np.concatenate([np.concatenate([face(X, Y, skin, **s) for s in show[i:i + 3]], 1) for i in (0, 3)], 0); ref = Image.open(root / 'IncomingCrew/Popo/CON_Popo/ref.png').convert('RGB').crop((312, 330, 712, 610)).resize((840, 588)); im = Image.new('RGB', (1680, 1120 + 588), 'white'); im.paste(Image.fromarray((W * 255).astype('u1')), (0, 0)); im.paste(ref, (420, 1120)); im.save(root / 'QA/Popo/face.jpg', quality=90)
