"""Simplify the TRELLIS harbor props, retain source positions for UV reprojection."""
from surface import *
from charts import pack,project_paint
def prepare(k,yaw):
    data=raw(k)
    v,f=clean(data['v'],data['f'])
    v,f=simplify(v,f,{'Cooler':3520,'Buoy':2570,'Drifter':4800}[k])
    v=blur(v,f,1,.14)
    source=v.copy()
    v=Rotation.from_euler('z',yaw,degrees=True).apply(v)
    v-=(v.min(0)+v.max(0))*.5
    if k!='Drifter':v[:,2]-=v[:,2].min()
    v/=np.ptp(v[:,1 if k=='Drifter' else 2])
    body=Body(k)
    body.add(k,v,f,'#FFFFFF',flags=(0,.255))
    obj=body.save(reference=source)
    obj['reference']=source
    uv,_=pack(obj,Image.new('RGB',(16,16),'white'))
    tex=project_paint(k,obj,uv,512 if k!='Cooler' else 768)
    tex.save(out/(k+'_charts.png'))
    np.save(out/(k+'_charts.npy'),uv)
if __name__=='__main__':
    for spec in sys.argv[1:]:
        k,angle=spec.split('=')
        prepare(k,float(angle))
