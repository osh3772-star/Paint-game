"""Reopen all rig masters with scripts disabled and inspect the game meshes from two angles."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path.home()/'.agents/skills/blender-asset-qa/scripts'))
import review_shots
root=Path(__file__).resolve().parents[1]
dest=root/'QA/DockReview'
dest.mkdir(exist_ok=True,parents=True)
records={}
for f in sorted((root/'QA/Dock').glob('???_*_A.json')):
    k=f.stem
    rig=root/'Art/Dock'/(k+'.blend')
    rec=records[k]={}
    if rig.exists():
        bpy.ops.wm.open_mainfile(filepath=str(rig),use_scripts=False)
        sc=bpy.context.scene
        arm=next(o for o in sc.objects if o.type=='ARMATURE')
        rec['bones']=len(arm.data.bones)
        rec['images']=len([im for im in bpy.data.images if im.users and im.source=='FILE'])
        assert all(im.packed_file for im in bpy.data.images if im.users and im.source=='FILE')
        sc.frame_set(1)
        rest={o.name:o.matrix_world.copy() for o in sc.objects if o.type=='MESH'}
        changed=set()
        for frame in range(1,98,3):
            sc.frame_set(frame)
            for name,mat in rest.items():
                t=sc.objects[name].matrix_world
                assert abs(t.determinant()-1)<.001
                delta=max(abs(t[i][j]-mat[i][j]) for i in range(4) for j in range(4))
                if frame==97:assert delta<.0001,(name,delta)
                if delta>.0001:changed.add(name)
        rec['moving']=sorted(changed)
        assert changed,k
        sc.frame_set(25 if k.startswith(('ENM','KIT','SEA','PRP','ARN_F','ARN_Z')) else 49)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=str(f.with_suffix('.fbx')),use_anim=False,use_image_search=False)
    obs=[o.name for o in bpy.context.scene.objects if o.type=='MESH']
    bpy.context.scene.display.render_aa='5'
    for mode in ('random','wire'):
        review_shots.run(objects=obs,out=str(dest/(k+'_'+mode+'.png')),views=['three_quarter','right'],mode=mode,res=290)
    print('PASS',k,rec,flush=True)
    (dest/'rigs.json').write_text(json.dumps(records,indent=2))

