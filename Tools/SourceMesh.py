"""Source-index reduction and guttered texture bake. No fitted or procedural replacement surfaces."""
from pathlib import Path
import sys,subprocess,hashlib,json,io,struct
sys.path[:0]=['QA/ArtLib','QA/SurfaceLib']
from PIL import Image,ImageDraw
import numpy as np
from scipy.spatial import cKDTree
from Refit.catalog import files, models as fitted
base=Path('IncomingCrew')
directory=Path('QA/Original');directory.mkdir(parents=True,exist_ok=True)
dest=Path('Assets/Resources/Cast');dest.mkdir(parents=True,exist_ok=True)
def read(p):
    f=p.open('rb')
    magic,version,length,n,_=struct.unpack('<5I',f.read(20))
    assert magic==0x46546c67 and version==2 and length==p.stat().st_size,p
    a=json.loads(f.read(n));f.read(8);data=f.read()
    def view(i):
        b=a['bufferViews'][i];k=b.get('byteOffset',0)
        return memoryview(data)[k:k+b['byteLength']]
    m=a['meshes'][0]['primitives'][0]
    def attr(k,n):
        d=a['accessors'][m['attributes'][k]]
        return np.frombuffer(view(d['bufferView']),dtype='<f4',offset=d.get('byteOffset',0)).reshape(-1,n)
    v=attr('POSITION',3);uv=attr('TEXCOORD_0',2)
    tx=a['textures'][a['materials'][m['material']]['pbrMetallicRoughness']['baseColorTexture']['index']]
    src=tx['source'] if 'source' in tx else tx['extensions']['EXT_texture_webp']['source']
    im=np.asarray(Image.open(io.BytesIO(view(a['images'][src]['bufferView']))).convert('RGB'))
    col=im[(uv[:,1]*len(im)).astype(int)%len(im),(uv[:,0]*im.shape[1]).astype(int)%im.shape[1]]
    return v-(v.min(0)+v.max(0))/2,col
def preview(key,v,col):
    im=Image.new('RGB',(900,325),'#262c38')
    for j,(x,y,z) in enumerate([(0,1,2),(2,1,0),(0,2,1)]):
        idx=np.argsort(v[:,z])
        pix=np.full((300,300,3),36,np.uint8)
        pix[(150-v[idx,y]*286).astype(int),(150+v[idx,x]*286).astype(int)]=col[idx]
        im.paste(Image.fromarray(pix),(300*j,0))
    ImageDraw.Draw(im).text((6,301),key,fill='white')
    im.save(directory/(key+'.png'))
def bake(key,v,col,faces):
    # Orient each tile along its longest edge for consistent density.
    tri=v[faces]
    longest=np.linalg.norm(tri-np.roll(tri,-1,axis=1),axis=2).argmax(1)
    corners=(longest[:,None]+np.array([0,1,2]))%3
    tri=v[np.take_along_axis(faces,corners,axis=1)]
    side=2048 if len(faces)>11500 else 1024
    tile=min(16,int(side/np.ceil(np.sqrt(len(tri)))))
    width=side//tile
    i=np.arange(len(tri))
    anchor=np.column_stack((i%width,i//width))*tile
    uv=(anchor[:,None,:]+np.array([[1.5,1.5],[tile-1.5,1.5],[1.5,tile-1.5]]))/side
    uv[:,:,1]=1-uv[:,:,1]
    uv=np.take_along_axis(uv,np.argsort(corners,axis=1)[:,:,None],axis=1)
    yy,xx=np.mgrid[:tile,:tile]
    b=np.maximum(0,(np.column_stack((xx.ravel(),yy.ravel()))-1)/(tile-3))
    b/=np.maximum(1,b.sum(1,keepdims=True))
    w=np.column_stack((1-b.sum(1),b)).astype('f')
    tree=cKDTree(v)
    atlas=np.zeros((side,side,3),np.uint8)
    for start in range(0,len(i),1250):
        sl=slice(start,start+1250)
        q=w@tri[sl]
        _,idx=tree.query(q,k=1,workers=5)
        y=anchor[sl,1,None]+yy.ravel()
        x=anchor[sl,0,None]+xx.ravel()
        atlas[y,x]=col[idx]
    # A donor study has neither the fitted UVs nor the alpha mask for skin tones.
    path=directory/(key+'-legacy.png') if key in fitted else dest/(key+'.png')
    Image.fromarray(atlas).save(path,compress_level=1)
    return uv
def load(key):
    name=files.get(key,key)+'.glb'
    choices=[Path('..',group,name) for group in ('Characters/originals','Parts','Weapons')]
    choices.extend(base/group/name for group in ('Original','Parts2','Parts','Weapons'))
    p=next((f for f in choices if f.is_file()),None)
    if p is None:raise FileNotFoundError(name)
    v,c=read(p)
    preview(key,v,c)
    cache=directory/(key+'.idx')
    target=20200 if key in ('Octoling','Inkling','InklingVariant') else 9700 if key in ('Smallfry','InkGun') else 2300 if key in ("bomb","bounce-bomb","sticky-bomb","mine","smoke-canister") else 6400
    subprocess.run(['node','Tools/Simplify.mjs',str(p),str(cache),str(target)],check=True)
    faces=np.fromfile(cache,dtype=np.uint32).reshape(-1,3)
    uv=bake(key,v,c,faces)
    ids,f=np.unique(faces.ravel(),return_inverse=True)
    pts=v[ids][:,[0,2,1]]*[1,-1,1]
    np.savez(directory/(key+'.npz'),v=pts,col=c[ids],f=f.reshape(-1,3),uv=uv,ids=ids,sha=hashlib.sha256(p.read_bytes()).hexdigest(),n=len(v))
if __name__=='__main__':
    for key in sys.argv[1:]:load(key)
