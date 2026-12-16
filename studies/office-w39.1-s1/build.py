"""Private period office interpretation for the R15 observation w39.1-s1."""
import bpy, math, random
from pathlib import Path
from mathutils import Vector
import numpy as np

out=Path(__file__).resolve().parent
(out/'textures').mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
rng=random.Random(3901)
def material(name,color,metal=0,rough=.55,texture=False):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    if texture:
        n=512;y,x=np.mgrid[0:n,0:n].astype(np.float32)*math.tau/n
        gen=np.random.default_rng(3901)
        grain=np.sin(23*y+2*np.sin(x*3)+.8*np.sin(x*9))*.12
        grain+=np.sin(71*y+4*np.sin(x*2))*.07
        grain+=gen.normal(0,.022,(n,n))
        pixels=np.ones((n,n,4),np.float32)
        pixels[:,:,:3]=np.clip(np.array(color)[None,None,:]*(1+grain[:,:,None]),0,1)
        im=bpy.data.images.new(name,width=n,height=n,alpha=False)
        im.pixels.foreach_set(pixels.ravel())
        im.filepath_raw=str(out/'textures'/(name+'.png'));im.file_format='PNG';im.save();im.pack()
        node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=im
        m.node_tree.links.new(node.outputs['Color'],p.inputs['Base Color'])
    return m
wood=material('Walnut',(.23,.095,.035),.08,.46,True)
floor=material('Linoleum',(.18,.25,.19),.05,.66,True)
plaster=material('Warm plaster',(.63,.48,.29))
brass=material('Brass',(.61,.35,.11),.72,.28)
dark=material('Machine enamel',(.025,.039,.042),.35,.32)
paper=material('Paper',(.84,.74,.53))
cloth=material('Jacket teal',(.025,.19,.15),.03,.71,True)
blue=material('Jacket blue',(.09,.15,.22),.03,.73,True)
skin=material('Warm skin',(.48,.25,.13))
red=material('Red synthetic complexion',(.45,.075,.055),.15,.48)
hair=material('Hair',(.035,.026,.02))
glass=material('Window blue',(.10,.27,.32),.4,.22)
ink=material('Ink',(.052,.062,.061))
lightmat=material('Lamp shade',(.74,.46,.16),.15,.4)
mats=[wood,floor,plaster,brass,dark,paper,cloth,blue,skin,red,hair,glass,ink,lightmat]

class Batch:
    def __init__(self,mat,kind):self.mat=mat;self.kind=kind;self.v=[];self.f=[]
    def add(self,vs,fs):
        off=len(self.v);self.v.extend(vs);self.f.extend(tuple(off+i for i in f) for f in fs)
    def box(self,c,s):
        x,y,z=c;a,b,d=(v/2 for v in s)
        self.add([(x+i*a,y+j*b,z+k*d) for k in (-1,1) for j in (-1,1) for i in (-1,1)],
                 [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
    def sphere(self,c,s):
        x,y,z=c;u,v,w=s;n=16;rows=10
        vs=[(x+u*math.sin(math.pi*j/rows)*math.cos(math.tau*i/n),
             y+v*math.sin(math.pi*j/rows)*math.sin(math.tau*i/n),
             z+w*math.cos(math.pi*j/rows)) for j in range(rows+1) for i in range(n)]
        fs=[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(rows) for i in range(n)]
        self.add(vs,fs)
    def tube(self,pts,r):
        vs=[];n=8
        for i,p in enumerate(pts):
            t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized()
            u=t.cross(Vector((0,0,1)) if abs(t.z)<.9 else Vector((0,1,0))).normalized()
            v=t.cross(u)
            for j in range(n):
                a=math.tau*j/n;vs.append(Vector(p)+r*(u*math.cos(a)+v*math.sin(a)))
        self.add(vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)
                     for i in range(len(pts)-1) for j in range(n)])
batches={(m.name,k):Batch(m,k) for m in mats for k in ('box','round')}
def box(m,c,s):batches[m.name,'box'].box(c,s)
def ball(m,c,s):batches[m.name,'round'].sphere(c,s)
def tube(m,pts,r):batches[m.name,'round'].tube(pts,r)
def ring(m,c,r,axis='y',width=.018):
    x,y,z=c
    pts=[]
    for i in range(49):
        a=math.tau*i/48;u=r*math.cos(a);v=r*math.sin(a)
        pts.append((x+u,y,z+v) if axis=='y' else (x+u,y+v,z))
    tube(m,pts,width)

# Cutaway office with layered moulding, period windows and flooring.
box(dark,(0,0,-.22),(10.4,7.4,.40))
box(brass,(0,0,-.13),(10.45,7.45,.035))
box(floor,(0,0,.015),(10.2,7.2,.07))
for i in range(21):
    x=-5+i*.5
    box(wood,(x,0,.054),(.012,7.15,.008))
for j in range(15):
    box(wood,(0,-3.5+j*.5,.055),(10.1,.012,.008))
box(plaster,(0,3.58,1.75),(10.3,.16,3.5))
box(plaster,(-5.08,0,1.75),(.16,7.2,3.5))
for z in (.15,1.05,3.38):
    box(wood,(0,3.46,z),(10.1,.12,.12))
    box(wood,(-4.97,0,z),(.12,7.1,.12))
for i in range(25):
    x=-4.8+i*.4
    box(wood,(x,3.46,.58),(.035,.07,.80))
for x in (-3.5,-1.15,1.2,3.55):
    box(wood,(x,3.43,2.23),(2.12,.15,1.93))
    box(glass,(x,3.33,2.23),(1.91,.06,1.72))
    for dx in (-.94,0,.94):
        box(plaster,(x+dx,3.28,2.23),(.055,.07,1.75))
    for z in (1.38,2.18,3.08):box(plaster,(x,3.28,z),(1.94,.07,.05))
    box(wood,(x,3.20,1.30),(2.22,.46,.12))
    for k in range(6):
        box(plaster,(x-.94+k*.065,3.15,2.24),(.075,.10,1.78))
# Wall clock, independently modeled dial, hands and hour marks.
ring(brass,(-4.95,-.4,2.38),.42,'y') if False else None
ball(brass,(-4.88,.65,2.38),(.09,.44,.44))
ball(paper,(-4.78,.65,2.38),(.035,.37,.37))
for i in range(12):
    a=math.tau*i/12
    tube(ink,[(-4.736,.65+r*math.sin(a),2.38+r*math.cos(a)) for r in (.27,.32)],.012)
tube(ink,[(-4.73,.65,2.38),(-4.73,.49,2.52)],.019)
tube(ink,[(-4.73,.65,2.38),(-4.73,.86,2.43)],.014)

def desk(x,y,main=False):
    box(wood,(x,y,.81),(1.9,.95,.14))
    box(brass,(x,y,.75),(1.91,.96,.025))
    for dx in (-.78,.78):
        box(wood,(x+dx,y,.42),(.27,.78,.70))
        for z in (.33,.59):
            box(brass,(x+dx,y-.40,z),(.16,.04,.034))
    # Period typewriter with individually modeled keys and paper carriage.
    box(dark,(x,y,.94),(.72,.52,.17))
    box(dark,(x,y+.13,1.04),(.65,.26,.20))
    tube(brass,[(x-.4,y+.21,1.13),(x+.4,y+.21,1.13)],.035)
    box(paper,(x,y+.22,1.26),(.46,.025,.36))
    for row in range(3):
        for col in range(9):
            ball(paper,(x-.27+col*.067,y-.20+row*.067,1.045+row*.016),(.023,.023,.018))
    # Stacks at different stages of completion.
    for j in range(12 if main else 3):
        box(paper,(x+.57,y+.12,.89+j*.027),(.31,.41,.023))
    for j in range(2):
        box(paper,(x-.59,y+.11,.89+j*.022),(.29,.40,.018))
    for j in range(4):
        box(ink,(x-.59,y-.01+j*.056,.925),(.19,.008,.004))

def worker(x,y,main=False):
    # Seated stylized figures, with distinct material and layered clothing.
    box(wood,(x,y-.91,.48),(.53,.48,.10))
    box(cloth if main else blue,(x,y-1.13,.81),(.55,.10,.58))
    for dx in (-.20,.20):
        for dy in (-.17,.17):
            tube(brass,[(x+dx,y-.91+dy,.08),(x+dx,y-.91+dy,.45)],.025)
    coat=cloth if main else blue
    face=red if main else skin
    ball(coat,(x,y-.80,.91),(.25,.18,.35))
    ball(face,(x,y-.78,1.22),(.10,.10,.13))
    ball(face,(x,y-.77,1.43),(.16,.15,.20))
    if main:
        for dx in (-.060,.060):
            ball(ink,(x+dx,y-.626,1.44),(.024,.018,.019))
        ball(red,(x,y-.603,1.40),(.035,.040,.048))
        tube(ink,[(x-.045,y-.626,1.34),(x+.045,y-.626,1.34)],.009)
        ball(brass,(x,y-.623,1.51),(.034,.016,.053))
        box(brass,(x,y-.635,1.03),(.09,.02,.23))
    else:ball(hair,(x,y-.79,1.55),(.16,.15,.10))
    for side in (-1,1):
        # Arms bend toward the desk. The pose is fixed for inspection.
        tube(coat,[(x+side*.21,y-.79,1.10),(x+side*.27,y-.50,.96),(x+side*.18,y-.28,1.02)],.083)
        ball(face,(x+side*.18,y-.24,1.04),(.065,.10,.045))
        tube(dark,[(x+side*.12,y-.75,.65),(x+side*.12,y-.43,.59),(x+side*.12,y-.43,.13)],.093)
        ball(dark,(x+side*.12,y-.34,.12),(.10,.20,.06))
for x,y,main in [(1,-.1,True),(-2.5,1.0,False),(3.45,2.0,False),(-2.6,-1.65,False)]:
    starts={k:len(b.v) for k,b in batches.items()}
    desk(x,y,main);worker(x,y,main)
    if main:
        # The central workstation faces the room for a readable approach.
        for k,b in batches.items():
            for i in range(starts[k],len(b.v)):
                vx,vy,vz=b.v[i];b.v[i]=(2*x-vx,2*y-vy,vz)

# Surface fixtures and desk lamps.
for x,y in [(-4.0,2.2),(.0,2.2),(2.0,.1)]:
    ball(brass,(x,y,.12),(.26,.26,.07))
    tube(brass,[(x,y,.13),(x,y,1.65)],.033)
    ball(lightmat,(x,y,1.69),(.30,.30,.13))
for batch in batches.values():
    if not batch.f:continue
    mesh=bpy.data.meshes.new(batch.mat.name+' '+batch.kind)
    mesh.from_pydata(batch.v,[],batch.f);mesh.update()
    obj=bpy.data.objects.new(mesh.name,mesh);scene.collection.objects.link(obj);mesh.materials.append(batch.mat)
    if batch.kind=='round':
        for f in mesh.polygons:f.use_smooth=True
    else:
        bevel=obj.modifiers.new('Small manufactured edges','BEVEL');bevel.width=.018;bevel.segments=2
        obj.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    uv=mesh.uv_layers.new(name='SurfaceUV')
    for poly in mesh.polygons:
        axis=max(range(3),key=lambda i:abs(poly.normal[i]));a,b=((1,2),(0,2),(0,1))[axis]
        for li in poly.loop_indices:
            co=mesh.vertices[mesh.loops[li].vertex_index].co
            uv.data[li].uv=(co[a]*.6,co[b]*.6)

def light(loc,color,power,size,target):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object
    o.data.energy=power;o.data.color=color;o.data.size=size
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
light((0,-5,8),(1,.77,.50),2400,7,(0,0,1))
light((-4,2,6),(.42,.72,1),1500,4,(0,0,1))
light((5,1,5),(1,.55,.25),700,3,(1,0,1))
bpy.ops.object.camera_add(location=(11,-15,11));cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,1.4))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=15.2;scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1280;scene.render.resolution_y=800;scene.render.resolution_percentage=100
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.006,1)
scene['source_event']='w39.1-s1';scene['status']='HOLD'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'office.blend'))
scene.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
