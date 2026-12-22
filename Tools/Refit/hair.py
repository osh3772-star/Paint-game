"""Independent removable hair shells. None of these meshes is present on a naked player rig."""
from surface import *
from coiffure import crown,arrangement

from catalog import hair as keys
tones=[
    ('#C01F28','#FF761A','#911336'),('#EABB87','#FFF6DA','#7B4AE3'),('#40178C','#673CFF','#BE66D9'),
    ('#0867A4','#06D5BF','#FF8FAF'),('#123565','#18BDAC','#E87CA2'),('#152B67','#078696','#FA309A'),
    ('#04588B','#02CADA','#FD9BC1')]

def base(h):
    # The root surface is part of the active haircut. Leave the bridge, brows and ears clear.
    n,m=19,54
    u,t=np.meshgrid(np.linspace(-np.pi,np.pi,m,endpoint=False),np.linspace(0,1,n))
    a=u.ravel()
    front=np.maximum(0,np.cos(a))
    z=np.array([.188,.161,.178,.124,.163,.143,.156])[h]
    edge=-.092+.068*np.cos(a)+front**3*(z+.024)
    if h in [0,2,6]:edge-=np.exp(-((abs(a)-.70)/.31)**2)*.051
    if h==0:edge+=.037*np.exp(-(a/.205)**2)
    # z=.045 at the centre of the cranium, radii matching the fitted head.
    phi0=np.arcsin(np.clip((edge-.051)/.256,-.994,.994))
    phi=phi0+(np.pi/2-.018-phi0)*t.ravel()
    x=.252*np.sin(a)*np.cos(phi)
    y=.017-.235*np.cos(a)*np.cos(phi)
    z=.051+.256*np.sin(phi)
    v=np.c_[x,y,z]
    tint=.675-.38*ramp(.02,.31,z)
    c=mix(tones[h][0],tones[h][1],tint+.045*np.cos(a*12))
    faces=grid(n,m,True,False)
    return v,faces,c

def locks(h):
    b=raw(keys[h])
    q=b['v'];x,y,z=q.T
    r,g,blue=b['c'].astype(float).T
    if h==3:
        keep=((y>.024)|(abs(x)>.253)|(z>.142+.036*np.sin(13*x)+.025*np.cos(33*x)))&~((blue>g*1.29)&(z<-.02)&(abs(x)<.32))
        v=q[keep]*[.825,.768,.874]+[0,.014,.021]
    elif h==4:
        keep=((y>.058)|(abs(x)>.227)|(z>.215+.051*np.cos(19*x)))&~((z<.10)&(y<-.034)&(abs(x)<.271))
        v=q[keep]*[.895,.939,.99]+[0,.004,-.054]
        v[:,1]+=.1*ramp(-.15,-.38,v[:,2])
    elif h==5:
        keep=(z>-.042)|(y>.084)&(z>-.267)|(abs(x)>.34)&(z>-.174)
        v=q[keep]*[.773,.77,.756]+[0,.021,.166]
    else:
        v=q*[1.107,1.453,1.041]+[0,-.006,.061]
    # Cut the donor's inner face/head proxy by the actual fitted eye and temple envelope.
    x,y,z=v.T
    front=.083+.037*np.cos(15*x+.43*h)+.023*np.cos(28*x)
    keep=~((abs(x)<.209)&(y<-.053)&(z<front))
    keep&=~((z<-.132)&(abs(x)<.178)&(y<.126))
    keep&=~((z<.102)&(y<-.285)&(abs(x)<.255))
    # Remove interior backing surfaces for the fake face/mask. Maintain overlap at the roots.
    v=v[keep]
    verts,f=filled(v,.0065 if h in [0,1,2] else .007,2,1.11,5300 if h>1 else 2760,2 if h==6 else 1)
    x,y,z=verts.T
    # Keep the bridge and pupils clear at all angles. Relax sharp cut edges into the under-cap.
    zone=ramp(.099,.022,z)*ramp(.038,-.105,y)*ramp(.268,.195,abs(x))
    x+=np.sign(x)*np.maximum(0,.214-abs(x))*zone
    y+=ramp(.122,.021,z)*ramp(.236,.181,abs(x))*ramp(-.115,-.189,y)*.06
    r,g,b=tones[h]
    shade=.75-.41*ramp(.013,.355,z)
    c=mix(r,g,shade)
    tips=ramp([-.37,-.139,-.075,-.094,-.166,.245,-.109][h],[-.69,-.326,-.278,-.274,-.402,.474,-.257][h],z)
    if h==5:tips=np.maximum(tips,ramp(.282,.39,np.linalg.norm(verts[:,:2],axis=1))*.85)
    c=mix(c,b,tips)
    # Retain distinctive painted tips, ribbon details and suction-cup spots.
    if h>=3:
        ref=raw(keys[h])
        scale,off={3:([.825,.768,.874],[0,.014,.021]),4:([.895,.939,.99],[0,.004,-.054]),
            5:([.773,.77,.756],[0,.021,.166]),6:([1.107,1.453,1.041],[0,-.006,.061])}[h]
        src=(verts-off)/scale
        if h==4:src[:,1]-=.1*ramp(-.15,-.38,z)/scale[1]
        orig=sample(ref['v'],ref['c'],src,8)
        c=mix(c,orig,.28+.39*ramp(84,181,orig[:,0]))
    return verts,f,c

def fit(v,h,cap,phones):
    v=v.copy()
    x,y,z=v.T
    if cap:
        # Tuck by radial distance to the inside of the cap; keep curls below its rim.
        helmet=cap==2
        rear=ramp(-.15,.08,y)
        # The helmet sits below the hairline at the back. Keep its narrow
        # side vents free and move the ties out below the padded edge.
        high=ramp(-.129 if helmet else -.02,.006 if helmet else .084,z+.036*rear)
        if h==6:
            tie=ramp(.138,.265,abs(x))
            z-=tie*(.229 if helmet else .158)*ramp(-.562,-.19,z)
            y+=tie*(.101 if helmet else .061)
            high=ramp(-.081 if helmet else -.015,.02 if helmet else .096,z)
        if h==5:
            z-=.071*ramp(.11,.24,abs(x))*ramp(-.187,.052,z)
        k=np.maximum(1.,np.sqrt((x/.239)**2+((y-.016)/.218)**2+(np.maximum(0,z-.081)/.203)**2))
        alpha=high*(1-1/k)
        x*=1-alpha
        y+=(.016-y)*alpha
        z+=(.081-z)*alpha
    if phones:
        # Move curls that would otherwise run through an earcup around its lower edge.
        if h==4 or h==3:
            y+=.104*ramp(.18,.29,abs(x))*ramp(.109,.0,z)*ramp(-.39,-.167,z)
        zone=ramp(.214,.132,abs(y-.033))*ramp(.238,.121,abs(z))
        if not cap:
            # Compress only the locks directly under the band, preserving the tips
            # outside its width. Otherwise it can disappear into a tall haircut.
            band=ramp(.128,.059,abs(y-.109))*ramp(.145,.268,z)
            z-=band*np.maximum(0,z-.296)*.94
        if h==6:
            y+=ramp(.168,.319,abs(x))*(.147 if cap else .219)
            x+=np.sign(x)*ramp(.232,.34,abs(x))*.042
        else:
            x*=1-zone*ramp(.142,.247,abs(x))*.235
            x-=np.sign(x)*np.maximum(0,abs(x)-.236)*zone*.9
    return v
def make(h):
    k=keys[h]
    body=Body(k)
    scalp,style=(crown(h),arrangement(h)) if h<3 else (base(h),locks(h))
    for label,part in [('Roots',scalp),('Locks',style)]:
        v,f,c=part
        body.add(label,v,f,c,flags=(.32,.82))
    obj=body.save()
    shapes={}
    for label,cap,phones in [('Hat',1,False),('Phones',0,True),('HatPhones',1,True),('Helm',2,False),('HelmPhones',2,True)]:
        shapes[label]=fit(obj['v'],h,cap,phones)
    np.savez(out/(k+'_fits.npz'),**shapes)
if __name__=='__main__':
    for h in (map(int,sys.argv[1:]) if sys.argv[1:] else range(len(keys))):make(h)

