from pathlib import Path
import numpy as np
exec((Path(__file__).parent/'Atelier.py').read_text(encoding='utf8').split('def hero():')[0])
out=out/'Loadout'
out.mkdir(exist_ok=True)
sys.path.insert(0,str(Path.home()/'.agents/skills/blender-asset-qa/scripts'))
import qa_check
# Source directions in original GLB space, followed by desired in-game length.
guides={'shooter':((1,0,0),.91),'charger':((-.79,0,.99),1.32),
 'roller':((-.91,.74,0),1.23),'brush':((0,-.36,-1),1.15),
 'sword':((1,1,-1),1.12),'umbrella-shield':((1,.88,.2),1.03),
 'gatling':((-.63,.06,.65),.94),'dual-pistols':((-.93,0,.34),.54),'second-pistol':((-.93,0,.34),.54),
 'bucket':((1,0,0),.57),'bow':((0,0,1),1.03)}
checks={}
def components():
    for path in sorted(Path('QA/Gear').glob('*.npz')):
        data=np.load(path)
        if path.stem!='dual-pistols':
            yield path.stem,data
            continue
        v=data['v'];f=data['f']
        group={int(np.argmax(v[:,2]))}
        while True:
            before=len(group)
            for face in f:
                if any(x in group for x in face):group.update(face)
            if before==len(group):break
        for key,ids in [('dual-pistols',sorted(group)),('second-pistol',sorted(set(range(len(v)))-group))]:
            remap=np.full(len(v),-1);remap[ids]=np.arange(len(ids))
            faces=remap[f];faces=faces[(faces>=0).all(1)]
            yield key,dict(v=v[ids],f=faces,c=data['c'][ids])
for k,data in components():
    v=data['v']
    if k in guides:
        direction,size=guides[k]
        forward=Vector(direction).normalized()
        right=Vector((0,1,0)).cross(forward).normalized()
        up=forward.cross(right)
        if k=='bow':right,up=up,-right
        v=v@np.array([right,-forward,up]).T
        v-=.5*(v.min(0)+v.max(0))
        v*=size/np.ptp(v,axis=0).max()
    else:v=v@np.array([[1,0,0],[0,0,-1],[0,1,0]]).T
    m=bpy.data.meshes.new(k)
    m.from_pydata(v.tolist(),[],data['f'].tolist())
    bm=bmesh.new();bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    bm.to_mesh(m);bm.free()
    a=Part('Gear')
    a.v=[q.co.copy() for q in m.vertices]
    a.f=[tuple(q.vertices) for q in m.polygons]
    a.colors=[tuple(c)+(1,) for c in data['c']]
    a.slots=[0]*len(a.f);a.shade=[True]*len(a.f)
    objects=save(k,[a])
    checks[k]=qa_check.run(objects=[objects[0].name],profile='game',eps=.00008,tol=.04)
    print('CHECK',k,checks[k]['pass'],checks[k]['errors'][:2],flush=True)
    bpy.data.objects.remove(objects[0],do_unlink=True)
    bpy.data.meshes.remove(m)
assert len(checks)>=21
Path('QA/GearReport.json').write_text(json.dumps(checks,default=str))
