"""Projected facial surfaces bound to the head, with independent expression keys."""
from surface import *
from scipy.interpolate import LinearNDInterpolator

def features(body,i,head):
    skin=head[head[:,1]<-.04]*1000
    fit=LinearNDInterpolator(skin[:,[0,2]],skin[:,1])
    def place(x,z,h):
        return np.stack([x,fit(x,z)-h,z],-1).reshape(-1,3)*.001+rest['Head']
    def patch(name,xyz,col,targets,uv=None,flags=(0,-4)):
        n,m=xyz[0].shape
        body.add(name,place(*xyz),grid(n,m,False,False),col,flags=flags,uv=uv)
        for key,args in targets.items():
            body.grips.setdefault(key,[]).append((len(body.parts)-1,place(*args)))
    def rect(n,m):
        return np.meshgrid(np.linspace(0,1,m),np.linspace(0,1,n))
    ink=['#39172B','#20172F','#261332'][i]
    for side,suffix in [(-1,'R'),(1,'L')]:
        def eye(u):
            span=np.maximum(0,np.sin(np.pi*u))**.52
            x=side*(31+109*u)
            center=-9+[-1,2,3][i]*(2*u-1)
            upper=center+[46,42,45][i]*span+2.1*np.sin(2*np.pi*u)+.7
            lower=center-[34,31,35][i]*span-.7
            closed=center-3+12*span
            return x,upper,lower,closed,span
        u,v=rect(20,49)
        x,hi,lo,c,span=eye(u)
        z=lo+(hi-lo)*v
        depth=2.3+8*span*np.sin(v*np.pi)
        shut=c+.26*(v-.5)
        uv=np.stack([.5+(x-side*85)/196,.5+(z+7)/392],-1).reshape(-1,2)
        # Store the lid displacement alongside the side ID. Pupil tracking
        # compensates for the blink without stretching the iris.
        flags=np.c_[1+(shut-z).ravel()/100,np.full(x.size,-2 if side>0 else -3)]
        color=mix('#FFF8F6','#A899B8',ramp(.63,1,v.ravel())*.75)
        patch('Eye'+suffix,(x,z,depth),color,{'Blink'+suffix:(x,shut,2.15)},uv,flags)
        for top in (True,False):
            u,v=rect(5,49)
            x,hi,lo,c,span=eye(u)
            w=(1.4+span*(8.5 if i!=1 else 7.4)+6*u*u) if top else (.7+1.5*span+1.6*u*u)
            z=hi+(v-.18)*w if top else lo-(v-.28)*w
            shut=c+(v-.5)*w if top else c-(v-.45)*w
            h=3.95+1.2*np.sin(v*np.pi)
            edge=mix('#321328' if i==0 else '#1F142E',ink,.5+.5*np.sin(np.pi*u.ravel()))
            patch(('Lash' if top else 'Rim')+suffix,(x,z,h),edge if top else '#75323A',
                  {'Blink'+suffix:(x,shut,h)})
        # Root each swept lash on the lid and follow that point through a blink.
        for j in range(1 if i==1 else 2):
            u,v=rect(6,23)
            root=.89+j*.074
            start,high,_,closed,_=eye(np.full_like(u,root))
            x=start+side*u*((25 if i!=1 else 19)-j*9)
            flick=(9-j*4)*u**2-2.7*np.sin(u*np.pi)+(v-.37)*(10-j*3)*(1-u)**.74
            patch('Flick'+suffix+str(j),(x,high+flick,5.7),ink,
                  {'Blink'+suffix:(x,closed+flick-3*u,5.7)})
        u,v=rect(6,30)
        x=side*(41+92*u)
        arch=11*np.sin(np.pi*u)
        z=58+arch+u*[-7,-3,-4][i]+(v-.45)*(.7+12*(1-u)**.56)*ramp(-.09,.12,u)
        h=2+1.9*np.sin(np.pi*v)
        patch('Brow'+suffix,(x,z,h),['#762A36','#272039','#371A44'][i],
              {'Brow'+suffix:(x,z+16-6*u,h),'Resolve':(x,z-19+24*u,h),
               'Worry':(x,z+14-24*u,h)})
    # The lip silhouette stays joined at both corners as the jaw opens.
    u,v=rect(15,43)
    a=2*u-1
    curve=np.maximum(0,1-a*a)**.75
    def lip(w,rise,drop,tilt):
        x=a*w
        line=-88+rise*(1-curve)+tilt*a
        z=line+(v-.5)*(.85+4.9*curve)-drop*curve*(1-v)
        return x,z,2.65+np.sin(np.pi*v)
    uv=np.stack([.12+.76*u,.033+.175*v],-1).reshape(-1,2)
    patch('Smile',lip(28,4,0,0),'#ffffff',
          {'Smile':lip(38,11,2,1),'Jaw':lip(29,4,24,0),
           'Worry':lip(28,-5,0,0),'Resolve':lip(32,0,0,1)},uv,(0,-5))
    for idx,(name,vtx,*_) in enumerate(body.parts):
        if name not in ('Crown','Face'):continue
        x,y,z=(vtx-rest['Head']).T
        weight=ramp(-.02,-.14,y)
        cheeks=np.exp(-(((abs(x)-.09)/.062)**2+((z+.069)/.033)**2))*weight
        jaw=ramp(-.118,-.18,z)*ramp(.158,.036,abs(x))
        for key,delta in [('Smile',np.c_[x*.016*cheeks,-.004*cheeks,.004*cheeks]),
                          ('Jaw',np.c_[x*0,.003*jaw,-.009*jaw])]:
            body.grips.setdefault(key,[]).append((idx,vtx+delta))

