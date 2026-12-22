"""Contact sheets of QA/Crew<body>: python Tools/Popo/crew.py [body]"""
import sys, glob, re, os
from PIL import Image, ImageDraw
d = f'QA/Crew{sys.argv[1] if len(sys.argv) > 1 else 3}'; sets = {}
for f in sorted(glob.glob(d + '/*.png')):
    n = os.path.basename(f)[:-4]; g = re.match(r'(step\d_\d|take|kit|arm|bend|wear|face|cheer|stand|foot|leap)', n).group(1); sets.setdefault('step' if 0 else g, []).append((n, f))
for g, fs in sets.items():
    c = {'kit': 8, 'wear': 6, 'take': 10, 'arm': 8, 'bend': 6, 'leap': 8}.get(g, 5); s = 300; r = -(-len(fs) // c); o = Image.new('RGB', (c * s, r * s))
    for i, (n, f) in enumerate(fs):
        o.paste(Image.open(f).convert('RGB').resize((s, s), Image.LANCZOS), (i % c * s, i // c * s)); ImageDraw.Draw(o).text((i % c * s + 5, i // c * s + 4), n, fill='white')
    o.save(f'{d}/{g}.jpg', quality=90)
print(sorted(sets))
