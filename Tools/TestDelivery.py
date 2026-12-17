"""Generated geometry for import contract tests, outside Assets. Not used in the game."""
from pathlib import Path
import bpy
from mathutils import Vector
root = Path(__file__).resolve().parent.parent / "QA/MockDelivery"

def sample(key, size, nodes=(),low=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat=bpy.data.materials.new('Enamel')
    def part(name, center, dims, sphere=False):
        if sphere:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1)
        else:
            bpy.ops.mesh.primitive_cube_add(size=2)
        obj=bpy.context.object
        obj.name=name
        obj.location=(0,0,0) if name=='Body' else center
        for v in obj.data.vertices:
            for j in range(3): v.co[j]=v.co[j]*dims[j]*.5+(center[j] if name=='Body' else 0)
        obj.data.materials.append(mat)
        cc=obj.data.color_attributes.new(name="Paint",type="BYTE_COLOR",domain="POINT")
        for c in cc.data: c.color=(.43,.48,.51,1)
    part('Body',(0,0,size[2]*.5),size,not low)
    for j,name in enumerate(nodes):
        pt=(.07*j,0,.21+j*.04)
        if name in ('Core','Muzzle'):
            socket=bpy.data.objects.new(name,None)
            bpy.context.scene.collection.objects.link(socket)
            socket.location=pt
        else: part(name,pt,(.03,.03,.03))
    dst=root/key/'export'/(key+('_LOD1' if low else '')+'.fbx')
    dst.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.fbx(filepath=str(dst),use_selection=True,object_types={'MESH','EMPTY'},
        axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_ALL',
        use_space_transform=True,bake_space_transform=True,use_triangles=True,bake_anim=False,
        add_leaf_bones=False,colors_type='LINEAR',mesh_smooth_type='FACE')
sample("OBJ_Cell_A",(.66,.66,.84),low=False)
sample("ENM_Skater_A",(1.20,1.10,1.05))
for mode in (False,True):
    sample("BOS_Carillon_A",(4.60,3.80,4),('Bell','ArmL','ArmR','Core','Muzzle'),mode)
