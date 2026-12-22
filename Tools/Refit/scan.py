"""Read the supplied GLBs in Blender coordinates and keep a hash-keyed surface cache.
All tools run from the JellyDrift directory. The local libraries stay outside Assets.
"""
from pathlib import Path
import sys, hashlib, struct, json, io, math
sys.path[:0] = ['QA/ArtLib', 'QA/RigLib', 'Tools']
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, distance_transform_edt
from scipy.spatial.transform import Rotation
from catalog import players, files
out = Path('QA/Rig')
out.mkdir(exist_ok=True, parents=True)
art = Path('Art/Cast')
dest = Path('Assets/Resources/Cast')
height = dict(zip(players,(1.62,1.60,1.59)))
def source(k):
    name=files.get(k,k)+'.glb'
    for folder in ['QA/Tide/VM','QA/Tide/Raw','../Characters/originals','../Parts','../Weapons','IncomingCrew/Original',
                   'IncomingCrew/Parts','IncomingCrew/Parts2','IncomingCrew/Weapons']:
        p=Path(folder,name)
        if p.is_file():return p
    raise FileNotFoundError(name)

def raw(k, force=False):
    p=source(k)
    cache=out/(k+'_source.npz')
    blob=p.read_bytes()
    digest=hashlib.sha256(blob).hexdigest()
    if not force and cache.exists():
        saved=np.load(cache)
        if 'hash' in saved and saved['hash'].item()==digest:return saved
        saved.close()
    magic,ver,size,n,_=struct.unpack_from('<5I',blob)
    assert magic==0x46546c67 and size==len(blob) and ver==2
    data=memoryview(blob)[28+n:]
    info=json.loads(blob[20:20+n])
    def view(i):
        b=info['bufferViews'][i]
        a=b.get('byteOffset',0)
        return data[a:a+b['byteLength']]
    def access(i):
        a=info['accessors'][i]
        dim={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
        return np.frombuffer(view(a['bufferView']),dtype=dtype,count=a['count']*dim,offset=a.get('byteOffset',0)).reshape(-1,dim)
    prim=info['meshes'][0]['primitives'][0]
    tri=access(prim['indices']).reshape(-1,3)
    pts=access(prim['attributes']['POSITION'])
    uv=access(prim['attributes']['TEXCOORD_0'])
    tex=info['textures'][info['materials'][prim['material']]['pbrMetallicRoughness']['baseColorTexture']['index']]
    tid=tex['source'] if 'source' in tex else tex['extensions']['EXT_texture_webp']['source']
    pixels=np.asarray(Image.open(io.BytesIO(view(info['images'][tid]['bufferView']))).convert('RGB'))
    c=pixels[(uv[:,1]*len(pixels)).astype(int)%len(pixels),(uv[:,0]*pixels.shape[1]).astype(int)%pixels.shape[1]]
    pts=(pts-(pts.min(0)+pts.max(0))*.5)[:,[0,2,1]]*np.array([1,-1,1],np.float32)
    if k in height:
        pts*=height[k]/np.ptp(pts[:,2])
        pts[:,2]-=pts[:,2].min()
    # Weld only position duplicates. Original IDs survive subdivision recovery.
    _,id0,remap=np.unique(np.ascontiguousarray(pts).view('V12').ravel(),return_index=True,return_inverse=True)
    f=remap[tri].astype('i')
    f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0])]
    np.savez(cache,v=pts[id0],f=f,c=c[id0],id=id0,hash=digest)
    return np.load(cache)

def project(v,c,axes,center,scale,w=500,h=500,grid=False,fill=3):
    u,z,d=axes
    x,y,depth=v[:,abs(u)-1]*np.sign(u),v[:,abs(z)-1]*np.sign(z),v[:,abs(d)-1]*np.sign(d)
    px=((x-center[0])*scale+w/2).astype(int)
    py=(h/2-(y-center[1])*scale).astype(int)
    ok=(px>=0)&(px<w)&(py>=0)&(py<h)
    ids=np.flatnonzero(ok)
    ids=ids[depth[ids].argsort()]
    col=np.full((h,w,3),[25,32,44],dtype='uint8')
    col[py[ids],px[ids]]=c[ids]
    if fill:
        empty=np.ones((h,w),bool);empty[py[ids],px[ids]]=False
        dist,near=distance_transform_edt(empty,return_indices=True)
        mask=empty&(dist<fill)
        col[mask]=col[near[0][mask],near[1][mask]]
    im=Image.fromarray(col)
    if grid:
        dr=ImageDraw.Draw(im,'RGBA')
        for i in range(-30,31):
            x=w/2+(i*.1-center[0])*scale
            y=h/2-(i*.1-center[1])*scale
            dr.line((x,0,x,h),fill=(210,240,255,62))
            dr.text((x,1),str(i),fill='white')
            dr.line((0,y,w,y),fill=(210,240,255,62))
            dr.text((1,y),str(i),fill='white')
    return im

def profile(k,center=(0,0,0),scale=470,grid=True,w=500,h=500,v=None,c=None):
    if v is None:
        data=raw(k)
        v,c=data['v'],data['c']
    x,y,z=center
    s=Image.new('RGB',(w*3,h))
    for i,(axes,cen) in enumerate([((1,3,-2),(x,z)),((2,3,1),(y,z)),((1,2,3),(x,y))]):
        s.paste(project(v,c,axes,cen,scale,w,h,grid),(w*i,0))
    s.save(out/(k+'_profile.png'))
if __name__=='__main__':
    for k in sys.argv[1:] or list(players):
        data=raw(k)
        print(k,data['v'].shape,data['f'].shape,flush=True)
        if k in players:
            profile(k,(0,0,.8),400,w=810,h=690)
        else:profile(k)
