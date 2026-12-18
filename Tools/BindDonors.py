"""Transfer source-indexed mesh, projection coordinates and four-weight armature to Blender and Unity."""
import bpy,numpy as np,sys
from pathlib import Path
from mathutils import Vector
def build(key):
    data=np.load('QA/Bound'+key+'.npz')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    c=bpy.context
    mesh=bpy.data.meshes.new(key)
    mesh.from_pydata(data['v'].tolist(),[],data['f'].tolist())
    mesh.update()
    ob=bpy.data.objects.new(key+'Surface',mesh)
    c.scene.collection.objects.link(ob)
    faces=data['f']
    mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    for name,a in [('Project',data['uv']),('Influence',data['mix'][faces])]:
        uv=mesh.uv_layers.new(name=name)
        uv.data.foreach_set('uv',np.ascontiguousarray(a.ravel(),dtype='f'))
    source=mesh.attributes.new('SupplierVertex','INT','POINT')
    source.data.foreach_set('value',data['ids'].astype('i'))
    rig=bpy.data.armatures.new('Skeleton')
    arm=bpy.data.objects.new('Rig',rig)
    c.scene.collection.objects.link(arm)
    arm.show_in_front=True
    c.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    names=data['names'].tolist()
    for name,p,parent in zip(names,data['j'],data['parents']):
        bone=rig.edit_bones.new(name);bone.head=p;bone.tail=Vector(p)+Vector((0,0,.074))
        if parent>=0:bone.parent=rig.edit_bones[names[parent]]
    bpy.ops.object.mode_set(mode='OBJECT')
    groups=[ob.vertex_groups.new(name=n) for n in names]
    for i,(indices,weights) in enumerate(zip(data['idx'],data['weights'])):
        for j,w in zip(indices,weights):
            if w>1e-6:groups[j].add([i],float(w),'REPLACE')
    ob.modifiers.new('Pose','ARMATURE').object=arm
    ob.parent=arm
    ob.select_set(True)
    c.view_layer.update()
    dest=Path('Assets/Resources/Cast').absolute()
    bpy.ops.export_scene.fbx(filepath=str(dest/(key+'.fbx')),use_selection=True,axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_ALL',bake_anim=False,add_leaf_bones=False,colors_type='LINEAR',mesh_smooth_type='FACE',use_mesh_modifiers=False)
    assert len(mesh.vertices)==len(data['ids']) and len(mesh.polygons)==len(faces)
    mat=bpy.data.materials.new('Projection');mat.use_nodes=True;nodes=mat.node_tree.nodes;links=mat.node_tree.links
    img=nodes.new('ShaderNodeTexImage')
    img.image=bpy.data.images.load(str(dest/(key+'.png')))
    img.image.pack()
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='Project';links.new(uv.outputs[0],img.inputs[0])
    links.new(img.outputs[0],nodes.get('Principled BSDF').inputs[0])
    ob.data.materials.append(mat)
    Path('Art/Cast').mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path('Art/Cast',key+'.blend').absolute()),compress=True)
# Human armatures and their wardrobe are built by Refit/build.py.
build('Smallfry')
