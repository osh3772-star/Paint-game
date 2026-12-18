"""Recover the game's original swim mesh and rig its mantle, two fins and four arms.
Only the swim mesh is read from the retired kit. Humanoid parts use the supplied GLBs.
"""
from pathlib import Path
import bpy
import numpy as np

def islands(mesh):
    links=[set() for p in mesh.vertices]
    for a,b in (e.vertices for e in mesh.edges):
        links[a].add(b);links[b].add(a)
    unseen=set(range(len(links)))
    while unseen:
        stack=[unseen.pop()]
        part=[]
        while stack:
            a=stack.pop();part.append(a)
            for b in links[a]:
                if b in unseen:unseen.remove(b);stack.append(b)
        yield np.asarray(part)

def swimmer(folder):
    path=Path('Art/Legacy/Withdrawn/CHR_Ripple_A.fbx').absolute()
    bpy.ops.wm.fbx_import(filepath=str(path))
    src=bpy.data.objects['Jet']
    m=src.data
    v=np.asarray([src.matrix_world@p.co for p in m.vertices])
    f=np.array([p.vertices[:] for p in m.polygons],dtype='i')
    parts=list(islands(m))
    mantle=max(parts,key=lambda i:np.ptp(v[i,1]))
    arms=sorted([i for i in parts if v[i,1].mean()>.1],key=lambda i:v[i,0].mean())
    eyes=[i for i in parts if v[i,2].mean()>.33]
    assert len(arms)==4 and len(eyes)==8 and len(f)==1644
    joints=[('Root',-1,(0,0,0)),('Mantle',0,(0,.038,.203)),
            ('FinR',1,(-.133,-.244,.249)),('FinL',1,(.133,-.244,.249))]
    for n,part in enumerate(arms):
        x=v[part,0].mean()
        joints.extend([('Jet'+str(n),1,(x*.79,.107,.178)),('Tip'+str(n),4+n*2,(x,.317,.119))])
    bones=np.zeros((len(v),4),'i');bones[:,0]=1
    weight=np.zeros_like(bones,dtype='f');weight[:,0]=1
    flags=np.zeros((len(v),2),'f');flags[:]=[1,.91]
    dye=np.zeros((len(v),3),'f')
    dye[:]=np.clip(175+150*v[:,2:3],182,249)
    for part in eyes:
        # Restore the four original enamel swatches rather than shading the eyes as team ink.
        z=v[part,2].mean()
        dye[part]=[20,35,63] if z<.385 else [255,250,239] if z<.412 else [24,15,36] if z<.45 else [255,248,224]
        flags[part]=[0,.28]
    for n,part in enumerate(arms):
        r=np.clip((v[part,1]-.086)/.15,0,1)
        t=np.clip((v[part,1]-.223)/.211,0,1)
        weight[part,:3]=np.c_[1-r,r*(1-t),r*t]
        bones[part,1:3]=[4+n*2,5+n*2]
        dye[part]+=t[:,None]*28
    x=v[mantle,0]
    t=np.clip((abs(x)-.127)/.201,0,1)
    bones[mantle,1]=np.where(x<0,2,3)
    weight[mantle,:2]=np.c_[1-t,t]
    bpy.context.view_layer.objects.active=src;src.select_set(True)
    if not m.uv_layers:m.uv_layers.new()
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(island_margin=.003,angle_limit=.98)
    bpy.ops.object.mode_set(mode='OBJECT')
    uv=np.array([item.uv[:] for item in m.uv_layers.active.data]).reshape(-1,3,2)
    im=bpy.data.images.new('Plain',width=16,height=16)
    im.generated_color=(1,1,1,1)
    im.filepath_raw=str((folder/'Ripple_charts.png').resolve())
    im.file_format='PNG';im.save()
    bpy.data.objects.remove(src,do_unlink=True)
    return dict(v=v,f=f,loopUV=uv,color=dye,mix=flags,idx=bones,weights=weight,
                names=np.array([b[0] for b in joints]),parents=np.array([b[1] for b in joints]),
                j=np.array([b[2] for b in joints]))

