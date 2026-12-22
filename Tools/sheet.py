"""Contact sheet: python Tools/sheet.py <out.jpg> <columns> <cell width> file..."""
import sys
from PIL import Image
out,cols,w,*files=sys.argv[1:]
cols=int(cols);w=int(w);h=w*9//16
s=Image.new('RGB',(cols*w,h*-(-len(files)//cols)))
for i,f in enumerate(files): s.paste(Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS),(i%cols*w,i//cols*h))
s.save(out,quality=92)
