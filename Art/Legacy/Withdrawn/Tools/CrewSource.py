import bpy, pathlib,numpy as np
base=pathlib.Path('IncomingCrew/Characters')
for f in [*base.glob('*rigready.blend'),*base.glob('*tpose.blend'),base/'Slosher_Inkling.blend',base/'Headphones_Octoling.blend']:
 bpy.ops.wm.open_mainfile(filepath=str(f.absolute()),load_ui=False,use_scripts=False)
 data={}
 for o in bpy.context.scene.objects:
  if o.type=='MESH':
   data[o.name]=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
   data[o.name+'_f']=np.array([tuple(p.vertices) for p in o.data.polygons])
 np.savez('QA/'+f.stem.removesuffix('_rigready')+'.npz',**data)
