import bpy,json,sys
from pathlib import Path
sys.path.insert(0,str(Path.home()/'.agents/skills/blender-game-optimization/scripts'))
import mesh_stats
for key in ['Inkling','InklingVariant','Octoling','Smallfry']:
    bpy.ops.wm.open_mainfile(filepath=str(Path('Art',key+'.blend').absolute()),load_ui=False,use_scripts=False)
    r=mesh_stats.run(objects=[o.name for o in bpy.context.scene.objects if o.type=='MESH'],budget='pc')
    Path('QA',key+'_stats.json').write_text(json.dumps(r,default=str))
    print('BUDGET',key,r['budget'],r.get('totals'))
