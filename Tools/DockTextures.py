"""Pack supplier PBR into a pair of padded atlases per model. Requires numpy and Pillow.
Usage from the project: python Tools/DockTextures.py ../../JellyDrift_IncomingArt/IncomingArt [--install]
"""
from pathlib import Path
import sys, json, math, shutil, hashlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'QA/ArtLib'))
from PIL import Image
stage=root/'QA/Dock'
src=Path(sys.argv[1])
assets=root/'Assets/Resources/Studio/Incoming'
def pack(meta):
    rec=json.loads(meta.read_text())
    key=rec['id']
    remade=root/'IncomingRemade'/key
    folder=remade if remade.exists() else src/key
    assert hashlib.sha256((folder/'export'/(key+'.fbx')).read_bytes()).hexdigest()==rec['sha256']
    slots={n:m for n,m in rec['materials'].items() if not n.startswith('Sheet_')}
    grid=math.ceil(math.sqrt(len(slots)))
    res=1024 if remade.exists() or key.startswith(('ENM_','BOS_','OBJ_','SEA_Beacon','SEA_Ferry','SEA_Wreck','SEA_Crane','ARN_Tram','ARN_Garden','ARN_Hangar')) else 512
    tile=res//grid
    margin=max(5,tile//32)
    size=(tile-2*margin,)*2
    base=Image.new('RGBA',(res,res),(255,255,255,0))
    surface=Image.new('RGBA',(res,res),(128,128,0,135))
    for i,(name,m) in enumerate(slots.items()):
        paths=m['images']
        def img(k,mode,default):
            if k not in paths:return Image.new(mode,rgb.size,default)
            with Image.open(folder/paths[k]) as f:return f.convert(mode).resize(rgb.size,Image.Resampling.BILINEAR)
        rgb=Image.open(folder/paths['base']).convert('RGB') if 'base' in paths else Image.new('RGB',(16,16),'white')
        valid=Image.fromarray((np.max(np.asarray(rgb),axis=2)>2).astype('uint8')*255)
        holes=valid.getextrema()[0]==0
        def shrink(im):
            if not holes:return im.resize(size,Image.Resampling.LANCZOS)
            # Exclude black bake padding, then extend colour across unused texels for distant mip levels.
            im=im.convert('RGBA')
            im.putalpha(valid)
            reduced=im.resize(size,Image.Resampling.BOX)
            stack=[reduced]
            while stack[-1].width>1:
                stack.append(stack[-1].resize((max(1,stack[-1].width//2),)*2,Image.Resampling.BOX))
            result=stack[-1].convert('RGB')
            for level in reversed(stack[:-1]):
                result=result.resize(level.size,Image.Resampling.BILINEAR)
                result.paste(level.convert('RGB'),mask=level.getchannel('A').point(lambda x:255 if x>0 else 0))
            return result
        tone=shrink(rgb)
        if m['team']:
            brightness=np.max(np.asarray(tone),axis=2)
            tone=Image.fromarray(np.clip(brightness,210,255)).convert('RGB')
        emit=img('emit','L',0).resize(size,Image.Resampling.BILINEAR)
        tone.putalpha(emit)
        metallic=img('metal','L',150 if any(v in name.lower() for v in ('steel','gold','metal')) else 12)
        rough=img('rough','L',136)
        normal=img('normal','RGB',(128,128,255))
        masks=shrink(Image.merge('RGB',(normal.getchannel('R'),normal.getchannel('G'),metallic)))
        masks.putalpha(shrink(rough.convert('RGB')).getchannel('R'))
        for dest,part in [(base,tone),(surface,masks)]:
            # Grid row zero is the bottom in UV space.
            buf=np.pad(np.asarray(part),((margin,margin),(margin,margin),(0,0)),mode='edge')
            dest.paste(Image.fromarray(buf),(i%grid*tile,res-(i//grid+1)*tile))
    for tex,suffix in [(base,'_Paint'),(surface,'_Surface')]:
        tex.save(stage/(key+suffix+'.png'),compress_level=3)
    return dict(id=key,grid=grid,margin=margin,pixels=tile,main=rec['main']['tris'],low=rec['low']['tris'],
                parts=list(rec['main']['parts']),sockets=[n for n in rec['main']['pivots'] if n not in rec['main']['parts']],
                suppliedLow=not rec['low']['generated'],sha256=rec['sha256'])

files=sorted(stage.glob('???_*_A.json'))
if len(files)!=36:raise RuntimeError(f'Expected 36 inputs, found {len(files)}')
with ThreadPoolExecutor(max_workers=3) as pool:entries=list(pool.map(pack,files))
manifest=stage/'DockIndex.json'
manifest.write_text(json.dumps(dict(entries=entries),indent=2)+'\n')
print('Atlases ready',len(entries),'tris',sum(e['main'] for e in entries),sum(e['low'] for e in entries))
if '--install' in sys.argv:
    assets.mkdir(exist_ok=True,parents=True)
    for record in entries:
        for suffix in ('.fbx','_LOD1.fbx','_Paint.png','_Surface.png'):
            name=record['id']+suffix
            target=assets/name
            if not target.exists() or target.read_bytes()!=(stage/name).read_bytes():
                shutil.copyfile(stage/name,target)
    shutil.copyfile(manifest,assets/manifest.name)

