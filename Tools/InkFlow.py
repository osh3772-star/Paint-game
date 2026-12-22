"""Bake the periodic slope/height/bubble data used only for ink reflections.
Run from the project directory with numpy, scipy and Pillow (Refit dependencies).
"""
from pathlib import Path
import sys
sys.path.extend(['QA/ArtLib','QA/RigLib'])
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image

def bake(size=256):
    rng=np.random.default_rng(2073)
    y,x=np.indices((size,size),dtype=float)
    def smooth(sigma):
        a=gaussian_filter(rng.normal(size=x.shape),sigma,mode='wrap')
        return (a-a.mean())/a.std()
    # Warp the long waves first, then superimpose small details. No seam when tiled.
    coord=[y+4*smooth(16),x+5*smooth(14)]
    waves=map_coordinates(smooth((10,16))+.47*smooth(5),coord,mode='grid-wrap')
    h=waves+.095*smooth(2.5)
    bubbles=np.zeros_like(x)
    for _ in range(38):
        u,v=rng.uniform(0,size,2)
        for i in range(rng.integers(1,4)):
            radius=rng.uniform(1.9,4.2) if not i else rng.uniform(1.1,2.4)
            u+=rng.normal()*8
            v+=rng.normal()*8
            px=(x-u+size/2)%size-size/2
            py=(y-v+size/2)%size-size/2
            r=np.sqrt(px**2+py**2)/radius
            bubbles=np.maximum(bubbles,np.clip(1-r*r,0,1))
    h+=.61*bubbles
    # PNG scanlines run toward negative V. Store the tangent-space slope with UV sign.
    slopes=[(np.roll(h,1,a)-np.roll(h,-1,a))*(1 if a==1 else -1) for a in (1,0)]
    data=np.stack([.5+slopes[0]*.63,.5+slopes[1]*.63,.5+h*.151,bubbles],axis=-1)
    return (np.clip(data,0,1)*255+.5).astype(np.uint8)

if __name__=='__main__':
    Image.fromarray(bake()).save(Path('Assets/Resources/InkFlow.png'))
