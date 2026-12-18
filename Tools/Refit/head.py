"""Fit sealed scalp/cheek loops to the three posed GLB heads. No hat, hair, or glasses in this mesh."""
from surface import *
from guides import aligned
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter
skins={'Inkling':'#F49268','InklingVariant':'#C6743D','Octoling':'#9F5B3A'}
irises={'Inkling':('#542525','#FDA314','#FFF14D'),'InklingVariant':('#164956','#1DD2BC','#A8FF4F'),'Octoling':('#48265F','#DE3064','#FFBE38')}
# Eyes are centred on the y=0 plane in this local XZ chart. The lower atlas holds the blink pose.
def face_map(k):
    size=2048
    base=Image.new('RGB',(size,size),skins[k])
    a=Image.new('L',base.size,0)
    draw=ImageDraw.Draw(base)
    mask=ImageDraw.Draw(a)
    def uv(x,z,side=1):return ((.5+x*side/.54)*size,(.25-z/.54+blink*.5)*size)
    def curve(ctrl,color,side=1,width=None,d=draw):
        p=np.array([uv(x/1000.,z/1000.,side) for x,z in ctrl])
        if width==None:p=np.vstack([p,p[0]])
        s=CubicSpline(np.arange(len(p)),p,bc_type='periodic' if width is None else 'natural')
        xy=s(np.linspace(0,len(p)-1,len(p)*8))
        if width is None:d.polygon([tuple(pt) for pt in xy],color)
        else:d.line([tuple(pt) for pt in xy],color,width=int(width*size/540),joint='curve')
    def disk(x,y,rx,ry,color,s=1,target=draw):
        u,v=uv(x/1000,y/1000,s)
        dx,dy=rx*size/540,ry*size/540
        target.ellipse((u-dx,v-dy,u+dx,v+dy),color)
    # Closely follow the donor landmarks, restoring the areas obscured by glass, specular glare and damaged UVs.
    b=k=='InklingVariant';c=k=='Octoling'
    ink='#211328' if c else '#20142B'
    cx=100 if b else 95
    for blink in [0,1]:
        if not c:curve([(-49,12),(-14,6),(14,6),(49,12),(48,-18),(16,-10),(-16,-10),(-48,-18)],ink)
        for s in [-1,1]:
            if c:
                shape=[(21,-14),(48,19),(103,49),(166,65),(161,20),(151,-28),(106,-59),(49,-56)]
            elif b:
                shape=[(20,-4),(48,44),(109,66),(161,44),(177,-6),(153,-52),(95,-68),(43,-51)]
            else:
                shape=[(14,-4),(47,24),(113,54),(154,52),(171,12),(154,-38),(97,-65),(43,-47)]
            curve(shape,ink,s)
            if c:
                curve([(132,59),(184,80),(161,41),(133,38)],ink,s)
                curve([(153,33),(180,41),(158,14)],ink,s)
            if not blink:
                eye=[(32,-9),(63,15),(119,42),(146,41),(158,6),(140,-32),(91,-53),(48,-37)]
                if b:eye=[(33,-3),(58,36),(112,54),(153,34),(166,-5),(143,-43),(99,-56),(50,-42)]
                if c:eye=[(36,-15),(69,9),(122,38),(149,40),(145,-12),(127,-35),(91,-51),(54,-45)]
                curve(eye,255,s,d=mask)
                curve(eye,'#FFFDF4',s)
            else:
                curve([(39,-19),(80,-2),(121,6),(147,2)],'#73505C',s,4)
                curve([(31,-18),(90,-6),(150,5)],'#130C1C',s,8)
            brow=[(42,65),(57,55),(102,76),(132,93),(96,95),(55,83)]
            if b:brow=[(55,81),(83,103),(120,109),(136,97),(104,96),(67,74)]
            if c:brow=[(49,57),(55,49),(89,70),(113,93),(89,88)]
            curve(brow,'#421934' if c else '#592332',s)
            for j in range(3):
                disk(108+14*j,-70+(j%2)*6,3.2,2.2,'#BE5A40' if k=='Inkling' else '#763427',s)
        curve([(-35,-97),(-21,-103),(3,-105),(22,-99),(34,-92)],'#62233A',width=5.8)
        curve([(-22,-101),(-8,-104),(12,-101)],'#FFBC95',width=2.2)
        curve([(-14,-68),(-4,-72),(8,-71)],'#9C4636' if not c else '#6D3230',width=3)
    layer=base.copy()
    ds=ImageDraw.Draw(layer)
    blink=0
    for s in [-1,1]:
        dark,lit,spec=irises[k]
        xx=cx-5
        disk(xx,-2,45,53,ink,s,ds)
        disk(xx,-3,41,49,dark,s,ds)
        disk(xx,-11,38,41,lit,s,ds)
        disk(xx,-22,30,27,spec,s,ds)
        disk(xx,2,26,40,'#1D122B',s,ds)
        disk(xx,11,21,23,'#2F2247',s,ds)
        disk(xx-15*s,13,10,11,'#FFFFFF',s,ds)
        disk(xx+16*s,-20,4,5,'#FFFFFF',s,ds)
        disk(xx-4*s,-43,5,2,'#FFFFFF',s,ds)
    base.paste(layer,(0,0),a)
    # A white island in unused texture space serves vertex-painted seams, limbs, and shoes.
    ImageDraw.Draw(base).rectangle((size-32,size-32,size,size),'#FFFFFF')
    # Alpha is a tint mask, never transparency. Rasterize it before filtering RGB
    # so eye paint, lips, freckles and both blink states keep their own colors.
    ref=rgb(skins[k]).astype('uint8')
    bare=Image.fromarray((np.all(np.asarray(base)==ref,axis=2)*255).astype('uint8'))
    base=base.resize((1024,1024),Image.Resampling.LANCZOS)
    base.putalpha(bare.resize((1024,1024),Image.Resampling.LANCZOS))
    return base

def cranium(body,k):
    v,c=aligned(k)
    x,y,z=v.T
    r,g,b=c.astype(float).T
    skin=(r>g*1.23)&(r>b*1.48)&(g>35)
    good=(abs(x)<.228)&(y<-.048)&(z>-.186)&(z<.173)&(skin|((z>-.07)&(z<.05)&(b<r*1.32)))
    source_pts=v[good]
    # Surface at each measured loop is pulled toward the scan. Absent scalp and occluded regions
    # are closed from the temple and chin profiles; the rear is always continuous.
    a=1.0 if k=='Inkling' else .972 if k=='InklingVariant' else .956
    rows=[[-.185,.014,.017,-.067],[-.18,.054,.065,-.065],[-.157,.106,.121,-.043],
      [-.129,.154,.154,-.028],[-.094,.193,.178,-.011],[-.032,.216,.194,-.003],
      [.012,.222,.202,0],[.078,.231,.209,.008],[.149,.214,.201,.012],
      [.204,.172,.168,.019],[.247,.102,.111,.019],[.266,.046,.052,.02],[.271,.006,.008,.02]]
    pts,f=band(rows,cols=68,levels=46)
    pts[:,0]*=a
    x,y,z=pts.T
    d,i=cKDTree(source_pts).query(pts,k=26)
    matched=source_pts[i].mean(axis=1)
    push=(matched-pts)*ramp(.108,.008,d.mean(1))[:,None]
    push=gaussian_filter(push.reshape(46,68,3),(1.25,1.25,0),mode=('nearest','wrap','nearest')).reshape(-1,3)
    wear=ramp(.025,-.135,y)*ramp(-.181,-.141,z)*ramp(.19,.109,z)
    pts+=np.clip(push,-.026,.026)*wear[:,None]*.73
    # Preserve rounded cheeks and eye volumes across the occluded bridge.
    x,y,z=pts.T
    exp=np.exp
    y-=ramp(-.075,-.149,y)*(.018*exp(-((x/.034)**2+((z+.051)/.026)**2))
        +.015*exp(-(((abs(x)-.096)/.069)**2+(z/.065)**2)))
    front=(y<-.052)&(abs(z)<.135)&(abs(x)<.211)
    uv=np.column_stack([.5+x/.54,.75+z/.54])
    uv[~front]=[.995,.005]
    # Split seams at the chart edge. This keeps painted details off the back and avoids UV stretching.
    use=front[f].all(1)
    color=mix(skins[k], '#C44637' if k=='Inkling' else '#823238',
        .24*exp(-(((abs(x)-.134)/.046)**2+((z+.077)/.029)**2))*ramp(.0,-.139,y))
    for face in [False,True]:
        ids,index=np.unique(f[use==face],return_inverse=True)
        xyz=pts[ids]+rest['Head']
        col=color[ids]
        if face:col=(col/rgb(skins[k])*255).clip(0,255)
        body.add('Face' if face else 'Scalp',xyz,index.reshape(-1,3),col,flags=(-1,-1 if face else .09),uv=uv[ids] if face else None)
    return face_map(k)

def ears(body,k):
    source='Inkling' if k=='InklingVariant' else k
    v,c=aligned(source)
    x,y,z=v.T
    r,g,b=c.astype(float).T
    if source=='Inkling':
        keep=(x>.228)&(z>-.108)&(z<.101)&(r>g*1.37)&(b<r*.8)&(abs(y)<.138)
    else:
        keep=(x<-.234)&(z>-.043)&(z<.155)&(r>g*1.32)&(b<r*.8)&(abs(y)<.177)
    pts=v[keep].copy()
    if source=='Octoling':pts[:,0]*=-1
    m,f=filled(pts,.005,3,1.15,436)
    q=(m-m.min(0))/np.maximum(.0001,np.ptp(m,axis=0))
    m=(q-[0,.5,.5])*[.15 if source=='Inkling' else .135,.079,.131]+[.195,.0,-.001]
    m[:,1]+=.014+.019*q[:,0]-.006*(1-q[:,0])
    shade=ramp(.05,.4,q[:,0])*ramp(1,.79,q[:,0])*ramp(.45,.18,np.abs(q[:,2]-.52))*ramp(.5,.22,q[:,1])
    m[:,1]+=.012*shade
    col=mix(skins[k],'#BB4C3E' if k=='Inkling' else '#893323',.71*shade)
    for side in [-1,1]:
        body.add('Ear',m*[side,1,1]+rest['Head'],f if side>0 else f[:,::-1],col,flags=(-1,.1))

if __name__=='__main__':
    for key in players:
        body=Body(key)
        tex=cranium(body,key)
        ears(body,key)
        body.save(tex)

