"""Fit the six supplied rigid props to the common temple, ear and brow landmarks."""
from surface import *

from catalog import props

def trim(v,f,c):
    # Remove the opaque proxy lenses. Leave the actual rims, arms and bridge.
    x,y,z=v[f].mean(1).T
    r,g,b=c[f].astype(float).mean(1).T
    pane=(y<-.28)&(g>101)&(r>103)&(b>102)
    return f[~pane]

def eyewear(k):
    d=raw(k)
    v=d['v'];f=trim(v,d['f'],d['c'])
    v,f=clean(v,f,1)
    v,f=simplify(v,f,2850)
    v=blur(v,f,2,.275)
    star=k.endswith('star')
    x,y,z=v.T
    # The original temple arms are more than twice the depth of the fitted skull.
    bridge=ramp(-.395,.02,y)
    x*=.443 if star else .446
    z*=.456 if star else .459
    y[:]=(y+.447)*.294-.239
    x+=np.sign(x)*bridge*.012
    y+=.044*ramp(.101,.214,abs(x))
    z+=.005 if star else .002
    z-=.015*bridge
    color=mix('#E71B6A' if star else '#10206F','#FF427E' if star else '#1269B8',ramp(-.076,.07,z))
    return v,f,color
def shape(k):
    v,f=filled(raw(k)['v'],.0053,2,.88,4050 if k.startswith('cap') else 4500)
    return v,f,v.copy()
def hat(k):
    v,f,ref=shape(k)
    if k=='cap-snapback':
        # Centre the crown, not the brim. Offset the brim above the eyebrows.
        v=(v-[0,.115,-.199])*[.773,.743,.612]
        v[:,2]-=v[:,1]*.098
        v[:,2]+=.104
    else:
        # Front mask removed in the original mesh. Open the lower edge around both temples.
        x,y,z=v.T
        v=v*[.837,.722,.604]+[0,.031,.226]
        brow=ramp(.025,-.285,y)
        v[:,2]+=.066*brow+.067*brow*ramp(.095,-.313,z)
        v[:,1]-=.013
    return v,f,ref
def phones(k):
    v,f,ref=shape(k)
    x,y,z=v.T
    dj=k.endswith('dj')
    arc=ramp(-.14,.284,z)
    # Straighten the cups where they meet the ear, leaving the headband under tension.
    x=x*(.68 if dj else .69)+np.sign(x)*(.088-.084*arc)
    y=y*.566+.038
    z=z*.54+.138
    v=np.column_stack([x,y,z])
    # Seat the padded band directly on the crown.
    v[:,2]-=ramp(.112,.391,z)*.039
    v[:,1]+=ramp(.135,.342,z)*.024
    return v,f,ref
def make(k):
    body=Body(k)
    glasses=k.startswith('glasses')
    if glasses:
        v,f,c=eyewear(k)
        extra={}
    else:
        v,f,ref=phones(k) if k.startswith('headphones') else hat(k)
        c='#FFFFFF'
        extra=dict(reference=ref)
    body.add(k,v,f,c,flags=(0,.59 if glasses else .37))
    body.save(**extra)
    if k.startswith('headphones'):
        # The band is routed below the crown when two head props are worn together.
        tucked=v.copy()
        t=ramp(.072,.234,v[:,2])
        tucked[:,2]-=t*.125
        tucked[:,0]*=1-t*.33
        np.savez(out/(k+'_fits.npz'),Hat=tucked)
if __name__=='__main__':
    for k in sys.argv[1:] or props: make(k)

