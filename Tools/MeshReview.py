import bpy,sys,json
from pathlib import Path
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(Path.home()/'.agents/skills/blender-asset-qa/scripts'))
import qa_check,review_shots
out=root/'QA'
results={}
for col in bpy.data.collections:
    if not col.objects: continue
    names=[o.name for o in col.objects if not o.name.startswith('Crest') or o.name=='Crest0']
    if col.name.startswith('MAP'): names=[o.name for o in col.objects]
    groups=[names]+[[n] for n in col.objects.keys() if n.startswith('Crest') and n!='Crest0']
    for i,objs in enumerate(groups):
        key=col.name if i==0 else objs[0]
        report=qa_check.run(objects=objs,profile='game',eps=.00012,tol=.04 if not key.startswith('MAP') else 2.6)
        results[key]=report
        print('CHECK',key,report['pass'],report['errors'][:4],report['warnings'][:2],flush=True)
(out/'meshcheck.json').write_text(json.dumps(results,indent=2,default=str))
hero=[o.name for o in bpy.data.collections['CHR_Pico_A'].objects if o.name not in ['Crest1','Crest2','Crest3']]
for mode in ['random','wire']:
    print(review_shots.run(objects=hero,out=str(out/('pico-'+mode+'.png')),mode=mode,res=320))

