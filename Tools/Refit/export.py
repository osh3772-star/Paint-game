"""Blender 5.3. Run after player.py, hair.py, clothing.py and gear.py.
Use -- --preview to export to QA/RigEditor instead of the active Unity project.
"""
import bpy,bmesh,sys,json,shutil
import numpy as np
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ripple import swimmer

folder=Path('QA/Rig')
from catalog import players,tops,hair,props,models
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
prefix=Path('QA/TideEditor') if '--tide' in args else Path('QA/RigEditor') if '--preview' in args else Path('.')
dest=(prefix/'Assets/Resources/Cast').absolute()
art=(prefix/'Art/Cast' if '--tide' in args else Path('QA/Rig/Blends' if '--preview' in args else 'Art/Cast')).absolute()
art.mkdir(parents=True,exist_ok=True);dest.mkdir(parents=True,exist_ok=True)
stats={}

def armature(data):
    a=bpy.data.armatures.new('Stage skeleton')
    rig=bpy.data.objects.new('Rig',a)
    rig.show_in_front=True
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    names=data['names'].tolist()
    for i,(k,p,parent) in enumerate(zip(names,data['j'],data['parents'])):
        b=a.edit_bones.new(k)
        children=np.flatnonzero(data['parents']==i)
        if k=='Root':
            end=p+[0,-.144,0];b.use_deform=False
        elif k=='Head':end=p+[0,0,.209]
        elif k=='Mantle':end=p+[0,-.486,.046]
        elif k.startswith('Fin'):end=p+[np.sign(p[0])*.171,-.056,.026]
        elif k.startswith('Tip'):end=p+[p[0]*.104,.197,.049]
        elif k[:-1] in ('Deltoid','Elbow','Twist','Wrist','Knee'):
            dest={'Deltoid':'Fore','Elbow':'Hand','Twist':'Hand','Wrist':'Fore','Knee':'Foot'}[k[:-1]]
            axis=data['j'][names.index(dest+k[-1])]-p
            end=p+axis*({'Twist':.74,'Wrist':-.35}.get(k[:-1],.32))
        elif k.startswith('Toe'):end=p+[0,-.096,0]
        elif k.startswith('Hand'):end=p+[-.068 if k[-1]=='R' else .068,0,-.087]
        elif len(children):
            j=names.index('Spine') if k=='Hips' else names.index('Neck') if k=='Chest' else children[0]
            end=data['j'][j]
        else:end=p+[0,0,.066]
        b.head=p;b.tail=end
        if parent>=0:
            b.parent=a.edit_bones[names[parent]]
            b.use_connect=(b.head-b.parent.tail).length<.0001
        b.align_roll(Vector((0,-1,0) if abs(b.vector.normalized().y)<.91 else (0,0,1)))
    bpy.ops.object.mode_set(mode='OBJECT')
    for bone in a.bones:
        side=bone.name[-1]
        group='Right' if side=='R' else 'Left' if side=='L' else 'Spine'
        col=a.collections.get(group) or a.collections.new(group)
        col.assign(bone)
        bone.color.palette={'Right':'THEME03','Left':'THEME04','Spine':'THEME09'}[group]
    return rig

def mesh(data,title,verts=None,rig=None):
    v=data['v'] if verts is None else verts
    f=data['f']
    m=bpy.data.meshes.new(title)
    m.from_pydata(v.tolist(),[],f.tolist());m.update()
    ob=bpy.data.objects.new(title,m)
    bpy.context.scene.collection.objects.link(ob)
    for layer,attr in [('Project','uv'),('Influence','mix')]:
        t=m.uv_layers.new(name=layer)
        values=data['loopUV'] if attr=='uv' else data[attr][f]
        t.data.foreach_set('uv',np.ascontiguousarray(values.ravel(),dtype='f'))
    colors=m.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='CORNER')
    rgba=np.column_stack([np.clip(data['color']/255,0,1),np.ones(len(v))])
    colors.data.foreach_set('color',rgba[f].ravel().astype('f'))
    m.color_attributes.active_color=colors
    if rig is not None:
        groups=[ob.vertex_groups.new(name=name) for name in data['names'].tolist()]
        weights=data['weights']
        assert np.isfinite(weights).all() and np.allclose(weights.sum(axis=1),1,atol=.00001)
        for i,(bones,w) in enumerate(zip(data['idx'],weights)):
            for ind,weight in zip(bones,w):
                if weight>0:groups[ind].add([i],float(weight),'REPLACE')
        ob.modifiers.new('Pose','ARMATURE').object=rig;ob.parent=rig
    bm=bmesh.new();bm.from_mesh(m)
    poses=[k for k in ('GripR','GripL','PeaceL','PeaceR','SpreadL','SpreadR','BlinkL','BlinkR','BrowL','BrowR','Smile','Jaw','Resolve','Worry') if k in data]
    if poses:
        ids=bm.verts.layers.int.new('BindIndex')
        for i,p in enumerate(bm.verts):p[ids]=i
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000012)
    # Dense eyelid and finger loops contain very thin, valid triangles.
    # A collapse here would move bind vertices away from the curl targets.
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.0000001 if poses else .000006)
    if any(len(q.verts)!=3 for q in bm.faces):
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    for face in bm.faces:face.smooth=True
    if poses:
        bind_idx=np.array([p[ids] for p in bm.verts])
        bm.verts.layers.int.remove(ids)
    bm.to_mesh(m);bm.free();m.update()
    if poses:
        original=ob.shape_key_add(name='Basis',from_mix=False)
        base=np.array([p.co for p in original.data])
        assert np.max(abs(base-v[bind_idx]))<.0001
        for name in poses:
            key=ob.shape_key_add(name=name,from_mix=False)
            key.data.foreach_set('co',np.ascontiguousarray(data[name][bind_idx].ravel(),'f'))
            key.value=0
    if rig is not None:
        for p in m.vertices:
            assert len(p.groups)<=4 and abs(sum(g.weight for g in p.groups)-1)<.0001,(title,p.index)
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    return ob

def pigment(ob,k):
    mat=bpy.data.materials.new(k+' dye')
    mat.use_nodes=True
    nt=mat.node_tree
    bsdf=nt.nodes.get('Principled BSDF')
    uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='Project'
    tex=nt.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(dest/(k+'.png')),check_existing=True)
    if k in players:tex.image.alpha_mode='CHANNEL_PACKED'
    tex.image.pack()
    paint=nt.nodes.new('ShaderNodeVertexColor');paint.layer_name='Pigment'
    correction=nt.nodes.new('ShaderNodeGamma');correction.inputs['Gamma'].default_value=2.2
    mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
    nt.links.new(uv.outputs[0],tex.inputs[0]);nt.links.new(tex.outputs[0],mix.inputs[1])
    nt.links.new(paint.outputs[0],correction.inputs[0]);nt.links.new(correction.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],bsdf.inputs[0])
    bsdf.inputs['Roughness'].default_value=.41
    for node,pos in [(uv,(-890,300)),(tex,(-645,300)),(paint,(-860,-60)),(correction,(-607,-60)),(mix,(-305,80))]:
        node.location=pos
    ob.data.materials.append(mat)
def source(k):
    data=dict(np.load(folder/(k+'.npz')))
    data['loopUV']=np.load(folder/(k+'_charts.npy'))
    return data
def save_character(k,rig,root):
    # The editable .blend opens dressed. FBX pieces are still individually swappable.
    i=players.index(k)
    pigment(root,k)
    shirt=mesh(source(tops[i]),'Top',rig=rig)
    pigment(shirt,tops[i])
    locks=mesh(source(hair[i]),'Hair')
    pigment(locks,hair[i])
    locks.location=rig.data.bones['Head'].head_local
    bpy.context.view_layer.update()
    mat=locks.matrix_world.copy()
    locks.parent=rig;locks.parent_type='BONE';locks.parent_bone='Head';locks.matrix_world=mat
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True);bpy.context.view_layer.objects.active=rig
    rig.show_in_front=False
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                s=area.spaces.active
                s.shading.type='MATERIAL';s.overlay.show_overlays=False
                s.region_3d.view_location=(0,0,.868);s.region_3d.view_distance=2.88
                s.region_3d.view_rotation=(.7071,.7071,0,0)
    bpy.ops.wm.save_as_mainfile(filepath=str(art/(k+'.blend')),compress=True)
def build(k):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    data=swimmer(folder) if k=='Ripple' else source(k)
    rig=armature(data) if k in players+tops+['Ripple'] else None
    title=k+'Skin' if rig else 'Cut_Bare'
    primary=mesh(data,title,rig=rig)
    shapes=folder/(k+'_fits.npz')
    variants={}
    if shapes.exists():
        fits=np.load(shapes)
        for name in fits.files:variants[name]=len(mesh(data,'Cut_'+name,fits[name]).data.polygons)
    bpy.context.view_layer.update()
    stats[k]=dict(vertices=len(primary.data.vertices),triangles=len(primary.data.polygons),variants=variants,
                  joints=0 if not rig else len(rig.data.bones),minZ=float(min(v.co.z for v in primary.data.vertices)))
    if k in players:assert abs(stats[k]['minZ'])<.003
    embedded=dest/(k+'.png')
    shutil.copyfile(folder/(k+'_charts.png'),embedded)
    bpy.ops.export_scene.fbx(filepath=str(dest/(k+'.fbx')),use_selection=True,axis_forward='-Z',axis_up='Y',
        apply_scale_options='FBX_SCALE_ALL',bake_space_transform=rig is None,bake_anim=False,
        add_leaf_bones=False,colors_type='LINEAR',prioritize_active_color=True,mesh_smooth_type='FACE',
        use_mesh_modifiers=False)
    if k in players:save_character(k,rig,primary)
    if k=='Ripple':
        pigment(primary,k)
        bpy.ops.wm.save_as_mainfile(filepath=str(art/'Ripple.blend'),compress=True)
    print('Processed',k,stats[k],flush=True)
for k in [n for n in args if not n.startswith('--')] or models:build(k)
if any(not n.startswith('--') for n in args) and (art/'Geometry.json').is_file():
    stats={**json.loads((art/'Geometry.json').read_text()),**stats}
(art/'Geometry.json').write_text(json.dumps(stats,indent=2))

