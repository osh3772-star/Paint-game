"""Run on the art VM inside TRELLIS.2 with the project's single-view references."""
import os, sys, time, json
from pathlib import Path
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
os.environ['PYTORCH_CUDA_ALLOC_CONF']='expandable_segments:True'
from PIL import Image
from trellis2.pipelines import Trellis2ImageTo3DPipeline
import o_voxel

def cook(model,name,seed):
    assert name.isalnum()
    start=time.monotonic()
    source=Path('input',name+'.png')
    target=Path('output',name+'.glb')
    target.parent.mkdir(exist_ok=True)
    print('Reconstructing',name,flush=True)
    image=Image.open(source).convert('RGB')
    args={'steps':25}
    mesh=model.run(image,seed=seed,pipeline_type='1024_cascade',
                   sparse_structure_sampler_params=args.copy(),
                   shape_slat_sampler_params=args.copy(),
                   tex_slat_sampler_params=args.copy())[0]
    mesh.simplify(16777216)
    scene=o_voxel.postprocess.to_glb(vertices=mesh.vertices,faces=mesh.faces,attr_volume=mesh.attrs,
          coords=mesh.coords,attr_layout=mesh.layout,voxel_size=mesh.voxel_size,
          aabb=[[-.5,-.5,-.5],[.5,.5,.5]],decimation_target=380000,texture_size=2048,
          remesh=True,remesh_band=1,remesh_project=0,verbose=False)
    scene.export(str(target),extension_webp=True)
    print('Done',name,seed,target.stat().st_size,round(time.monotonic()-start,2))
if __name__=='__main__':
    import gc, torch
    print('Loading',sys.argv[1::2],flush=True)
    model=Trellis2ImageTo3DPipeline.from_pretrained(str(Path.home()/'models/TRELLIS.2-4B'))
    model.cuda()
    for name,seed in zip(sys.argv[1::2],sys.argv[2::2],strict=True):
        cook(model,name,int(seed))
        gc.collect()
        torch.cuda.empty_cache()
