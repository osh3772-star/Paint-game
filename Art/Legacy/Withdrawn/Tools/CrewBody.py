"""Section-based retopology of the supplied meshes. Use a shared joint frame, not the scanned lunge."""
def fitted(p,key,rows,c,n=20,axis=2):
    # Map measured radial sections to the joint guide. Ignore distant fused props.
    cloud=raw[key].copy()
    if axis==0:
        cloud=cloud[:,[1,2,0]]
        cloud[:,2]*=1 if key=='Arm_L' else -1
    lo,hi=np.percentile(cloud[:,2],[4,96])
    start=len(p.v)
    ribbon(p,rows,c,n,axis=(1,0,0) if axis==2 else (0,1,0))
    for i,row in enumerate(rows):
        t=i/(len(rows)-1)
        z=lo+(hi-lo)*t
        xy=cloud[abs(cloud[:,2]-z)<(hi-lo)*.073,:2]
        if len(xy)<15:continue
        xy-=np.median(xy,axis=0)
        xy/=np.maximum(.003,np.percentile(abs(xy),85,axis=0))
        rad=np.linalg.norm(xy,axis=1)
        ang=np.arctan2(xy[:,1],xy[:,0])
        factors=[]
        for j in range(n):
            r=rad[np.cos(ang-tau*j/n)>.89]
            factors.append(np.percentile(r,77) if len(r)>3 else 1.)
        factors=np.array(factors)
        factors=np.clip(factors/np.median(factors),.78,1.22)
        for j,f in enumerate(factors):
            center=Vector(row[:3])-p.origin
            idx=start+i*n+j
            p.v[idx]=center+(p.v[idx]-center)*float(.4+.6*f)
def portrait(i):
    h=Part('Head',(0,0,1.202))
    fitted(h,'Head',[(0,-.064,1.159,.045,.043),(0,-.062,1.182,.115,.112),
        (0,-.046,1.225,.192,.161),(0,-.025,1.303,.247,.193),(0,0,1.405,.272,.225),
        (0,.015,1.505,.244,.216),(0,.014,1.603,.156,.14),(0,0,1.641,.057,.048)],skinHi,32)
    if i!=2:h.ball((0,-.229,1.36),(.197,.031,.042),black,n=20)
    for s in (-1,1):
        if i==2:
            h.ball((s*.26,-.027,1.335),(.047,.056,.078),skin,(0,s*31,0))
        else:
            ribbon(h,[(s*.21,0,1.313,.051,.052),(s*.275,.001,1.343,.053,.068),
                (s*.349,.017,1.391,.031,.037),(s*.41,.045,1.44,.004,.005)],skinHi,12,(0,1,0))
            h.ball((s*.303,-.042,1.366),(.068,.015,.023),skin,(0,-s*26,0),12)
        h.hoop((s*.278,-.043,1.299),.024,.006,sun,(90,0,0),12)
        r=(0,-s*(14+i*2),s*17)
        h.ball((s*.106,-.213,1.36),(.129,.055,.098),black,r,24)
        h.ball((s*.104,-.232,1.358),(.101,.05,.077),shell,r,22)
        h.ball((s*.082,-.269,1.358),(.054,.019,.068),eye,r,18)
        h.ball((s*.08,-.283,1.36),(.026,.011,.054),black,r,14)
        h.ball((s*.082-.011,-.293,1.397),(.015,.006,.016),shell,n=10)
        h.ball((s*.106,-.219,1.466),(.083,.023,.025),team,(0,-s*24,s*14),16)
        for j in range(3):h.ball((s*(.125+j*.019),-.203+.009*j,1.26+.008*j),(.006,.006,.005),skin,n=8)
    h.ball((0,-.228,1.283),(.016,.015,.012),skin,n=10)
    ribbon(h,[(-.053,-.219,1.233,.003,.003),(-.021,-.224,1.224,.006,.007),(.02,-.223,1.224,.006,.007),(.048,-.217,1.245,.003,.003)],black,8,(0,1,0))
    return h
def uniform(i):
    a=Part('Chest',(0,0,.731))
    fitted(a,'Torso',[(0,0,.602,.153,.113),(0,0,.628,.192,.131),(0,0,.688,.188,.133),
       (0,0,.78,.162,.115),(0,.008,.885,.145,.109),(0,.012,1.014,.16,.123),
       (0,.009,1.087,.194,.119),(0,.004,1.127,.148,.087),(0,0,1.14,.08,.074)],coat)
    a.tube((0,0,.641),(.198,.145,.048),trim,n=22)
    a.tube((0,0,1.152),(.071,.068,.122),skinHi,n=14)
    a.hoop((0,0,1.124),.089,.026,trim,n=18)
    a.box((0,-.129,.95),(.187,.026,.166),trim,.012)
    for j in range(3):a.box((.042*(j-1),-.146,.952),(.022,.017,.068+j*.016),team,.007,(0,21,0))
    for s in (-1,1):
        cap(a,(s*.13,-.072,1.104),(s*.144,-.081,.72),.018,dark,n=8)
        a.box((s*.14,-.098,.8),(.047,.026,.06),sun,.009)
    a.box((0,.138,.915),(.204,.106,.319),black,.034)
    for z in [.734,1.128]:
        a.tube((0,.203,z),(.102,.102,.064),dark,n=16)
        a.tube((0,.203,z+.013),(.105,.105,.016),sun,n=16)
    a.tube((0,.203,.932),(.088,.088,.36),edge,n=14)
    a.tube((0,.203,1.185),(.054,.054,.056),team,n=14)
    for j in range(5):a.box((-.025,.309,.809+j*.06),(.046 if j%2==0 else .024,.012,.009),shell,.003,n=1)
    g=Part('Gauge',(0,.203,.763))
    g.tube((0,.203,.932),(.098,.098,.338),team,n=18)
    return [a,g]
def appendages(s):
    k='.L' if s<0 else '.R'
    leg='Leg_R' if s<0 else 'Leg_L'
    arm='Arm_L' if s>0 and 'Arm_L' in raw else 'Arm_R'
    if arm not in raw:arm='Arm_L'
    x=.105*s
    t=Part('Thigh'+k,(x,0,.677))
    fitted(t,leg,[(x,0,.336,.056,.059),(x,0,.395,.065,.064),(x,0,.496,.079,.072),(x,0,.595,.087,.084),(x,0,.698,.078,.073)],dark,14)
    t.tube((x,0,.482),(.084,.081,.047),trim,n=16)
    l=Part('Shin'+k,(x,0,.366))
    cap(l,(x,0,.364),(x,.012,.149),.058,skinHi,.042,12)
    l.tube((x,.007,.224),(.062,.063,.124),shell,n=14)
    for z in (.256,.279):l.tube((x,.007,z),(.064,.065,.011),team,n=14)
    b=Part('Step'+k,(x,.014,.154))
    fitted(b,leg,[(x,-.062,.021,.096,.173),(x,-.064,.069,.108,.182),(x,-.054,.125,.105,.166),(x,.008,.17,.085,.103),(x,.019,.203,.078,.084)],team,16)
    b.box((x,-.062,.039),(.209,.374,.078),shell,.035,n=3)
    b.box((x,-.064,.023),(.208,.371,.043),dark,.019)
    b.tube((x,.012,.191),(.081,.092,.041),trim,n=16)
    for j in range(3):b.box((x,-.068-j*.04,.173-j*.015),(.121,.031,.024),shell,.01,(14,0,0))
    a=Part('Arm'+k,(s*.166,0,1.073))
    fitted(a,arm,[(s*.163,0,1.1,.075,.074),(s*.195,0,1.036,.084,.084),(s*.22,0,.966,.076,.074),(s*.238,0,.908,.074,.072)],coat,14,0)
    a.tube((s*.232,0,.923),(.081,.082,.035),trim,(0,-s*14,0),14)
    cap(a,(s*.213,0,.978),(s*.25,0,.827),.05,skinHi,.044,12)
    e=Part('Elbow'+k,(s*.25,0,.827))
    cap(e,(s*.25,0,.827),(s*.245,-.192,.746),.049,skinHi,.037,12)
    e.rod((s*.247,-.121,.775),(s*.245,-.17,.756),.057,trim,14)
    h=Part('Palm'+k,(s*.245,-.19,.746))
    h.ball((s*.245,-.206,.744),(.062,.081,.069),skinHi,n=14)
    h.ball((s*.209,-.222,.775),(.039,.044,.038),skinHi,n=12)
    for j in range(3):h.ball((s*.237,-.263,.714+.025*j),(.05,.03,.019),skinHi,n=10)
    return [t,l,b,a,e,h]
def playable(i,key):
    global raw,coat,trim,skinHi,skin
    raw=np.load('QA/'+key+('' if i==0 else '_tpose')+'.npz')
    coat=['FAF7EA','46618E','F1E7CD'][i]
    trim=['171C2B','D8A757','B63841'][i]
    skinHi=['FFB480','D88251','BB7044'][i]
    skin=['D9774A','A54C37','8F4638'][i]
    return uniform(i)+[portrait(i),crown(i,key)]+appendages(-1)+appendages(1)
