"""Convert the four supplied seated/flat outfit scans to wearable skinned layers.
The piece replaces the default top. The printed fronts are projected from the original GLB.
"""
from limbs import *
from scipy import ndimage as nd
from catalog import tops as styles
palette=[
    ('#F7F1FE','#1C1C31','#F45A32'),('#F6E7C4','#5943AE','#FAC938'),
    ('#D9BB94','#433347','#F26737'),('#046D60','#034E49','#F68DA1'),
    ('#123A59','#28165D','#EB426A'),('#FFF8FA','#122F79','#F188BF'),
    ('#B92558','#113443','#FD7192')]
def cloth_weights(z):
    hips=ramp(.826,.691,z)
    chest=ramp(.754,.948,z)
    return {'Hips':hips,'Spine':1.-hips-chest,'Chest':chest}
def cloth_v(k):
    d=raw(k);v=d['v'];x,y,z=v.T
    if k=='outfit-hoodie':
        q=np.column_stack([x/.213,(z+.21)/.402,-y+.76*z])
    if k=='outfit-sport':
        q=np.column_stack([y/.244,(x+.089)/.514,z])
    if k=='outfit-sailor':
        q=np.column_stack([x/.226,(y+.041)/.548,z])
    if k=='outfit-jacket':
        q=np.column_stack([(x-.12)/.229,(y-.039)/.441,z])
    keep=(abs(q[:,0])<1.025)&(q[:,1]>-.024)&(q[:,1]<1.014)
    return q[keep],d['c'][keep]
def print_map(i):
    p,c=cloth_v(styles[i])
    # Orthographic donor transfer with a normalised centre chart and padded margins.
    n=512
    uv=((p[:,:2]*[.452,-.88]+[.5,.94])*n).astype(int)
    ids=np.argsort(p[:,2])
    xx,yy=uv[ids].T
    a=np.zeros((n,n,3),'f')
    a[yy,xx]=c[ids]
    empty=np.max(a,axis=2)==0
    d,near=nd.distance_transform_edt(empty,return_indices=True)
    a[empty]=a[near[0][empty],near[1][empty]]
    a=nd.gaussian_filter(a,(1.0,1.0,0))
    base,trim,accent=palette[i]
    if i==3:
        # Repairs the untextured gap between the pocket and sleeves.
        s=ramp(30,135,a[:,:,0]-a[:,:,1]*.31)
        s=nd.gaussian_filter(s,2.3)
        a=mix(base,accent,ramp(.24,.6,s))
    elif i==4:
        a=mix(a,base,.23)
    elif i==5:
        a=mix(a,base,.06)
    else:
        a=mix(a,base,.07)
    a[-12:,-12:]=255
    return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def graphic(body,i,z,pts,c,s=.0045):
    p=loop_path(pts,20)
    v,f=tube(p,s,7)
    body.add('Trim'+str(z),v,f,c,cloth_weights(v[:,2]),flags=(.05,.14))
def make(i):
    k=styles[i];body=Body(k)
    base,accent,edge=palette[i]
    hem=[.657,.645,.611,.642,.632,.701,.677][i]
    width=[.188,.195,.197,.205,.208,.183,.189][i]
    rows=[[hem,width*.97,.129,.0],[hem+.012,width,.132,0],
          [hem+.037,width*.985,.132,0],[.765,.168,.125,.002],[.838,.155,.118,.005],
          [.912,.171,.117,0.],[.948,.186,.115,.0],[.973,.195,.11,.0],
          [.989,.186,.105,0],[1.011,.161,.094,0],[1.032,.121,.083,0.],
          [1.046,.089,.077,.0]]
    if i==1:rows[0:3]=[[hem,.195,.13,0],[hem+.012,.196,.131,0],[hem+.037,.188,.13,0]]
    if i in (3,4):rows[3:6]=[[.765,.192,.141,0],[.838,.186,.144,0],[.912,.18,.139,0]]
    v,f=band(rows,36,levels=23)
    x,y,z=v.T
    scale=(z-hem)/(1.046-hem)
    a=np.tile(np.linspace(-np.pi,np.pi,36,endpoint=False),23)
    # A little hem break follows the same skin weights as the main fabric.
    y+=.004*np.sin(a*7+.65*scale)*ramp(.76,.01,scale)
    z+=.005*np.cos(3*a)*ramp(.49,0,scale)
    maptex=None
    if i<3:
        col=mix(base,accent,.14*ramp(.15,.0,scale))
        body.add('Body',v,f,col,cloth_weights(z),flags=(0,.082))
        # Reapply the colours and shoulder bands visible on each of the three full-body donors.
        if i==1:
            for t in [-.021,0]:
                graphic(body,i,0,[[-.153,-.065,.906+t],[-.107,-.1,.875+t],[0,-.122,.816+t],
                        [.107,-.105,.869+t],[.153,-.069,.897+t]],accent,.014)
        if i==2:
            graphic(body,i,0,[[-.063,-.115,.947],[-.025,-.128,.873],[.017,-.128,.894],[.056,-.108,.934]],accent,.012)
        if i==0:
            for n in range(3):
                graphic(body,i,n,[[-.029,-.124,.88+n*.023],[0,-.126,.905+n*.023],[.026,-.124,.88+n*.023]],accent if n!=2 else edge,.009)
    else:
        maptex=print_map(i)
        front=(y[f].mean(1)<-.016)&(z[f].mean(1)<1.044)
        for use in [False,True]:
            pts,idx=np.unique(f[front==use],return_inverse=True)
            uv=np.column_stack([.5+.448*np.sin(a[pts]),.06+.88*scale[pts]])
            body.add('Front' if use else 'Back',v[pts],idx.reshape(-1,3),'white' if use else base,
                cloth_weights(z[pts]),uv=uv if use else None,flags=(0,.089))
    # Ribbing covers the seam where the garment replaces a short-sleeved default.
    for j in [0,1]:
        if j==0:
            h=hem
            if i in (0,2,5):w=.011
            else:w=.026
            bandv,bf=band([[h-.008,width*.96,.131,0],[h-.003,width*1.02,.136,0],
                            [h+w,width*1.028,.136,0],[h+w+.004,width*.963,.128,0]],36)
        else:
            bandv,bf=band([[1.026,.106,.087,0],[1.033,.109,.089,0],[1.054,.087,.077,0],[1.058,.076,.071,0]],28)
        body.add('Ribbing',bandv,bf,accent if i!=0 or j else base,cloth_weights(bandv[:,2]),flags=(.12 if j else 0,.114))
    for side,tag in [(-1,'R'),(1,'L')]:
        end=[.473,.591,.568,1.633,1.65,.559,.438][i]
        t=np.linspace(-.226,end,17 if end>1 else 10)
        path=arm_at(tag,t)
        r=np.interp(t,[-.23,-.1,.09,.241,.45,.55,.93,1.31,1.616],[.052,.069,.074,.073,.067,.068,.064,.069,.058])
        if i in (3,4):r+=.008
        coords,idx=tube(path,r,20)
        t_all=np.repeat(t,20)
        color=mix(base,accent,ramp(end-.126,end-.063,t_all))
        if i==5:color=mix(color,base,ramp(end-.062,end-.015,t_all))
        if i==4:
            detail=ramp(.038,.017,abs(coords[:,1]))*ramp(.009,.06,side*(coords[:,0]-np.repeat(path[:,0],20)))
            color=mix(color,edge,detail)
        body.add('Sleeve'+tag,coords,idx,color,arm_weights(tag,t_all),flags=(.05,.14))
        rim=np.array([end-.041,end-.014,end+.008,end+.013])
        sm,sf=tube(arm_at(tag,rim),np.array([1,1.034,1.016,.83])*r[-1],20)
        body.add('Hem'+tag,sm,sf,accent if i!=5 else base,arm_weights(tag,np.repeat(rim,20)),flags=(.15,.14))
    if i==3:
        hood,hf=band([(.888,.071,.062,.12),(.93,.136,.078,.146),(1.015,.182,.086,.104),
                      (1.069,.159,.077,.071),(1.099,.124,.065,.063),(1.1,.076,.038,.045)],26)
        body.add('Hood',hood,hf,base,'Chest')
        for s in [-1,1]:
            graphic(body,i,0,[[.045*s,-.071,1.047],[.055*s,-.117,.989],[.051*s,-.135,.946],[.046*s,-.147,.893]],edge)
    if i==4:
        graphic(body,i,0,[[0,-.085,1.041],[0,-.136,.926],[0,-.145,.846],[0,-.145,.735],[0,-.136,hem+.02]],edge,.005)
    body.save(maptex)
if __name__=='__main__':
    for i in (map(int,sys.argv[1:]) if sys.argv[1:] else range(7)):make(i)

