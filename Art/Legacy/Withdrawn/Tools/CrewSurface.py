"""Recover closed, smooth envelopes from fragmented vendor scans."""
import sys
sys.path.insert(0,'QA/SurfaceLib')
import numpy as np
from scipy import ndimage as nd
from skimage.measure import marching_cubes
from pathlib import Path
rng=np.random.default_rng(42)
surfaces={}
def surface(name,v,step,thickness):
    offset=v.min(0)-step*10
    idx=np.rint((v-offset)/step).astype(int)
    mask=np.zeros(idx.max(0)+11,bool)
    mask[tuple(idx.T)]=True
    solid=nd.distance_transform_edt(~mask)<thickness
    labels,count=nd.label(solid)
    solid=labels==np.argmax(np.bincount(labels.ravel())[1:])+1
    field=nd.gaussian_filter(nd.binary_fill_holes(solid).astype('f'),1.4)
    vertices,faces,*_=marching_cubes(field,.52,allow_degenerate=False)
    surfaces[name]=vertices*step+offset
    surfaces[name+'F']=faces
    print(name,len(faces))
def sample(a,key):
    v=a[key]
    tri=v[a[key+'_f']]
    area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
    tri=tri[rng.choice(len(area),160000,p=area/area.sum())]
    return np.vstack([v,(tri*rng.dirichlet([1]*3,len(tri))[:,:,None]).sum(1)])
for i,k in enumerate(['Inkling','InklingVariant','Octoling']):
    a=np.load('QA/'+k+'.npz')
    p=sample(a,'Head')
    p-=[(-.39,.18,1.62),(.355,.016,1.6),(-.062,.08,1.59)][i]
    if i==1:
        x,y,z=p.T.copy()
        p[:,2]+=.29*x
        p[:,0]-=.29*(z+.45)
    p*=[1.,.79,.825][i]
    p[:,2]+=[1.757,1.952,1.769][i]
    x,y,z=p.T
    p=p[(z>1.535)|(y>.096)|((abs(x)>.227)&(z>1.295))]
    surface(k,p,.007,3.65)
a=np.load('QA/Smallfry.npz')
for key in ('Body','Head','Tail','Fin_L','Fin_R','Crest'):
    surface(key,sample(a,key),.005,3.35)
np.savez('QA/Crew.npz',**surfaces)
