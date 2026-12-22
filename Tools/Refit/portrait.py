"""Hand-authored head loops, recessed ears and an expression sheet shared by the game and Blender."""
from surface import *
from head import skins
from scipy.interpolate import CubicSpline

def sculpt(body,k,i):
    # Widest across the temples. The smaller jaw and rounded cheek taper independently.
    profiles=[(-163,10,11,-94),(-158,54,54,-87),(-150,87,91,-69),
              (-134,126,132,-45),(-107,167,159,-34),(-72,198,180,-19),
              (-32,210,192,-5),(10,218,198,0),(70,222,192,8),(117,214,185,15),
              (160,201,176,17),(202,173,149,17),(237,129,114,15),(258,83,70,15),
              (269,33,28,14),(271,4,4,14)]
    v,f=band(np.array(profiles)*.001,cols=128,levels=86)
    x,y,z=v.T
    x*=1+[.018,.032,-.009][i]*ramp(.071,-.112,z)
    X=abs(x)
    def spot(u,w,a,b):
        return np.exp(-(((X-u)/a)**2+((z-w)/b)**2))
    front=ramp(-.015,-.143,y)
    # Flatten the forehead under the fringe. Push the sclera and lips forward.
    y-=front*(.009*spot(.083,-.006,.055,.049)+.012*spot(.14,-.067,.064,.043)
              +.016*spot(0,-.054,.024,.017)+.005*spot(0,-.034,.018,.045)
              +.006*spot(0,-.104,.049,.017)-.004*spot(0,-.122,.034,.009))
    y+=front*.005*spot(.085,.06,.059,.017)
    cheeks=spot(.129,-.065,.061,.031)
    flush=(.49*cheeks+.18*spot(0,-.057,.026,.018)+.14*spot(.095,.047,.068,.028))*front
    base=rgb(skins[k])
    col=mix(base,base*[1.08,.48,.74],flush)
    shade=.23*ramp(.043,.149,z)+.14*ramp(-.129,-.179,z)+.11*ramp(.158,.22,X)
    col*=1-shade[:,None]*[.68,1,.83]
    # Keep the skin chart in the top quarter. Constrain the edges to the skin gutter.
    uv=np.c_[.5+x/.54, .875+np.interp(z,[-.18,-.135,.13,.275],[-.142,-.135,.13,.142])/1.16]
    use=((y[f]<-.045)&(z[f]>-.155)&(z[f]<.154)).all(1)
    for face in [False,True]:
        ids,ix=np.unique(f[use==face],return_inverse=True)
        body.add('Face' if face else 'Crown',v[ids]+rest['Head'],ix.reshape(-1,3),
                 col[ids]*255/base if face else col[ids],flags=(-1,-1 if face else .08),
                 uv=uv[ids] if face else None)
    from features import features
    features(body,i,v)
    ears(body,i,base)
    return expression_sheet(k,i)

def ears(body,i,base):
    # Ring radii run from the ear bowl over the rim to the soft back.
    a=np.linspace(-np.pi,np.pi,56,endpoint=False)
    for side in (-1,1):
        pts=[]; colors=[]
        for r,d,warm in [(0.04,-26,.66),(.38,-27,.8),(.55,-34,.58),(.65,-47,.26),
                         (.77,-50,.02),(.92,-42,.09),(1,-21,.14),(.92,7,.18),(.62,23,.29),(.04,27,.25)]:
            u=r*np.cos(a)
            x=216+u*[57,52,44][i]
            z=-24+61*r*np.sin(a)*(1-u*[.73,.58,.04][i])+u*[46,33,20][i]
            pts.append(np.c_[x*side,d+u*5,z]*.001)
            colors.append(np.tile(base*(1-warm*np.array([.09,.61,.51])),(56,1)))
        body.add('Ear',np.vstack(pts)+rest['Head'],grid(len(pts),56),np.vstack(colors),flags=(-1,.09))
        # Small polished stud with a contrasting recessed centre.
        center=np.array([.234*side,-.049,-.05 if i!=2 else -.062])
        for size,depth,color in [(1,0,'#432440'),(.81,-.005,['#FFCE68','#62FBE4','#EE82BA'][i]),(.4,-.008,'#FFFCDA')]:
            v,f=band([(-.012,.002,.001,0),(0,.012,.006,0),(.012,.002,.001,0)],24,12)
            body.add('Stud',v*size+center+rest['Head']+[0,depth,0],f,color,flags=(0,.92))

def expression_sheet(k,i):
    atlas=Image.new('RGBA',(2048,4096),'white')
    atlas.paste(paint(k,i),(0,0))
    # Shared iris painted at high resolution with a clear sclera gutter.
    atlas.paste(iris(i),(0,1024))
    lips=Image.new('RGB',(2048,1024),'#511A34')
    d=ImageDraw.Draw(lips)
    d.ellipse((388,592,1660,1030),'#DA4F66')
    d.ellipse((510,653,1538,970),'#FF8190')
    d.rounded_rectangle((276,165,1772,374),radius=90,fill='#FFF6EA')
    atlas.paste(lips,(0,3072))
    return atlas

def paint(k,i):
    base=Image.new('RGB',(2160,1160),skins[k])
    draw=ImageDraw.Draw(base)
    def pt(x,z,s):return (1080+4*x*s,580-4*z)
    def path(ctrl,col,s=1,stroke=0,pen=None):
        points=np.array([pt(x,z,s) for x,z in ctrl])
        if not stroke:points=np.vstack((points,points[0]))
        t=np.arange(len(points))
        line=CubicSpline(t,points,bc_type='natural' if stroke else 'periodic')
        poly=list(map(tuple,line(np.linspace(0,len(points)-1,len(points)*10))))
        if stroke:(pen or draw).line(poly,col,width=round(4*stroke),joint='curve')
        else:(pen or draw).polygon(poly,col)
    def oval(x,z,a,b,color,s=1,pen=None):
        u,v=pt(x,z,s)
        (pen or draw).ellipse((u-4*a,v-4*b,u+4*a,v+4*b),color)
    for s in (-1,1):
        if i==0:
            for j in range(4):
                oval(90+j*13,-65+(j%2)*6+(j%3)*2,[1.8,2.6,1.5,2][j],1.85,'#B95943',s)
        if i==1:
            for j in range(2):
                x=103+17*j
                path([(x,-70),(x+9,-67),(x+18,-53),(x+8,-56)],'#8CF5DB',s)
        if i==2 and s<0:
            path([(122,-49),(127,-60),(138,-65),(127,-70),(122,-81),(117,-70),(106,-65),(117,-60)],'#FFE296',s)
        if i!=1:
            oval(139,-54,4,1.65,['#FFD1AC','#F4BE8E','#E89B83'][i],s)
            oval(147,-55,1.7,1.28,['#FFD1AC','#F4BE8E','#E89B83'][i],s)
    path([(-7,-58),(-2,-60),(6,-59)],['#BD5A48','#86362E','#682431'][i],stroke=1.8)
    oval(-3,-49,4.3,2.1,['#FFDBAF','#FFBE8C','#EFA884'][i])
    alpha=Image.fromarray((np.all(np.asarray(base)==rgb(skins[k]),axis=2)*255).astype('uint8'))
    # Model the soft coloured light around the sockets and upper lip in
    # face coordinates. Preserve the original complexion mask for skin swaps.
    z,x=np.mgrid[:1160,:2160].astype('f')
    z=(580-z)*.25;x=(x-1080)*.25
    a=np.abs(x)
    tex=np.array(base,dtype='f')
    def tint(weight,c):
        tex[:]*=1+weight[...,None]*np.array(c,dtype='f')
    def soft(u,v,w,h):
        return np.exp(-((a-u)/w)**2-((z-v)/h)**2)
    tint(soft(87,26,60,22),(-.07,-.21,-.16))
    tint(soft(105,-43,40,14),(-.019,-.095,-.083))
    tint(soft(123,-56,33,9),(.085,.087,.058))
    tint(soft(138,-67,44,21),(.07,-.062,.048))
    tint(soft(0,-62,13,6),(-.08,-.18,-.17))
    tint(soft(0,-101,21,4),(.055,.048,.074))
    tint(soft(0,-107,27,6),(-.036,-.088,-.062))
    tint(soft(0,-114,44,16),(.052,.048,.049))
    tint(soft(19,83,144,20),(-.037,-.075,-.064))
    base=Image.fromarray(np.uint8(np.clip(tex,0,255)))
    base=base.resize((2048,1024),Image.Resampling.LANCZOS)
    base.putalpha(alpha.resize((2048,1024),Image.Resampling.LANCZOS))
    return base


def iris(i):
    """Generate the eye material in iris space so gaze and lids stay independent."""
    dark,mid,light,fire=[
        ('#3B193B','#C05223','#FFBF46','#FFF693'),
        ('#202355','#107C9A','#22EAC2','#D8FFAC'),
        ('#381B55','#8D3BA2','#FF83AC','#FFE6C3')][i]
    # Only shade texels reachable by the pupils, leaving a sclera gutter.
    glass=Image.new('RGB',(2048,2048),'#FFF9F4')
    y,x=np.mgrid[:1152,:960].astype('f')
    x=(x-479.5)*(196/2048)/[37.5,35.5,37][i]
    y=(y-575.5)*(196/2048)/45
    r=np.hypot(x,y)
    a=np.arctan2(x,y)
    def blend(c,k,t):
        w=np.clip(t,0,1).astype('f')[...,None]
        return c*(1-w)+np.asarray(rgb(k),'f')*w
    def haze(cx,cy,w,h):
        return np.exp(-((x-cx)/w)**2-((y-cy)/h)**2)
    def spot(cx,cy,w,h):
        return ramp(1.10,.90,((x-cx)/w)**2+((y-cy)/h)**2)
    tint=blend(np.array(rgb(dark),'f'),mid,ramp(-.64,.42,y))
    tint=blend(tint,light,ramp(-.06,.84,y))
    # A luminous lower crescent, fine radial fibres and irregular facets.
    grain=(.5+.5*np.sin(33*a+1.8*np.cos(7*a)+r*5))**6
    grain+=.36*(.5+.5*np.cos(73*a-9*r))**5
    tint=blend(tint,fire,(.09+.29*grain)*ramp(.52,.67,r)*ramp(.94,.72,r))
    tint=blend(tint,fire,.72*np.exp(-((r-.78)/.12)**2)*ramp(.29,.8,y))
    tint=blend(tint,'#27152E',ramp(.82,.978,r))
    pupil=np.hypot(x/.63,(y+.065)/.624)
    tint=blend(tint,'#20132E',ramp(1.09,.95,pupil))
    tint=blend(tint,'#523467',.54*haze(.06,-.37,.62,.38))
    tint=blend(tint,'#120F29',.65*ramp(.01,-.62,y))
    tint=blend(tint,'#C2B4FF',.21*haze(.29,-.35,.66,.19))
    tint=blend(tint,'#FFF9F4',ramp(.99,1.015,r))
    glow=haze(-.32,-.32,.33,.23)
    tint=blend(tint,'#FFFFF0',.57*glow)
    tint=blend(tint,'#FFFFFF',spot(-.329,-.318,.205,.158)+spot(.046,-.46,.066,.055))
    tint=blend(tint,'#FFFEF6',spot(.417,.267,.087,.079)+.8*spot(.54,.13,.038,.034))
    tint=blend(tint,fire,.66*haze(.27,.58,.31,.09))
    for j in (-3,-2,0,1,3):
        theta=.29*j+.048
        scale=.036 if j%2 else .068
        dx=x-.74*np.sin(theta);dy=y-.74*np.cos(theta)
        tint=blend(tint,'#FFFDEB',ramp(1.25,.48,abs(dx)/scale+abs(dy)/(1.4*scale)))
    glass.paste(Image.fromarray(np.uint8(np.clip(tint+.5,0,255))),(544,448))
    return glass

