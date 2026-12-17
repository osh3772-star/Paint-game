"""Jelly Drift | Master meshes. Units in meters. Z up, forward -Y."""
import bpy,bmesh,math,json,sys,os,random
from mathutils import Vector,Matrix,Euler
from pathlib import Path
from math import pi,tau,sin,cos,radians
from functools import lru_cache

root=Path(__file__).resolve().parent.parent
out=root/'Assets'/'Resources'/'Studio'
art=root/'Art'
out.mkdir(parents=True,exist_ok=True)
art.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1
R=random.Random(410)
salt='FFF8E0'; ink='14233F'; edge='394C69'; teal='27D8CF';sun='FFD14E';red='FF465F';ice='BCE4EC';leaf='C3F347'
team='Team';eye='Lens'
def color(hex):
    return tuple((int(hex[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def mat(name,base):
    m=bpy.data.materials.new(name)
    m.diffuse_color=color(base)
    m.roughness=.34
    return m
mats=[mat('Enamel','FFFFFF'),mat(team,'FF6637'),mat(eye,'7AFFED')]
@lru_cache(None)
def geometry(shape,n,sizes,rounding):
    b=bmesh.new()
    if shape=='ball':
        bmesh.ops.create_uvsphere(b,u_segments=n,v_segments=max(5,n//2),radius=1)
    elif shape=='box':
        bmesh.ops.create_cube(b,size=1)
    elif shape=='hoop':
        circles=[]
        for i in range(n):
            a=tau*i/n
            row=[]
            for j in range(8):
                ang=tau*j/8
                rad=1+cos(ang)*rounding
                row.append(b.verts.new((rad*cos(a),rad*sin(a),sin(ang)*rounding)))
            circles.append(row)
        for i in range(n):
            for j in range(8):
                b.faces.new((circles[i-1][j-1],circles[i][j-1],circles[i][j],circles[i-1][j]))
    else:
        bmesh.ops.create_cone(b,cap_ends=True,cap_tris=True,segments=n,radius1=1,radius2=rounding,depth=1)
    bmesh.ops.scale(b,vec=Vector(sizes),verts=b.verts[:])
    if shape=='box' and rounding>0:
        bmesh.ops.bevel(b,geom=b.edges[:],offset=min(rounding,min(sizes)*.48),segments=n,affect='EDGES')
    bmesh.ops.triangulate(b,faces=b.faces[:])
    bmesh.ops.recalc_face_normals(b,faces=b.faces[:])
    b.verts.index_update()
    v=[p.co.copy() for p in b.verts]
    f=[tuple(j.index for j in t.verts) for t in b.faces]
    smooth=[shape in ('ball','hoop') or (shape=='box' and n>1 and rounding>0) or (shape=='tube' and abs(t.normal.z)<.9) for t in b.faces]
    b.free()
    return v,f,smooth

class Part:
    def __init__(self,name,origin=(0,0,0)):
        self.name=name; self.origin=Vector(origin);self.v=[];self.f=[];self.shade=[];self.colors=[];self.slots=[]
    def add(self,kind,p,s,c,n,edge=0,r=(0,0,0)):
        v,f,smooth=geometry(kind,n,tuple(s),edge)
        start=len(self.v); rot=r if isinstance(r,Matrix) else Euler(tuple(map(radians,r))).to_matrix()
        pos=Vector(p)-self.origin
        self.v.extend(pos+rot@q for q in v)
        self.f.extend(tuple(a+start for a in face) for face in f)
        self.shade.extend(smooth)
        k=1 if c==team else 2 if c==eye else 0
        self.slots.extend([k]*len(f))
        self.colors.extend([(1,1,1,1) if k else color(c)]*len(v))
    def ball(self,p,s,c,r=(0,0,0),n=16): self.add("ball",p,s,c,n,0,r)
    def box(self,p,s,c,b=.025,r=(0,0,0),n=2): self.add("box",p,s,c,n,b,r)
    def tube(self,p,s,c,r=(0,0,0),n=16,taper=1):self.add("tube",p,s,c,n,taper,r)
    def hoop(self,p,rad,thick,c,r=(0,0,0),n=20):self.add("hoop",p,(rad,rad,rad),c,n,thick/rad,r)
    def rod(self,a,b,rad,c,n=10,taper=1):
        d=Vector(b)-Vector(a)
        self.tube((Vector(a)+Vector(b))*.5,(rad,rad,d.length),c,d.to_track_quat('Z','Y').to_matrix(),n,taper)
    def build(self,col):
        m=bpy.data.meshes.new(self.name)
        m.from_pydata(self.v,[],self.f)
        m.update()
        slots=sorted(set(self.slots))
        for i in slots: m.materials.append(mats[i])
        for f in m.polygons:
            f.material_index=slots.index(self.slots[f.index])
            f.use_smooth=self.shade[f.index]
        colors=m.color_attributes.new(name='Paint',type='BYTE_COLOR',domain='POINT')
        colors.data.foreach_set('color',[ch for c in self.colors for ch in c])
        uv=m.uv_layers.new(name='UVMap')
        size=math.ceil(math.sqrt(len(m.polygons)))
        coords=[]
        for i in range(len(m.polygons)):
            a,b=i%size,i//size
            for x,y in ((.08,.09),(.92,.09),(.08,.93)): coords.extend(((a+x)/size,(b+y)/size))
        uv.data.foreach_set('uv',coords)
        o=bpy.data.objects.new(self.name,m)
        col.objects.link(o);o.location=self.origin
        return o
all_counts={}
def save(name,parts,offset=(0,0,0),export=True):
    col=bpy.data.collections.new(name);scene.collection.children.link(col)
    objs=[p.build(col) for p in parts]
    all_counts[name]={o.name:len(o.data.polygons) for o in objs}
    if export:
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active=objs[0]
        bpy.context.view_layer.update()
        result=bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
            axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_ALL',
            use_space_transform=True,bake_space_transform=True,use_triangles=True,bake_anim=False,
            add_leaf_bones=False,colors_type='LINEAR',mesh_smooth_type='FACE')
        assert 'FINISHED' in result
    for o in objs: o.location+=Vector(offset)
    print('ASSET',name,sum(all_counts[name].values()))
    return objs

def hero():
    p=Part('Body',(0,0,.77))
    p.ball((0,0,.75),(.267,.215,.326),ink)
    p.ball((0,0,.855),(.30,.242,.30),salt)
    p.tube((0,0,.704),(.29,.246,.103),team,taper=.92)
    p.hoop((0,0,1.065),.245,.059,ink)
    p.hoop((0,0,1.102),.243,.047,sun)
    p.box((0,-.218,.86),(.27,.072,.214),ink,.033)
    p.box((0,-.264,.872),(.184,.036,.103),teal,.015)
    for s in [-1,1]:
        p.box((.19*s,-.173,.901),(.065,.077,.266),edge,.019,(0,-s*12,0))
    # Buoyant capsule on the back with visible gauge and dock latch.
    p.box((0,.209,.843),(.452,.218,.508),ink,.095,n=3)
    p.tube((0,.317,.85),(.147,.123,.377),team,n=18)
    for z in [.656,1.039]:
        p.tube((0,.317,z),(.178,.15,.067),ice,n=18)
    for z in [.75,.82,.89,.96]:
        p.box((0,.441,z),(.132,.018,.023),salt,.006)
    p.box((.207,.252,.865),(.057,.137,.247),sun,.025,n=2)
    for side in [-1,1]:
        p.rod((.138*side,.383,.704),(.138*side,.383,.981),.021,ink,10)
        p.box((.143*side,.336,.966),(.034,.063,.083),teal,.013)
    parts=[p]
    h=Part('Bell',(0,0,1.12))
    h.ball((0,0,1.352),(.421,.348,.365),team,n=28)
    h.ball((0,-.145,1.332),(.408,.291,.306),salt,n=36)
    h.ball((0,-.206,1.339),(.385,.273,.269),ink,n=44)
    h.ball((.024,.18,1.414),(.331,.212,.221),team,n=20)
    h.box((0,.372,1.417),(.173,.053,.087),ink,.016)
    h.box((0,.403,1.417),(.12,.016,.044),sun,.007)
    for s in [-1,1]:
        h.tube((s*.404,0,1.357),(.149,.149,.098),ink,(0,90,0),20)
        h.tube((s*.458,0,1.357),(.114,.114,.039),sun,(0,90,0),20)
        h.tube((s*.485,0,1.357),(.072,.072,.023),teal,(0,90,0),16)
        h.ball((s*.141,-.455,1.357),(.054,.029,.092),eye,(0,0,s*18))
        h.ball((s*.139,-.476,1.399),(.022,.016,.024),'FFFFFF',n=10)
        h.ball((s*.225,-.411,1.257),(.039,.022,.019),red,(0,0,s*35),12)
        h.ball((s*.216,-.114,1.625),(.101,.066,.036),ice,(0,s*23,0),14)
    h.ball((0,-.469,1.266),(.033,.01,.014),teal,n=10)
    parts.append(h)
    for i in range(4):
        a=Part('Crest'+str(i),(0,0,1.54))
        if i==0:
            for s in [-1,1]:
                a.ball((s*.16,.09,1.757),(.114,.107,.217),team,(17,s*31,s*9))
                a.hoop((s*.186,.108,1.799),.105,.018,salt,(17,s*31,s*9),16)
        if i==1:
            for j in range(4):
                a.ball((0,(j-1.5)*.148,1.715-abs(j-1.5)*.053),(.104,.108,.226),team,(j*-16,0,0))
        if i==2:
            for s in [-1,1]:
                a.ball((s*.29,.125,1.639),(.168,.173,.165),team,n=20)
                a.hoop((s*.29,.125,1.669),.164,.019,sun,(4,s*33,0))
        if i==3:
            a.rod((0,0,1.653),(.08,.1,1.874),.032,ink)
            a.ball((.08,.1,1.885),(.107,.107,.103),team)
            a.hoop((.08,.1,1.89),.155,.018,sun,(0,20,0))
        parts.append(a)
    for s,tag in [(-1,'L'),(1,'R')]:
        leg=Part('Boot'+tag,(s*.144,0,.62))
        leg.ball((s*.144,0,.425),(.11,.108,.224),edge)
        leg.tube((s*.144,0,.315),(.122,.119,.133),salt)
        leg.tube((s*.144,0,.289),(.129,.124,.046),team)
        leg.box((s*.144,-.055,.113),(.261,.421,.205),ink,.088,n=3)
        leg.box((s*.144,-.063,.061),(.277,.436,.091),ice,.041,n=3)
        leg.box((s*.144,-.057,.043),(.27,.431,.068),ink,.033,n=2)
        for j in range(3):
            leg.box((s*.144,-.219+j*.167,.019),(.241,.103,.037),edge,.014,n=2)
        leg.ball((s*.144,-.129,.158),(.132,.158,.09),team,n=20)
        leg.box((s*.144,.141,.145),(.133,.045,.067),sun,.014)
        parts.append(leg)
        arm=Part('Glove'+tag,(s*.274,0,.989))
        arm.ball((s*.316,-.052,.895),(.127,.137,.163),team,(20,0,s*20))
        arm.rod((s*.335,-.101,.875),(s*.309,-.284,.803),.089,edge)
        arm.tube((s*.315,-.261,.817),(.116,.116,.084),salt,(107,0,0))
        arm.ball((s*.31,-.333,.806),(.121,.132,.119),ink)
        arm.ball((s*.239,-.373,.853),(.056,.058,.071),ink,n=12)
        parts.append(arm)
    save("CHR_Pico_A",parts)
    d=Part("Skipper")
    d.ball((0,0,.144),(.39,.55,.156),team,n=24)
    d.ball((0,-.204,.21),(.26,.267,.117),ink,n=20)
    for s in [-1,1]:
        d.ball((s*.111,-.379,.284),(.046,.07,.028),eye)
        d.ball((s*.365,.09,.132),(.19,.297,.062),team,(0,s*-16,s*34))
    d.hoop((0,.12,.232),.19,.034,salt)
    save("CHR_Pico_Flow",[d],(1.6,0,0))


def equipment():
    front=(90,0,0)
    for i,name in enumerate(['Coral','Picnic','Prism','Bubble','Rhythm','Fanfare','Seed','Shower']):
        p=Part(name)
        if i<6:
            p.box((0,0,0),(.224,.307,.198),ink,.05)
            p.ball((.018,.059,.066),(.134,.116,.127),team)
            p.box((0,0,-.108),(.135,.168,.179),edge,.032,(18,0,0))
            p.box((.117,-.032,.006),(.032,.137,.089),sun,.013)
        if i==0:
            p.tube((0,-.274,.023),(.164,.164,.347),salt,front,20,.87)
            p.tube((0,-.446,.023),(.133,.133,.088),team,front,18)
            p.hoop((0,-.489,.023),.122,.032,ink,front)
            p.tube((0,-.493,.023),(.073,.073,.023),teal,front)
            for y in [-.198,-.254]:p.hoop((0,y,.023),.156,.017,team,front)
        elif i==1:
            for s in [-1,1]:
                p.rod((s*.049,-.06,0),(s*.427,-.437,-.43),.038,salt)
                p.rod((s*.427,-.435,-.43),(s*.427,-.64,-.63),.044,sun)
            p.tube((0,-.64,-.63),(.172,.172,.801),team,(0,90,0),20)
            for s in [-1,1]:
                p.tube((s*.427,-.64,-.63),(.123,.123,.072),ink,(0,90,0))
                p.tube((s*.469,-.64,-.63),(.074,.074,.036),ice,(0,90,0))
        elif i==2:
            p.tube((0,-.531,.04),(.079,.079,.89),team,front,8,.68)
            for s in [-1,1]:p.box((s*.09,-.423,.018),(.063,.65,.1),salt)
            p.tube((0,-.125,.145),(.066,.066,.18),sun,front,8)
            p.hoop((0,-.788,.04),.09,.029,ink,front)
        elif i==3:
            p.tube((0,-.17,.054),(.207,.207,.313),salt,(24,0,0),18,1.19)
            p.hoop((0,-.236,.197),.244,.034,ink,(24,0,0))
            p.ball((0,-.236,.209),(.226,.22,.05),team,(24,0,0))
            for j in range(3):p.ball((.1*cos(tau*j/3),-.25,.304+.04*j),(.072,.068,.08),team,n=12)
        elif i==4:
            p.tube((0,-.23,0),(.19,.19,.219),salt,front)
            p.tube((0,-.448,0),(.083,.083,.32),team,front)
            for j in range(6):
                a=tau*j/6
                p.tube((.117*cos(a),-.44,.117*sin(a)),(.053,.053,.228),edge,front,10)
                p.ball((.117*cos(a),-.549,.117*sin(a)),(.048,.038,.048),sun,n=10)
            p.hoop((0,-.385,0),.174,.024,team,front)
        elif i==5:
            p.tube((0,-.298,.021),(.113,.113,.39),team,front,10,2.21)
            p.hoop((0,-.49,.021),.25,.042,salt,front)
            p.tube((0,-.496,.021),(.216,.216,.034),ink,front)
            p.ball((0,-.512,.021),(.108,.059,.108),sun)
        elif i==6:
            p.ball((0,0,0),(.19,.19,.206),team)
            p.hoop((0,0,0),.188,.025,ink)
            p.ball((0,0,.223),(.061,.07,.066),sun)
        else:
            p.ball((0,0,0),(.413,.413,.24),team)
            p.hoop((0,0,0),.412,.046,salt)
            for i2 in range(6):p.ball((.34*cos(tau*i2/6),.34*sin(tau*i2/6),-.129),(.072,.072,.072),sun,n=10)
        save('WPN_'+name+'_A',[p],(i*1.25-3.5,-2,1))

def finish():
    bpy.context.view_layer.update()
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.color_type='VERTEX'
            area.spaces.active.region_3d.view_distance=4
    (art/'MeshCounts.json').write_text(json.dumps(all_counts,indent=2))
    bpy.ops.wm.save_as_mainfile(filepath=str(art/'JellyDrift.blend'),compress=True)
hero()
equipment()
if (root/'Tools'/'Harbor.py').exists():exec((root/'Tools'/'Harbor.py').read_text(encoding='utf8'))
finish()

