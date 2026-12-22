"""Sweep hand-shaped, tapered locks with a soft underside and two-tone tips."""
from surface import *

palette=[('#321834','#AC2543','#FF6246','#FFC353'),
         ('#101531','#174664','#10BFB8','#AAFF7D'),
         ('#231539','#4E2188','#B64DE5','#FF679E')]

def crown(h):
    n,m=32,100
    a,t=np.meshgrid(np.linspace(-np.pi,np.pi,m,endpoint=False),np.linspace(0,1,n))
    a,t=a.ravel(),t.ravel()
    fringe=.128+.014*np.sin(a*4+h)
    edge=-.135+.045*np.cos(a)+ramp(-.24,.86,np.cos(a))*(fringe+.09)
    side=ramp(.87,.4,np.cos(a))
    edge+=.121*np.exp(-((np.abs(a)-1.5)/.41)**2)
    phi=np.arcsin(np.clip((edge-.047)/.267,-.99,.99))
    phi=phi+(.499*np.pi-phi)*t
    groove=(.5+.5*np.cos(7*a+2*t+h))**6
    s=np.cos(phi)*(1-.051*groove*side*(1-t))
    v=np.c_[.261*s*np.sin(a),.016-.244*s*np.cos(a),.047+.267*np.sin(phi)]
    low,main,high,_=palette[h]
    c=mix(low,main,ramp(-.19,.19,v[:,2])*(1-.18*groove*side*(1-t)))
    c=mix(c,high,.29*ramp(.14,.31,v[:,2]))
    c*=1-.18*groove[:,None]*(1-t[:,None])
    # Fold the lower edge into the scalp, leaving no visible unlined shell.
    inner=v[:m].copy()
    inner[:,:2]*=.75;inner[:,2]*=.72
    return np.vstack((inner,v)),grid(n+1,m),np.vstack((c[:m]*.78,c))

def arrangement(h):
    parts=[]
    def lock(ctrl,side=1,ratio=.54,accent=0,tip=0,axis=(0,-1,0),count=21,sides=14):
        count=count*2;sides=sides*2
        p=loop_path(ctrl,count)*.001
        v=p[:,:3];w=p[:,3,None]
        v[:,0]*=side
        tangent=norm(np.gradient(v,axis=0))
        # Parallel transport keeps thin tips stable even at a vertical curl.
        normal=np.empty_like(v)
        prev=np.array(axis,dtype=float)
        for j,d in enumerate(tangent):
            prev=norm(prev-d*np.dot(d,prev))
            normal[j]=prev
        across=np.cross(normal,tangent)
        a=np.linspace(-np.pi,np.pi,sides,endpoint=False)[None,:,None]
        t=np.linspace(0,1,count)[:,None,None]
        flow=a+.26*np.sin(t*4.1)
        groove=(.5+.5*np.cos(5*flow))**7
        strand=v[:,None,:]+w[:,None,:]*(1-.083*groove)*(across[:,None,:]*np.sin(a)+normal[:,None,:]*ratio*np.cos(a))
        low,main,high,end=palette[h]
        tone=.62+.31*np.cos(a)-.07*np.sin(t*3.14)**4
        col=mix(low,main,tone[...,0])
        col=mix(col,high,((.04+accent+.20*np.exp(-((t-.32)/.21)**2))*ramp(-.38,.94,np.cos(a)))[...,0])
        if tip:col=mix(col,end,tip*ramp(.52,.95,t[...,0]))
        if tip and count>=29:
            # Graduated flecks along the outward-facing part of each lock.
            mask=np.zeros_like(col[...,0])
            for u,b,r in [(.68,-.52,.053),(.76,.43,.038),(.835,-.23,.062)]:
                q=((t-u)/r)**2+((a-b)/(.51 if u>.8 else .39))**2
                mask=np.maximum(mask,np.exp(-q[...,0]))
            col=mix(col,'#FFDB81' if h==0 else '#FFC8EB',mask*.92)
        # A tapered streak to break up broad surfaces, visible from behind.
        streak=np.exp(-((a+.56-.4*t)/.24)**2)*np.sin(t*3.14159)**4
        col=mix(col,high,.61*streak[...,0])
        filament=(.5+.5*np.cos(14*flow+3*t))**12
        col*=1-.26*groove-.135*filament
        col=mix(col,high,.25*((.5+.5*np.cos(12*flow-1.3))**9*np.sin(t*np.pi))[...,0])
        # Tint the tips of the swept blue fringe and the crown of the side curls.
        if h==1 and tip>.3:
            col=mix(col,'#26D3C4',.73*ramp(.39,.98,t[...,0]))
        if h==2:
            col=mix(col,'#FF77B3',.34*streak[...,0])
        parts.append((strand.reshape(-1,3),grid(count,sides),col.reshape(-1,3)))
    if h==0:
        # Side-swept fringe, loose cheek wisps and a high tied fan.
        lock([(65,-25,272,33),(29,-152,245,78),(-38,-214,174,68),(-118,-209,101,37),(-189,-165,41,2)],ratio=.48)
        lock([(43,-113,255,18),(23,-193,208,38),(-7,-240,145,33),(-54,-244,83,3)],ratio=.39,accent=.13)
        lock([(71,-67,262,27),(119,-157,208,51),(165,-181,136,37),(187,-147,52,2)],ratio=.65)
        lock([(52,-109,252,21),(74,-197,193,41),(111,-229,127,26),(157,-204,101,2)],ratio=.48)
        for s in (-1,1):
            lock([(119,-78,226,31),(176,-134,140,57),(206,-123,25,38),(182,-132,-65,20),(162,-144,-109,2)],s,.56,0,.58)
            lock([(196,-72,152,16),(220,-83,65,32),(211,-84,-46,20),(232,-85,-101,2)],s,.66)
            lock([(123,56,187,42),(197,90,93,63),(194,135,-52,59),(155,115,-133,26),(109,87,-158,3)],s,.88,.01,.52,(0,1,0))
            lock([(2,102,239,54),(31,212,320,65),(84,324,334,73),(158,376,229,72),
                  (173,405,61,49),(218,414,-43,24),(277,390,-63,3)],s,.91,.02,.82,(0,1,0),26)
        lock([(0,115,242,34),(0,258,351,61),(-19,388,282,86),(-32,445,115,86),(-7,446,-69,59),(69,425,-159,3)],ratio=.87,tip=.87,axis=(0,1,0))
    elif h==1:
        # Broken, offset fringe and outward-flicking tips.
        for j in range(4):
            lock([(145-j*61,-37,223,31),(122-j*60,-131,253-j*13,60),
                  (72-j*59,-208,192-j*14,52),(26-j*64,-229+j*20,123-j*6,33),
                  (-41-j*63,-230+j*26,61+j*10,2)],ratio=.63,tip=.42 if j==1 else .05)
        lock([(86,56,213,27),(151,-4,244,54),(179,-105,199,63),(173,-178,113,42),(157,-188,65,2)],ratio=.48,tip=.38)
        lock([(22,-90,266,33),(-11,-233,232,49),(-68,-272,166,31),(-142,-261,138,1)],ratio=.51,accent=.18)
        for s in (-1,1):
            lock([(122,-52,208,48),(172,-131,146,52),(195,-141,46,35),(178,-153,-41,3)],s,.62,0,.56)
            for j in range(3):
                lock([(108,53,217,28),(179,97,201-j*83,62),(223,145,146-j*96,57),
                      (253,208,142-j*99,28),(280,235,173-j*106,3)],s,.68,.06,.62,(1,0,0))
            lock([(46,91,203,33),(100,192,146,70),(108,254,43,67),(132,249,-75,40),(167,216,-125,3)],s,.72,.02,.31,(0,1,0))
        lock([(62,-43,248,29),(98,-53,313,38),(181,-42,340,23),(224,-17,322,2)],ratio=.81)
    else:
        for s in (-1,1):
            lock([(21,-36,264,39),(58,-151,230,65),(124,-201,160,65),(176,-156,81,37),(192,-146,8,3)],s,.65,.08)
            lock([(39,-171,214,21),(67,-221,158,27),(114,-233,99,20),(154,-201,66,2)],s,.54,.14)
            lock([(139,-87,174,35),(195,-117,65,46),(194,-128,-44,29),(161,-147,-125,18),(170,-144,-167,3)],s,.65,0,.65)
            lock([(133,41,198,43),(188,79,107,87),(220,99,-23,77),(215,117,-148,59),
                  (261,119,-207,62),(313,86,-206,39),(346,57,-161,2)],s,.86,.08,.93,(0,1,0),30,16)
            lock([(56,132,167,48),(101,218,89,85),(117,241,-106,75),(87,257,-265,54),(115,233,-363,28),(152,205,-381,3)],s,.77,.08,.93,(0,1,0))
            lock([(123,146,163,32),(177,185,39,58),(169,211,-119,52),(205,236,-236,34),(259,219,-250,3)],s,.68,.12,.69,(0,1,0))
        lock([(-19,-58,269,24),(-18,-156,231,48),(-45,-221,161,49),(-101,-239,111,17),(-135,-223,108,2)],ratio=.51)
    # Layer a broken brow fringe and a swept, asymmetric nape over the base mass.
    sweep=[1,-1,-1][h]
    for j in range(3):
        lock([(95,-117,233,17),(55+j*23,-201,192,32-j*4),
              (19+41*j,-242+j*6,121+6*j,23-j*4),(-43+46*j,-241,57+j*19,1)],
             sweep,.42,.18,.31)
    for s in [-1,1]:
        lock([(134,-113,184,22),(195,-151,94,36),(208,-156,7,24),
              (195,-179,-55,15),(180,-175,-112 if s==sweep else -79,1)],s,.52,.03,.64)
        for j in range(3):
            length=[131,83,191][h]+j*28+(33 if s==sweep else 0)
            lock([(93+j*26,102,214,29),(123+j*38,173-j*23,117,48),
                  (158+j*35,181-j*41,0,38),(172+j*37,204-j*45,-length*.78,23),
                  (244+j*35,181-j*41,-length,1)],s,.64,.09,.84,(0,1,0))
    lock([(32,93,254,26),(65,61,309,32),(119,33,353,15),(166,16,335,1)],sweep,.48,.21,.83)
    # Small enamel barrettes follow the actual frontmost lock, including
    # the fitted hair variants. Hide the tips inside the hair surface.
    if h!=1:
        surface=np.vstack([part[0] for part in parts])
        def facepoint(x,z):
            dist=np.linalg.norm(surface[:,[0,2]]-[x,z],axis=1)
            j=np.argmin(surface[:,1]+dist*2.4)
            return surface[j,1]
        for j in range(2):
            u=np.linspace(-1,1,14)
            x=.157+.03*u
            z=.136-.020*j+.019*u if h==0 else .13+.022*u*(1-2*j)
            y=np.array([facepoint(a,b) for a,b in zip(x,z)])
            y=np.polyval(np.polyfit(u,y,2),u)-.008+.006*u**8-.005*j
            pin,idx=tube(np.c_[x,y,z],.007-.004*u**8,10,up=(0,0,1))
            col=np.tile(rgb(('#FFE7A0','#FFE870')[j] if h==0 else ('#FFAD53','#FFDA7C')[j]),(len(pin),1))
            parts.append((pin,idx,col))
    verts=[];tris=[];colors=[];start=0
    for v,f,c in parts:
        verts.append(v);tris.append(f+start);colors.append(c);start+=len(v)
    return np.vstack(verts),np.vstack(tris),np.vstack(colors)

