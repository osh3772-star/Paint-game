"""Independent removable hair shells. None of these meshes is present on a naked player rig."""
from surface import *
from guides import aligned

from catalog import hair as keys
tones=[
    ('#FDA716','#FFC823','#FC773D'),('#ECE8C8','#FFF6DA','#E4B94B'),('#452684','#7654DA','#BE86E3'),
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
    phi0=np.arcsin((edge-.051)/.256)
    phi=phi0+(np.pi/2-.018-phi0)*t.ravel()
    x=.252*np.sin(a)*np.cos(phi)
    y=.017-.235*np.cos(a)*np.cos(phi)
    z=.051+.256*np.sin(phi)
    if h in (0,1):
        # Seat the cap below the scanned parting, clear of its specular surface.
        a1=ramp(.055,.258,z)
        x*=1-.022*a1
        y+=(.017-y)*.018*a1
        z-=.007*a1
    v=np.c_[x,y,z]
    tint=.41+.41*ramp(-.07,.28,z) if h<3 else .675-.38*ramp(.02,.31,z)
    c=mix(tones[h][0],tones[h][1],tint+.045*np.cos(a*12))
    return v,grid(n,m,True,False),c

def locks(h):
    if h<3:
        v,c=aligned(players[h])
        x,y,z=v.T
        r,g,b=c.astype(float).T
        if h==0:
            use=(g>r*.7)&(b<r*.766)&(r>86)&(g>90)
            use|=(x<-.387)&(z<-.195)&(x>-.642)&(z>-.765)&(y<.11)
            use&=(z>-.092)&(z<.4)&(x<.304)&(y<.375)&(y>-.221)
            v=v[use].copy()
            # Pull the windblown lock back off the hand, around the shoulder.
            v[:,1]+=.153*ramp(-.069,-.45,v[:,2])
            v[:,0]*=1-.217*ramp(-.05,-.46,v[:,2])
            v[:,2]*=.93
        elif h==1:
            # The horned prop and glasses intersect the crown. Restore the original sweep
            # by retargeting the other supplied inkling's roof to this head width.
            v,c=aligned('Inkling')
            x,y,z=v.T
            r,g,b=c.astype(float).T
            use=(g>r*.7)&(b<r*.766)&(r>86)&(g>90)&(z>-.039)&(z<.399)&(abs(x)<.306)
            v=v[use]*[-.982,1,.976]
        else:
            use=(b>r*1.125)&(b>g*1.144)&(b>66)&(z>-.319)&(z<.43)&(abs(x)<.35)
            use&=(~((z<-.15)&(abs(x)<.168)&(y<.098)))&(y<.495)
            v=v[use].copy()
            v[:,1]+=np.where(v[:,1]<0,.078,.0)
            v[:,2]*=.881
            v[:,0]*=.96
    else:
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
    if h in (0,1):
        # Preserve a gap between the upper scanned fringe and the cap.
        sweep=ramp(.074,.194,z)
        z+=sweep*.013
        x*=1+.026*sweep
        y+=(y-.017)*.025*sweep
    r,g,b=tones[h]
    t=ramp(-.24,.245,z)
    shade=.33+.56*t if h<3 else .905-.76*ramp(.006,.368,z)
    if h>=3:shade=.75-.41*ramp(.013,.355,z)
    c=mix(r,g,shade)
    tips=ramp([-.37,-.139,-.075,-.094,-.166,.245,-.109][h],[-.69,-.326,-.278,-.274,-.402,.474,-.257][h],z)
    if h==5:tips=np.maximum(tips,ramp(.282,.39,np.linalg.norm(verts[:,:2],axis=1))*.85)
    if h==0:tips*=.4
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
    if h in [0,2]:
        src=verts.copy()
        if h==0:
            src[:,2]/=.93
            src[:,0]/=1-.217*ramp(-.05,-.46,src[:,2])
            src[:,1]-=.153*ramp(-.069,-.45,src[:,2])
        else:
            src[:,0]/=.96;src[:,2]/=.881
        vs,cs=aligned(players[h])
        col=sample(vs,cs,src,9)
        c=mix(c,col,ramp(.045,-.25,z)*.61)
    return verts,f,c

def tips(body,h):
    # Re-topologized sections along the intact edge of each posed lock. The original cuts
    # intersect the arms. Continue the lower section behind the shoulders in the A pose.
    for s in [-1,1]:
        if h==0 and s<0:
            line=[[.173,-.046,.172,.045],[.209,-.098,.05,.055],
                  [.221,-.09,-.063,.046],[.269,.004,-.162,.047],
                  [.333,.107,-.264,.071],[.373,.171,-.381,.102],
                  [.367,.189,-.487,.105],[.337,.193,-.567,.079],[.303,.186,-.595,.009]]
        elif h==0:
            line=[[.152,-.041,.181,.05],[.205,-.089,.081,.061],
                  [.218,-.076,-.023,.049],[.223,-.054,-.099,.054],
                  [.25,-.002,-.17,.043],[.257,.052,-.264,.049],
                  [.273,.13,-.337,.067],[.263,.174,-.389,.049],[.243,.188,-.414,.004]]
        else:
            line=[[.15,-.061,.159,.047],[.205,-.079,.08,.048],[.222,-.067,.009,.049],
                  [.235,-.018,-.072,.049],[.257,.082,-.149,.036],[.281,.171,-.212,.042],
                  [.328,.194,-.231,.056],[.366,.191,-.199,.034],[.376,.184,-.159,.003]]
        path=loop_path(line,32)
        p=path[:,:3]*[s,1,1]
        v,f=tube(p,path[:,3],20,thin=.86)
        x,y,z=v.T
        t=ramp(-.16,-.569 if s<0 and not h else -.279,z)
        col=mix(tones[h][1],tones[h][2],.66*t)
        col=mix(col,'#FFEDDA',.91*ramp(0,.048,y-np.repeat(p[:,1],20)))
        if h==0 and s==1:
            band=(abs(z+.169)<.021)|(abs(z+.113)<.011)
            col[band]=rgb('#25223B')
        body.add('LockEnd',v,f,col,flags=(.26,.71))
        if h==0 and s<0:
            for a,radius in [(20,.055),(24,.04)]:
                origin=p[a]-[0,path[a,3]*.82,0]
                v,f=band_mesh(origin,radius)
                body.add('Cup',v,f,'#FFF0DC',flags=(.06,.47))
def band_mesh(origin,r):
    t=np.linspace(0,2*np.pi,17)
    return tube(origin+[r,0,r]*np.column_stack([np.sin(t),0*t,np.cos(t)]),r*.22,8)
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
    for label,part in [('Roots',base(h)),('Locks',locks(h))]:
        v,f,c=part
        body.add(label,v,f,c,flags=(.32,.82))
    if h<2:tips(body,h)
    obj=body.save()
    shapes={}
    for label,cap,phones in [('Hat',1,False),('Phones',0,True),('HatPhones',1,True),('Helm',2,False),('HelmPhones',2,True)]:
        shapes[label]=fit(obj['v'],h,cap,phones)
    np.savez(out/(k+'_fits.npz'),**shapes)
if __name__=='__main__':
    for h in (map(int,sys.argv[1:]) if sys.argv[1:] else range(len(keys))):make(h)

