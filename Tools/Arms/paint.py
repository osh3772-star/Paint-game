"""Printed trim for the hand tools: python Tools/Arms/paint.py
Every texture shares one layout. Bottom eighth: plain. Next quarter: two labels. Rest: wrap around the main revolved part."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
root = Path(__file__).resolve().parents[2]
cast = root / 'Assets/Resources/Cast'
S = 1024; K = 2                                  # drawn at twice the size
NAVY, IVORY, LEMON, LIME = (26, 30, 58), (250, 246, 226), (255, 222, 36), (208, 255, 48)
fonts = sorted((root / 'Assets/Resources/Fonts').glob('*.[to]tf'))
font = lambda s: ImageFont.truetype(str(fonts[0]), s)


def text(word, size, ink, weight=0):
    f = font(size); a, b, c, d = f.getbbox(word, stroke_width=weight); im = Image.new('RGBA', (c - a + 4, d - b + 4), (0, 0, 0, 0)); ImageDraw.Draw(im).text((2 - a, 2 - b), word, font=f, fill=ink, stroke_width=weight, stroke_fill=ink); return im


def waves(w, h, ink, n=3):
    from math import sin, pi
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); t = h / (2 * n)
    for i in range(n): d.line([(x, t * (2 * i + 1) + .32 * t * sin(x / w * 4 * pi)) for x in range(int(t / 2), int(w - t / 2))], fill=ink, width=int(t * .82), joint='curve')
    return im


def label(word, small, stripe):
    w, h = 512, 256; im = Image.new('RGBA', (w, h), IVORY); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 92, h), fill=stripe); im.alpha_composite(waves(68, 120, NAVY), (12, 68))
    t = text(word, 104, NAVY, 3); t.thumbnail((372, 118)); im.alpha_composite(t, (112, 34)); u = text(small, 38, NAVY, 1); u.thumbnail((250, 40)); im.alpha_composite(u, (114, 176))
    x = 392
    for k in (5, 3, 8, 3, 5, 10, 3, 6): d.rectangle((x, 172, x + k, 218), fill=NAVY); x += k + 5
    return im


def sheet(name, cells=(), wrap=None, tint=(255, 255, 255)):
    im = Image.new('RGBA', (S, S), (255, 255, 255, 255)); d = ImageDraw.Draw(im)
    for i, c in enumerate(cells): im.paste(c, (i * 512, S * 5 // 8))
    if wrap: im.paste(wrap, (0, 0))
    im.convert('RGB').resize((S // K, S // K), Image.LANCZOS).save(cast / f'{name}.png', optimize=True)


def jacket():
    w, h = S, S * 5 // 8; im = Image.new('RGBA', (w, h), LEMON); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 70), fill=NAVY)
    for x in range(-80, w + 80, 64): d.polygon([(x, 70), (x + 32, 70), (x + 62, 0), (x + 30, 0)], fill=LEMON)
    d.rectangle((0, 70, w, 84), fill=NAVY); d.rectangle((0, h - 74, w, h - 58), fill=IVORY); d.rectangle((0, h - 58, w, h), fill=NAVY)
    for u, turn in ((.75, 90), (.25, -90)):
        s = Image.new('RGBA', (430, 210), (0, 0, 0, 0)); t = text('08', 190, NAVY, 5); t.thumbnail((190, 170)); s.alpha_composite(t, (6, 18)); s.alpha_composite(waves(196, 116, NAVY), (218, 16)); m = text('TIDE PUMP', 44, NAVY, 1); m.thumbnail((196, 44)); s.alpha_composite(m, (220, 148))
        s = s.rotate(turn, expand=True); im.alpha_composite(s, (int(u * w - s.width / 2), int(h / 2 - s.height / 2)))
    return im


def gingham():
    w, h = S, S * 5 // 8; im = Image.new('RGBA', (w, h)); px = im.load(); nx, ny = 20, 16
    for y in range(h):
        for x in range(w):
            a, b = int(x * nx / w) & 1, int(y * ny / h) & 1; v = (255, 214, 158)[a + b]; px[x, y] = (v, v, v, 255)
    return im


if __name__ == '__main__':
    sheet('InkGun', (), jacket()); sheet('roller', (), gingham())
    sheet('shooter', [label('FOGHORN', 'HARBOR WORKS 12', (255, 138, 176))]); sheet('charger', [label('PRISM', 'DRAFTING No.7', (92, 190, 255))])
    sheet('dual-pistols', [label('CITRUS', 'FRESH PRESSED', (255, 168, 28))])
    for n in ('bucket', 'gatling', 'bow', 'umbrella-shield', 'brush', 'sword', 'bomb', 'bounce-bomb', 'sticky-bomb', 'mine', 'smoke-canister'): Image.new('RGB', (32, 32), (255, 255, 255)).save(cast / f'{n}.png')
