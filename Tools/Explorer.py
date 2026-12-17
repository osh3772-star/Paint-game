"""Vela, an articulated sailor. Coordinates in metres, Z up, forward -Y.
The two style sheets supplied in the project guide face, hair and outfit.
The geometry is hand-built here and is kept in editable rigid groups.
"""
from pathlib import Path
exec((Path(__file__).parent/'Atelier.py').read_text(encoding='utf8').split('def hero():')[0])
skin='F19764';skinHi='FFB177';cheek='DC6145';black='180F24';dark='211E37'
rope='78474D';jacket='F65B28';boot='272342';shell='FFFAEF';sea='2EE3C8'
# Sweep a closed elliptical rib cage along a 3D curve, using a carried surface frame.
def ribbon(part,sections,c,n=14,axis=(1,0,0),fade=None):
    points=[Vector(v[:3]) for v in sections]
    start=len(part.v)
    u=Vector(axis)
    for i,(p,s) in enumerate(zip(points,sections)):
        a=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
        u=(u-u.dot(a)*a).normalized();v=a.cross(u).normalized()
        for j in range(n):
            q=tau*j/n
            part.v.append(p-part.origin+cos(q)*s[3]*u+sin(q)*s[4]*v)
            if c in (eye,team):tint=(1,1,1,1)
            else:tint=color(c)
            if fade:tint=fade(i/(len(sections)-1),j/n)
            part.colors.append(tint)
    def face(a,b,c1,smooth):
        part.f.append((a,b,c1));part.shade.append(smooth);part.slots.append(1 if c==team else 2 if c==eye else 0)
    for i in range(len(points)-1):
        for j in range(n):
            a=start+i*n+j;b=start+i*n+(j+1)%n
            face(a,b,b+n,True);face(a,b+n,a+n,True)
    end=start+(len(points)-1)*n
    for j in range(1,n-1):
        face(start,start+j+1,start+j,False);face(end,end+j,end+j+1,False)
def cap(p,a,b,r,c,end=None,n=10):
    p.rod(a,b,r,c,n,(end or r)/r)
    p.ball(a,(r,)*3,c,n=n);p.ball(b,((end or r),)*3,c,n=n)
def stripe(p,h,x,y,z,w,d,c):
    p.tube((x,y,z),(w,d,h),c,n=16)

def makeHead():
    h=Part('Head',(0,0,1.226))
    ribbon(h,[(0,-.067,1.188,.046,.057),(0,-.067,1.213,.123,.121),
        (0,-.043,1.262,.197,.178),(0,-.014,1.342,.243,.204),
        (0,-.008,1.43,.258,.218),(0,.008,1.52,.235,.193),
        (0,.014,1.61,.162,.158),(0,0,1.635,.061,.05)],skinHi,28)
    h.ball((0,-.213,1.383),(.216,.051,.089),black,n=24)
    for s in [-1,1]:
        # Pointed fin, amber studs, elastic mask strap.
        ribbon(h,[(s*.198,-.005,1.338,.061,.055),(s*.249,.001,1.354,.056,.064),
            (s*.307,.021,1.403,.04,.048),(s*.37,.046,1.476,.006,.006)],skin,12,(0,1,0))
        h.ball((s*.286,-.025,1.38),(.061,.023,.024),cheek,(14,-s*37,0),10)
        h.ball((s*.254,-.055,1.326),(.018,.013,.021),sun,n=10)
        cap(h,(s*.185,-.165,1.381),(s*.249,.072,1.431),.019,black,n=8)
        r=(0,-s*12,s*9)
        h.ball((s*.1,-.207,1.386),(.119,.064,.113),black,r,n=24)
        h.ball((s*.099,-.23,1.389),(.094,.049,.087),shell,r,n=22)
        h.ball((s*.084,-.272,1.385),(.057,.019,.068),eye,r,n=18)
        h.ball((s*.082,-.2846,1.391),(.039,.016,.054),black,r,n=16)
        h.ball((s*.090-.012,-.3002,1.423),(.017,.007,.019),'FFFFFF',n=10)
        h.ball((s*.085+.015,-.297,1.36),(.008,.007,.01),ice,n=8)
        h.ball((s*.106,-.212,1.506),(.075,.028,.023),team,(0,-s*18,s*16),14)
        for j in range(3):
            h.ball((s*(.133+.019*j),-.192+.009*j,1.28+.006*j),(.007,.006,.006),cheek,n=8)
    h.ball((0,-.234,1.299),(.018,.017,.014),skin,n=10)
    # Smile set into the lower jaw.
    ribbon(h,[(-.048,-.221,1.261,.003,.003),(-.021,-.229,1.251,.006,.008),
        (.016,-.228,1.25,.006,.009),(.042,-.222,1.257,.003,.004)],black,8,(0,1,0))
    return h

def locks(v):
    a=Part("Tress"+str(v),(0,.002,1.537))
    a.ball((0,.046,1.538),(.283,.278,.203),team,n=24)
    a.ball((0,.147,1.443),(.28,.217,.248),team,n=18)
    for s in [-1,1]:
        # Swept temples expose the eyes at all four lengths.
        end=[1.07,1.29,1.16,1.315][v]
        if v==1 and s==-1:end=1.062
        if v==2 and s==1:end=1.34
        ribbon(a,[(s*.018,-.111,1.679,.044,.032),(s*.090,-.127,1.655,.095,.113),
             (s*.178,-.132,1.618,.101,.122),(s*.24,-.144,1.559,.079,.101),
             (s*.262,-.15,1.489,.058,.086),(s*.258,-.148,1.389,.048,.078),
             (s*.256,-.134,1.324,.041,.064),(s*.224,-.16,(end+1.31)/2,.05,.058),
             (s*.238,-.197,end+.042,.057,.049),(s*.258,-.218,end+.009,.043,.025),
             (s*.265,-.218,end,.018,.011)],team,14,(0,1,0))
        a.ball((s*.123,-.239,1.668),(.041,.008,.014),ice,(0,s*17,s*7),10)
        if v==0:
            ribbon(a,[(s*.118,.214,1.57,.15,.126),(s*.154,.243,1.44,.146,.141),
              (s*.161,.237,1.317,.126,.138),(s*.186,.245,1.181,.116,.127),
              (s*.212,.244,1.071,.104,.126),(s*.246,.224,.993,.104,.115),
              (s*.238,.203,.925,.068,.071),(s*.219,.204,.912,.023,.014)],team)
            for j in range(3):a.ball((s*(.179+.018*j),.365-.012*j,1.213-.099*j),(.034,.013,.032),salt,n=10)
        elif v==1:
            a.ball((s*.176,.213,1.425),(.13,.129,.197),team,(-19,s*12,0))
            a.tube((s*.186,.268,1.293),(.091,.107,.055),dark,n=14)
            a.ball((s*.19,.288,1.214),(.097,.124,.138),team,(-15,0,0),12)
        elif v==2:
            a.ball((s*.222,.204,1.624),(.155,.151,.157),team,n=18)
            a.hoop((s*.232,.274,1.62),.121,.022,sun,(51,s*15,0),16)
            a.ball((s*.246,.343,1.651),(.041,.013,.048),ice,n=10)
        else:
            a.ball((s*.159,.2,1.47),(.151,.166,.174),team,n=16)
            a.box((s*.244,.095,1.49),(.08,.087,.179),dark,.034)
            a.ball((s*.28,.085,1.49),(.029,.059,.069),leaf,n=12)
    if v==3:
        a.ball((0,.172,1.744),(.135,.246,.125),team,(35,0,0))
        a.hoop((0,.18,1.754),.118,.027,sun,(-54,0,0),18)
    # Adjustable goggles on the forehead, two contrasting lenses.
    if v==0 or v==3:
        for s in [-1,1]:
            a.box((s*.109,-.146,1.727),(.223,.089,.115),ink,.04,(-35,s*6,s*14))
            a.box((s*.111,-.181,1.755),(.171,.027,.076),teal,.013,(-35,s*6,s*14))
            a.box((s*.111-.024,-.197,1.768),(.044,.013,.064),ice,.005,(-35,12,s*14))
    return a
def body():
    a=Part('Chest',(0,0,.772))
    ribbon(a,[(0,.021,.683,.132,.109),(0,0,.765,.156,.116),
       (0,0,.836,.126,.093),(0,.009,1.004,.145,.115),
       (0,.012,1.108,.18,.103),(0,.004,1.144,.147,.087),
       (0,0,1.153,.082,.076)],shell,16)
    a.ball((0,-.008,1.17),(.069,.064,.101),skin,n=12)
    a.tube((0,0,.755),(.177,.139,.132),jacket,n=16,taper=.9)
    a.tube((0,0,.81),(.173,.131,.06),dark,n=16,taper=.92)
    a.box((0,-.126,.814),(.128,.038,.066),sun,.016,n=1)
    a.box((0,-.143,.817),(.069,.018,.031),black,.006)
    for s in [-1,1]:
        a.rod((s*.099,-.081,1.123),(s*.095,-.081,.827),.026,dark,n=10)
        a.box((s*.099,-.115,1.04),(.044,.021,.056),ink,.007)
        a.box((s*.099,-.129,1.033),(.036,.008,.015),sun,.002)
        a.box((s*.166,.026,.794),(.077,.105,.127),rope,.019,n=1)
        a.box((s*.199,.012,.824),(.018,.099,.027),sun,.006,n=1)
    a.hoop((0,0,1.141),.094,.03,dark,n=16)
    a.rod((.125,-.089,1.108),(-.098,-.121,.877),.021,team,n=8)
    a.box((0,.142,.987),(.312,.157,.352),boot,.038)
    for s in [-1,1]:
        x=s*.133
        a.rod((x,.19,.863),(x,.19,1.114),.038,ice,10)
        a.tube((x,.19,1.12),(.048,.048,.047),sun,n=10)
        a.tube((x,.19,.833),(.048,.048,.054),rope,n=10)
    a.tube((0,.206,.989),(.106,.099,.334),edge,n=12)
    for z in [.814,1.139]:a.tube((0,.206,z),(.118,.11,.044),ink,n=14)
    a.tube((0,.206,1.168),(.058,.07,.027),teal,n=12)
    a.box((0,.308,.972),(.025,.014,.295),ice,.006,n=1)
    # Calibrated tank on the spine, tinted at runtime.
    gauge=Part('Gauge',(0,.221,.838))
    gauge.tube((0,.221,.983),(.111,.113,.29),team,n=16)
    return [a,gauge]
def limbs(s):
    k='.L' if s<0 else '.R'
    thigh=Part('Thigh'+k,(s*.095,0,.708))
    ribbon(thigh,[(s*.114,-.016,.389,.087,.089),(s*.113,-.012,.42,.098,.097),
       (s*.113,-.015,.469,.081,.092),(s*.112,.002,.529,.111,.119),
       (s*.094,.008,.653,.113,.132),(s*.086,.011,.749,.089,.114)],jacket,12)
    thigh.box((s*.191,-.02,.61),(.057,.146,.178),jacket,.027)
    thigh.box((s*.213,-.019,.667),(.035,.154,.054),dark,.009,n=1)
    thigh.box((s*.229,-.012,.65),(.018,.04,.044),team,.006,n=1)
    thigh.tube((s*.115,-.017,.417),(.096,.111,.029),dark,(0,0,s*5),n=12)
    shin=Part('Shin'+k,(s*.114,-.015,.417))
    cap(shin,(s*.111,-.017,.418),(s*.116,.018,.159),.074,boot,.064)
    shin.ball((s*.114,-.089,.416),(.076,.05,.064),edge,n=12)
    shin.tube((s*.114,.014,.277),(.077,.081,.11),shell,n=12)
    shin.tube((s*.115,.013,.298),(.081,.083,.032),team,n=12)
    shoe=Part('Step'+k,(s*.116,.014,.157))
    shoe.box((s*.117,-.055,.06),(.197,.356,.106),ink,.049,n=3)
    shoe.box((s*.117,-.059,.091),(.204,.36,.079),shell,.034,n=3)
    shoe.ball((s*.117,-.055,.136),(.094,.171,.079),team,n=14)
    shoe.ball((s*.117,.035,.153),(.095,.096,.093),dark,n=12)
    shoe.box((s*.117,.132,.166),(.088,.027,.077),sun,.011)
    for j in range(3):
        shoe.box((s*.117,-.064-j*.04,.214-.011*j),(.129,.024,.019),shell,.008,(11,0,0),1)
    arm=Part('Arm'+k,(s*.176,.005,1.102))
    cap(arm,(s*.18,.003,1.092),(s*.241,.01,.852),.067,skinHi,.049,12)
    arm.rod((s*.174,0,1.117),(s*.206,.002,1.008),.072,shell,12,1.08)
    arm.rod((s*.21,.002,1.016),(s*.216,.002,.983),.08,team,12)
    elbow=Part('Elbow'+k,(s*.241,.01,.853))
    cap(elbow,(s*.241,.009,.856),(s*.249,-.204,.762),.052,skinHi,.042,10)
    elbow.rod((s*.245,-.139,.786),(s*.249,-.205,.761),.065,dark,12,1.08)
    elbow.rod((s*.245,-.135,.791),(s*.245,-.153,.782),.068,sun,12)
    hand=Part('Palm'+k,(s*.249,-.198,.763))
    hand.ball((s*.249,-.249,.751),(.069,.09,.074),ink,n=12)
    hand.ball((s*.197,-.266,.779),(.037,.059,.033),dark,(0,0,s*19),10)
    for j in range(3):
        hand.ball((s*.244,-.303,.704+.04*j),(.052,.055,.023),boot,n=8)
    return [thigh,shin,shoe,arm,elbow,hand]
def swimmer():
    a=Part("Jet",(0,0,0))
    ribbon(a,[(0,-.57,.252,.02,.016),(0,-.42,.28,.28,.124),(0,-.31,.273,.346,.164),
        (0,-.125,.244,.261,.176),(0,.05,.211,.221,.143),(0,.193,.181,.153,.082),
        (0,.26,.173,.073,.044)],team,16,(1,0,0))
    for s in [-1,1]:
        a.ball((s*.104,-.167,.378),(.124,.128,.072),ink,n=14)
        a.ball((s*.104,-.177,.393),(.102,.112,.072),shell,n=14)
        a.ball((s*.105,-.207,.433),(.061,.068,.054),black,n=12)
        a.ball((s*.122,-.226,.47),(.02,.022,.026),salt,n=8)
    for j in range(4):
        x=(j-1.5)*.095
        ribbon(a,[(x,.101,.18,.062,.045),(x*1.27,.216,.14,.068,.054),
              (x*1.38,.374,.111,.046,.042),(x*1.53,.486,.159,.053,.041),(x*1.41,.514,.17,.016,.024)],team,10)
    save('CHR_Ripple_A',[a],(2,0,0))

def rig(objects):
    # The Blender master uses rigid bone parenting. Unity rebuilds the same
    # joint tree on import. Each shell has one owner and no blended weights.
    positions={o.name:o.location.copy() for o in objects}
    data=bpy.data.armatures.new('Island.Game')
    arm=bpy.data.objects.new('Island controls',data)
    scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    def bone(name,start,end,parent=None):
        e=data.edit_bones.new(name)
        e.head=start;e.tail=end
        if parent:e.parent=data.edit_bones[parent]
    bone('Root',(0,0,0),(0,-.2,0))
    bone('Hips',(0,0,.686),(0,0,.772),'Root')
    bone('Chest',positions['Chest'],positions['Head'],'Hips')
    bone('Head',positions['Head'],(0,0,1.56),'Chest')
    for j in range(4):bone('Tress'+str(j),(0,0,1.54),(0,.116,1.609),'Head')
    for k in ['.L','.R']:
        for p,c,base in [('Arm','Elbow','Chest'),('Elbow','Palm','Arm'+k),('Thigh','Shin','Hips'),('Shin','Step','Thigh'+k)]:
            bone(p+k,positions[p+k],positions[c+k],base)
        for p,base in [('Step','Shin'),('Palm','Elbow')]:
            bone(p+k,positions[p+k],positions[p+k]+Vector((0,-.125,0)),base+k)
    bpy.ops.object.mode_set(mode='OBJECT');bpy.context.view_layer.update()
    for obj in objects:
        w=obj.matrix_world.copy()
        obj.parent=arm;obj.parent_type='BONE';obj.parent_bone='Chest' if obj.name=='Gauge' else obj.name
        obj.matrix_world=w
        if obj.name.startswith('Tress') and obj.name!='Tress0':
            obj.hide_set(True);obj.hide_render=True
    bpy.context.view_layer.update()
    assert max((o.matrix_world.translation-positions[o.name]).length for o in objects)<.002
    return arm
parts=body()+[makeHead()]+[locks(j) for j in range(4)]+limbs(-1)+limbs(1)
objs=save('CHR_Vela_A',parts)
swimmer()
rig(objs)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.color_type='VERTEX'
        area.spaces.active.region_3d.view_distance=3
(art/'Explorer.json').write_text(json.dumps(all_counts,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(art/'Explorer.blend'),compress=True)
qa=Path.home()/'.agents/skills/blender-asset-qa/scripts'
if qa.exists():
    sys.path.insert(0,str(qa))
    import qa_check
    report={}
    for i in range(4):
        names=[o.name for o in objs if not o.name.startswith('Tress') or o.name=='Tress'+str(i)]
        r=qa_check.run(objects=names,profile='game',eps=.00012,tol=.04)
        print('VERIFY',i,r['pass'],r['errors'][:4],r['warnings'][:2],flush=True)
        report['Style'+str(i)]=r
    r=qa_check.run(objects=['Jet'],profile='game',eps=.00012,tol=.04)
    print('VERIFY flow',r['pass'],r['errors'][:4],r['warnings'][:2],flush=True)
    report['Jet']=r
    (root/'QA').mkdir(exist_ok=True)
    (root/'QA'/'Vela_check.json').write_text(json.dumps(report,indent=2,default=str))

