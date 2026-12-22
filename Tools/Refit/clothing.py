"""Tailor three original outfits and four additional outfits to the common rig.

The donor posture is not the bind pose. Rebuild the fabric around measured arm
and waist landmarks, with one continuous hem, fitted pocket facings and cuffs.
"""
from limbs import *
from catalog import tops as styles

palette=[
 ('#E4DFD2','#211D30','#F34932'),('#284152','#101924','#93F25B'),
 ('#463760','#211B34','#FFAE35'),('#007366','#043F48','#FF83AB'),
 ('#164566','#271948','#FF4062'),('#FAF6F1','#112E69','#F183B1'),
 ('#CB254D','#172443','#FEA390')]
def colors(i):
    # Neutral donor colours are sampled above the shorts. Saturated trims
    # stay deliberate, suppressing specular spots and scan gaps in the cloth.
    base,trim,accent=map(rgb,palette[i])
    if i<3:return base,trim,accent
    try:d=raw(styles[i])
    except FileNotFoundError:return base,trim,accent
    v=d['v'][::7];c=d['c'][::7].astype(float)
    x,y,z=v.T
    keep=np.linalg.norm(c-base,axis=1)<62
    if keep.sum()>30:
        measured=np.median(c[keep],axis=0)
        base=mix(base,measured,.22)
    return base,trim,accent

def cotton(i,base,trim,accent):
    # Two independent charts: front and back. Graphics use surface-relative
    # registration so neither a hood nor the hem samples a neighbouring panel.
    size=1024 if i<3 else 512
    v,u=np.indices((size,size),dtype='f')
    x=((u+.5)/size-.5)/.454
    h=(1-(v+.5)/size-.045)/.91
    a=abs(x)
    panels=[]
    for back in [False,True]:
        tex=np.broadcast_to(base,(*x.shape,3)).copy()
        def paint(mask,color):tex[mask]=color
        def icon(cx,cy,scale,color):
            q=(x-cx)/scale;w=(h-cy)/scale
            for k in [-1,0,1]:
                u=q-k*.43
                paint((abs(u)<.156)&(abs(w+.04*k-.16*u)<.13-.14*abs(u)),color)
            paint((abs(q)<.49)&(abs(w+.257-.22*abs(q))<.063),color)
        # Bias-cut underarm gussets and a woven double-needle seam.
        seam=a+.54*(h-.68)
        paint((seam>.942)&(h>.63),base*.92)
        paint((abs(seam-.941)<.011)&(h>.64),base*.72)
        paint((abs(seam-.912)<.008)&(h>.65)&((v%7)<4),base*.82)
        if i==0:
            y=h-.61+.29*x+.24*a
            paint(y>.19,accent)
            paint((y>.115)&(y<.176),trim)
            paint((h<.26+.18*x)&(x<.31),trim)
            paint((h<.205+.18*x)&(x<.31),accent)
            if back:
                icon(0,.52,.68,trim)
                icon(0,.55,.68,accent)
            else:
                paint(a<.055,trim)
                paint((a<.021)&(v%15<9),rgb('#FFBB68'))
                icon(.45,.59,.31,trim)
                paint((abs(h-.24-.42*(a-.48))<.027)&(abs(a-.48)<.171),trim)
        elif i==1:
            slope=h-.42-.34*x
            paint((slope>0)&(slope<.11),accent)
            paint((slope>-.061)&(slope<-.033),rgb('#F3FAE9'))
            paint((a>.64)&(h<.64),trim)
            if not back:
                icon(-.41,.69,.22,accent)
                paint((x>.25)&(x<.49)&(h>.18)&(h<.23),rgb('#FFD144'))
            else:icon(0,.77,.4,rgb('#FFF6DD'))
        elif i==2:
            if back:
                paint(h>.74+.1*a,trim)
                icon(0,.64,.45,accent)
            else:
                paint(a<.165+h*.18,trim)
                paint(abs(a-.165-h*.18)<.021,accent)
                paint((abs(h-.72)<.044)&(a<.2),rgb('#FFF1D2'))
                for cx in [-.55,.55]:
                    paint((abs(x-cx)<.242)&(abs(h-.29)<.135),base*.68)
        elif i==3:
            if back:
                # Broad wave across the shoulder blades.
                z=h-.55-.078*np.cos(4*x+.48)
                paint((abs(z)<.078)&(a<.685),accent)
                paint((abs(z+.127)<.018)&(a<.68),accent)
                icon(0,.36,.38,base*1.65)
            else:
                paint((abs(h-.51-.29*a)<.066)&(a<.65),accent)
                paint((abs(h-.404-.29*a)<.014)&(a<.65),accent)
                icon(0,.686,.245,rgb('#FFF1E5'))
        elif i==4:
            y=h-.51-.19*a
            paint(y>.02,trim);paint(abs(y)<.036,accent)
            paint(abs(y+.073)<.012,rgb('#B9F7ED'))
            if back:
                icon(0,.712,.42,rgb('#FFFBF4'))
            else:
                paint(a<.079,trim);paint(a<.021,accent)
                paint((a<.051)&(v%11<4),rgb('#DCBBCA'))
                for s in [-1,1]:
                    pocket=abs(h-.258+.46*(s*x-.48))
                    paint((pocket<.025)&(abs(s*x-.52)<.2),trim)
                    paint((pocket<.008)&(abs(s*x-.52)<.2),accent)
                icon(-.43,.762,.235,rgb('#F2EEED'))
        elif i==5:
            edge=.53+.31*np.maximum(0,a-.47) if back else .527+.407*a
            paint(h>edge,trim)
            for line in [.047,.104]:paint(abs(h-edge-line)<.012,base)
            paint(abs(h-.132)<.01,trim)
            if back:icon(0,.736,.34,accent)
        else:
            paint((a>.72-.21*h)&(h>.127),trim)
            paint((abs(a-.616+.21*h)<.026)&(h>.131),accent)
            if back:
                paint(((h>.726)&(h<.807)&(a<.28))|((abs(x-1.02*(h-.55))<.094)&(h>.258)&(h<.767)),rgb('#FFF6ED'))
                paint((h>.214)&(h<.229)&(a<.32),accent)
            else:
                paint((abs(h-.591-.266*x)<.041)&(a<.55),trim)
                paint((abs(h-.508-.266*x)<.014)&(a<.55),accent)
                icon(0,.74,.37,rgb('#FFF6ED'))
        # Collar, folded hem and diffuse stitch/fold shadows are in the same
        # chart as the torso. No second opaque disc protrudes through a print.
        rib=.084 if i in (3,4,6) else .044
        paint(h<rib,trim if i in (3,4,5,6) else base*.938)
        paint(abs(h-rib)<.009,base*.65)
        paint((abs(h-rib-.018)<.005)&(u%9<5),base*.77)
        if i<3:paint(h<.092,trim)
        if i in [0,1,2,3,4,6]:paint(abs(h-rib*.45)<.009,accent)
        y=h-.927-.018*a
        paint(y>0,trim if i!=0 else base*.87)
        paint(abs(y)<.008,base*.6)
        grain=.008*np.sin(u*1.47)*np.cos(v*1.32)
        wrinkle=.047*np.sin(52*h+6*x+3*np.cos(6*x))*ramp(.41,.015,h)
        groove=.043*np.sin(a*28+4*h)*ramp(.35,1,a)
        shade=(1+grain+wrinkle+groove-.071*a**3-.13*ramp(.896,1,h))
        panels.append(tex*shade[:,:,None])
    return Image.fromarray(np.clip(np.hstack(panels),0,255).astype('uint8'))

def cloth_weights(z):
    hips=ramp(.826,.691,z);chest=ramp(.754,.948,z)
    return {'Hips':hips,'Spine':1.-hips-chest,'Chest':chest}

def make(i):
    body=Body(styles[i])
    base,trim,accent=colors(i)
    hem=[.67,.609,.65,.642,.633,.676,.658][i]
    w=[.198,.216,.195,.21,.208,.191,.191][i]
    thick=i in (0,1,2,3,4)
    rows=[[hem,w*.953,.129,0],[hem+.005,w,.136,0],[hem+.018,w,.136,0],
          [hem+.028,w*.982,.133,0],[hem+.043,w*.979,.132,0],
          [.765,.173,.125,.002],[.838,.161,.121,.003],[.912,.171,.117,0],
          [.948,.184,.116,0],[.973,.189,.11,0],[.99,.181,.105,0],
          [1.011,.159,.098,0],[1.027,.112,.086,0],[1.032,.11,.09,0],
          [1.048,.097,.083,0],[1.053,.085,.078,0],[1.056,.075,.071,0]]
    if thick:rows[5:8]=[[.765,.193,.142,0],[.838,.187,.143,0],[.912,.185,.137,0]]
    # The ribbed hem sits against the hips, with a loose fold just above it.
    if thick:
        rows[0:5]=[[hem,w*.856,.116,0],[hem+.005,w*.89,.119,0],
            [hem+.025,w*.891,.12,0],[hem+.031,w*.88,.119,0],[hem+.054,w*1.017,.146,0]]
        rows[5:8]=[[.765,.181,.134,0],[.838,.164,.127,0],[.912,.177,.132,0]]
    if i==1:
        rows[5:8]=[[.765,.205,.154,0],[.838,.192,.145,0],[.912,.19,.147,0]]
    levels=np.unique(np.round(np.r_[np.array(rows)[:,0],np.linspace(hem+.054,.946,13)],5))
    levels=levels[np.r_[True,np.diff(levels)>.003]]
    cols=64 if i<3 else 36
    angles=np.tile(np.linspace(-np.pi,np.pi,cols,endpoint=False),len(levels))
    z=np.repeat(levels,cols)
    rx,ry,cy=np.moveaxis(radii(rows,z),-1,0)
    def depth(a,z):
        rx,ry,cy=np.moveaxis(radii(rows,z),-1,0)
        fold=.006*np.sin(7*a+5*z)*ramp(.826,hem,z)
        tuck=(z-hem-.091+.037*np.sin(a*3+.46))
        fold+=.009*np.exp(-(tuck/.016)**2)-.006*np.exp(-((tuck-.021)/.013)**2)
        return cy-(ry+fold)*np.cos(a)
    ripple=.007*np.sin(5*angles+13*z)*ramp(.84,hem+.035,z)
    v=np.c_[(rx+ripple)*np.sin(angles),depth(angles,z),z+.012*np.sin(2*angles+.45)*ramp(.778,hem,z)]
    f=grid(len(levels),cols,cap=False)
    front=np.cos(angles[f]).mean(1)>0
    t=(z-hem)/(1.056-hem)
    for use in [True,False]:
        pts,idx=np.unique(f[front==use],return_inverse=True)
        u=.25+.227*np.sin(angles[pts]) if use else .75-.227*np.sin(angles[pts])
        uv=np.c_[u,.045+.91*t[pts]]
        body.add('Front' if use else 'Back',v[pts],idx.reshape(-1,3),'white',cloth_weights(z[pts]),flags=(0,.076),uv=uv)
    # Closed facing inside each opening. Merge with the front/back in Blender.
    for name,row,sign in [('Neckline',v[-cols:],1),('Fold',v[:cols],-1)]:
        inside=row*[.91,.92,1]-[0,0,.01*sign]
        shell=np.vstack((row,inside))
        boundary=grid(2,cols,cap=True)
        body.add(name,shell,boundary[boundary.max(1)>=cols],trim if i!=0 else base*.85,cloth_weights(shell[:,2]))
    # Articulated panels are mapped parametrically to the local torso contour.
    # Their underside sinks into the chest. The raised face follows the same weights.
    def facing(name,x,z,width,c,lift=.006,back=0,n=9):
        zz=np.linspace(z[0],z[-1],n)
        def interp(q):return np.interp(zz,z,q) if np.ndim(q) else np.full(n,q)
        u=np.array([-1,-.94,-.66,-.33,0,.33,.66,.94,1,.94,.52,0,-.52,-.94])
        height=np.array([.05,.8,.98,1,1,1,.98,.8,.05,-.32,-.36,-.39,-.36,-.32])
        xx=interp(x)[:,None]+interp(width)[:,None]*u
        a=np.arcsin(np.clip(xx/radii(rows,zz)[:,0,None],-.987,.987))
        yy=depth(a,np.broadcast_to(zz[:,None],a.shape))-lift*height-back
        vv=np.c_[xx.ravel(),yy.ravel(),np.repeat(zz,len(u))]
        color=np.tile(mix(rgb(c)*.71,c,ramp(-.1,.87,height)),(n,1))
        body.add(name,vv,grid(n,len(u)),color,cloth_weights(vv[:,2]),flags=(0,.086))
    def snap(x,z,r,offset=0):
        h=np.linspace(-.994,.994,6)
        facing('Snap',x,z+h*r,r*np.sqrt(1-h*h),trim,.007,offset,7)
    if i==2:
        for s in [-1,1]:
            facing('Piping',[s*.103,s*.084,s*.065],[.672,.852,1.008],.004,accent,.008)
            for z0,x0 in [(.746,.097)]:
                facing('Pocket',s*x0,[z0-.059,z0-.046,z0-.037,z0+.047],[.017,.045,.051,.049],base*.89,.01)
                facing('Flap',s*x0,[z0+.003,z0+.02,z0+.051],[.005,.052,.051],base*1.035,.007,.008,6)
                snap(s*x0,z0+.026,.011,.016)
            facing('Collar',[s*.045,s*.065,s*.065],[.959,.992,1.038],[.005,.04,.022],base*.88,.012,0,7)
        facing('Pendant',0,[.838,.865,.874],[.002,.023,.012],accent,.008)
    if i==1:
        facing('Webbing',[-.149,-.106,-.034,.057,.103],[.786,.842,.913,.991,1.03],
               [.011,.032,.032,.032,.019],trim,.009,0,21)
        facing('Pouch',-.091,[.74,.751,.84,.85],[.048,.071,.068,.045],trim,.026,.003,13)
        facing('Tape',-.09,[.807,.819],.064,accent,.004,.028,5)
        facing('Tab',-.055,[.782,.818],.008,'#FFC348',.006,.033,5)
        facing('Buckle',[-.068,-.018],[.887,.928],.041,'#776C93',.005,.008,6)
        facing('Band',[-.064,-.024],[.892,.923],.031,trim,.005,.012,6)
    if i==0:
        facing('Zip',0,[hem+.028,1.04],.006,trim,.006,0,24)
        facing('Pull',0,[.949,.982],.013,'#F7AC40',.011,.004,7)
        facing('Label',.111,[hem+.001,hem+.042],.018,accent,.005,0,5)
    if i in (0,3):
        if i==3:facing('Kangaroo',0,[.695,.741,.782,.817],[.128,.127,.084,.076],base*.86,.013,0,12)
        hood,hf=band([(.888,.071,.062,.12),(.93,.136,.078,.146),(1.015,.182,.086,.104),
                      (1.069,.159,.077,.071),(1.099,.124,.065,.063),(1.1,.076,.038,.045)],26)
        body.add('Hood',hood,hf,accent if i==0 else base,'Chest')
        for s in [-1,1]:
            facing('String',[s*.036,s*.043,s*.034],[.882,.946,1.022],.005,trim if i==0 else '#FFE5DD',.008,0,10)
            facing('Tip',s*.036,[.874,.902],.007,accent,.006,.004,4)
    if i==4:
        facing('Zip',0,[.68,.99],.008,accent,.006,0,19)
        facing('Pull',0,[.932,.968],.015,'#FFD798',.007,.004,6)
    if i==5:
        for s in [-1,1]:
            facing('Tie',[s*.071,s*.052,s*.025,0],[.775,.809,.854,.884],[.004,.022,.025,.01],accent,.016,0,10)
        facing('Knot',0,[.852,.863,.89,.899],[.017,.029,.029,.014],'#F664A3',.019,.007,6)
    for side,tag in [(-1,'R'),(1,'L')]:
        end=[1.32,.843,.628,1.633,1.636,.575,.491][i]
        t=np.r_[np.linspace(-.32,end-.115,54 if end>1 else 28),end+np.array([-.085,-.06,-.046,-.034,-.012,0,.006,.009])]
        path=arm_at(tag,t)
        # Draw the sleeve cap inward to meet the sloping neckline.
        cap=ramp(.29,-.32,t)
        path[:,2]-=.057*cap
        path[:,0]-=side*.023*cap
        r=np.interp(t,[-.32,-.19,-.04,.15,.33,.63,.88,1.03,1.28,1.44,1.62],
                    [.023,.051,.068,.075,.072,.061,.058,.064,.073,.072,.054])
        if thick:r+=.008
        if i<3:r+=.017*ramp(.14,.52,t)*ramp(end,end-.16,t)
        r[-8:]=np.array([.073,.071,.068,.064,.063,.062,.059,.05])+(.005 if end<1 else 0)
        coords,idx=tube(path,r,32,thin=.97)
        tt=np.repeat(t,32)
        q=np.tile(np.linspace(0,np.pi*2,32,endpoint=False),len(t))
        pleat=tt+.081*np.sin(q+.6)+.043*np.cos(q*3+tt*4)
        stress=(.006*np.sin(27*pleat)+.003*np.cos(43*pleat))*ramp(.39,.9,tt)*ramp(end-.046,end-.16,tt)
        center=np.repeat(path,32,axis=0)
        coords+=norm(coords-center)*stress[:,None]
        light=.98+stress*11-.085*ramp(.05,-.19,tt)
        col=np.tile(base,(len(tt),1))*light[:,None]
        if i==0:
            col=mix(col,trim,ramp(.22,.32,tt))
            col=mix(col,accent,ramp(.19,.16,abs(tt-.51)))
            col=mix(col,base,ramp(.054,.035,abs(tt-.73)))
        if i==1:
            # The original long sleeve has purple splash marks on the lower forearm.

            centre=1.284+.106*np.cos(4*q)
            ink=np.exp(-((tt-centre)/.134)**2)*(1+.42*np.sin(7*q+5*tt))
            col=mix(col,accent,ramp(.45,.73,ink))
        if i in (4,6):
            edge=side*(coords[:,0]-np.repeat(path[:,0],32))
            col=mix(col,trim,ramp(.012,.042,edge))
            col=mix(col,accent,ramp(.027,.006,abs(coords[:,1]))*ramp(.016,.044,edge))
        col=mix(col,(base*.8 if i in (1,2) else trim),ramp(end-.083,end-.056,tt))
        col=mix(col,accent if i in (0,1,2,3,4,6) else base,ramp(.023,.008,abs(tt-end+.035)))
        body.add('Sleeve'+tag,coords,idx,col,arm_weights(tag,tt),flags=(0,.09))
    if i<3:
        # A loose collar with a rolled facing, short pulls and asymmetrical taped seams.
        # Facing dips toward the clavicle instead of sealing the neck opening.
        a,t=np.meshgrid(np.linspace(-np.pi,np.pi,60,endpoint=False),np.linspace(0,1,11))
        cosine=np.cos(a)
        fwd=ramp(.24,1,cosine)
        z=1.002+.065*t-.048*fwd*(.3+.7*t)+.009*np.sin(3*a+.2)+.014*np.sin(a)
        radius=.151-.044*t+.011*np.sin(t*np.pi)+.005*np.sin(5*a)
        collar=np.c_[(radius*np.sin(a)).ravel(),(-(.115-.022*t+.018*fwd)*cosine).ravel(),z.ravel()]
        facingColor=mix(trim,accent,ramp(.75,.92,t.ravel()))
        body.add('StormCollar',collar,grid(11,60,cap=False),facingColor,'Chest')
        facing('Ticket',.092,[hem+.066,hem+.115],.049,trim,.014,.005,10)
        for j in range(6):
            facing('Print'+str(j),.058+.012*j,[hem+.077,hem+.107-.004*(j%3)],.002+j%2*.002,accent,.006,.021,5)
    body.save(cotton(i,base,trim,accent))

if __name__=='__main__':
    for i in (map(int,sys.argv[1:]) if sys.argv[1:] else range(7)):make(i)
