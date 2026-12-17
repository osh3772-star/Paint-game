"""Build modular playable outfits and a shoulder companion from the supplied scans."""
from pathlib import Path
import sys
import numpy as np
source=(Path(__file__).parent/'Explorer.py').read_text(encoding='utf8').split('parts=body()+')[0]
scans=np.load('QA/Crew.npz')
def scan(p,key,budget,paint):
    m=bpy.data.meshes.new('Surface')
    m.from_pydata(scans[key].tolist(),[],scans[key+'F'].tolist())
    o=bpy.data.objects.new('Surface',m)
    scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o
    mod=o.modifiers.new('Reduce','DECIMATE')
    mod.ratio=budget/len(m.polygons)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bm=bmesh.new();bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    bm.to_mesh(m);bm.free()
    offset=len(p.v)
    for v in m.vertices:
        p.v.append(v.co-p.origin)
        c=paint(*v.co) if callable(paint) else paint
        p.colors.append((1,1,1,1) if c==team else color(c))
    for f in m.polygons:
        p.f.append(tuple(offset+i for i in f.vertices))
        p.slots.append(int(paint==team));p.shade.append(True)
    bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.meshes.remove(m)
def crown(i,k):
    a=Part('Tress0',(0,0,1.537))
    def helmet(x,y,z):
        if abs(x)>.324:return '272139' if abs(x)>.47 else 'FFE2A4'
        return 'BA863B' if z<1.576 else 'F6E6B5'
    scan(a,k,3900,helmet if i==1 else team)
    a.ball((0,.034,1.544),(.276,.25,.173),team,n=22)
    a.ball((0,.14,1.443),(.267,.2,.203),team,n=18)
    for s in (-1,1):
        if i==0:
            ribbon(a,[(s*.18,.125,1.58,.108,.105),(s*.23,.195,1.414,.111,.12),
             (s*.26,.211,1.184,.091,.123),(s*.32,.23,.98,.086,.118),
             (s*.345,.217,.913,.058,.074),(s*.34,.2,.89,.015,.021)],team)
            for j in range(3):a.ball((s*(.26+j*.029),.326,1.211-j*.101),(.03,.015,.032),salt,n=10)
        elif i==1:
            a.ball((s*.235,.197,1.383),(.117,.175,.162),team,n=16)
            a.ball((s*.235,.273,1.31),(.105,.103,.105),team,n=16)
        else:
            a.ball((s*.213,.201,1.391),(.128,.176,.224),team,(16,s*13,0))
            a.ball((s*.305,.252,1.24),(.112,.121,.13),team)
            a.ball((s*.301,.361,1.229),(.071,.022,.077),salt)
            a.ball((s*.301,.38,1.229),(.042,.017,.048),dark)
    return a
def fish():
    b=Part('FryBody',(0,0,.22))
    scan(b,'Body',1450,lambda x,y,z:'EBE6CE' if y<-.08 else '627E64')
    scan(b,'Head',1000,'808D62')
    b.ball((0,0,.203),(.15,.14,.169),'71895B')
    b.ball((0,-.159,.225),(.114,.044,.105),'F2E8D9')
    b.ball((0,-.19,.229),(.091,.034,.078),'471C35')
    b.ball((0,-.22,.194),(.057,.014,.026),'FF7267')
    for s in [-1,1]:
        b.ball((s*.082,-.104,.351),(.09,.094,.095),'E9FF93')
        b.ball((s*.095,-.19,.36),(.044,.024,.049),'702132')
        b.ball((s*.095,-.208,.36),(.025,.012,.031),black)
        b.ball((s*.088,-.219,.377),(.012,.009,.011),shell,n=8)
    parts=[b]
    for k,p,c in [('Tail',(0,.059,.095),teal),('Fin_L',(.115,0,.21),salt),('Fin_R',(-.115,0,.21),salt),('Crest',(0,.07,.396),red)]:
        a=Part(k,p);scan(a,k,580,c)
        if k=='Tail':
            for v in a.v:v.y+=.009
        parts.append(a)
    return parts
for i,k in enumerate(['Inkling','InklingVariant','Octoling','Smallfry']):
    if "fish-only" in sys.argv and i!=3:continue
    exec(source)
    exec(Path("Tools/CrewBody.py").read_text(encoding="utf8"))
    if i<3:
        parts=playable(i,k)
    else:parts=fish()
    objs=save('CHR_'+k,parts)
    sys.path.insert(0,str(Path.home()/'.agents/skills/blender-asset-qa/scripts'))
    import qa_check
    r=qa_check.run(objects=[o.name for o in objs],profile='game',eps=.00012,tol=.04)
    (root/'QA'/(k+'_check.json')).write_text(json.dumps(r,default=str))
    print('CHECK',k,r['pass'],r['errors'][:2])
    if i<3:rig(objs)
    else:
        for o in objs[1:]:
            w=o.matrix_world.copy();o.parent=objs[0];o.matrix_world=w
    bpy.ops.wm.save_as_mainfile(filepath=str(art/(k+'.blend')),compress=True)
