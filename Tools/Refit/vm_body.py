"""Rebind VM T-pose surfaces to the common game skeleton. Dimensions in Blender metres."""
from limbs import *
from portrait import sculpt
from grasp import palm
from catalog import players

sources=['inkling-orange','inkling-variant','octoling']
# source joint indices in each of the three different automatic rigs
arms_map=[[(32,33,34),(13,14,15)],[(23,24,25),(7,8,9)],[(25,26,27),(6,7,8)]]
legs_map=[[(5,6,7),(1,2,3)],[(42,43,44),(38,39,40)],[(46,47,48),(43,44,45)]]
def piece(data,keep,target):
    v,f=data['v'],data['f']
    f=f[keep[f].all(axis=1)]
    ids,faces=np.unique(f,return_inverse=True)
    pts,inv=np.unique(np.round(v[ids],6),axis=0,return_inverse=True)
    f=inv.reshape(-1)[faces.reshape(-1,3)]
    pts,f=clean(pts,f)
    v,f=simplify(pts,f,target)
    return blur(v,f,3,.36),f

def skull(body,k,i,data):
    return sculpt(body,k,i)

def limbs(body,k,i,data):
    x,y,z=data['v'].T
    joints=data['j']
    for index,(s,tag) in enumerate([(-1,'R'),(1,'L')]):
        shoulder,elbow,wrist=joints[list(arms_map[i][index])]
        wrist_x=s*wrist[0]
        zone=(s*x>.084)&(s*x<wrist_x+.003)&(z>shoulder[2]-.074)&(z<shoulder[2]+.044)
        v,f=piece(data,zone,2100)
        knots=s*np.array([shoulder[0],elbow[0],wrist[0]])
        t=np.interp(s*v[:,0],knots,[0,1,2])
        # Fit successive sections of the scan to the A-pose, keeping its contours.
        axis=arm_at(tag,t)
        transverse=norm(np.cross([0,1,0],np.gradient(arm_at(tag,np.linspace(0,2,256)),axis=0)))
        direction=-s*transverse[np.rint(t*127.5).astype(int)]
        delta=v[:,1:].copy()
        for n in range(2):
            delta[:,n]-=np.interp(t,[0,1,2],[shoulder[n+1],elbow[n+1],wrist[n+1]])
        # Radius of each source slice determines how much to scale the sleeve opening.
        vv=axis.copy()
        d=np.hypot(*delta.T)
        u=np.linspace(0,2,18)
        for n in range(2):
            center=np.array([np.mean(delta[abs(t-a)<.092,n]) if np.any(abs(t-a)<.092) else 0 for a in u])
            delta[:,n]-=np.interp(t,u,center)
        d=np.hypot(*delta.T)
        radii0=np.array([np.median(d[abs(t-a)<.104]) if np.any(abs(t-a)<.104) else .03 for a in u])
        factor=np.interp(t,[0,.52,1,1.35,1.85,2],[.049,.04,.034,.04,.031,.033])/np.maximum(.015,np.interp(t,u,radii0))
        vv+=direction*(delta[:,1]*factor)[:,None]
        vv[:,1]+=delta[:,0]*factor
        vv=blur(vv,f,2,.33)
        body.add('Forearm'+tag,vv,f,skins[k],arm_weights(tag,t),flags=(-1,.08))
        palm(body,k,tag)
        # A tapered fabric glove extends along the leading forearm.
        start=1.28 if (index+i)%2==0 else 1.76
        rings=np.linspace(start,2.04,32)
        width=np.interp(rings,[1.28,1.49,1.75,1.91,2.04],[.046,.044,.039,.037,.031])
        width+=.003*np.sin(np.linspace(0,np.pi,32)*9)**4
        cuff,cf=tube(arm_at(tag,rings),width,28)
        progress=np.repeat(np.linspace(0,1,32),28)
        col=mix('#17152A','#3A344D',.5+.34*np.sin(progress*22))
        tape=ramp(.044,.017,abs(progress-.094))+.67*ramp(.032,.01,abs(progress-.193))
        body.add('Cuff'+tag,cuff,cf,mix(col,trim[k],tape),arm_weights(tag,np.repeat(rings,28)),flags=(.03,.055))
        hip,knee,ankle=joints[list(legs_map[i][index])]
        # Refit the lower legs to the new ankles and knee pivots. The upper shorts cover the join.
        lo=[-.392,-.339,-.386][i]
        hi=[-.14,-.117,-.187][i]
        v,f=piece(data,(z>lo)&(z<hi)&(s*x>.002),2260)
        z1=np.interp(v[:,2],[lo,knee[2],hi],[.135,.391,.528])
        sampleZ=np.linspace(.14,.52,23)
        section=np.array([np.percentile(v[abs(z1-q)<.021,:2],[2,98],axis=0) for q in sampleZ])
        center=section.mean(1)
        size=np.maximum(.01,np.diff(section,axis=1)[:,0]*.5)
        for j in range(2):
            v[:,j]=(v[:,j]-np.interp(z1,sampleZ,center[:,j]))/np.interp(z1,sampleZ,size[:,j])
        radius=np.interp(z1,[.13,.20,.28,.33,.39,.43,.5,.53],[.037,.036,.045,.053,.045,.051,.06,.064])
        if i==1:radius*=1.+.24*ramp(.185,.32,z1)
        v[:,:2]*=radius[:,None]
        v[:,0]+=s*np.interp(z1,[.13,.39,.53],[.116,.104,.098])
        v[:,1]+=np.interp(z1,[.13,.28,.39,.53],[0,0,-.028,-.01])
        v[:,2]=z1
        v=blur(v,f,3,.32)
        def knee_weights(height):
            thigh=ramp(.391,.467,height)
            cap=ramp(.312,.391,height)
            ankle=ramp(.201,.112,height)
            return {'Shin'+tag:1-cap-ankle,'Foot'+tag:ankle,'Knee'+tag:cap-thigh,'Thigh'+tag:thigh}
        weights=knee_weights(z1)
        cloth=i==1
        skin=np.zeros_like(z1) if cloth else ramp(.201,.219,z1)
        col=mix(pants[k],skins[k],skin)
        body.add('Calf'+tag,v,f,col,weights,flags=np.c_[-skin,skin*0+.11])
        if not cloth:
            # Ribbed crew socks with two contrast stitches below the calf.
            high=.277 if i==0 else .322
            levels=np.array([.151,.18,.215,high-.053,high-.038,high-.034,high-.027,high-.023,high-.013,high-.008,high-.002,high])
            size=np.interp(levels,[.15,.207,.28,.32,.36],[.046,.045,.053,.059,.058])
            size[-3:]+=[.002,.003,-.003]
            sock,sf=band(np.c_[levels,size,size,np.interp(levels,[.13,.28,.39],[0,0,-.028]),s*np.interp(levels,[.13,.39],[.116,.104])],22)
            stripe=np.repeat([0,0,0,0,0,1,1,0,0,1,1,0],22)
            color=mix('#FFF7E8' if i==0 else '#342446',trim[k],stripe)
            body.add('Sock'+tag,sock,sf,color,knee_weights(sock[:,2]),flags=(0,.04))
        # Boxing shorts are a separate overlapping shell; no painted-on hem or trouser seam.
        vv,ff=band([(.443,.064,.068,-.020,.102),(.451,.071,.071,-.019,.102),
            (.461,.072,.073,-.019,.102),(.466,.073,.076,-.019,.102),
            (.478,.074,.077,-.018,.102),(.537,.08,.085,-.006,.099),
            (.606,.088,.097,.001,.089),(.689,.076,.093,.004,.078)],38,levels=23)
        vv[:,0]*=s
        zz=vv[:,2];a=ramp(.565,.693,zz)
        col=mix(pants[k],trim[k],ramp(.013,.005,abs(zz-.474))*ramp(.133,.16,abs(vv[:,0])))
        outer=ramp(.138,.165,abs(vv[:,0]))
        seam=abs(vv[:,1]+.014+.033*np.sin(zz*11))
        col=mix(col,trim[k],outer*ramp(.023,.009,seam))
        col=mix(col,'#FFF1D4',outer*ramp(.009,.003,seam))
        vv[:,0]+=s*outer*(.013*ramp(.585,.466,zz)+.004*np.sin(zz*108+vv[:,1]*21))
        vv[:,2]+= .004*outer
        flare=ramp(.61,.45,zz)
        vv[:,0]+=s*(.006*outer-.003)*flare
        vv[:,1]*=1+.145*flare
        vv[:,2]+=flare*([.024,-.011,.037][i]+.003*np.sin(vv[:,0]*39+vv[:,1]*22))
        col*=1-.16*(np.sin(vv[:,0]*91+vv[:,1]*28+zz*16)**8*flare)[:,None]
        body.add('Shorts'+tag,vv,ff,col,{'Hips':a,'Thigh'+tag:1-a},flags=(.04,.09))
    waist,ff=band([(.577,.112,.062,.015),(.598,.145,.087,.014),(.646,.159,.101,0),
                        (.686,.157,.108,0),(.759,.119,.094,0)],28)
    body.add('Waist',waist,ff,pants[k],'Hips')

def build(i):
    k=players[i]
    data=dict(np.load(Path('QA/Tide/VM',sources[i]+'-body_rigged.npz')))
    body=Body(k)
    tex=skull(body,k,i,data)
    torso(body,k)
    limbs(body,k,i,data)
    from sprint import footwear
    footwear(body,i)
    body.save(tex)
if __name__=='__main__':
    for i in range(3):build(i)

