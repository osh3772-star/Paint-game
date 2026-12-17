"""Register supplied studio views against the unposed donor meshes. No synthetic views."""
from pathlib import Path
import sys,numpy as np
sys.path.insert(0,'QA/ArtLib')
from PIL import Image
from scipy import ndimage as nd
from scipy.optimize import minimize
from scipy.spatial import cKDTree
def project(v,param):
    s,tx,ty,theta,el,d=param
    x,y,z=v.T
    u=np.cos(theta)*x+np.sin(theta)*y
    f=np.sin(theta)*x-np.cos(theta)*y
    h=np.cos(el)*z-np.sin(el)*f
    depth=np.cos(el)*f+np.sin(el)*z
    return np.column_stack((tx+s*u/(1-d*depth),ty-s*h/(1-d*depth),depth))
def fit(k,slug,prop,height):
    a=np.load('QA/'+k+'.npz')
    vs=[a[n] for n in a.files[::2]]
    if prop:
        b=np.load('QA/'+prop+'.npz')
        vs.extend(b[n] for n in b.files[::2])
    points=np.vstack(vs)
    print(k,points.min(0),points.max(0),flush=True)
    origin=(points.min(0)+points.max(0))/2
    v=points-origin
    params={}
    for name,yaw in [('front',0),('side',1.57)]:
        p=Path('IncomingCrew/Characters/previews')/(slug+'_'+name+'.png')
        im=np.asarray(Image.open(p))[:,:,:3].astype(float)
        m=abs(im-im[0,0]).max(2)>12
        m=nd.binary_fill_holes(nd.binary_closing(m,iterations=3))
        border=m&~nd.binary_erosion(m)
        r,c=np.where(border);keep=(r<792)
        target=np.array([c[keep],r[keep]]).T[::5]
        ref=cKDTree(target)
        def cost(x):
            xy=project(v,x)[:,:2]
            idx=np.rint(xy/4).astype(int)
            valid=(idx[:,0]>0)&(idx[:,0]<300)&(idx[:,1]>0)&(idx[:,1]<200)
            grid=np.zeros((201,301),bool);grid[tuple(idx[valid].T[::-1])]=True
            smooth=nd.maximum_filter(grid,5)
            contour=smooth&~nd.binary_erosion(smooth)
            b=np.array(np.where(contour)).T[:,::-1]*4
            b=b[b[:,1]<789]
            if not len(b):return 5000
            err=ref.query(b)[0]
            return np.minimum(55,err).mean()+np.minimum(55,cKDTree(b).query(target)[0]).mean()
        s=900/height
        initial=[s,600,457,yaw,.14,.13/height]
        x=minimize(cost,initial,method='Powell',bounds=[(s*.8,s*1.2),(526,674),(365,515),(yaw-.32,yaw+.32),(-.08,.45),(-.01,.45/height)],options={'maxiter':5,'xtol':.001}).x
        params[name]=x
        print(name,x,cost(x),flush=True)
        xy=project(v,x)[:,:2].astype(int)
        im[xy[:,1].clip(0,799),xy[:,0].clip(0,1199)]=[255,40,55]
        Image.fromarray(im.astype('uint8')).resize((450,300)).save('QA/Fit'+k+name+'.png')
    np.savez('QA/Camera'+k+'.npz',origin=origin,**params)
if __name__=='__main__':
 for args in [('Octoling','octoling','Headphones_Octoling',1.59),('InklingVariant','inkling-variant','Slosher_Inkling',2.04),('Smallfry','smallfry',None,.62)]:fit(*args)
