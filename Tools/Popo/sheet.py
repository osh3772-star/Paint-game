from PIL import Image
import sys
from pathlib import Path
d = Path(__file__).resolve().parents[2] / 'QA/Popo'; n = int(sys.argv[2]); cols = int(sys.argv[3]) if len(sys.argv) > 3 else n
a = [Image.open(d / f'{sys.argv[1]}{i}.png').convert('RGB') for i in range(n)]; w, h = a[0].size; rows = -(-n // cols)
W = Image.new('RGB', (w * cols, h * rows)); [W.paste(x, (i % cols * w, i // cols * h)) for i, x in enumerate(a)]; W.thumbnail((2000, 1600)); W.save(d / f'{sys.argv[1]}.jpg', quality=88)
