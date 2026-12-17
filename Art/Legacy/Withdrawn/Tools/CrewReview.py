import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path.home()/'.agents/skills/blender-asset-qa/scripts'))
import review_shots
for f in sorted(Path('Art/CrewPoses').resolve().glob('*_T.blend')):
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
    names=[o.name for o in bpy.context.scene.objects if o.type=='MESH']
    print(review_shots.run(objects=names,out=str(Path('QA',f.stem+'.png').absolute()),views=['front','three_quarter','back'],mode='random',res=340))
