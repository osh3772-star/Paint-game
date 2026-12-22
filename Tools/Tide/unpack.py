"""Blender background import of the three rigged VM bodies. Keep original joint locations for retargeting."""
from pathlib import Path
import bpy,numpy as np
for path in Path('QA/Tide/VM').glob('*-body_rigged.fbx'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.fbx_import(filepath=str(path.resolve()))
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    obj=next(o for o in bpy.context.scene.objects if o.type=='MESH')
    m=obj.data
    v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
    matrix=np.array(obj.matrix_world)
    v=v@matrix[:3,:3].T+matrix[:3,3]
    f=np.empty((len(m.polygons),3),'i');m.loops.foreach_get('vertex_index',f.ravel())
    joint=np.array([rig.matrix_world@rig.data.bones[g.name].head_local for g in obj.vertex_groups])
    dominant=np.array([max(p.groups,key=lambda g:g.weight).group if p.groups else 0 for p in m.vertices])
    np.savez(path.with_suffix('.npz'),v=v,f=f,j=joint,d=dominant)

