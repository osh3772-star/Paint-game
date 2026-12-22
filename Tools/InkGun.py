"""Rebuild the fitted InkGun using Blender 5.3 from the JellyDrift directory.

blender -b --factory-startup --python-exit-code 1 -P Tools/InkGun.py
Pass -- --preview to keep all output in QA/Blaster. Dimensions here are mm in
the Unity weapon frame: rear hand (0,-52,-170), support (0,-55,22), bore (0,65,420).
The supplied weapon_inkgun_v4.glb contained merged views and detached pieces.
The paired yellow pressure tanks, retaining collars, black nose, red valve
and ivory cuffs are rebuilt as closed machined profiles on one coherent axis.
"""
from pathlib import Path
from math import pi, sin,cos,tau
import sys
import bpy,bmesh
from mathutils import Vector
import numpy as np

root=Path(__file__).resolve().parents[1]
preview='--preview' in sys.argv
qa=root/'QA/Blaster'
qa.mkdir(parents=True,exist_ok=True)
dest=qa if preview else root/'Assets/Resources/Cast'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0

# Source colour medians sampled from the actual surface of the supplied GLB.
swatches={'yellow':[234,237,42],'black':[43,43,42],'gray':[118,118,118],
          'red':[212,34,21],'white':[252,251,250]}
sample=root/'QA/Original/InkGun.npz'
if sample.is_file():
    with np.load(sample) as data:
        if data['sha'].item()=='3f152e585e5339088c3c2ad6d639d8d60776b95f897151212733315a204ef8ad':
            c=data['col'].astype(float)
            r,g,b=c.T
            selection={'yellow':(r>200)&(g>180)&(b<100),'black':c.max(1)<53,
                       'gray':(r>73)&(r<140)&(np.ptp(c,axis=1)<15),
                       'red':(r>150)&(g<65),'white':c.min(1)>200}
            for key,mask in selection.items():
                swatches[key]=np.floor(np.median(c[mask],axis=0)+.5)
lemon=np.array(swatches['yellow'])+[18,0,-8]
coal=np.array(swatches['black'])+[-10,-9,9]
ivory=np.array(swatches['white'])+[0,-3,-13]
steel=np.array(swatches['gray'])+[-7,8,26]
cherry=np.array(swatches['red'])+[26,18,34]
paints={
    'lemon':(lemon,.54),'coal':(coal,.16),'steel':(steel,.56),'cherry':(cherry,.65),
    'white':(ivory,.4),'tangerine':([255,118,29],.64),'rim':([206,221,223],.73),
    'liner':([14,14,33],.05),'rubber':([47,45,64],.08),'screen':([44,239,207],.65),
    'tank':(lemon,.64),'jacket':(lemon,.52),'orange':([248,113,16],.68),
    'graphite':([65,68,92],.34),'stripe':(coal,.30),'leak':([236,73,18],.32)
}
names=list(paints)
def atlas():
    # Shared trim strips. Both tank shells have their own gauge, water mark
    # and high-contrast safety stripes. Margins isolate adjacent DXT blocks.
    w,h=512,64
    texture=np.ones((len(names)*h,w,4),dtype='f')
    y,x=np.indices((h,w),dtype=float)
    u=(x+.5)/w
    t=np.clip((y-4)/(h-9),0,1)
    a=(u%.5)-.25
    for i,(key,(rgb,gloss)) in enumerate(paints.items()):
        values=np.broadcast_to(np.array(rgb,dtype=float),(h,w,3)).copy()
        if key=='tank':
            values[(t<.077)|((t>.115)&(t<.14))]=coal
            values[(t>.87)&(t<.93)]=ivory
            # Black window with a mint fill gauge and white level ticks.
            shape=((np.maximum(0,abs(t-.49)-.166)/.067)**2+(a/.035)**2)
            values[shape<1]=coal
            values[(shape<.46)&(t<.565)]=[49,230,216]
            values[(abs(a)<.021)&(t>.3)&(t<.69)&(t*17%1<.21)]=ivory
            values[(abs(a)>.084)&(abs(a)<.112)&(t>.23)&(t<.78)]=ivory
            values[(abs(a)>.114)&(abs(a)<.127)&(t>.23)&(t<.74)]=cherry
        if key=='jacket':
            # Stencilled twin drops face forward on each side of the can.
            values[t<.104]=coal
            values[(t>.146)&(t<.197)]=ivory
            m=a*np.where(u<.5,1,-1)
            for j,center in enumerate([.442,.708]):
                width=.044 if j else .062
                r=np.sqrt(((t-center)/(.088 if j else .127))**2+(m/width)**2)
                tail=(m>0)&(m<1.40*width)&(abs((t-center)+m*.58)<(1.4*width-m)*1.32)
                values[(r<1)|tail]=coal
                values[(t-center-.025)**2+(m*2.1+.028)**2<.00088]=ivory
            values[(t>.87)&((u*16+t*1.2)%1<.43)]=coal
        if key=='stripe':
            values[((u*14+t*.22)%1)<.36]=lemon
        if key=='orange':
            values[(abs(a)<.027)&(t>.12)&(t<.85)]=[255,170,43]
        # Thin baked edge shadow and a soft plastic mould line.
        light=1-.12*np.exp(-t*13)-.095*np.exp((t-1)*13)
        light+=.044*np.exp(-((t-.93)*29)**2)
        texture[i*h:(i+1)*h,:,:3]=np.clip(values*light[:,:,None]/255,0,1)
    image=bpy.data.images.new('InkGun trim',width=w,height=h*len(names),alpha=False)
    image.colorspace_settings.name='sRGB'
    image.pixels.foreach_set(texture.ravel())
    image.file_format='PNG';image.filepath_raw=str(dest/'InkGun.png')
    image.save();image.pack()
    return image

image=atlas()
vs=[];fs=[];uv=[];mix=[];tint=[]
def point(xyz):
    x,y,z=xyz
    vs.append((-x*.001,-z*.001,y*.001))
    return len(vs)-1
def face(indices,coords,material,shading):
    fs.append(tuple(indices))
    row=names.index(material)
    uv.extend((u,(row+(4.5+55*v)/64)/len(names)) for u,v in coords)
    mix.extend([(0,paints[material][1])]*len(indices))
    tint.extend((c,c,c,1) for c in shading)
def along(center,axis,rings,count=16,ratio=1,shape=1):
    """Turn a sequence of (position, radius, trim, occlusion) rings on one axis."""
    normals={'z':[(1,0,0),(0,1,0),(0,0,1)],'y':[(1,0,0),(0,0,1),(0,1,0)],
             'x':[(0,0,1),(0,1,0),(1,0,0)]}
    u,v,w=map(Vector,normals[axis])
    center=Vector(center)
    loop=[]
    power=lambda x:abs(x)**shape*(1 if x>=0 else -1)
    for z,r,material,*_ in rings:
        anchor=center+w*z
        loop.append([point(anchor+u*(r*power(sin(k*tau/count)))+v*(r*ratio*power(cos(k*tau/count)))) for k in range(count)])
    for j in [0,len(loop)-1]:
        centerId=point(center+w*rings[j][0])
        for k in range(count):
            a,b=k/count,(k+1)/count
            face([loop[j][k],loop[j][(k+1)%count],centerId],[(a,.4),(b,.4),((a+b)/2,.71)],rings[j][2],[.94,.94,1])
    for j in range(1,len(loop)):
        lower=rings[j-1];upper=rings[j]
        c0=lower[3] if len(lower)>3 else 1
        c1=upper[3] if len(upper)>3 else 1
        for k in range(count):
            n=(k+1)%count;a,b=k/count,(k+1)/count
            face([loop[j-1][k],loop[j-1][n],loop[j][n],loop[j][k]],
                 [(a,0),(b,0),(b,1),(a,1)],lower[2],[c0,c0,c1,c1])

def collar(p,axis,a,b,r,paint,edge='graphite',count=16,ratio=1,shape=1):
    bevel=min((b-a)*.22,3.1,r*.14)
    along(p,axis,[(a,r-bevel,edge,.77),(a+bevel,r,paint),(b-bevel,r,edge),(b,r-bevel,edge,.95)],count,ratio,shape)

# Main pump and moulded housing.
axis=(0,65,0)
along(axis,'z',[(-250,29,'steel'),(-241,43,'graphite'),(-214,57,'coal'),
    (-201,66,'graphite'),(-115,68,'steel'),(-99,66,'coal'),(-80,65,'graphite'),
    (-23,65,'white'),(75,65,'coal'),(146,55,'steel'),(209,44,'steel')],20,.87,.57)
collar(axis,'z',-239,-227,53,'white','steel',20,.87,.65)
collar(axis,'z',-256,-243,25,'tangerine','coal')
collar(axis,'z',-263,-252,14,'coal','liner',12)
# Twin external reservoirs, service caps and contrasting compression rings.
for side in (-1,1):
    pod=(side*93,91,0)
    along(pod,'z',[(-263,24,'coal'),(-255,40,'graphite'),(-244,49,'coal'),
        (-229,55,'steel'),(-215,56,'lemon'),(-205,53,'tank'),(-38,53,'lemon'),
        (-27,53,'steel'),(-6,52,'lemon'),(13,49,'lemon'),(26,41,'lemon'),
        (36,29,'tangerine'),(44,20,'coal')],20)
    collar(pod,'z',-232,-215,59,'rim','steel',20)
    collar(pod,'z',-32,-10,59,'graphite','steel',20)
    collar(pod,'z',-21,-16,60.6,'white','rim',20)
    collar(pod,'z',-276,-254,36,'coal','graphite',16)
    collar(pod,'z',-283,-274,28,'white','steel',16)
    collar(pod,'z',-288,-279,20,'cherry','leak',16)
    collar(pod,'z',-291,-286,10,'orange','cherry',12)
    # Hexagonal latch fasteners on the side of each strap.
    for z,r in [(-221,13),(-25,11)]:
        collar((0,91,z),'x',min(side*148,side*155),max(side*148,side*155),r,'coal','graphite',8)
        collar((0,91,z),'x',min(side*153,side*158),max(side*153,side*158),r*.63,'rim','steel',6)
    # The mounts are a broad common bridge over the two vertical grip seats.
    collar((0,62,-133),'x',min(0,96*side)-1,max(0,96*side)+1,26,'graphite','coal',12,.84,.52)
# Top cartridge.
top=(0,143,0)
along(top,'z',[(-195,18,'coal'),(-181,29,'graphite'),(-162,33,'orange'),
    (-12,33,'tangerine'),(4,30,'tangerine'),(15,19,'coal')],16)
collar(top,'z',-183,-163,38,'coal','steel')
collar(top,'z',-11,5,36,'graphite','steel')
collar(top,'z',-201,-191,14,'rim','rim',12)
# Side badge, with metal bezel and inset signal button.
for side in (-1,1):
    p=(0,59,54)
    for a,b,r,m,e in [(57,71,29,'coal','graphite'),(68,76,21,'rim','steel'),(73,79,14,'cherry','leak')]:
        collar(p,'x',min(side*a,side*b),max(side*a,side*b),r,m,e)
# Ribbed pressure sleeve and flared, recessed bore.
along(axis,'z',[(72,59,'graphite'),(87,72,'lemon'),(99,74,'jacket'),
    (219,74,'lemon'),(227,71,'steel'),(255,67,'coal'),(283,62,'graphite'),
    (306,54,'coal'),(328,49,'coal'),(342,52,'steel'),(351,56,'coal'),
    (385,55,'tangerine'),(393,57,'tangerine'),(408,56,'tangerine'),(420,49,'white'),
    (420,41,'graphite'),(414,37,'coal'),(402,36,'liner'),(365,29,'liner')],24)
collar(axis,'z',75,95,76,'coal','graphite',24)
collar(axis,'z',87,93,78,'white','rim',24)
collar(axis,'z',224,252,76,'graphite','steel',24)
collar(axis,'z',231,243,78.6,'stripe','coal',24)
for z,r in [(263,69),(280,66),(297,61),(318,55)]:
    collar(axis,'z',z,z+9,r,'coal','graphite',20)
collar(axis,'z',359,373,57.9,'rim','steel',24)
# Both handles have the same 50 mm width where fingers close. The collar
# on each end projects slightly beyond the rubber grip to retain the hand.
for z,center in [(-170,-52),(22,-55)]:
    p=(0,0,z)
    along(p,'y',[(center-74,20,'coal'),(center-71,24,'cherry'),
        (center-58,28,'rubber'),(center+45,25,'coal'),
        (center+57,29,'graphite'),(center+76,34,'steel'),(center+89,34,'steel')],16,1.14,.78)
    collar(p,'y',center-78,center-62,31,'tangerine' if z<0 else 'white','graphite',16,1.1,.78)
    collar(p,'y',center+48,center+63,33,'coal','steel',16,1.09,.78)
    for k in range(4):
        yy=center-48+k*19
        collar(p,'y',yy,yy+6,28.3-k*.48,'graphite','rubber',12,1.14,.76)
# Finger guard and release.
collar((0,7,0),'z',-159,-55,17,'coal','graphite',12,.74,.64)
collar((0,0,-127),'y',-37,12,11,'cherry','leak',12,1.04,.86)
collar((0,0,-71),'y',-49,14,9,'graphite','coal',12)
collar((0,-47,0),'z',-151,-64,9,'graphite','coal',12,.86)

mesh=bpy.data.meshes.new('Pressure Pump')
mesh.from_pydata(vs,[],fs);mesh.update()
obj=bpy.data.objects.new('Part',mesh)
bpy.context.scene.collection.objects.link(obj)
obj.select_set(True);bpy.context.view_layer.objects.active=obj
for name,values in [('Project',uv),('Influence',mix)]:
    layer=mesh.uv_layers.new(name=name)
    layer.data.foreach_set('uv',np.array(values,dtype='f').ravel())
layer=mesh.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='CORNER')
layer.data.foreach_set('color',np.array(tint,dtype='f').ravel())
mesh.color_attributes.active_color=layer
bm=bmesh.new();bm.from_mesh(mesh)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
for face0 in bm.faces:face0.smooth=True
for edge in bm.edges:edge.smooth=edge.calc_face_angle(0)<.76
assert all(e.is_manifold for e in bm.edges)
assert all(f.calc_area()>1e-10 for f in bm.faces)
bm.to_mesh(mesh);bm.free();mesh.update()
mesh.calc_loop_triangles()
fields=np.array(vs)
assert np.ptp(fields[:,0])<=.32
assert abs(fields[:,1].min()+.42)<1e-5
print('FITTED',len(mesh.vertices),'vertices',len(mesh.loop_triangles),'triangles',fields.min(0),fields.max(0))
bpy.ops.export_scene.fbx(filepath=str(dest/'InkGun.fbx'),use_selection=True,axis_forward='-Z',axis_up='Y',
    apply_scale_options='FBX_SCALE_ALL',bake_space_transform=True,bake_anim=False,
    add_leaf_bones=False,colors_type='LINEAR',prioritize_active_color=True,
    mesh_smooth_type='FACE',use_mesh_modifiers=False)
mat=bpy.data.materials.new('Reservoir decals');mat.use_nodes=True
bsdf=mat.node_tree.nodes.get('Principled BSDF')
texture=mat.node_tree.nodes.new('ShaderNodeTexImage')
texture.image=image
uvNode=mat.node_tree.nodes.new('ShaderNodeUVMap');uvNode.uv_map='Project'
mat.node_tree.links.new(uvNode.outputs[0],texture.inputs[0])
mat.node_tree.links.new(texture.outputs[0],bsdf.inputs[0])
bsdf.inputs['Roughness'].default_value=.32
mesh.materials.append(mat)
bpy.ops.wm.save_as_mainfile(filepath=str(qa/'InkGun.blend'),compress=True)
