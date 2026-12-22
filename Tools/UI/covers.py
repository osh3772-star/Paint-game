"""Grades the staged shots into the mode covers. python Tools/UI/covers.py <folder with s-match.png …> <out folder>
Shots come from: python Tools/UI/stage.py && bash Tools/UI/shots.sh <build> stage stage 1920x1080 1 -jdStage <abs>/Tools/UI/covers.json"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter

LOOK = {"match": ("Match", (1.0, 1.0, .98), (.93, .97, 1.08)), "campaign": ("Campaign", (1.02, 1.0, .97), (.92, .95, 1.1)), "shore": ("Shore", (1.01, 1.01, .97), (.92, .98, 1.08))}
src, out = sys.argv[1:3]
for name, (file, warm, cool) in LOOK.items():
    im = Image.open(f"{src}/s-{name}.png").convert("RGB")
    im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    luma = (a * (.2126, .7152, .0722)).sum(-1, keepdims=True)
    a = luma + (a - luma) * 1.04
    a = np.clip(a, 0, 1); a = a + (a * a * (3 - 2 * a) - a) * .3
    luma = np.clip((a * (.2126, .7152, .0722)).sum(-1, keepdims=True), 0, 1)
    a = a * (np.array(cool) * (1 - luma) + np.array(warm) * luma)
    bright = np.clip(a - .74, 0, 1)
    a = a + .5 * np.stack([gaussian_filter(bright[..., c], a.shape[0] / 40) for c in range(3)], -1)
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]
    r = np.hypot((x / w - .5) * 1.05, (y / h - .46) * .95)
    a = a * (1 - .5 * np.clip(r - .36, 0, 1) ** 1.2)[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.4, 55, 2))
    pic.save(f"{out}/{file}.jpg", quality=93, subsampling=0)
    print(file, pic.size)
