"""Unpose the usable palm and each pair of shoes. Retopologize the fused joints along neutral chains."""
from surface import *
from head import skins

pants={'Inkling':'#25223E','InklingVariant':'#254C46','Octoling':'#22213A'}
trim={'Inkling':'#FE5B2C','InklingVariant':'#FC9741','Octoling':'#FA3E75'}
def aligned_shoe(k):
    d=raw(k);v=d['v'];x,y,z=v.T
    if k=='Inkling':
        take=(z>.108)&(z<.338)&(x<-.439)&(y<.277)
        origin=[-.586,.049,.184];rot=[-16,0,0]
    elif k=='InklingVariant':
        take=(z<.26)&(x>.326)&(y<.35)
        origin=[.537,.145,.081];rot=[47,-14,4]
    else:
        take=(z<.239)&(x<-.027)
        origin=[-.191,-.071,.109];rot=[20,-9,2]
    pts=Rotation.from_euler('zxy',rot,degrees=True).apply(v[take]-origin)
    color=d['c'][take]
    keep=(abs(pts[:,0])<.14)&(abs(pts[:,1])<.246)&(pts[:,2]<.14)
    pts,color=pts[keep],color[keep]
    low,high=np.percentile(pts,[.08,99.93],axis=0)
    # Put the sole at zero. Normalize to a consistent ankle and toe flex point.
    pts=(pts-low)/(high-low)*[.207,.339,.211 if k!='Octoling' else .183]+[-.1035,-.232,0]
    pts[:,2]=np.maximum(pts[:,2]-.013,0)
    return pts,color
def shoes(body,k):
    pts,color=aligned_shoe(k)
    # The original shoe sides are incomplete where they met the stand. Restore cross sections from
    # their envelopes, then project the intact upper, toe print and side panels into the new loops.
    z,y,x=pts[:,2],pts[:,1],pts[:,0]
    target=np.linspace(-.225,.101,24)
    sections=[]
    for t in target:
        m=abs(y-t)<.014
        a,b=np.percentile(x[m],[1,99])
        top=np.percentile(z[m],94)
        sections.append([max(.01,(b-a)*.5),np.clip(top,.078,.193)])
    from scipy.ndimage import gaussian_filter1d
    w,h=gaussian_filter1d(np.array(sections),1.55,axis=0).T
    w=np.clip(w,.063,.101);w[0]*=.64;w[-1]*=.67
    h=np.maximum(.086,h)
    # Square off the sole without flattening the upper.
    cut=np.array([[-.95,0],[-1,.1],[-1,.33],[-.94,.53],[-.85,.7],[-.61,.92],[-.35,.985],
                  [0,1],[.35,.985],[.61,.92],[.85,.7],[.94,.53],[1,.33],[1,.10],[.94,0],[0,0]])
    upper=[]
    for t,width,high in zip(target,w,h):
        upper.append(np.column_stack([cut[:,0]*width,np.full(len(cut),t),.024+cut[:,1]*(high-.022)]))
    upper=np.asarray(upper).reshape(-1,3)
    f=grid(len(target),len(cut))
    upper=blur(upper,f,2,.268)
    col=sample(pts,color,upper,14)
    mean=col.mean(1)
    if k=='Inkling':
        shade=mix('#231E32','#FFFCF1',ramp(88,161,mean))
        shade=mix(shade,'#FC643C',ramp(35,128,col[:,0]-col[:,1]))
        sole='#3A2B42';laces='#D7C9E3'
    elif k=='InklingVariant':
        shade=mix('#222136','#60464F',ramp(35,126,mean))
        shade=mix(shade,'#E9462B',ramp(15,54,col[:,0]-col[:,1]))
        sole='#D7A46C';laces='#F8613C'
    else:
        shade=mix('#62537B','#E8EAF2',ramp(44,161,mean))
        shade=mix(shade,'#FF8555',ramp(12,54,col[:,0]-col[:,1]))
        sole='#FFF8F0';laces='#FFFAED'
    col=mix(shade,col,.16)
    rim=np.array([[-.68,.09],[-.89,.285],[-1.,.73],[-.94,.94],[-.69,1],
       [0,1],[.69,1],[.94,.94],[1,.73],[.89,.285],[.68,.09],[0.,0.]])
    rubber=[]
    for t,width in zip(target,w):
        space=ramp(-.17,-.235,t)*.007
        rubber.append(np.column_stack([rim[:,0]*(width+.008),np.full(len(rim),t),space+rim[:,1]*.052]))
    rubber=np.vstack(rubber)
    bottom=grid(len(target),len(rim))
    stripe=mix(sole,trim[k],ramp(.038,.049,rubber[:,2]))
    for side,tag in [(-1,'R'),(1,'L')]:
        def attach(label,v,f,col):
            m=v.copy()
            m[:,0]=side*(.116+v[:,0])
            toe=ramp(-.095,-.18,m[:,1])
            body.add(label+tag,m,f[:,::side],col,{'Toe'+tag:toe,'Foot'+tag:1-toe},flags=(0,.19))
        attach('Upper',upper,f,col)
        attach('Sole',rubber,bottom,stripe)
        for j in range(4):
            t=-.13+j*.027
            top=np.interp(t,target,h)
            line=loop_path([[-.056,t,top-.018],[-.036,t-.005,top+.003],[0,t-.008,top+.01],[.036,t-.005,top+.003],[.056,t,top-.018]],9)
            lace,index=tube(line,.0057,6,up=[0,0,1])
            attach('Lace'+str(j),lace,index,laces)
        ankle=rest['Foot'+tag]
        collar,idx=band([(.129,.073,.076,.0),(.146,.077,.079,0),(.175,.074,.075,.005),
                     (.184,.065,.071,.005),(.186,.052,.062,.006)],20)
        collar[:,0]+=ankle[0]
        body.add('Heel'+tag,collar,idx,mix(sole,trim[k],ramp(.161,.186,collar[:,2])),'Foot'+tag)
def legs(body,k):
    # Preserve the three source leg shapes while easing the shared knee and ankle.
    loose=k=='InklingVariant'
    rows=[[.11,.041,.047,.005,.116],[.154,.046,.05,.003,.115],[.19,.044,.046,0,.115],
          [.232,.046,.047,0,.115],[.278,.054,.056,-.003,.113],[.325,.053,.056,-.014,.11],
          [.364,.051,.053,-.024,.106],[.392,.053,.056,-.032,.104],[.417,.055,.054,-.026,.102],
          [.437,.056,.056,-.023,.101],[.45,.056,.056,-.022,.101],[.455,.063,.064,-.019,.1],
          [.467,.065,.067,-.017,.099],[.48,.064,.068,-.015,.099],[.516,.072,.079,-.009,.098],
          [.566,.079,.088,-.002,.096],[.614,.085,.093,-.001,.094],[.67,.086,.094,.003,.091],
          [.704,.076,.083,.002,.089]]
    v,f=band(rows,20)
    x,y,z=v.T
    if loose:
        p=ramp(.177,.347,z)*ramp(.678,.521,z)
        x[:]+=(x-.109)*.42*p
        y[:]+=y*.35*p+.009
    x[:]-=(x-.095)*ramp(.551,.708,z)*.34
    knee=ramp(.329,.462,z);foot=ramp(.203,.097,z);hip=ramp(.575,.691,z)
    leg=ramp(.201,.218,z)
    cloth=ramp(.448,.454,z) if not loose else ramp(.207,.234,z)
    col=mix('#292539',skins[k],leg)
    col=mix(col,pants[k],cloth)
    col=mix(col,trim[k],ramp(.214,.192,z)*ramp(.178,.186,z))
    col=mix(col,'#493D59',ramp(.028,.005,abs(z-.469))*.48)
    for side,tag in [(-1,'R'),(1,'L')]:
        weights={'Foot'+tag:foot,'Shin'+tag:1-knee-foot,'Thigh'+tag:knee-hip,'Hips':hip}
        body.add('Leg'+tag,v*[side,1,1],f[:,::side],col,weights,
                 flags=np.c_[-leg*(1-cloth),np.full(len(v),.18)])
    waist,f=band([(.572,.11,.062,.025),(.589,.151,.088,.013),(.641,.171,.114,.001),
                  (.683,.166,.112,0),(.746,.136,.097,.0),(.781,.111,.085,0)],28)
    body.add('Waist',waist,f,pants[k],'Hips')
    shoes(body,k)

def palm():
    b=raw('Inkling');x,y,z=b['v'].T;r,g,bl=b['c'].astype(float).T
    good=(x<-.581)&(z>.484)&(z<.697)&(y<.336)&(r>g*1.26)&(r>117)
    p=b['v'][good]
    v,f=filled(p,.0041,2,1.06,946)
    v=(v-[-.697,.219,.682])*[.724,.743,.816]
    # Free right hand of the supplied inkling, mirrored to replace the fused weapon palm.
    return v,f
def arm_line(tag):
    a,b,c=[rest[key+tag] for key in ('Arm','Fore','Hand')]
    return a,b,c
def arm_at(tag,t):
    a,b,c=arm_line(tag)
    t=np.asarray(t)
    return np.where(t[...,None]<1,a+(b-a)*t[...,None],b+(c-b)*(t[...,None]-1))
def arm_weights(tag,t):
    collar=ramp(.36,-.04,t);elbow=ramp(.71,1.29,t);hand=ramp(1.79,2.08,t)
    return {'Collar'+tag:collar,'Arm'+tag:1-collar-elbow,'Fore'+tag:elbow-hand,'Hand'+tag:hand}
def arms(body,k):
    hand,hf=palm()
    for side,tag in [(-1,'R'),(1,'L')]:
        t=np.array([-.14,0,.15,.28,.4,.65,.81,.91,1.0,1.1,1.19,1.35,1.59,1.78,1.93,2.04,2.105])
        line=arm_at(tag,t)
        radius=[.047,.057,.054,.049,.043,.04,.039,.04,.041,.043,.044,.045,.043,.039,.037,.039,.029]
        v,f=tube(line,radius,16)
        weights=arm_weights(tag,np.repeat(t,16))
        body.add('Sleeveless'+tag,v,f,skins[k],weights,flags=(-1,.087))
        wrist=rest['Hand'+tag]
        p=Rotation.from_euler('y',-side*31,degrees=True).apply(hand*[-side,1,1])
        body.add('Palm'+tag,p+wrist,hf[:,::-side],skins[k],'Hand'+tag,flags=(-1,.13))
        # Cloth cuff over the actual wrist seam.
        t=np.array([1.679,1.69,1.73,1.825,1.84,1.853])
        v,f=tube(arm_at(tag,t),[.04,.045,.046,.046,.045,.039],16)
        color=mix('#1A182D',trim[k],np.repeat([0,0,0,0,1,1],16))
        body.add('Cuff'+tag,v,f,color,arm_weights(tag,np.repeat(t,16)),flags=(.1,.34))

def torso(body,k):
    v,f=band([(.937,.089,.081,.0),(1.007,.095,.078,.0),(1.042,.08,.069,0),
            (1.074,.071,.068,0),(1.128,.067,.067,0),(1.187,.079,.07,0)],22)
    neck=ramp(.968,1.109,v[:,2])
    body.add('Neck',v,f,skins[k],{'Chest':1-neck,'Neck':neck},flags=(-1,.18))

