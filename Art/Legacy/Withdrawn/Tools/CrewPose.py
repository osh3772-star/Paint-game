"""Editable T pose on the playable skeleton. Clear pose to resume the game bind."""
import bpy
from pathlib import Path
from mathutils import Vector,Matrix
art=Path('Art').resolve()
out=art/'CrewPoses'
out.mkdir(exist_ok=True)
for name in ['Inkling','InklingVariant','Octoling']:
    bpy.ops.wm.open_mainfile(filepath=str(art/(name+'.blend')),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    for side,d in [('.L',-1),('.R',1)]:
        for joint in ['Arm','Elbow']:
            b=arm.pose.bones[joint+side]
            rot=(b.tail-b.head).rotation_difference(Vector((d,0,0)))
            tr=Matrix.Translation(b.head)
            b.matrix=tr@rot.to_matrix().to_4x4()@tr.inverted()@b.matrix
            bpy.context.view_layer.update()
        hand=bpy.data.objects['Palm'+side].matrix_world.translation
        assert abs(hand.z-1.073)<.002 and hand.x*d>.60,(name,side,hand)
        print('WRIST',name,side,tuple(round(t,4) for t in hand))
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'_T.blend')),compress=True)
