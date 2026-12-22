"""Before/after sheet: python Tools/look_pair.py <tagA> <tagB> <out.png> m0-wide m0-ink ..."""
import sys
from PIL import Image
a,b,out,*views=sys.argv[1:]
s=Image.new('RGB',(1920,540*len(views)))
for i,v in enumerate(views):
    for j,t in enumerate((a,b)): s.paste(Image.open(f'QA/Look/{t}-{v}.png').convert('RGB').resize((960,540),Image.LANCZOS),(j*960,i*540))
s.save(out)
