"""Contact sheet. python Tools/UI/sheet.py out.jpg cols width pic..."""
import sys, os
from PIL import Image, ImageDraw
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
tiles = []
for p in sys.argv[4:]:
    im = Image.open(p).convert("RGB"); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    ImageDraw.Draw(im).text((8, 6), os.path.basename(os.path.dirname(p)) + "/" + os.path.basename(p), fill=(255, 255, 0))
    tiles.append(im)
rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
sheet = Image.new("RGB", (cols * w, sum(max(t.height for t in r) for r in rows)))
y = 0
for r in rows:
    for i, t in enumerate(r): sheet.paste(t, (i * w, y))
    y += max(t.height for t in r)
sheet.save(out, quality=90)
