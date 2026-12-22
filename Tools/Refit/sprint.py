"""Pair the TRELLIS.2 sneaker with the shared toe flex and the three outfit palettes."""
from surface import *
from functools import lru_cache

@lru_cache(None)
def trainer():
    data=raw('Sprint')
    v,f=clean(data['v'],data['f'])
    v,f=simplify(v,f,3270)
    v=blur(v,f,1,.21)
    color=sample(data['v'],data['c'],v,5)
    v=(v-v.min(0))/np.ptp(v,axis=0)*[.168,.321,.196]+[-.084,-.218,0]
    v[:,2]=np.maximum(0,v[:,2]-.004)
    return v,f,color

def footwear(body,i):
    v,f,col=trainer()
    r,g,b=col.T
    orange=ramp(30,94,r-g)*ramp(50,120,r-b)
    aqua=ramp(30,94,g-r)
    base=['#ff5413','#7138FF','#F92473'][i]
    wave=['#00EFD4','#E7FF38','#4BE9FF'][i]
    hue=mix(col,rgb(base)*(.47+.58*r[:,None]/255),.9*orange)
    hue=mix(hue,rgb(wave)*(.63+.53*g[:,None]/255),aqua)
    for side,tag in [(-1,'R'),(1,'L')]:
        q=v.copy()
        q[:,0]=side*(q[:,0]+.116)
        toe=ramp(-.092,-.183,q[:,1])
        cuff=.36*ramp(.135,.218,q[:,2])*ramp(-.079,.006,q[:,1])
        body.add('Sprint'+tag,q,f[:,::side],hue,{'Foot'+tag:1-toe-cuff,'Toe'+tag:toe,'Shin'+tag:cuff},
                 flags=np.c_[.1*orange,.16+.4*aqua])

