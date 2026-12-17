"""GLB scans -> smoothed shells with base-colour samples, no runtime textures."""
import io,json,struct,sys
from pathlib import Path
sys.path[:0]=['QA/SurfaceLib','QA/ArtLib']
import numpy as np, fast_simplification
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
dest=Path('QA/Gear')
dest.mkdir(exist_ok=True)
def read(p):
    f=p.open('rb');f.seek(12)
    n=struct.unpack('<I',f.read(4))[0];f.read(4);a=json.loads(f.read(n));f.read(8);data=f.read()
    def view(i):
        b=a['bufferViews'][i];k=b.get('byteOffset',0)
        return memoryview(data)[k:k+b['byteLength']]
    def attr(k,n):
        d=a['accessors'][a['meshes'][0]['primitives'][0]['attributes'][k]]
        return np.frombuffer(view(d['bufferView']),dtype='<f4').reshape(-1,n)
    v=attr('POSITION',3);uv=attr('TEXCOORD_0',2)
    tx=a['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']
    im=np.asarray(Image.open(io.BytesIO(view(a['images'][a['textures'][tx]['extensions']['EXT_texture_webp']['source']]['bufferView']))).convert('RGB'))
    col=im[(uv[:,1]*len(im)).astype(int)%len(im),(uv[:,0]*im.shape[1]).astype(int)%im.shape[1]]
    return v-(v.min(0)+v.max(0))/2,col
def preview(key,v,col):
    im=Image.new('RGB',(384,145),'#262c38')
    d=ImageDraw.Draw(im)
    for j,(x,y,z) in enumerate([(0,1,2),(2,1,0),(0,2,1)]):
        idx=np.argsort(v[::4,z])*4
        pix=np.full((128,128,3),36,np.uint8)
        pix[(64-v[idx,y]*118).astype(int),(64+v[idx,x]*118).astype(int)]=col[idx]
        im.paste(Image.fromarray(pix),(128*j,0))
    d.text((4,128),key,fill='white')
    im.save(dest/(key+'.png'))
def reduce(key,v,col):
    n=118;pad=7
    coords=np.rint((v+.5)*n).astype(int)+pad
    mask=np.zeros((n+2*pad+1,)*3,bool);mask[tuple(coords.T)]=True
    field=nd.distance_transform_edt(~mask)<(3.4 if key in ('gatling','umbrella-shield') else 2.45)
    labels,_=nd.label(field)
    field=(np.bincount(labels.ravel())[labels]>550)&field
    field=nd.binary_fill_holes(field)
    surf=nd.gaussian_filter(field.astype('f'),1.65 if key in ('gatling','umbrella-shield') else 1.1)
    pts,tri,*_=marching_cubes(surf,.58,allow_degenerate=False)
    pts,tri=fast_simplification.simplify((pts-pad)/n-.5,tri,target_count=7900 if key.startswith(('hair-','outfit-')) else 4400)
    _,nearest=cKDTree(v).query(pts,k=6)
    colors=np.mean((col[nearest]/255)**2.2,axis=1)
    np.savez(dest/(key+'.npz'),v=pts,f=tri,c=colors)
for p in sorted(Path('IncomingCrew').glob('*/*.glb')):
    if p.parent.name=='Parts' and p.stem=='glasses-round':continue
    if len(sys.argv)>1 and p.stem not in sys.argv:continue
    v,c=read(p)
    preview(p.stem,v,c)
    print(p.stem,len(v),flush=True)
    reduce(p.stem,v,c)
