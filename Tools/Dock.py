"""Blender 5.3 background tool. Read only export/<id>.fbx, never execute supplier code.
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/Dock.py -- <IncomingArt> [--rig] [--check] [ID ...]
Run DockTextures.py after this step, then Workshop.Dock in Unity.
"""
from pathlib import Path
import sys, json, math, re, shutil, hashlib
from collections import defaultdict
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
source=Path(args[0]).resolve()
out=root/'QA/Dock'
out.mkdir(parents=True,exist_ok=True)
if '--check' in args:
    sys.path.insert(0,str(Path.home()/'.agents/skills/blender-asset-qa/scripts'))
    import qa_check
rigs=root/'Art/Dock'
def group(key,n):
    if key=='Net':
        if n.startswith('Net_Trap'):return n[:9]+'_Body'
        if n.startswith('Net_Ball') or n in ('Net_RopeA','Net_RopeB','Net_RopeC'):return n
    if key=='Barrel':
        if n=='Barrel_Handle':return n
        if n.startswith(('Barrel_Lid','Barrel_Bolt','Barrel_Bung','Barrel_HandlePlate')):return 'Barrel_Lid'
    if n in ('Float_Mast','Float_Beacon','Float_ReflX','Float_ReflY'):return n
    if key=='Mast' and n.startswith(('Lens','HeadRim','HeadArm')):return 'Head'+n[-1]
    if key=='Zone' and n.startswith('Flag'):return 'Flag'
    if key=='Speaker' and n.startswith(('DustCap','Surround')):return 'Cone'+n[-1]
    if key=='Sonar' and n in ('DishHub','HubDot'):return 'Dish'
    if key=='Pipe' and n.startswith(('ValveHandle','ValveSpoke','ValveHub')):return 'ValveHandle'
    if key=='Tram' and n.startswith(('Door_','FanRotor_','Bogie_','Axle_','Wheel_','Suspension_','Mirror_')):return n
    if n in ('WheelL','WheelR','Turret','WingL','WingR','ArmL','ArmR','Bell','Rotor','Lid','Dish','Turn','Radar','Vane','Head0','Head1','Head2','Cone0','Cone1','DoorMain','PersonDoor','HoseReel','DoorLeaf_L','DoorLeaf_R'):return n
    return 'Body'

def load(f):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # An FBX can contain embedded files. Extract in staging only.
    stage=out/('rigread' if '--rig' in args else 'read')
    stage.mkdir(exist_ok=True)
    temp=stage/f.name
    for p in (f.parent.parent/'textures').glob('*.png'):
        directory=stage/(f.stem+'.fbm')
        directory.mkdir(exist_ok=True)
        shutil.copyfile(p,directory/p.name)
    for p in f.parent.glob('*.png'):
        directory=stage/(f.stem+'.fbm')
        directory.mkdir(exist_ok=True)
        if not (directory/p.name).exists():shutil.copyfile(p,directory/p.name)
    shutil.copyfile(f,temp)
    bpy.ops.import_scene.fbx(filepath=str(temp),use_image_search=False,use_anim=False)
    sc=bpy.context.scene
    key=f.stem.split('_')[1]
    objects=list(sc.objects)
    matrices={o.name:o.matrix_world.copy() for o in objects}
    groups=defaultdict(list)
    sockets={}
    for o in objects:
        mat=matrices[o.name]
        o.parent=None
        if o.type=='EMPTY':
            if o.name in ('Muzzle','Dock','Core','Signal'):
                sockets[o.name]=o
                o.matrix_world=Matrix.Translation(mat.translation)
                o.empty_display_size=.075
            else:bpy.data.objects.remove(o,do_unlink=True)
            continue
        assert o.type=='MESH'
        if o.data.users>1:o.data=o.data.copy()
        assert mat.determinant()>0
        o.data.transform(mat)
        o.matrix_world=Matrix.Identity(4)
        o.data.uv_layers.active.name='Coordinates'
        groups[group(key,o.name)].append(o)
    bpy.context.view_layer.update()
    parts={}
    for n,items in groups.items():
        origin=matrices[n].translation if n!='Body' else Vector()
        # The supplied origin sits on the roof. The mating hinge barrels are at 0.622 m.
        if key=='Coffer' and n=='Lid':origin=Vector((0,.40,.622))
        active=next((o for o in items if o.name==n),items[0])
        if len(items)>1:
            with bpy.context.temp_override(object=active,active_object=active,selected_objects=items,selected_editable_objects=items):
                assert 'FINISHED' in bpy.ops.object.join()
        active.name=n
        active.data.transform(Matrix.Translation(-origin))
        active.location=origin
        active.data.update()
        parts[n]=active
    bpy.context.view_layer.update()
    return parts,sockets

def material_info(folder):
    tex={p.name.lower():p for d in ('textures','export','export/textures') for p in (folder/d).glob('*.png')}
    mats={}
    for m in bpy.data.materials:
        if not m.users:continue
        sets={}
        for node in m.node_tree.nodes if m.node_tree else []:
            if node.type!='TEX_IMAGE' or not node.image:continue
            img=node.image
            name=Path(img.filepath).name.lower()
            if name not in tex: raise ValueError((folder,name))
            img.filepath=str(tex[name])
            suffix=name.rsplit('_',1)[-1].split('.')[0]
            kind={'basecolor':'base','alb':'base','albedo':'base','roughness':'rough','rgh':'rough','metallic':'metal','met':'metal','nrm':'normal'}.get(suffix,suffix)
            sets[kind]=str(tex[name].relative_to(folder))
        team='team' in m.name.lower()
        if 'base' not in sets and not team:raise ValueError((m.name,sets))
        mats[m.name]=dict(images=sets,team=team,glow=any(x in m.name.lower() for x in ('signal','glasslit','lampwhite','tailred')))
    return dict(sorted(mats.items()))

def decimate(o):
    old=o.data
    if len(old.polygons)<48:return
    mod=o.modifiers.new('Distance','DECIMATE')
    mod.ratio=.31
    mod.use_collapse_triangulate=True
    graph=bpy.context.evaluated_depsgraph_get()
    graph.update()
    data=bpy.data.meshes.new_from_object(o.evaluated_get(graph),preserve_all_data_layers=True,depsgraph=graph)
    o.modifiers.clear()
    o.data=data
    bpy.data.meshes.remove(old)

def prepare(o,slots,paint):
    m=o.data
    assert m.uv_layers.active
    while len(m.uv_layers)>1:m.uv_layers.remove(m.uv_layers[-1])
    # Collapse all material slots to one draw. UV1 indexes a tile and its tint/emission flags.
    tile=m.uv_layers.new(name='Panel',do_init=False)
    ids=np.zeros(len(m.polygons),dtype='i')
    m.polygons.foreach_get('material_index',ids)
    lookup=[]
    cells=[n for n in slots if not n.startswith('Sheet_')]
    grid=math.ceil(math.sqrt(len(cells)))
    for s in o.material_slots:
        if s.name not in slots:raise ValueError((o.name,s.name))
        i=cells.index('Sheet' if s.name.startswith('Sheet_') else s.name)
        info=slots[s.name]
        lookup.append([i%grid+8*int(info['team']),i//grid+8*int(info['glow'])])
    sizes=np.empty(len(ids),dtype='i')
    m.polygons.foreach_get('loop_total',sizes)
    values=np.repeat(np.array(lookup,dtype='f')[ids],sizes,axis=0)
    tile.data.foreach_set('uv',values.ravel())
    m.uv_layers.active_index=0
    m.uv_layers[0].active_render=True
    m.materials.clear()
    m.materials.append(paint)
    m.polygons.foreach_set('material_index',np.zeros(len(ids),dtype='i'))
    m.update()
    m.calc_loop_triangles()
    return len(m.loop_triangles)

from mathutils.bvhtree import BVHTree
def clean(o):
    mesh=o.data
    bm=bmesh.new()
    bm.from_mesh(mesh)
    seams=[e for e in bm.edges if len(e.link_faces)>2]
    if seams:bmesh.ops.split_edges(bm,edges=seams)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    # On nested mechanical shells recalculate_face_normals may choose the cavity side.
    pending=set(bm.faces)
    while pending:
        seed=pending.pop()
        group=[seed]
        closed=True
        for face in group:
            for e in face.edges:
                if not e.is_manifold:closed=False
                for other in e.link_faces:
                    if other in pending:
                        pending.remove(other)
                        group.append(other)
        if closed:
            ref=seed.verts[0].co
            volume=0.
            for face in group:
                a,b,c=(v.co-ref for v in face.verts)
                volume+=a.dot(b.cross(c))
            if volume<0:bmesh.ops.reverse_faces(bm,faces=group)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    # Invalid custom normals in flipped components must not override the corrected winding.
    if mesh.has_custom_normals:
        ns=np.empty(3*len(mesh.loops),'f')
        mesh.corner_normals.foreach_get('vector',ns)
        corners=ns.reshape(-1,3)
        normals=np.empty(3*len(mesh.polygons),'f')
        mesh.polygons.foreach_get('normal',normals)
        dots=np.sum(corners*np.repeat(normals.reshape(-1,3),3,axis=0),axis=1)
        if np.any(dots<0):
            corners[dots<0]*=-1
            mesh.normals_split_custom_set(corners.tolist())
    # Give edge-on projected triangles a non-singular texture derivative, keeping their original sample.
    uv=mesh.uv_layers.active.data
    arr=np.empty(2*len(uv),'f')
    uv.foreach_get('uv',arr)
    xyz=arr.reshape(-1,3,2)
    A,B,C=xyz.transpose(1,0,2).astype('d')
    u,v=B-A,C-A
    det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    bad=np.flatnonzero(abs(det)<1e-10)
    for i in bad:
        pts=xyz[i]
        lng=np.sum((pts-np.roll(pts,1,axis=0))**2,axis=1)
        e=lng.argmax()
        d=pts[e]-pts[e-1]
        if lng[e]<1e-8:pts[:]=pts.mean(axis=0)+np.array([[-.001,-.001],[.001,-.001],[0,.001]])
        else:pts[(e+1)%3]+=np.array([-d[1],d[0]])*(.001/math.sqrt(lng[e]))
    if len(bad):uv.foreach_set('uv',arr)
    mesh.update()

def islands(parts):
    points=[];tris=[];refs=[];component=[];counts={}
    for o in parts.values():
        m=o.data; start=len(points)
        points.extend(v.co+o.location for v in m.vertices)
        refs.extend((o,i) for i in range(len(m.vertices)))
        parent=list(range(len(m.vertices)))
        def find(i):
            while i!=parent[i]:
                parent[i]=parent[parent[i]]
                i=parent[i]
            return i
        for e in m.edges:
            x,y=e.vertices
            parent[find(x)]=find(y)
        for i in range(len(parent)):
            tag=start+find(i)
            counts[tag]=counts.get(tag,0)+1
            component.append(tag)
        tris.extend(tuple(start+j for j in f.vertices) for f in m.polygons)
    return points,tris,component,counts,refs

def relieve(parts):
    # Bias the smaller overlay, not a shared axis. This prevents coplanar flicker at oblique angles.
    vs,tris,comp,count,refs=islands(parts)
    def contains(p,a,b,c,n):
        return all((v-u).cross(p-u).dot(n)>=-1e-9 for u,v in ((a,b),(b,c),(c,a)))
    for step in range(7):
        bvh=BVHTree.FromPolygons(vs,tris,all_triangles=True)
        offsets=defaultdict(Vector)
        normals=[(vs[j]-vs[i]).cross(vs[k]-vs[i]).normalized() for i,j,k in tris]
        for i,t in enumerate(tris):
            a,b,c=(vs[k] for k in t)
            n=normals[i]
            center=(a+b+c)/3
            for p in (center,center.lerp(a,.6),center.lerp(b,.6),center.lerp(c,.6)):
                for _,_,j,_ in bvh.find_nearest_range(p,.00009):
                    if j==i or n.dot(normals[j])<.999:continue
                    t2=tris[j]
                    if any(v in t for v in t2):continue
                    q=p-normals[j]*normals[j].dot(p-vs[t2[0]])
                    if not contains(q,*(vs[v] for v in t2),normals[j]):continue
                    g,h=comp[t[0]],comp[t2[0]]
                    if g==h and step==0:print('INTERNAL',refs[t[0]][0].name,tuple(round(v,3) for v in p)) if not offsets else None
                    which=t if (count[g],g,i)<(count[h],h,j) else t2
                    for v in which:offsets[v]+=n
        if not offsets:break
        for v,n in offsets.items():
            o,i=refs[v]
            move=n.normalized()*(.00069+.00011*step)
            vs[v]+=move
            o.data.vertices[i].co+=move
        for o in parts.values():o.data.update()

def brace(parts,tag):
    # Attach isolated mechanical details to the nearest surface of the same moving part.
    # The rock set is a scatter of independent stones. Its ground is supplied by the pier.
    if tag.startswith('SEA_Rock'):return
    vs,tris,comp,count,refs=islands(parts)
    groups=defaultdict(list)
    for i,g in enumerate(comp):groups[g].append(i)
    bvh=BVHTree.FromPolygons(vs,tris,all_triangles=True)
    bygroup=defaultdict(list)
    for tri in tris:bygroup[comp[tri[0]]].append(tri)
    pins=defaultdict(list)
    largest=max(count,key=count.get)
    for g,indices in groups.items():
        if g==largest:continue
        if any(comp[tris[h][0]]!=g for i in indices[::max(1,len(indices)//400)] for _,_,h,_ in bvh.find_nearest_range(vs[i],.025)):continue
        if not bygroup[g]:continue
        sub=BVHTree.FromPolygons(vs,bygroup[g],all_triangles=True)
        if any(comp[tris[h][0]]!=g for _,h in sub.overlap(bvh)):continue
        o=refs[g][0]
        other=[t for t in tris if comp[t[0]]!=g and refs[t[0]][0]==o]
        if not other:continue
        rest=BVHTree.FromPolygons(vs,other,all_triangles=True)
        center=Vector((min(vs[i][ax] for i in indices)+max(vs[i][ax] for i in indices))*.5 for ax in range(3))
        # Inside another shell? Leave enclosed fasteners alone.
        p=center.copy();d=Vector((.137,.271,.953)).normalized();hits=0
        for _ in range(64):
            loc,_,j,_=rest.ray_cast(p,d)
            if loc is None:break
            hits+=1;p=loc+d*.00001
        if hits%2 and not tag.endswith('_LOD1'):continue
        pt=rest.find_nearest(center)[0]
        radius=max(.009,min(.055,max((vs[i]-center).length for i in indices)*.16))
        if (pt-center).length<.005:continue
        # Attach to surface from the nearest point of the detail (handles concave rings).
        tip=sub.find_nearest(pt)[0]
        if (tip-pt).length<.001:
            tip=vs[min(indices,key=lambda i:rest.find_nearest(vs[i])[3])]
            pt=rest.find_nearest(tip)[0]
        if (tip-pt).length<.00001:continue
        pins[o].append((tip-o.location,pt-o.location,radius))
        print('PIN',tag,o.name,tuple(round(v,2) for v in center),round((pt-tip).length,3))
    for o,items in pins.items():
        bm=bmesh.new();bm.from_mesh(o.data)
        tex=bm.loops.layers.uv.active
        material=next((i for i,m in enumerate(o.material_slots) if any(t in m.name.lower() for t in ('metal','steel','dark','rubber'))),0)
        for a,b,r in items:
            orient=(b-a).to_track_quat('Z','Y').to_matrix().to_4x4()
            mat=Matrix.Translation((a+b)*.5)@orient
            res=bmesh.ops.create_cone(bm,segments=8,radius1=r,radius2=r,depth=(b-a).length+r*1.2,cap_ends=True,cap_tris=True,matrix=mat)
            faces=set(f for v in res['verts'] for f in v.link_faces)
            bmesh.ops.triangulate(bm,faces=list(faces))
            for f in set(f for v in res['verts'] for f in v.link_faces):
                f.material_index=material
                for l,uv in zip(f.loops,[(.48,.48),(.52,.48),(.50,.52)]):l[tex].uv=uv
        bm.to_mesh(o.data);bm.free();o.data.update()

def export(folder,lod,slots,auto):
    tag=folder.name+('_LOD1' if lod else '')
    parts,sockets=load(folder/'export'/((folder.name if auto else tag)+'.fbx'))
    if not lod:
        slots.update(material_info(folder))
    paint=bpy.data.materials.new("Panel")
    stats={}
    if lod and folder.name in ('ARN_Tram_A','PRP_Net_A','PRP_Float_A'):
        # The far train is a stationary silhouette. Avoid 30 draws per carriage.
        active=parts['Body']
        with bpy.context.temp_override(object=active,active_object=active,selected_objects=list(parts.values()),selected_editable_objects=list(parts.values())):
            assert 'FINISHED' in bpy.ops.object.join()
        parts={'Body':active}
    for o in parts.values():
        if auto:decimate(o)
        clean(o)
    brace(parts,tag)
    relieve(parts)
    if folder.name in {'ENM_Ray_A','OBJ_Coffer_A','SEA_Beacon_A','SEA_Crane_A','SEA_Ferry_A','SEA_Wreck_A','SEA_Palm_A'}:
        for o in parts.values():clean(o)
    if '--rig' in args and not lod:
        rig(folder,parts,sockets)
        return None
    for n,o in parts.items():
        stats[n]=prepare(o,slots,paint)
    bpy.context.view_layer.update()
    if '--check' in args:
        report=qa_check.run(objects=list(parts),profile='game',eps=.000055,tol=1.8 if tag.startswith('SEA_Rock') else .025)
        (out/(tag+'.check.json')).write_text(json.dumps(report,indent=1,default=str))
        print('CHECK',tag,report['pass'],report['errors'][:3],flush=True)
    bpy.ops.object.select_all(action='SELECT')
    target=out/(tag+'.fbx')
    assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(target),use_selection=True,object_types={'MESH','EMPTY'},
        axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_ALL',use_space_transform=True,bake_space_transform=True,
        use_triangles=True,bake_anim=False,add_leaf_bones=False,colors_type='LINEAR',mesh_smooth_type='FACE')
    return dict(tris=sum(stats.values()),parts=stats,pivots={n:[round(x,5) for x in o.location] for n,o in {**parts,**sockets}.items()},generated=auto)

# Bone-parented rigid assemblies are lossless for mechanical parts. Unity drives
# the same origins directly on render transforms, so skinning is unnecessary.
def parent_joint(key,n):
    if n=='Barrel_Handle':return 'Barrel_Lid'
    if n in ('Float_Beacon','Float_ReflX','Float_ReflY','Signal') and key=='Float':return 'Float_Mast'
    if n=='Muzzle' and key=='Puffer':return 'Turret'
    if n=='Signal' and key=='Sonar':return 'Dish'
    if n=='Dock' and key=='Crane':return 'Turn'
    if n.startswith('Wheel_'):return 'Axle_'+n[6:8]
    if n.startswith('Axle_'):return 'Bogie_'+n[5]
    if n.startswith('Suspension_'):return 'Bogie_'+n[11]
    return 'Root'

def motion(key,n,t):
    ang=Vector()
    disp=Vector()
    s=math.sin(t*math.tau)
    u=(1-math.cos(t*math.tau))*.5
    if n=='Root':
        if key in ('Ferry','Float'):disp.z=.085*s;ang.y=s*2
        if key=='Star':ang.z=t*360;disp.z=.12*s
        if key=='Shield':disp.y=-.08*u;ang.x=-7*u
        if key=='Ray':disp.z=s*.13
    if n in ('WheelL','WheelR') or n.startswith('Axle_'):ang.x=-720*t
    if n.startswith('Bogie_'):ang.z=s*.75
    if n.startswith('Suspension_'):disp.z=.013*s
    if n.startswith('Mirror_'):ang.z=(1 if n.endswith('L') else -1)*14*u
    if n=='Float_Mast':ang.x=6*s
    if n.startswith(('Float_Refl','Float_Beacon')):ang.z=t*360
    if n=='Barrel_Lid':ang.y=-105*u
    if n=='Barrel_Handle':ang.x=s*67
    if n.startswith('Net_TrapA'):ang.x=s*14
    if n.startswith('Net_TrapB'):ang=Vector((.38,-.66,.64))*s*7
    if n.startswith('Net_Rope'):ang.z=s*4
    if n.startswith('Net_Ball'):ang.x=s*12
    if n=='Turret':ang.z=86*s
    if n=='Dish':ang.z=34*s
    if n.startswith('Wing'):ang.y=(1 if n.endswith('L') else -1)*28*s
    if n.startswith('Arm'):ang.x=-52*u
    if n=='Bell':ang.x=-22*u
    if n=='Lid':ang.x=-105*u
    if n=='Rotor' and key=='Pulse':ang.y=-720*t
    elif n in ('Rotor','Radar') or n.startswith('FanRotor'):ang.z=360*t
    if n=='Turn':ang.z=14*s
    if n=='Vane' or n=='Flag':ang.z=24*s
    if n.startswith('Head'):ang.x=s*8
    if n.startswith('Cone'):disp.y=-.017*s
    if n.startswith('Door_'):disp.y=(-1 if n.endswith('F') else 1)*.58*u
    if n.startswith('DoorLeaf_'):ang.z=(-1 if n.endswith('L') else 1)*43*u
    if n=='DoorMain':disp.x=1.1*u
    if n=='PersonDoor':ang.z=36*u
    if n in ('HoseReel','ValveHandle'):ang.x=t*360
    return disp,tuple(math.radians(x) for x in ang)

def rig(folder,parts,sockets):
    key=folder.name.split('_')[1]
    if len(parts)==1 and key not in ('Float','Star','Shield'):return
    rigs.mkdir(parents=True,exist_ok=True)
    sc=bpy.context.scene
    sc.render.fps=24;sc.frame_start=1;sc.frame_end=97
    sc.unit_settings.system='METRIC'
    ad=bpy.data.armatures.new(folder.name)
    arm=bpy.data.objects.new('Control_'+key,ad)
    sc.collection.objects.link(arm)
    arm.show_in_front=True
    ad.display_type='STICK'
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=arm;arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bones={'Root':Vector()}
    bones.update({n:o.location.copy() for n,o in parts.items() if n!='Body'})
    for n,pos in bones.items():
        eb=ad.edit_bones.new(n)
        eb.head=pos;eb.tail=pos+Vector((0,.25 if n=='Root' else .15,0))
        eb.use_deform=False
    for n in bones:
        if n!='Root':ad.edit_bones[n].parent=ad.edit_bones[parent_joint(key,n)]
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.update()
    assembly={**parts,**sockets}
    for n,o in assembly.items():
        link=n if n in bones else parent_joint(key,n)
        bone=arm.pose.bones[link]
        o.parent=arm;o.parent_type='BONE';o.parent_bone=link
        o.matrix_parent_inverse=(bone.matrix@Matrix.Translation((0,bone.length,0))).inverted()
    for f in range(1,98,6):
        for n in bones:
            b=arm.pose.bones[n]
            b.rotation_mode='XYZ'
            b.location,b.rotation_euler=motion(key,n,(f-1)/96)
            for ch in ('location','rotation_euler'):b.keyframe_insert(ch,frame=f,group=n)
    arm.animation_data.action.name='Cycle_'+key
    for f,title in [(1,'Bind'),(25,'Sweep'),(49,'Deploy'),(73,'Recover'),(97,'Loop')]:
        sc.timeline_markers.new(title,frame=f)
    for f in (1,25,49,73,97,1):
        sc.frame_set(f)
        for n,o in assembly.items():
            assert abs(o.matrix_world.determinant()-1)<.0001
            if f in (1,97):assert (o.matrix_world.translation-o.location).length<.0001,(key,n,f)
    bpy.context.preferences.filepaths.save_version=0
    for image in bpy.data.images:
        if image.source!='FILE' or not image.users:continue
        if not image.packed_file:
            assert Path(image.filepath).is_file(),image.filepath
            image.pack()
    for area in bpy.context.screen.areas:
        if area.type!='VIEW_3D':continue
        sp=area.spaces.active
        sp.region_3d.view_distance=max(max(o.dimensions) for o in parts.values())*1.7
        sp.region_3d.view_location=Vector((0,0,parts['Body'].dimensions.z*.45))
        sp.shading.color_type='TEXTURE'
    target=rigs/(folder.name+'.blend')
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    print('RIG',key,len(bones),flush=True)

selected={v for v in args[1:] if not v.startswith('--')}
for folder in sorted(source.iterdir()):
    key=folder.name
    # Tools/Tide/props.py, harbour.py and mend.py write closed replacements for the torn deliveries.
    if (root/'IncomingRemade'/key/'export'/(key+'.fbx')).exists():folder=root/'IncomingRemade'/key
    if not re.fullmatch('[A-Z]{3}_[A-Za-z]+_A',key) or (selected and key not in selected):continue
    slots={}
    path=folder/'export'/(key+'.fbx')
    if not path.exists():raise FileNotFoundError(path)
    entry=dict(id=key,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    entry['main']=export(folder,False,slots,False)
    if '--rig' in args:continue
    entry['materials']=slots
    entry['low']=export(folder,True,slots,not (folder/'export'/(key+'_LOD1.fbx')).exists())
    print('DOCK',key,entry['main']['tris'],entry['low']['tris'],flush=True)
    (out/(key+'.json')).write_text(json.dumps(entry,indent=1))

