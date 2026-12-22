"""Shared mesh builder. Positions, seams and named joint weights are authored before FBX export."""
from scan import *
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
import trimesh

def norm(a):
    return a/np.maximum(1e-9,np.linalg.norm(a,axis=-1,keepdims=True))
def ramp(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def rgb(c):
    return np.array(Image.new('RGB',(1,1),c).getpixel((0,0)) if isinstance(c,str) else c,float)
def mix(a,b,t):
    f=np.asarray(t)[...,None]
    return rgb(a)*(1-f)+rgb(b)*f
def radii(rows,z):
    a=np.asarray(rows)
    return PchipInterpolator(a[:,0],a[:,1:])(np.clip(z,a[0,0],a[-1,0]))
def regular(z,cols,fn):
    Z,A=np.meshgrid(z,np.linspace(-np.pi,np.pi,cols,endpoint=False),indexing='ij')
    x,y=fn(Z.ravel(),A.ravel())
    return np.column_stack([x,y,Z.ravel()])
def grid(n,m,loop=True,cap=True):
    ids=np.arange(n*m).reshape(n,m)
    a=ids[:-1].ravel();b=np.roll(ids,-1,axis=1)[:-1].ravel()
    if not loop:a,b=a[a%m!=m-1],b[a%m!=m-1]
    f=[np.c_[a,b,b+m],np.c_[a,b+m,a+m]]
    if cap:
        for row in [ids[0,::-1],ids[-1]]:
            f.append(np.c_[np.repeat(row[0],m-2),row[1:-1],row[2:]])
    return np.vstack(f)
def blur(v,f,steps=2,s=0.45):
    from scipy.sparse import coo_matrix
    a=f.ravel();b=np.roll(f,1,1).ravel()
    m=coo_matrix((np.ones(len(a)),(a,b)),shape=(len(v),len(v))).tocsr()
    m=m+m.T
    d=np.maximum(1,np.asarray(m.sum(1)))
    for _ in range(steps):
        v=v+(m@v/d-v)*s
    return v
def simplify(v,f,target):
    import fast_simplification as fs
    if len(f)<=target:return v,f
    return fs.simplify(np.asarray(v,dtype=np.float64),np.asarray(f,dtype=np.int32),target_count=target,agg=5)
def clean(v,f,main=1):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    a=f.ravel();b=np.roll(f,1,axis=1).ravel()
    g=coo_matrix((np.ones(len(a)),(a,b)),shape=(len(v),len(v)))
    n,ix=connected_components(g,directed=False)
    count=np.bincount(ix);ids=count.argsort()[::-1][:main]
    ff=f[np.isin(ix[f[:,0]],ids)]
    used,remap=np.unique(ff,return_inverse=True)
    return v[used],remap.reshape(-1,3)
def reduce_closed(v,f,target):
    import manifold3d as solid
    original=solid.Manifold(solid.Mesh(np.ascontiguousarray(v,'f'),np.ascontiguousarray(f,'uint32')))
    assert original.num_tri()>0,original.status()
    results=[]
    lo,hi=.00003,.011
    for _ in range(6):
        tol=(lo*hi)**.5
        candidate=original.simplify(tol)
        n=candidate.num_tri()
        if n>target:lo=tol
        else:hi=tol
        results.append((abs(n-target),candidate))
        if abs(n-target)<.06*target:break
    result=min(results,key=lambda a:a[0])[1].to_mesh()
    return result.vert_properties[:,:3].astype(float),result.tri_verts.astype('i')

def filled(points,step=.006,seal=2,sigma=1.1,target=3800,components=1):
    """Close the thin, fused and perforated parts of a cropped section of the scan."""
    from scipy import ndimage as nd
    from skimage.measure import marching_cubes
    lo=points.min(0)-step*(seal+5)
    p=np.rint((points-lo)/step).astype(int)
    m=np.zeros(p.max(0)+seal+6,bool);m[tuple(p.T)]=True
    m=nd.binary_dilation(m,iterations=seal)
    m=nd.binary_fill_holes(m)
    m=nd.binary_erosion(m,iterations=max(1,seal-1))
    s=nd.gaussian_filter(m.astype('f'),sigma)
    v,f,_,_=marching_cubes(s,.39,allow_degenerate=False,gradient_direction='ascent')
    v,f=clean(v*step+lo,f,components)
    v,f=reduce_closed(v,f,target)
    m=trimesh.Trimesh(v,f,process=False)
    if m.volume<0:f=f[:,::-1].copy()
    return blur(v,f,2,.29),f
def sample(src,col,pts,n=7):
    tree=cKDTree(src)
    dist,idx=tree.query(pts,n,workers=4)
    if n==1:return col[idx]
    weights=1/(dist+.002)**2
    return (col[idx]*weights[:,:,None]).sum(1)/weights.sum(1)[:,None]

# Body dimensions refer to the unscaled game unit, 1 metre. Handedness is Blender's.
bones=[
 ('Root',None,[0,0,0]),('Hips','Root',[0,0,.665]),
 ('Spine','Hips',[0,0,.785]),('Chest','Spine',[0,0,.932]),
 ('Neck','Chest',[0,0,1.055]),('Head','Neck',[0,0,1.29])]
for tag,side in [('R',-1),('L',1)]:
    bones.extend([
        ('Collar'+tag,'Chest',[side*.052,0,1.002]),
        ('Arm'+tag,'Collar'+tag,[side*.163,0,.996]),
        ('Fore'+tag,'Arm'+tag,[side*.33,.012,.845]),
        ('Hand'+tag,'Fore'+tag,[side*.481,-.009,.691]),
        ('Thigh'+tag,'Hips',[side*.094,0,.665]),
        ('Shin'+tag,'Thigh'+tag,[side*.104,-.028,.391]),
        ('Foot'+tag,'Shin'+tag,[side*.116,0,.112]),
        ('Toe'+tag,'Foot'+tag,[side*.116,-.126,.05])])
# These deformers branch off the main chain so they cannot move an IK target.
for tag in ('R','L'):
    points={k:np.array(p,float) for k,_,p in bones}
    for name,parent,origin in [('Deltoid','Collar','Arm'),('Elbow','Arm','Fore'),
                               ('Twist','Fore','Fore'),('Wrist','Fore','Hand'),('Knee','Thigh','Shin')]:
        bones.append((name+tag,parent+tag,points[origin+tag].copy()))
names=[b[0] for b in bones]
rest={k:np.array(p,dtype=float) for k,_,p in bones}
class Body:
    def __init__(self,key):
        self.key=key
        self.parts=[]
        self.grips={}
        self.provenance={}
    def add(self,tag,v,f,color,bone='Head',flags=(0.,.18),uv=None):
        v=np.asarray(v,float);n=len(v);f=np.asarray(f,'i')
        assert np.isfinite(v).all() and f.max()<n and f.min()>=0,(tag,v.shape,f.shape)
        # Weight gradients are authored explicitly, so nearby hair, hands and clothing never cross-bind.
        weights=np.zeros((n,len(names)),'f')
        if isinstance(bone,str):bone={bone:1.}
        for k,b in bone.items():weights[:,names.index(k)]=b
        weights[weights<.008]=0
        assert weights.sum(1).min()>.0,tag
        idx=np.argsort(-weights,axis=1)[:,:4].astype('i')
        w=np.take_along_axis(weights,idx,1)
        w/=w.sum(1)[:,None]
        if uv is None:uv=(.995,.005)
        c=np.broadcast_to(rgb(color),(n,3)).clip(0,255).astype('f')
        a=np.broadcast_to(flags,(n,2)).copy()
        uv=np.broadcast_to(uv,(n,2)).copy()
        self.parts.append((tag,v,f,c,idx,w,uv,a))
    def save(self,texture=None,**extra):
        keys=['v','f','color','idx','weights','uv','mix']
        store={k:[] for k in keys}
        starts=[];labels=[];offset=0
        for tag,v,f,c,idx,w,uv,a in self.parts:
            for k,arr in zip(keys,[v,f+offset,c,idx,w,uv,a]):
                store[k].append(arr)
            starts.append(offset);labels.append(tag)
            offset+=len(v)
        data={k:np.vstack(arrs) for k,arrs in store.items()}
        assert np.isfinite(data['color']).all() and np.isfinite(data['uv']).all()
        assert np.max(np.abs(data['weights'].sum(axis=1)-1))<.0001
        parents=np.array([-1 if not parent else names.index(parent) for key,parent,p in bones])
        for key,targets in self.grips.items():
            pose=data['v'].copy()
            for index,coords in targets:
                lo=starts[index]
                pose[lo:lo+len(coords)]=coords
            extra[key]=pose
        np.savez(out/(self.key+'.npz'),**data,**extra,starts=starts,labels=labels,names=names,parents=parents,
                 j=np.array([rest[n] for n in names]))
        if texture is None:texture=Image.new('RGB',(16,16),'white')
        texture.save(out/(self.key+'.png'),compress_level=2)
        print(self.key,len(data['v']),len(data['f']),flush=True)
        return data

def band(rows,cols=24,levels=None):
    """Control rings z, radius X, depth, centre y, optional centre x and reshaping."""
    r=np.array(rows)
    z=r[:,0] if levels is None else np.linspace(r[0,0],r[-1,0],levels)
    def fn(z,a):
        shape=radii(r,z).T
        rx,ry,cy=shape[:3]
        cx=shape[3] if len(shape)>3 else 0
        return cx+rx*np.sin(a),cy-ry*np.cos(a)
    return regular(z,cols,fn),grid(len(z),cols)
def tube(points,r,sides=12,up=(0,1,0),thin=1.0):
    points=np.array(points,float)
    t=norm(np.gradient(points,axis=0))
    a=norm(np.cross(up,t));b=np.cross(t,a)
    theta=np.linspace(0,np.pi*2,sides,endpoint=False)[None,:,None]
    vv=points[:,None,:]+np.broadcast_to(r,(len(t),))[:,None,None]*(np.cos(theta)*a[:,None,:]+np.sin(theta)*b[:,None,:]*thin)
    return vv.reshape(-1,3),grid(len(t),sides)
def loop_path(ctrl,n=24):
    t=np.linspace(0,1,len(ctrl))
    return PchipInterpolator(t,ctrl)(np.linspace(0,1,n))

