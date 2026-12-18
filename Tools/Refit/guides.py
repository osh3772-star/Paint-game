"""Landmarks measured on the supplied posed surfaces, before unposing. Metres, +Z up."""
from scan import *
# Eye midpoint, horizontal axis, direction towards the crown, eye plane depth, width correction
marks={
 'Inkling':((-.397,-.003,1.308),(1,-.007,.036),(0,.052,1),.173,1.04),
 'InklingVariant':((.267,-.212,.954),(.910,-.066,-.409),(.374,-.290,.881),.196,.88),
 'Octoling':((-.055,-.123,1.232),(.983,-.08,-.169),(.168,.157,.973),.195,.97)}
def basis(right,up):
    x=right/np.linalg.norm(right)
    y=np.cross(up,x)
    y/=np.linalg.norm(y)
    return np.column_stack([x,y,np.cross(x,y)])
def aligned(k):
    d=raw(k);origin,right,up,depth,scale=marks[k]
    v=((d['v']-origin)@basis(right,up)-[0,depth,0])*scale
    return v,d['c']
if __name__=='__main__':
    for k in players:
        v,c=aligned(k)
        m=(v[:,2]>-.49)&(v[:,2]<.49)&(abs(v[:,0])<.79)&(abs(v[:,1])<.49)
        profile(k+'_level',w=680,h=441,scale=470,v=v[m],c=c[m])
