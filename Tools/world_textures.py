"""Rebuild the environment's linear packed masks. Uses numpy, scipy and Pillow (Tools/Refit/requirements.txt)."""
from pathlib import Path
import math, sys
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'QA/RigLib'),str(root/'QA/ArtLib')]
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, maximum_filter, map_coordinates
from scipy.spatial import cKDTree

rng=np.random.default_rng(24901)
out=root/'Assets/Resources'
def packed(name,*channels):
    a=np.stack(np.broadcast_arrays(*channels),axis=-1)[::-1]
    Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(out/(name+'.png'))
def texture(shape,radius):
    v=rng.normal(size=shape).astype('f')
    sm=gaussian_filter(v,radius,mode='wrap')
    return (sm-sm.mean())/sm.std()
def sat(v):return np.clip(v,0,1)
def sample(a,x,y):return map_coordinates(a,[y,x],order=1,mode='grid-wrap')

def clouds():
    # Orographic banks with multiple layers, broad flat anvils and rounded, silver-lit tops.
    W,H=2048,512
    shape=(H,W)
    y,x=np.mgrid[:H,:W].astype('f')
    mass=np.zeros(shape,'f')
    shade=np.zeros_like(mass)
    rise=np.zeros_like(mass)
    def puff(x,y,w,h,light):
        yl=max(1,int(y-h-2));yh=min(H-1,int(y+h+2))
        xl=int(x-w-2);xh=int(x+w+2)
        if yl>=yh:return
        v,u=np.mgrid[yl:yh,xl:xh].astype('f')
        sub=np.s_[yl:yh,np.arange(xl,xh)%W]
        u=(u-x)/w; v=(v-y)/h
        cover=sat((1-u*u-v*v)*min(w,h)*.55+.42)
        sun=np.sqrt(sat(1-u*u-v*v))*.3+.65*v-.34*u
        lighting=light+.33*(sun>.08)+.28*sun+.18*(sun>.55)
        shade[sub]=shade[sub]*(1-cover)+lighting*cover
        mass[sub]=np.maximum(mass[sub],cover)
        rise[sub]=rise[sub]*(1-cover)+sat(.35+.64*v-.16*u)*cover
    for i in range(39):
        cx=rng.uniform(0,W); cy=rng.uniform(14,83)
        s=rng.uniform(.16,.64)
        puff(cx,cy,s*113,s*11,.42)
        for j in range(5):
            puff(cx+s*rng.uniform(-63,72),cy+s*rng.uniform(2,13),s*rng.uniform(21,62),s*rng.uniform(10,35),.49)
    for cx,cy,scale in [(95,71,1.4),(352,94,.8),(518,52,1.38),(720,137,.72),(871,64,1.2),
                        (1162,109,1.0),(1290,83,.61),(1406,75,1.47),(1650,64,1),(1828,103,1)]:
        s=scale*.78
        puff(cx,cy,s*143,s*15,.14)
        for dx,dy,w,h in [(-68,21,57,25),(-37,41,45,44),(-12,67,49,61),(40,52,56,44),(81,23,47,32)]:
            puff(cx+dx*s,cy+dy*s,w*s,h*s,.33)
        for j in range(30):
            dx=rng.uniform(-104,99);dy=rng.uniform(-6,72*(1-(dx/119)**2))
            sz=rng.uniform(9,33)
            puff(cx+dx*s,cy+dy*s,sz*1.35*s,sz*.85*s,.14+dy/219)
        for j in range(13):
            puff(cx+rng.uniform(-149,141)*s,cy+rng.uniform(-21,1)*s,rng.uniform(8,64)*s,rng.uniform(1.8,7)*s,.09)
    for i in range(17):
        cy=rng.uniform(75,310)
        puff(rng.uniform(0,W),cy,rng.uniform(26,129),rng.uniform(1.2,5.7),.51)
    wx=x+texture(shape,18)*3+texture(shape,4)*.98
    wy=y+texture(shape,29)*4+texture(shape,6)*.96+texture(shape,1.3)*.33
    stars=np.zeros(shape,'f')
    for i in range(560):
        xx=rng.integers(4,W-4);yy=rng.integers(11,H-6)
        stars[yy,xx]=rng.uniform(.38,1)
    stars=gaussian_filter(stars,.75,mode='wrap')*5
    brightest=stars*(stars>.83)
    stars+=gaussian_filter(brightest,(.64,2.1),mode='wrap')*1.2+gaussian_filter(brightest,(2.5,.66),mode='wrap')*1.1
    body=sample(mass,wx,wy)
    packed('TideSky',body,sample(shade,wx,wy),stars,sample(rise,wx,wy))
def swell():
    shape=(512,512)
    y,x=np.mgrid[:512,:512].astype('f')
    nx=texture(shape,18);ny=texture(shape,27)
    u=x+13*nx+texture(shape,7)*3.5
    v=y+12*ny+texture(shape,4)*1.8
    wave=sum(texture(shape,(sy,sx))*h for sy,sx,h in [(22,39,2.7),(7,19,.96),(3,9,.34),(1.4,3,.09)])
    wave=sample(wave,x+5*nx,y+5*ny)
    gx=(np.roll(wave,1,axis=1)-np.roll(wave,-1,axis=1))
    gy=(np.roll(wave,1,axis=0)-np.roll(wave,-1,axis=0))
    # Warped Voronoi channels form bright, broken ribbons at the waterline.
    tree=cKDTree(rng.uniform(0,512,size=(148,2)),boxsize=512)
    dist=tree.query(np.stack([u%512,v%512],axis=2),k=2)[0]
    caustic=sat(1-(dist[:,:,1]-dist[:,:,0])*.17)
    foam=1-sat(abs(texture(shape,(6,13))+.24*texture(shape,2))*.76)
    packed('TideSurf',.5+gx/gx.std()*.168,.5+gy/gy.std()*.168,foam,.15+.78*caustic)
def ceramic():
    shape=(512,512)
    y,x=np.mgrid[:512,:512].astype('f')
    grain=sum(texture(shape,r)*h for r,h in [(41,.061),(12,.05),(3,.039),(.4,.082)])
    flecks=texture(shape,1)
    chips=sat((flecks-1.61)*2.35)
    dry=texture(shape,.0)
    v=y+2.9*texture(shape,(22,67))+.66*texture(shape,(6,18))
    rings=sample(texture(shape,(1,24)),x,v)
    bark=.5+rings*.13+.1*texture(shape,(3,55))+.047*dry
    brush=texture(shape,(.3,14))
    tread=abs((x+.3*np.minimum(y%128,128-(y%128)))%64-32)
    grip=sat((28-tread)*.5)*sat((np.minimum(y%128,128-y%128)-7)*.34)
    packed('TideSurface',.52+grain-.25*chips,.48+brush*.143+.075*dry,bark,grip)
def marks():
    def mark(kind):
        im=Image.new('L',(1024,1024))
        d=ImageDraw.Draw(im)
        def poly(*pts,v=255):
            d.polygon([(round(p[0]*10.24),round(p[1]*10.24)) for p in pts],fill=v)
        def arc(cx,cy,r,v=255,w=0):
            rect=(int((cx-r)*10),int((cy-r)*10),int((cx+r)*10),int((cy+r)*10))
            if w:d.ellipse(rect,outline=v,width=w*10)
            else:d.ellipse(rect,fill=v)
        if kind==0:
            # Airship badge over two whitecaps.
            arc(51,51,46,w=4)
            poly((15,56),(34,30),(64,30),(75,45),(90,33),(86,61),(75,53),(66,62),(30,62))
            poly((37,37),(56,19),(51,37))
            arc(35,46,6,0)
            poly((50,57),(59,43),(52,43),(47,57),v=0)
            for j in (63,74):
                poly((24,j+9),(42,j+2),(58,j+6),(77,j+1),(64,j+9),(42,j+7),(30,j+12))
        elif kind==1:
            # Marine warning/express arrow.
            poly((12,56),(50,13),(88,56),(66,56),(50,39),(34,56))
            poly((12,86),(50,43),(88,86),(66,86),(50,69),(34,86))
        elif kind==2:
            # Transport container louvres and inspection chevrons.
            for j in range(5):
                y=22+j*13
                poly((16,y),(89,y),(84,y+6),(11,y+6))
        else:
            # Harbour speed mark.
            for j in range(3):
                u=j*27
                poly((6+u,75),(29+u,24),(46+u,24),(23+u,75))
        return np.asarray(im.resize((256,256),Image.Resampling.LANCZOS),dtype='f')[::-1]/255
    packed('TideMarks',*[mark(n) for n in range(4)])
def relief():
    # Slopes, height and polish of the enamel, derived from TideSurface. Uses no random numbers.
    a=np.asarray(Image.open(out/'TideSurface.png'),dtype='f')[::-1]/255
    g=a[...,0]
    gx=np.roll(g,1,1)-np.roll(g,-1,1); gy=np.roll(g,1,0)-np.roll(g,-1,0)
    packed('TideRelief',.5+gx/gx.std()*.12,.5+gy/gy.std()*.12,
        sat(.5+(g-gaussian_filter(g,6,mode='wrap'))*2.2),sat(.42+.5*a[...,1]))
def murals():
    # Eight wall paintings of our own, two for each arena, as strips that repeat sideways. Every
    # channel is the distance to one layer of paint, so the edges stay sharp at any size.
    from scipy.ndimage import distance_transform_edt
    H=256;W=2048;S=4;U=H*S
    pick=np.random.default_rng(5150)
    class Strip:
        def __init__(self):
            self.im=[Image.new('L',(W*S,U)) for _ in range(4)]
            self.d=[ImageDraw.Draw(i) for i in self.im]
        def poly(self,k,pts,v=255):
            for o in (-8,0,8): self.d[k].polygon([((x+o)*U,(1-y)*U) for x,y in pts],fill=v)
        def disc(self,k,x,y,r,v=255,ry=None):
            ry=ry or r
            for o in (-8,0,8): self.d[k].ellipse(((x+o-r)*U,(1-y-ry)*U,(x+o+r)*U,(1-y+ry)*U),fill=v)
        def line(self,k,pts,w,v=255):
            for o in (-8,0,8):
                p=[((x+o)*U,(1-y)*U) for x,y in pts]
                self.d[k].line(p,fill=v,width=int(w*U),joint='curve')
                r=w*U/2
                for x,y in (p[0],p[-1]): self.d[k].ellipse((x-r,y-r,x+r,y+r),fill=v)
        def under(self,k,f,v=255):
            x=np.linspace(0,8,1601)
            self.d[k].polygon([(a*U,(1-b)*U) for a,b in zip(x,f(x))]+[(8*U,U),(0,U)],fill=v)
        def turn(self,k,cx,cy,a,pts,v=255):
            c,s=math.cos(a),math.sin(a)
            self.poly(k,[(cx+c*x-s*y,cy+s*x+c*y) for x,y in pts],v)
        def layers(self):
            out=[]
            for i in self.im:
                a=np.asarray(i.resize((W,H),Image.Resampling.BOX),dtype='f')/255
                b=np.tile(a,(1,3))>.5
                b=np.pad(b,((24,24),(0,0)),mode='edge')
                d=(distance_transform_edt(b)-distance_transform_edt(~b))[24:-24,W:2*W]
                # The covered fraction of the texel on the edge keeps the line smooth.
                d=np.where(abs(d)<=1,(a-.5)*2,d-np.sign(d)*.5)
                out.append(sat(.5+d/20))
            return np.stack(out,-1)
    def leaf(l,w,n=22):
        up=[(l*i/n,w*math.sin(math.pi*(i/n)**.8)*(1-.25*i/n)) for i in range(n+1)]
        return up+[(x,-y) for x,y in reversed(up)]
    t=2*math.pi/8
    def waves():
        m=Strip()
        crest=lambda x:.44+.10*np.sin(4*t*x)+.045*np.sin(9*t*x+1)
        m.under(0,crest);m.under(3,lambda x:.20+.055*np.sin(5*t*x+2)+.03*np.sin(11*t*x))
        for i in range(4):
            x=i*2+.62
            m.disc(0,x,.55,.27);m.disc(0,x-.16,.60,.21,0);m.poly(0,[(x-.05,.3),(x+.62,.3),(x+.25,.72)])
            for j,r in enumerate((.225,.15)):
                a=np.linspace(-.6,2.5,24);m.line(1,[(x+r*math.cos(v),.55+r*math.sin(v)) for v in a],.024)
            m.disc(1,x-.37,.70,.030);m.disc(1,x-.46,.60,.019);m.disc(1,x-.30,.80,.018)
        for k in range(3):
            xs=np.linspace(0,8,200);m.line(1,[(x,.31-k*.10+.032*math.sin((7+k)*t*x+k*2)) for x in xs],.013)
        for x in (1.72,5.72):
            m.disc(2,x,.74,.125)
            for j in range(12):
                a=j*math.pi/6;m.line(2,[(x+.17*math.cos(a),.74+.17*math.sin(a)),(x+.225*math.cos(a),.74+.225*math.sin(a))],.028)
        for x,y in ((3.6,.83),(3.86,.9),(7.55,.82),(7.8,.9),(4.05,.78)):
            m.line(2,[(x-.085,y+.035),(x-.04,y+.05),(x,y),(x+.04,y+.05),(x+.085,y+.035)],.017)
        return m
    def sails():
        m=Strip()
        for i in range(5):
            x=i*1.6+.7;s=(.92,.72,1,.66,.84)[i]
            m.poly(0,[(x+.03,.27),(x+.03,.27+.62*s),(x+.44*s,.27)]);m.poly(1,[(x-.03,.30),(x-.03,.27+.52*s),(x-.31*s,.30)])
            m.line(2,[(x,.2),(x,.29+.63*s)],.022)
            m.poly(2,[(x-.38*s,.235),(x+.5*s,.235),(x+.36*s,.12),(x-.26*s,.12)])
            m.poly(1,[(x+.03,.29+.63*s),(x+.17,.25+.63*s),(x+.03,.21+.63*s)])
            for j in range(2):
                y=.38+.19*j*s;m.line(1,[(x+.05,y),(x+.41*s*(1-(y-.27)/(.62*s)),y)],.030)
        m.under(3,lambda x:.13+.045*np.abs(np.sin(10*t*x)));m.under(0,lambda x:.055+.030*np.abs(np.sin(10*t*x+.8)))
        for x,y,r in ((1.5,.80,.1),(4.7,.84,.075),(6.35,.72,.12)):
            m.disc(3,x,y,r);m.disc(3,x+r*1.2,y-.02,r*.8);m.disc(3,x-r*1.2,y-.02,r*.7);m.poly(3,[(x-r*1.9,y-r*.95),(x+r*2,y-r*.95),(x+r*2,y-r*.5),(x-r*1.9,y-r*.5)])
        return m
    def leaves():
        m=Strip()
        for i in range(17):
            x=i*8/17;m.disc(3,x,.02,.24+.07*math.sin(i*2.1))
        for i in range(9):
            x=i*8/9+.2;a=1.57+(.62,-.5,.15,-.75,.38,-.12,.7,-.32,.05)[i];l=(.86,.74,.93,.7,.82,.9,.7,.8,.88)[i]
            k=i%2
            m.turn(k,x,-.02,a,leaf(l,l*(.25 if k==0 else .115)))
            c,s=math.cos(a),math.sin(a)
            m.line(2,[(x+c*l*.12,-.02+s*l*.12),(x+c*l*.93,-.02+s*l*.93)],.016)
            for j in range(1,6):
                q=j/6.4;px,py=x+c*l*q,-.02+s*l*q
                for g in (-1,1):
                    b=a+g*.72;e=l*(.235 if k==0 else .10)*math.sin(math.pi*q**.8)
                    if k==0:
                        m.line(0,[(px+math.cos(b)*e*.62,py+math.sin(b)*e*.62),(px+math.cos(b)*e*1.7,py+math.sin(b)*e*1.7)],.030,0)
                    m.line(2,[(px,py),(px+math.cos(b)*e*.66,py+math.sin(b)*e*.66)],.010)
        for i in range(11):
            x=i*8/11+.33;y=.60+.24*math.sin(i*2.7);
            for j in range(5):m.disc(2,x+.042*math.cos(j*1.257),y+.042*math.sin(j*1.257),.024)
        return m
    def moons():
        m=Strip()
        for i in range(8):
            x=i+.5;y=.62+.05*math.sin(i*1.57);r=.215
            m.disc(0,x,y,r);off=(i-4)/4*2*r
            if i!=4:m.disc(0,x+off,y,r*1.02,0)
            m.disc(3,x,y,r) if i==4 else None
            for j in range(3):m.disc(2,x+.5+.09*(j-1),y+.20*math.sin(j*2+i),.013+.008*(j%2))
        xs=np.linspace(0,8,260);m.line(1,[(x,.24+.06*math.sin(6*t*x)) for x in xs],.022)
        for i in range(24):
            x=i/3+.1;y=.24+.06*math.sin(6*t*x);m.turn(1,x,y,(1.05 if i%2 else -1.05),leaf(.165,.05))
        for i in range(6):
            x=i*4/3+.6
            for j in range(5):m.turn(2,x,.02,1.57+(j-2)*.42,leaf(.185,.045))
        m.under(3,lambda x:.045+.02*np.sin(12*t*x))
        return m
    def routes():
        m=Strip()
        a=[(-.4,.72),(1.2,.72),(1.6,.40),(3.1,.40),(3.45,.72),(5.4,.72),(5.8,.40),(7.2,.40),(7.6,.72),(8.6,.72)]
        b=[(-.4,.30),(.9,.30),(1.45,.80),(2.6,.80),(3.2,.22),(4.6,.22),(5.1,.62),(6.6,.62),(7.05,.30),(8.5,.30)]
        c=[(.2,.52),(2.2,.52),(2.7,.13),(5.4,.13),(6.0,.84),(7.9,.84),(8.2,.52)]
        m.line(3,c,.050);m.line(1,b,.080);m.line(0,a,.105)
        for p,q in ((a,(.4,2.3,4.4,6.4)),(b,(1.9,3.9,5.9)),(c,(1.1,3.4,7.0))):
            for x in q:
                y=np.interp(x,[v[0] for v in p],[v[1] for v in p])
                m.disc(2,x,y,.078);m.disc(2,x,y,.043,0)
        for x,y in ((1.33,.62),(3.29,.57),(5.6,.56),(7.35,.52)):
            m.disc(2,x,y,.10);m.disc(2,x,y,.058,0)
        for i in range(10):
            x=i*.8+.3;m.line(2,[(x,.945),(x+.22,.945)],.022)
        return m
    def express():
        m=Strip()
        for i in range(2):
            x=i*4+.35
            body=[(x,.25),(x,.66),(x+.12,.78),(x+2.55,.78),(x+3.05,.62),(x+3.2,.42),(x+3.12,.25)]
            m.poly(0,body)
            for j in range(4):
                u=x+.17+j*.56;m.poly(2,[(u,.50),(u+.43,.50),(u+.43,.70),(u,.70)])
            m.poly(2,[(x+2.46,.50),(x+3.06,.50),(x+2.95,.615),(x+2.52,.70),(x+2.46,.70)])
            m.poly(1,[(x,.34),(x+3.16,.34),(x+3.18,.42),(x,.42)])
            for j in range(3):m.disc(3,x+.5+j*1.05,.225,.075)
            for j in range(4):m.line(3,[(x+3.3+.06*j,.36+.11*j),(x+3.62-.03*j,.36+.11*j)],.024)
        m.poly(1,[(-1,.10),(9,.10),(9,.135),(-1,.135)])
        for i in range(26):m.poly(3,[(i*.3077,.055),(i*.3077+.14,.055),(i*.3077+.14,.10),(i*.3077,.10)])
        for i in range(8):m.poly(1,[(i,.87),(i+.62,.87),(i+.70,.93),(i+.08,.93)])
        return m
    def lanterns():
        m=Strip()
        xs=np.linspace(0,8,260);cord=lambda x:.93-.085*abs(math.sin(4*t*x))
        m.line(2,[(x,cord(x)) for x in xs],.014)
        for i in range(8):
            x=i+.5;s=(1,.78,.9,1.05,.8,.95,.86,1.02)[i];y=.56-.05*math.sin(i*2.2)
            m.line(2,[(x,cord(x)),(x,y+.2*s)],.014)
            m.disc(0,x,y,.185*s,ry=.205*s)
            for j in (-1,0,1):m.disc(1,x+j*.075*s,y,.012+.0*s,ry=.165*s)
            m.poly(1,[(x-.09*s,y+.185*s),(x+.09*s,y+.185*s),(x+.07*s,y+.235*s),(x-.07*s,y+.235*s)])
            m.poly(1,[(x-.08*s,y-.185*s),(x+.08*s,y-.185*s),(x+.06*s,y-.235*s),(x-.06*s,y-.235*s)])
            for j in (-1,0,1):m.line(2,[(x+j*.03,y-.245*s),(x+j*.036,y-.325*s)],.011)
        for i in range(16):
            x=i*.5;h=(.17,.26,.12,.22,.30,.15,.20,.11)[i%8]
            m.poly(3,[(x,-.1),(x,h),(x+.25,h+.09),(x+.5,h),(x+.5,-.1)])
        return m
    def gears():
        m=Strip()
        def gear(k,x,y,r,n,off=0):
            m.disc(k,x,y,r*.84)
            for j in range(n):
                a=off+j*2*math.pi/n;w=r*.19
                m.turn(k,x,y,a,[(0,-w),(r*.86,-w),(r,-w*.62),(r,w*.62),(r*.86,w),(0,w)])
            m.disc(k,x,y,r*.40,0)
        for i,(x,y,r,n) in enumerate(((.55,.52,.34,12),(1.33,.36,.25,9),(2.75,.60,.30,10),(3.42,.36,.22,8),(4.7,.46,.37,13),(5.52,.63,.24,9),(6.75,.42,.31,11),(7.42,.66,.22,8))):
            gear(i%2,x,y,r,n,i*.31);m.disc(2,x,y,r*.20)
        for x in (2.05,4.0,6.12):
            for j in range(3):
                u=x-.12+j*.15;m.poly(2,[(u-.11,.18),(u-.02,.18),(u+.11,.5),(u-.02,.82),(u-.11,.82),(u+.02,.5)])
        m.line(3,[(-1,.10),(9,.10)],.07);m.line(3,[(-1,.92),(9,.92)],.045)
        for i in range(8):m.poly(3,[(i+.36,.045),(i+.46,.045),(i+.46,.155),(i+.36,.155)])
        return m
    sheet=np.concatenate([f().layers() for f in (waves,sails,leaves,moons,routes,express,lanterns,gears)][::-1],0)
    Image.fromarray((sheet*255+.5).astype('uint8')).save(out/'TideMural.png')
if __name__=='__main__':
    if 'mural' in sys.argv: murals(); raise SystemExit
    if 'relief' in sys.argv: relief(); raise SystemExit
    clouds()
    swell()
    ceramic()
    marks()
    relief()
    murals()
