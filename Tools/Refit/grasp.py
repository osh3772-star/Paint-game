"""Hand in a handle-aligned coordinate frame, with independent finger curl targets."""
from surface import *
from head import skins

# Local coordinates are in millimetres (outward, up the grip, forward along the barrel).
# Keep the knuckles still. The alternate targets share topology and skin weights.
def frame(tag):
    s=1 if tag=='R' else -1
    ax=np.deg2rad(57)
    ay=np.deg2rad(37)
    a,b=np.cos(ax),np.sin(ax)
    c,d=np.cos(ay),np.sin(ay)
    basis=np.array([[-s*c,0,d],[s*d*a,-b,c*a],[-s*d*b,-a,-c*b]])
    origin=rest['Hand'+tag]+np.array([-.046*s,-.023,-.061])
    return origin,basis

def palm(body,k,tag):
    origin,basis=frame(tag)
    def local(v):return origin+(v*[.94,.89,.96])@basis*.001
    joint='Hand'+tag
    def add(name,vert,tri,shade,pose=None):
        col=mix(skins[k],rgb(skins[k])*[.64,.46,.52],shade)
        coverage=ramp(36,26,vert[:,2]) if name!='Palm' else np.ones(len(vert))
        pad=mix('#171529','#3F3A51',ramp(-15,32,vert[:,0]))
        seam=ramp(4,1,abs(vert[:,2]+54+.18*vert[:,1]))
        pad=mix(pad,['#FF7444','#3EF3CD','#FFC83F'][k if isinstance(k,int) else ['Inkling','InklingVariant','Octoling'].index(k)],seam)
        col=mix(col,pad,coverage)
        if np.linalg.det(basis)<0:tri=tri[:,::-1]
        body.add(name+tag,local(vert),tri,col,joint,flags=np.c_[coverage-1,coverage*.03+.035])
        if pose is not None:
            body.grips.setdefault('Grip'+tag,[]).append((len(body.parts)-1,local(pose)))
    # A tapered palm widens into the knuckles, with a volar hollow around the grip.
    rows=[[-96,19,21,17,-2],[-86,31,32,14,0],[-69,36,41,8,3],[-52,37,48,3,10],
          [-36,31,53,0,17],[-23,25,56,0,22],[-6,20,56,0,29],[7,16,54,1,32],
          [14,12,49,2,32],[19,4,40,2,30]]
    v,f=band(rows,32,levels=22)
    x,y,z=v.T
    x+=.107*y*ramp(-69,0,z)
    z-=ramp(-24,-48,y)*ramp(-46,10,z)*9
    add('Palm',v,f,.23*ramp(15,-2,x)*ramp(-59,-11,z)+.16*ramp(12,19,z))
    # Four fingers with separate tip lengths, taper and joint arcs.
    for i in range(4):
        yy=[40,14,-12,-36][i]
        length=[.964,1.065,.943,.776][i]
        radius=[12.6,12.9,12.02,10.62][i]
        dx=[4,1,-1,-4][i]
        curl=[-8,1,11,21][i]
        reach=1. if i==0 else .0
        open_path=np.array([[31,-11],[34,4],[35,23],[33,41],[29,58],[23,70],[19,75]],float)
        open_path[:,1]=open_path[:,1]*length
        open_path[:,0]+=dx-curl*np.linspace(0,1,7)**2
        closed_path=np.array([[31,-11],[34,4],[30,22],[15,35],[0,35],[-14,29],[-19,24]],float)
        closed_path[:,0]+=dx*.6+7*reach*np.linspace(0,1,7)
        closed_path[:,1]+=reach*np.array([0,0,1,4,7,9,10])
        def shape(path,closed):
            t=np.linspace(0,1,len(path))
            elev=yy+t*(3.4*dx if not closed else -i*.34)
            points=loop_path(np.c_[path[:,0],elev,path[:,1]],13)
            a=np.array([.68,.98,1.025,1,.985,.96,.98,.96,.932,.923,.83,.57,.14])
            return tube(points,a*radius,18,thin=1.01)
        v,f=shape(open_path,False)
        curled,_=shape(closed_path,True)
        shade=np.repeat([.25,.20,.13,.047,.03,.127,.044,.035,.122,.055,.0,.0,.05],18)
        add('Digit'+str(i),v,f,shade,curled)
        # Open-palm and V-sign targets rotate the fingers about their
        # knuckles. Both share the same wrist and bind topology as the grip.
        for key in ('Peace','Spread'):
            if key=='Peace' and i>1:
                pose=curled.copy()
            else:
                path=open_path.copy()
                extension=np.linspace(0,1,7)
                path[:,0]=np.interp(extension,[0,.2,1],[31,34,29])
                path[:,1]=np.array([-11,4,25,49,71,78,80])*length
                spread=([.38,-.32,0,0] if key=='Peace' else [.22,.07,-.095,-.27])[i]
                line=loop_path(np.c_[path[:,0],yy+spread*(path[:,1]+11),path[:,1]],13)
                profile=[.68,.98,1.03,1,.98,.96,.98,.96,.93,.92,.83,.57,.14]
                pose=tube(line,np.array(profile)*radius,18,thin=1.01)[0]
            body.grips.setdefault(key+tag,[]).append((len(body.parts)-1,local(pose)))
    # The thumb crosses over the web from the other side. The nail area is left broad.
    raised=[[-4,8,-65],[-19,22,-54],[-29,33,-38],[-39,39,-19],[-45,43,1],[-46,43,10],[-46,43,14]]
    braced=[[-4,8,-65],[-17,21,-51],[-28,30,-37],[-34,35,-19],[-35,30,-3],[-32,24,8],[-30,21,13]]
    def thumb(path):
        return tube(loop_path(path,13),[18,21,22,21,20,18,17,16,16,15,13,10,3],20)
    v,f=thumb(raised)
    add('Thumb',v,f,np.repeat([.26,.25,.18,.16,.09,.12,.1,.06,.05,.06,.0,.02,.07],20),thumb(braced)[0])
    body.grips['Peace'+tag].append((len(body.parts)-1,local(thumb(braced)[0])))

