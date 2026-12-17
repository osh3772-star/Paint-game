from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
dest=Path('Assets/Resources/Cast').absolute()
directions={'shooter':((1,0,0),.91),'charger':((-.79,-.99,0),1.32),
 'roller':((-.91,0,.74),1.23),'brush':((0,1,-.36),1.15),
 'sword':((1,1,1),1.12),'umbrella-shield':((1,-.2,.88),1.03),
 'gatling':((-.63,-.65,.06),.94),'dual-pistols':((-.93,-.34,0),.54),'second-pistol':((-.93,-.34,0),.54),
 'bucket':((1,0,0),.57),'bow':((0,-1,0),1.03),'InkGun':((-1,.43,0),.84)}
for path in [*Path('QA/Original').glob('*.npz'),Path('QA/Original/dual-pistols.npz')]:
    key=path.stem
    if key=='dual-pistols' and globals().get('firstDone'):key='second-pistol'
    if key=='dual-pistols':firstDone=True

    if key in ['Inkling','InklingVariant','Octoling','Smallfry']:continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    b=np.load(path);v=b['v'].copy();f=b['f'];uv=b['uv']
    x,y,z=v[f].mean(1).T
    keep=np.ones(len(f),bool)
    if key=='hair-long':keep=~((y<.04)&(abs(x)<.275)&(z<.254))
    if key=='hair-spiky':keep=(z>-.074)|(y>.07)|(abs(x)>.327)
    if key=='hair-bob':keep=~((z<.036)&(abs(x)<.244)&(y<.182))
    if key.startswith('glasses-'):
        r,g,blue=b['col'][f].astype('f').mean(1).T
        keep=~((r>95)&(g>90)&(blue>100)&(y<-.225))
    if key.startswith('outfit-'):
        if key=='outfit-jacket':
            keep=y>.005
            v=v[:,[0,2,1]]*[1,-1,1]
        elif key=='outfit-sport':
            keep=x>-.107
            v=v[:,[1,2,0]]*[-1,-1,1]
        elif key=='outfit-sailor':
            keep=y>-.02
            v=v[:,[0,2,1]]*[1,-1,1]
        else:
            keep=(z<.174)&(z>-.206)
            # Unbend the sitting pose before measuring the fit. Separate trousers from the hem.
            v[:,1]-=.755*v[:,2]
        p=v[f[keep]].reshape(-1,3)
        v-=.5*(p.max(0)+p.min(0))
        v/=np.maximum(np.ptp(p,axis=0),.001)
        # Fit the supplied flat lays around the chest, retaining their trims and sleeve contours.
        if key=='outfit-hoodie':
            v[:,1]-=.045
        v[:,1]*=1.05
        v[:,1]+=np.minimum(.18,.78*v[:,0]**2)
    if key=='InkGun':keep=x>-.374
    if key in ('dual-pistols','second-pistol'):
        keep=y<.02 if key=='dual-pistols' else y>=.02
    if key in directions:
        direction,size=directions[key]
        forward=Vector(direction).normalized()
        right=Vector((0,0,1)).cross(forward).normalized()
        up=forward.cross(right)
        if key=='bow':right,up=up,-right
        v=v@np.array([right,-forward,up]).T
        bounds=v[f[keep]].reshape(-1,3)
        v-=.5*(bounds.min(0)+bounds.max(0))
        v*=size/np.ptp(bounds,axis=0).max()
    ids,indices=np.unique(f[keep].ravel(),return_inverse=True)
    verts=v[ids]
    m=bpy.data.meshes.new(key)
    m.from_pydata(verts.tolist(),[],indices.reshape(-1,3).tolist())
    m.update()
    m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),dtype=bool))
    layer=m.uv_layers.new(name='Project')
    layer.data.foreach_set('uv',np.ascontiguousarray(uv[keep].ravel(),dtype='f'))
    o=bpy.data.objects.new('Part',m)
    bpy.context.scene.collection.objects.link(o);o.select_set(True)
    bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=str(dest/(key+'.fbx')),use_selection=True,axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_ALL',bake_space_transform=True,bake_anim=False,mesh_smooth_type='FACE')
    print(key,len(m.polygons))

