"""Film strips from the feel set. python Tools/UI/reel.py out.jpg width tag[=name][,tag[=name]] label:x,y,w,h:ms,ms,... [more rows]
Each row takes the frame nearest to each age. Two tags put the first above the second. Boxes are in 1920x1080 pixels."""
import glob, re, sys
from PIL import Image, ImageDraw
out, wide, tags = sys.argv[1], int(sys.argv[2]), [t.split("=") for t in sys.argv[3].split(",")]
rows = []
for spec in sys.argv[4:]:
    label, box, ages = spec.split(":")
    x, y, w, h = map(int, box.split(","))
    for tag, *name in tags:
        have = {int(re.search(r"-(\d{4})\.jpg$", p).group(1)): p for p in glob.glob(f"QA/UI/{tag}/s-{label}-????.jpg")}
        row = []
        for age in map(int, ages.split(",")):
            if not have: continue
            near = min(have, key=lambda a: abs(a - age))
            im = Image.open(have[near]).convert("RGB")
            k = im.width / 1920
            im = im.crop([round(v * k) for v in (x, y, x + w, y + h)]).resize((wide, round(wide * h / w)), Image.LANCZOS)
            d = ImageDraw.Draw(im); d.rectangle((0, 0, 170, 14), fill=(0, 0, 0)); d.text((4, 1), f"{name[0] if name else tag} {label} {near} ms", fill=(255, 255, 0))
            row.append(im)
        if row: rows.append(row)
sheet = Image.new("RGB", (max(len(r) for r in rows) * wide, sum(r[0].height for r in rows)))
y = 0
for r in rows:
    for i, im in enumerate(r): sheet.paste(im, (i * wide, y))
    y += r[0].height
sheet.save(out, quality=90)
