"""Pack paintable UVs for all surfaces including the vertex-dyed regions.
The face and garment illustration keep a dedicated rectangular chart on the left.
"""
from scan import *
import xatlas

def pack(data,texture):
    v=data['v'];f=data['f']
    uv=data['uv'][f].copy()
    painted=(np.ptp(uv,axis=1).max(1)<.0000001)
    illustrated=not painted.all()
    if illustrated:
        w,h=texture.size
        dims=(int(w*.75),h)
        target=Image.new(texture.mode,(w,h),'white')
        # A packed tint mask is independent of RGB, so do not premultiply on resize.
        target.paste(Image.merge(texture.mode,[c.resize(dims,Image.Resampling.LANCZOS) for c in texture.split()]))
        uv[~painted,:,0]*=.75
    else:target=texture
    if painted.any():
        ix,faces=np.unique(f[painted],return_inverse=True)
        faces=faces.reshape(-1,3)
        atlas=xatlas.Atlas()
        atlas.add_mesh(np.ascontiguousarray(v[ix],dtype='f'),np.ascontiguousarray(faces,dtype='uint32'))
        p=xatlas.PackOptions()
        p.resolution=512 if 'reference' in data else 1024;p.padding=2;p.bruteForce=False
        atlas.generate(pack_options=p)
        remap,ff,q=atlas[0]
        assert np.array_equal(remap[ff],faces)
        q=.003+q*.994
        q[:,1]=.034+q[:,1]*.963
        if illustrated:q[:,0]=.764+q[:,0]*.232
        uv[painted]=q[ff]
    # Small end caps sometimes collapse into one texel in xatlas. Give them
    # a separate triangle in the unprinted margin so every face is editable.
    a,b=(uv[:,1]-uv[:,0]).astype('d'),(uv[:,2]-uv[:,0]).astype('d')
    flat=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])<1.e-10
    if flat.any():
        i=np.arange(flat.sum())
        cols=max(32,(len(i)+4)//5)
        dx=(.224 if illustrated else .96)/cols
        lower=np.c_[(.769 if illustrated else .02)+(i%cols)*dx,.003+(i//cols)*.006]
        uv[flat]=lower[:,None,:]+np.array([[0,0],[.84*dx,0],[.48*dx,.0049]])
    return uv,target

def project_paint(k,obj,uv,size=512):
    """Bake donor paint onto the fitted geometry with a gutter around all charts."""
    triangles=obj['reference'][obj['f']]
    guide=raw(k)
    # Rasterize in UV space in batches. Grouping boxes by size avoids a large
    # temporary array for the few long triangles on the brim or the headband.
    xy=uv.astype('d')*size-.5
    lo=np.maximum(np.floor(xy.min(1)).astype(int),0)
    hi=np.minimum(np.ceil(xy.max(1)).astype(int),size-1)
    span=hi-lo+1
    buffer=np.zeros((size,size,3),'f')
    covered=np.zeros((size,size),bool)
    scale=2**np.ceil(np.log2(np.maximum(1,span.max(axis=1)))).astype(int)
    for width in np.unique(scale):
        yy,xx=np.mgrid[:width,:width]
        hits=np.flatnonzero(scale==width)
        step=max(1,262144//(width*width))
        for start in range(0,len(hits),step):
            index=hits[start:start+step]
            q=lo[index,None,:]+np.column_stack((xx.ravel(),yy.ravel()))
            o,a,b=xy[index].transpose(1,0,2)
            v=q-o[:,None,:]
            basis=np.stack((a-o,b-o),axis=1)
            w=v@np.linalg.inv(basis)
            good=(w.min(2)>=-1e-6)&(w.sum(2)<=1.000001)
            ii,jj=np.where(good)
            x,y=q[ii,jj].T
            weights=w[ii,jj]
            weights=np.column_stack((1-weights.sum(1),weights))
            buffer[y,x]=np.einsum('ij,ijk->ik',weights,triangles[index[ii]])
            covered[y,x]=True
    tree=cKDTree(guide['v'])
    ix=tree.query(buffer[covered],7,workers=4)[1]
    colors=np.median(guide['c'][ix],axis=1)
    # The source scans contain small unpainted pinholes. Keep dark teal, hot pink
    # and horn tips distinct while suppressing isolated colour speckling.
    if k=='helmet-horn':
        x,y,z=buffer[covered].T
        horn=(abs(x)>.222)&(z>.03)&(colors[:,1]>109)
        colors[horn]=[255,237,193]
        back=(y>.122)&(abs(x)<.239)&(z>-.27)
        colors[back,0]=np.minimum(26,colors[back,0])
        colors[back,2]=np.maximum(colors[back,2],64)
    paint=np.zeros_like(buffer,dtype='uint8')
    paint[covered]=np.minimum(255,colors*1.06)
    fill=distance_transform_edt(~covered,return_distances=False,return_indices=True)
    return Image.fromarray(paint[fill[0],fill[1]][::-1].copy())

def chart(k):
    obj=dict(np.load(out/(k+'.npz')))
    tex=Image.open(out/(k+'.png'))
    uv,t=pack(obj,tex)
    if 'reference' in obj:t=project_paint(k,obj,uv)
    t.save(out/(k+'_charts.png'),compress_level=1)
    np.save(out/(k+'_charts.npy'),uv)
    print(k,len(uv),flush=True)
if __name__=='__main__':
    from catalog import tops,hair,props
    for k in sys.argv[1:] or players+tops+hair+props:chart(k)

