"""Bind donor triangles in their authored pose, retain provenance and project supplied photography."""
from pathlib import Path
import numpy as np,json
from scipy.spatial import cKDTree

out=Path('Assets/Resources/Cast')
out.mkdir(exist_ok=True,parents=True)
report={}
# Blender coordinates, xyz in metres. Each guide is measured in the donor's original pose.
guides={
 'Inkling':([-.37,.20,1.04],[-.383,.187,1.34],[-.38,.2,.655],
            [[[-.49,.18,.636],[-.564,.237,.361],[-.553,.197,.158]],
             [[-.265,.20,.626],[-.175,.149,.38],[-.078,.025,.185]]],
            [[[-.518,.21,1.035],[-.644,.176,.845],[-.709,.173,.611]],
             [[-.246,.212,1.041],[-.072,.2,.861],[.108,.21,.629]]]),
 'InklingVariant':([.254,.141,.71],[.369,.016,.963],[.17,.181,.505],
            [[[.043,.107,.505],[-.239,.095,.314],[-.411,.09,.144]],
             [[.304,.165,.52],[.491,.184,.347],[.566,.165,.157]]],
            [[[.13,.035,.735],[-.087,-.081,.807],[-.43,-.132,.930]],
             [[.433,.12,.74],[.181,-.183,.637],[-.309,-.156,.747]]]),
 'Octoling':([-.024,.054,.912],[-.045,.077,1.281],[-.033,.044,.594],
            [[[-.123,.064,.597],[-.183,-.047,.322],[-.124,.108,.123]],
             [[.077,.047,.605],[.092,.045,.328],[.092,-.033,.122]]],
            [[[-.174,.038,.966],[-.27,-.083,.78],[-.07,-.312,.746]],
             [[.119,.038,.968],[.23,-.076,.81],[.281,-.246,.798]]])}
def bind(k,v,color):
    if k=='Smallfry':
        joints=[(0,0,.218),(0,.067,.091),(-.132,0,.183),(.132,0,.185),(0,.084,.405)]
        name=['Body','Tail','Fin_R','Fin_L','Crest']
        x,y,z=v.T
        scores=np.array([np.ones(len(v)),np.clip((.153-z)*23,0,1),
          np.clip((-x-.118)*16,0,1)*(z<.302),np.clip((x-.122)*16,0,1)*(z<.312),
          np.clip((z-.376)*21,0,1)*(y>-.09)*(abs(x)<.116)]).T
        scores[:,0]=1-scores[:,1:].max(1)
        return name,[-1,0,0,0,0],np.array(joints),scores
    chest,head,pelvis,legs,arms=guides[k]
    pts=[pelvis,chest,head];names=['Root','Chest','Head'];parents=[-1,0,1]
    segments=[(0,pelvis,chest,.135),(1,chest,head,.135),(2,head,head,.254)]
    for pair,tag,parent in [(legs,['Thigh','Shin','Foot'],0),(arms,['Arm','Fore','Hand'],1)]:
        for side,chain in zip(['R','L'],pair):
            for i,(joint,q) in enumerate(zip(tag,chain)):
                idx=len(pts)
                names.append(joint+side);parents.append(idx-1 if i else parent);pts.append(q)
                segments.append((idx,q,chain[min(2,i+1)],(.081 if parent==0 else .059)))
    scores=np.zeros((len(v),len(pts)))
    for idx,start,end,r in segments:
        delta=np.subtract(end,start);t=np.clip((v-start)@delta/(delta@delta+1e-9),0,1)
        d=np.linalg.norm(v-start-t[:,None]*delta,axis=1)-r
        scores[:,idx]=np.exp(-d*28)
    x,y,z=v.T
    neck={'Inkling':1.115,'InklingVariant':.845,'Octoling':1.022}[k]
    scores[:,2]=np.maximum(scores[:,2]*(z>neck),np.exp(np.clip((z-neck)*55,-30,16)))
    if k=='Inkling':
        r,g,b=color.astype('f').T
        sleeve=(x<-.6)&(z<1.045)&(z>.49)&(r>g*1.36)&(b<r*.78)
        scores[(x<-.66)&(z>.54)&~sleeve,2]=1e8
        scores[sleeve,2]=0
        scores[sleeve,9:12]*=15
    if k=='Octoling':scores[(x<-.218)&(y>.068)&(z<1.02),1]=1e8
    # Smooth across supplier split seams using spatial neighbours, then limit to four bones.
    scores/=scores.sum(1,keepdims=True)
    _,idx=cKDTree(v).query(v,k=12)
    scores=.6*scores+.4*scores[idx].mean(1)
    return names,parents,np.array(pts),scores
def run(k):
    b=np.load('QA/Original/'+k+'.npz')
    v=b['v'].copy();f=b['f']
    height=dict(Inkling=1.62,InklingVariant=1.60,Octoling=1.59,Smallfry=.5)[k]
    v*=height/np.ptp(v[:,2]);v[:,2]-=v[:,2].min()
    x,y,z=v[f].mean(1).T
    rgb=b['col'][f].mean(1)
    red,green,blue=rgb.T
    keep=np.ones(len(f),bool)
    if k=='Inkling':
        # Free both hands from the attached display blaster and remove the stand.
        keep&=~((x>-.178)&(z<.56)&((x>.018)|(y<-.03)))
        keep&=~((x>.136)&(z<.87)&(green>red*.87))
        keep&=~((z<.104)&((y>.385)|(x<-.708)|((x>-.465)&(x<-.219))))
        keep&=~((z<.68)&(y>.401)&(x>-.683))
        keep&=~((x>-.26)&(z>.469)&(z<.95)&(green>red*.77)&(green>95)&(blue<green*.64))
        keep&=~((x>-.015)&(z<.655)&((green>red*.7)|(red<108)|(y<.078)|(z<.574)))
        keep&=~((x>-.123)&(y>.362)&(z<.947))
        keep&=~((z<.93)&(z>.327)&(x>-.16)&(green>100)&(blue<green*.43))
    elif k=='InklingVariant':
        keep&=~((x<-.37)&(z<1.04)&(z>.224)&((x<-.46)|(z<.65)|(green>red*.87)))
        keep&=~((x<-.63)&(z<.3))
    elif k=='Octoling':
        # Preserve fingers surrounding the extracted headphones.
        keep&=~((y<-.068)&(z>.698)&(z<1.248)&(x>-.19)&((green<red*.445)|(red<67)|(z>.893)&(x>.25)))
        keep&=~((x>.296)&(z>.857)&(z<1.184)&(y<.05))
        keep&=~((x>.115)&(y<-.154)&(z>.825))
    f=f[keep];uv=b['uv'][keep]
    ids,remap=np.unique(f.ravel(),return_inverse=True)
    v=v[ids];f=remap.reshape(-1,3)
    names,parents,j,scores=bind(k,v,b['col'][ids])
    idx=np.argsort(-scores,axis=1)[:,:4]
    weights=np.take_along_axis(scores,idx,axis=1)
    weights/=weights.sum(1,keepdims=True)
    anchor=np.zeros(3) if k=='Smallfry' else np.array([*guides[k][2][:2],v[:,2].min()])
    x,y,z=v.T
    r,g,blue=b['col'][ids].astype('f').T
    hair=np.zeros(len(v),bool)
    if k=='Inkling':hair=(z>1.122)&(g>r*.78)&(blue<r*.67)|(x<-.697)&(z>.57)
    if k=='InklingVariant':hair=(z>1.081)|((z>.992)&(x>.683))|((z>1.02)&(x<.017))
    if k=='Octoling':hair=(z>.913)&(blue>r*1.06)&(blue>g*1.07)
    upper=np.zeros(len(v),bool)
    if k!='Smallfry':
        cx,cy,cz=guides[k][1]
        upper=hair&((z>cz+.206)|(abs(x-cx)>.307))
        if k=='Inkling':
            upper|=(x<-.662)&(z>.599)&~((r>g*1.36)&(blue<r*.78)&(z<1.021))
            upper|=hair&(z>1.02)&(abs(x-cx)>.173)
            upper|=(z>1.517)&(y>.025)
        if k=='Octoling':upper|=hair&((abs(x-cx)>.226)|(z>1.494))
        if k=='InklingVariant':upper=(z>1.093)|((z>.974)&(abs(x-.367)>.319))
    cloth=np.zeros(len(v),bool)
    if k=='Inkling':
        cloth=(abs(x+.37)<.247)&(z>.605)&(z<1.066)&(r>96)&(blue>r*.82)&(g>r*.66)
    elif k=='Octoling':
        cloth=(abs(x+.035)<.227)&(z>.53)&(z<.994)&(y>-.14)&(g>r*.69)
    elif k=='InklingVariant':
        cloth=(abs(x-.225)<.266)&(z>.49)&(z<.789)&(y>-.108)
    mix=np.column_stack((np.where(cloth,-1.,hair.astype(float)),upper.astype(float)))
    v-=anchor;j-=anchor
    assert np.isfinite(weights).all() and np.allclose(weights.sum(axis=1),1)
    np.savez('QA/Bound'+k+'.npz',v=v,f=f,uv=uv,mix=mix,idx=idx,weights=weights,names=names,parents=parents,j=j,ids=b['ids'][ids])
    report[k]=dict(sha256=str(b['sha']),sourceVertices=int(b['n']),keptVertices=len(v),faces=len(f),bones=len(j))
    print(k,len(v),len(f),'head',j[2])
for key in ['Inkling','InklingVariant','Octoling','Smallfry']:run(key)
Path('Art/Donors.json').write_text(json.dumps(report,indent=2))

