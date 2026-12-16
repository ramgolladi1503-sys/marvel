"""Interpretive Kamar-Taj courtyard approach for source event w14-3."""
import bpy, math, random
from pathlib import Path
from mathutils import Vector
import numpy as np
out=Path(__file__).resolve().parent
(out/'textures').mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
rng=random.Random(1403)
def material(name,c,metal=0,rough=.65,texture=False):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    if texture:
        n=512;g=np.random.default_rng(1403)
        y,x=np.mgrid[0:n,0:n].astype(np.float32)*math.tau/n
        z=np.zeros((n,n),np.float32)
        for k in (1,2,4,8,16,32,64):
            for _ in range(4):
                a,b=g.integers(-k,k+1,2)
                z+=np.sin(a*x+b*y+g.uniform(0,math.tau))/(k**.65*9)
        z+=g.normal(0,.025,(n,n))
        pix=np.ones((n,n,4),np.float32)
        pix[:,:,:3]=np.clip(np.array(c)[None,None,:]*(1+z[:,:,None]),0,1)
        im=bpy.data.images.new(name,width=n,height=n,alpha=False);im.pixels.foreach_set(pix.ravel())
        im.filepath_raw=str(out/'textures'/(name+'.png'));im.file_format='PNG';im.save();im.pack()
        node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=im
        m.node_tree.links.new(node.outputs['Color'],p.inputs['Base Color'])
    return m
stone=material('Courtyard sandstone',(.40,.26,.14),texture=True)
pale=material('Pale paving',(.52,.39,.23),texture=True)
wood=material('Carved timber',(.22,.075,.028),texture=True)
roof=material('Oxidized roof tile',(.055,.19,.17),.25,.5,True)
gold=material('Aged brass',(.61,.34,.09),.72,.3)
dark=material('Deep recess',(.035,.026,.018))
red=material('Red plaster',(.36,.075,.038),texture=True)
cloth=material('Travel coat',(.095,.12,.16),texture=True)
skin=material('Warm complexion',(.43,.24,.14))
hair=material('Hair',(.037,.026,.021))
mats=[stone,pale,wood,roof,gold,dark,red,cloth,skin,hair]
class Batch:
    def __init__(self,m,kind):self.m=m;self.kind=kind;self.v=[];self.f=[]
    def add(self,vs,fs):
        n=len(self.v);self.v.extend(vs);self.f.extend(tuple(n+i for i in f) for f in fs)
    def box(self,c,s):
        x,y,z=c;a,b,d=(v/2 for v in s)
        self.add([(x+i*a,y+j*b,z+k*d) for k in (-1,1) for j in (-1,1) for i in (-1,1)],
          [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
    def tube(self,pts,r,n=8):
        vs=[];fs=[]
        for i,p in enumerate(pts):
            t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)])).normalized()
            u=t.cross(Vector((0,0,1)) if abs(t.z)<.9 else Vector((0,1,0))).normalized();v=t.cross(u)
            for j in range(n):
                a=math.tau*j/n;vs.append(Vector(p)+r*(u*math.cos(a)+v*math.sin(a)))
        for i in range(len(pts)-1):
            for j in range(n):fs.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
        self.add(vs,fs)
    def ball(self,c,s):
        x,y,z=c;a,b,d=s;n=20;rows=12
        vs=[(x+a*math.sin(math.pi*j/rows)*math.cos(math.tau*i/n),
             y+b*math.sin(math.pi*j/rows)*math.sin(math.tau*i/n),z+d*math.cos(math.pi*j/rows))
            for j in range(rows+1) for i in range(n)]
        self.add(vs,[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n)
                     for j in range(rows) for i in range(n)])
B={(m.name,k):Batch(m,k) for m in mats for k in ('box','round')}
def box(m,c,s):B[m.name,'box'].box(c,s)
def tube(m,p,r):B[m.name,'round'].tube(p,r)
def ball(m,c,s):B[m.name,'round'].ball(c,s)
# Layered plinth and a paved court.
for z,w,d,h,m in [(-.55,12.4,9.5,.65,dark),(-.24,12.5,9.6,.06,gold),
                   (-.12,12.2,9.3,.19,stone),(-.01,12,9.1,.08,pale)]:
    box(m,(0,0,z),(w,d,h))
for ix in range(24):
    for iy in range(18):
        x=-5.75+ix*.5;y=-4.25+iy*.5
        box(stone if rng.random()<.19 else pale,(x,y,.045),(.488,.488,.055))
# Rear gate and two sheltered galleries.
for x in (-4.75,4.75):
    if x<0:box(red,(x,.25,1.5),(.23,8.0,3))
    else:box(stone,(x,.25,.23),(.26,8.0,.38))
    box(stone,(x,.25,.28),(.40,8.0,.40))
    for y in [-3.5,-1.8,0,1.8,3.5]:
        box(wood,(x*.93,y,1.65),(.20,.20,3.0))
        box(gold,(x*.93,y,2.83),(.27,.27,.11))
    box(wood,(x*.93,.1,3.05),(.34,8.2,.26))

box(stone,(0,3.45,.30),(9.6,1.55,.48))
for i in range(4):
    box(pale,(0,2.1+i*.22,.10+i*.095),(3.9,.26,.16))
for x in (-3.4,3.4):
    box(red,(x,3.65,1.75),(2.55,.35,3.2))
    for row in range(6):
        for col in range(4):
            xx=x-1.0+col*.66+(row%2)*.08
            box(stone,(xx,3.445,.48+row*.48),(.63,.12,.45))
for x in (-1.85,1.85):
    box(stone,(x,3.50,.60),(.68,.83,.6))
    box(wood,(x,3.50,2.12),(.40,.65,2.75))
    for z in (.90,3.10,3.37):box(gold,(x,3.48,z),(.49,.73,.10))
    # Layered bracket arms under the eaves.
    for j in range(3):
        box(wood,(x,3.45-j*.11,3.18+j*.14),(.62+j*.22,.52+j*.22,.13))
box(wood,(0,3.48,3.52),(8.8,.72,.36))
box(gold,(0,3.08,3.47),(8.75,.06,.06))
# Carved lintel medallions and lattice panels.
for i in range(19):
    x=-4.05+i*.45
    tube(gold,[(x-.13,3.095,3.51),(x,3.095,3.64),(x+.13,3.095,3.51),
               (x,3.095,3.38),(x-.13,3.095,3.51)],.018)
for x in (-3.35,3.35):
    box(dark,(x,3.31,2.16),(1.25,.08,1.14))
    for j in range(7):
        xx=x-.54+j*.18
        box(wood,(xx,3.24,2.16),(.044,.09,1.1))
    for j in range(5):box(wood,(x,3.21,1.66+j*.25),(1.2,.08,.035))
# Curved, layered roof surfaces with modeled tile ribs.
def roof_surface(cx,cy,z,width,depth):
    n=48;rows=12;vs=[];fs=[]
    for j in range(rows+1):
        t=j/rows
        for i in range(n+1):
            u=i/n;xx=(u-.5)*width;yy=(t-.5)*depth
            zz=z+.68*(1-abs(2*t-1))**1.3+.22*abs(2*u-1)**8
            vs.append((cx+xx,cy+yy,zz))
    for j in range(rows):
        for i in range(n):
            a=j*(n+1)+i;fs.append((a,a+1,a+n+2,a+n+1))
    B[roof.name,'round'].add(vs,fs)
    for i in range(33):
        u=i/32;xx=(u-.5)*width
        pts=[(cx+xx,cy+(j/rows-.5)*depth,
              z+.68*(1-abs(2*j/rows-1))**1.3+.22*abs(2*u-1)**8+.026) for j in range(rows+1)]
        tube(roof,pts,.031)
    for t in (0,1):
        tube(gold,[(cx+(i/n-.5)*width,cy+(t-.5)*depth,z+.22*abs(2*i/n-1)**8)
                   for i in range(n+1)],.045)
# Gallery roofs run along the sides of the court.
for side in (-1,1):
    cx=side*4.48;vs=[];fs=[];nx=12;ny=32
    for j in range(ny+1):
        for i in range(nx+1):
            u=i/nx;v=j/ny
            vs.append((cx+(u-.5)*1.45,.1+(v-.5)*8.35,3.22+.30*(1-abs(2*u-1))**1.3))
    for j in range(ny):
        for i in range(nx):
            a=j*(nx+1)+i;fs.append((a,a+1,a+nx+2,a+nx+1))
    B[roof.name,'round'].add(vs,fs)
    for j in range(33):
        y=.1+(j/32-.5)*8.35
        tube(roof,[(cx+(i/nx-.5)*1.45,y,3.25+.30*(1-abs(2*i/nx-1))**1.3) for i in range(nx+1)],.026)
    for u in (-.5,.5):
        tube(gold,[(cx+u*1.45,-4.075,3.22),(cx+u*1.45,4.275,3.22)],.027)
roof_surface(0,3.45,3.77,10.1,2.25)
roof_surface(0,3.45,4.51,7.3,1.50)
# Simple original traveler on the central approach, fixed pose.
ball(cloth,(0,-1.35,1.06),(.27,.20,.43))
ball(skin,(0,-1.31,1.62),(.16,.15,.20))
ball(hair,(0,-1.33,1.74),(.17,.16,.10))
for side in (-1,1):
    tube(cloth,[(side*.21,-1.35,1.32),(side*.31,-1.39,1.04),(side*.28,-1.21,.89)],.085)
    ball(skin,(side*.28,-1.19,.88),(.07,.085,.09))
    tube(cloth,[(side*.12,-1.35,.75),(side*.13,-1.35+side*.12,.40),
                (side*.13,-1.35+side*.18,.12)],.105)
    ball(dark,(side*.13,-1.30+side*.18,.12),(.11,.20,.075))
for x in (-4.15,-2.55,2.55,4.15):
    tube(gold,[(x,2.79,3.45),(x,2.79,3.10)],.024)
    ball(gold,(x,2.79,3.00),(.12,.12,.16))
for b in B.values():
    if not b.f:continue
    mesh=bpy.data.meshes.new(b.m.name+' '+b.kind);mesh.from_pydata(b.v,[],b.f);mesh.update()
    obj=bpy.data.objects.new(mesh.name,mesh);scene.collection.objects.link(obj);mesh.materials.append(b.m)
    if b.kind=='round':
        for f in mesh.polygons:f.use_smooth=True
    else:
        mod=obj.modifiers.new('Carved edges','BEVEL');mod.width=.018;mod.segments=2
        obj.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    uv=mesh.uv_layers.new(name='SurfaceUV')
    for poly in mesh.polygons:
        axis=max(range(3),key=lambda i:abs(poly.normal[i]));a,c=((1,2),(0,2),(0,1))[axis]
        for li in poly.loop_indices:
            v=mesh.vertices[mesh.loops[li].vertex_index].co;uv.data[li].uv=(v[a]*.5,v[c]*.5)
def light(loc,col,power,size,target):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object
    o.data.energy=power;o.data.color=col;o.data.size=size
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
light((0,-5,9),(1,.74,.45),3300,7,(0,0,1))
light((-6,1,6),(.30,.72,1),1800,4,(0,0,1))
light((4,5,7),(1,.56,.20),1500,4,(0,1,2))
bpy.ops.object.camera_add(location=(11,-16,12));cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,1.8))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=21;scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1280;scene.render.resolution_y=800;scene.render.resolution_percentage=100
scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.006,1)
scene['source_event']='w14-3';scene['status']='HOLD'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out/'courtyard.blend'))
scene.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
