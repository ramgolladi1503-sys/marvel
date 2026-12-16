"""Build an editable Manhattan-inspired geometric study for w6-8.

The source model is retained in a hidden reference collection. The new skyline
is interpretive and does not depict the portal or the event's people.
"""
import bpy, hashlib, json, math, random, sys
from pathlib import Path
from mathutils import Vector
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
cfg=json.loads((HERE/'config.json').read_text())
src=ROOT/cfg['sourceAsset']
if hashlib.sha256(src.read_bytes()).hexdigest()!=cfg['sourceSha256']:
    raise RuntimeError('Source GLB hash mismatch')
out=HERE
(out/'textures').mkdir(parents=True,exist_ok=True)
rng=random.Random(cfg['seed'])
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
def collection(name):
    c=bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c
ref=collection('SOURCE_REFERENCE')
bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[ref.name]
bpy.ops.import_scene.gltf(filepath=str(src))
ref.hide_render=True
ref.hide_viewport=True
geo=collection('MANHATTAN_STUDY')
def rgba(rgb):
    def lin(v):
        v/=255
        return v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4
    return tuple(lin(v) for v in rgb)+(1,)
def mat(name,rgb,metal=0,rough=.5,emit=0,image=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=rgba(rgb)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=rgba(rgb)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    if emit:
        p.inputs['Emission Color'].default_value=rgba(rgb)
        p.inputs['Emission Strength'].default_value=emit
    if image:
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=image
        m.node_tree.links.new(t.outputs['Color'],p.inputs['Base Color'])
    return m
def surface(name,lo,hi):
    n=512
    gen=np.random.default_rng(cfg['seed'])
    y,x=np.mgrid[0:n,0:n].astype(np.float32)*math.tau/n
    a=np.zeros((n,n),dtype=np.float32)
    for k in (1,2,4,8,16,32,64,128):
        for _ in range(5):
            u,v=gen.integers(-k,k+1,2)
            a+=np.sin(u*x+v*y+gen.uniform(0,math.tau)) / (k**.65*10)
    a=np.clip(a*.48+.5,0,1)
    pixels=np.ones((n,n,4),dtype=np.float32)
    pixels[:,:,:3]=(np.array(lo)[None,None,:]*(1-a[:,:,None])+np.array(hi)[None,None,:]*a[:,:,None])/255
    im=bpy.data.images.new(name,width=n,height=n,alpha=False)
    im.pixels.foreach_set(pixels.ravel())
    im.filepath_raw=str(out/'textures'/(name+'.png'));im.file_format='PNG';im.save();im.pack()
    return im
stone=mat('Limestone', (147,133,111),.08,.67,image=surface('limestone',(87,77,67),(200,181,150)))
road=mat('Asphalt',(48,53,56),.08,.78,image=surface('asphalt',(26,32,37),(73,76,75)))
brick=mat('Masonry',(116,77,58),.05,.72,image=surface('brick',(66,43,35),(154,103,73)))
glass=mat('Blue glass',(40,87,105),.72,.21)
shade=mat('Recessed glass',(27,44,53),.55,.28)
steel=mat('Brushed steel',(139,152,156),.8,.27)
gold=mat('Warm metal',(184,135,67),.74,.25)
warm=mat('Occupied windows',(244,177,89),.15,.34,1.2)
cyan=mat('Rim light',(46,198,209),.3,.24,1.4)
class Batch:
    def __init__(self,m):self.m=m;self.v=[];self.f=[]
    def add(self,v,f):
        n=len(self.v);self.v.extend(v);self.f.extend(tuple(n+i for i in p) for p in f)
    def box(self,c,s):
        x,y,z=c;a,b,d=(i/2 for i in s)
        self.add([(x+i*a,y+j*b,z+k*d) for k in (-1,1) for j in (-1,1) for i in (-1,1)],
                 [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
    def tube(self,points,r,sides=8):
        pts=[Vector(p) for p in points];v=[];f=[]
        for i,p in enumerate(pts):
            t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            u=t.cross(Vector((0,0,1)) if abs(t.z)<.9 else Vector((0,1,0))).normalized()
            w=t.cross(u).normalized()
            for j in range(sides):
                a=math.tau*j/sides;v.append(tuple(p+r*(math.cos(a)*u+math.sin(a)*w)))
        for i in range(len(pts)-1):
            for j in range(sides):
                a=i*sides+j;b=i*sides+(j+1)%sides;f.append((a,b,b+sides,a+sides))
        self.add(v,f)
    def finish(self):
        if not self.f:return
        mesh=bpy.data.meshes.new(self.m.name);mesh.from_pydata(self.v,[],self.f);mesh.update()
        obj=bpy.data.objects.new(self.m.name,mesh);geo.objects.link(obj);mesh.materials.append(self.m)
        uv=mesh.uv_layers.new(name='SurfaceUV')
        for p in mesh.polygons:
            axis=max(range(3),key=lambda i:abs(p.normal[i]))
            a,b=((1,2),(0,2),(0,1))[axis]
            for li in p.loop_indices:
                co=mesh.vertices[mesh.loops[li].vertex_index].co
                uv.data[li].uv=(co[a]*.33,co[b]*.33)
        return obj
B={m.name:Batch(m) for m in (stone,road,brick,glass,shade,steel,gold,warm,cyan)}
def box(m,c,s):B[m.name].box(c,s)
def tube(m,p,r):B[m.name].tube(p,r)
# Rounded rectangular island with layered cutaway.
N=160;v=[];f=[]
def perimeter(t,scale=1):
    co,si=math.cos(t),math.sin(t)
    return (10*scale*math.copysign(abs(co)**.38,co),12*scale*math.copysign(abs(si)**.38,si))
for layer,(r,z) in enumerate([(1,0),(1,-.25),(.98,-.55),(.94,-1.05),(.77,-1.6),(.3,-1.9)]):
    for i in range(N):
        t=math.tau*i/N;x,y=perimeter(t,r)
        d=0 if layer<2 else .06*math.sin(23*t+layer)
        v.append((x+d,y+d,z+(0 if layer<2 else .09*math.sin(17*t))))
for k in range(5):
    for i in range(N):
        a=k*N+i;b=k*N+(i+1)%N;f.extend([(a,b,b+N),(a,b+N,a+N)])
B[brick.name].add(v,f)
for m,z,r in [(cyan,-.08,.045),(gold,-.32,.04)]:
    tube(m,[(*perimeter(math.tau*i/N),z) for i in range(N+1)],r)
B[road.name].add([(*perimeter(math.tau*i/N,.985),.018) for i in range(N)],[tuple(range(N))])
# Distinct blocks use stepped masonry, recessed glazing, projecting cornices,
# rooftop equipment and varied water towers. No signage is generated.
for ix in range(-3,4):
    for iy in range(-4,5):
        x=ix*2.35;y=iy*2.25
        if y < -6.5:continue
        if abs(x)<2 and abs(y)<3:continue
        box(stone,(x,y,.105),(2.03,1.94,.16))
        box(shade,(x,y,.19),(1.89,1.80,.035))
        w=rng.uniform(1.25,1.78);d=rng.uniform(1.28,1.74)
        h=rng.uniform(1.45,4.25)+(0.6 if y>3 else 0)
        wall=rng.choice([stone,brick,brick])
        tiers=[(w,d,h*.72),(w*.82,d*.83,h*.28)]
        z=.21
        for tier,(tw,td,th) in enumerate(tiers):
            box(wall,(x,y,z+th/2),(tw,td,th))
            box(stone,(x,y,z+th-.025),(tw+.15,td+.15,.11))
            floors=max(2,int(th/.29));cols=max(3,int(tw/.24));scols=max(3,int(td/.24))
            for fl in range(floors):
                zz=z+(fl+.5)*th/floors
                for col in range(cols):
                    xx=x-tw/2+tw*(col+.5)/cols
                    for sign in (-1,1):
                        yy=y+sign*(td/2+.017)
                        box(steel,(xx,yy,zz),(tw/cols*.72,.036,th/floors*.72))
                        box(warm if rng.random()<.25 else shade,(xx,yy+sign*.024,zz+.008),
                            (tw/cols*.56,.025,th/floors*.57))
                for col in range(scols):
                    yy=y-td/2+td*(col+.5)/scols
                    for sign in (-1,1):
                        xx=x+sign*(tw/2+.018)
                        box(steel,(xx,yy,zz),(.036,td/scols*.72,th/floors*.72))
                        box(warm if rng.random()<.22 else shade,(xx+sign*.024,yy,zz+.008),
                            (.025,td/scols*.56,th/floors*.57))
            z+=th
        box(road,(x,y,z+.055),(w*.82, d*.83,.08))
        box(steel,(x+.28,y,z+.16),(.28,.45,.20))
        if rng.random()<.52:
            tx=x-.25;ty=y-.08
            for dx in (-.18,.18):
                for dy in (-.18,.18):
                    tube(steel,[(tx+dx,ty+dy,z+.07),(tx+dx*.7,ty+dy*.7,z+.39)],.022)
            pts=[(tx+.23*math.cos(math.tau*i/24),ty+.23*math.sin(math.tau*i/24),z+.38) for i in range(24)]
            vv=pts+[(a,b,c+.36) for a,b,c in pts]
            B[brick.name].add(vv,[(i,(i+1)%24,(i+1)%24+24,i+24) for i in range(24)])
            B[steel.name].add(vv[24:]+[(tx,ty,z+.86)],[(i,(i+1)%24,24) for i in range(24)])
            for dz in (.43,.69):
                tube(steel,[(tx+.235*math.cos(math.tau*i/24),ty+.235*math.sin(math.tau*i/24),z+dz) for i in range(25)],.012)
# Painted street dashes and sidewalk edge details.
for ix in range(-3,4):
    for iy in range(-4,5):
        x=ix*2.35+1.175;y=iy*2.25
        if x*x/95+y*y/140<.83:
            box(stone,(x,y,.028),(.018,.32,.012))
# Signature tower with stepped, tapered curtain walls and a swept crown.
box(stone,(0,0,.25),(3.7,4.0,.4))
for z,w,d,h in [(.62,3.35,3.65,.45),(1.55,2.85,3.25,1.45),
                 (4.15,2.28,2.7,3.75),(6.8,1.84,2.30,1.55)]:
    box(glass,(0,0,z),(w,d,h))
    for sign in (-1,1):
        for i in range(13):
            xx=-w/2+w*i/12
            box(steel,(xx,sign*(d/2+.014),z),(.026,.055,h))
        for i in range(15):
            yy=-d/2+d*i/14
            box(steel,(sign*(w/2+.014),yy,z),(.055,.026,h))
        for i in range(1,max(2,int(h/.22))):
            zz=z-h/2+i*.22
            if zz>=z+h/2:break
            box(gold,(0,sign*(d/2+.035),zz),(w,.034,.021))
            box(steel,(sign*(w/2+.035),0,zz),(.034,d,.021))
    box(gold,(0,0,z+h/2),(w+.14,d+.14,.07))
# A sloped, asymmetric roof surface and individually swept structural ribs.
v=[];f=[]
for j in range(17):
    t=j/16
    for i in range(17):
        u=i/16
        v.append((-1.04+2.08*u,-1.28+2.56*t,7.55+.66*t+.28*math.sin(math.pi*u)))
for j in range(16):
    for i in range(16):
        a=j*17+i;f.append((a,a+1,a+18,a+17))
B[glass.name].add(v,f)
for j in range(0,17,2):
    tube(gold,[v[j*17+i] for i in range(17)],.025)
for sign in (-1,1):
    for y in (-.95,.95):
        tube(gold,[(sign*1.6,y,.5),(sign*1.40,y,1.8),(sign*1.14,y,4.8),(sign*.96,y,7.6)],.055)
# Interpretive suspension bridge at the foreground edge of the island.
by=-9.1
box(steel,(0,by,.40),(17.8,1.08,.22))
box(road,(0,by,.525),(17.7,.84,.04))
for x in [i*.42 for i in range(-20,21)]:
    box(stone,(x,by,.553),(.20,.025,.012))
for x in (-4.5,4.5):
    for y in (by-.51,by+.51):
        box(stone,(x,y,1.95),(.25,.25,3.5))
        box(gold,(x,y,3.73),(.34,.34,.14))
    box(stone,(x,by,3.48),(.25,1.28,.18))
    box(stone,(x,by,2.6),(.19,1.12,.12))
for y in (by-.54,by+.54):
    points=[]
    for i in range(81):
        x=-8.8+17.6*i/80
        if x < -4.5:z=.72+3.05*((x+8.8)/4.3)**2
        elif x > 4.5:z=.72+3.05*((8.8-x)/4.3)**2
        else:z=1.35+2.42*(x/4.5)**2
        points.append((x,y,z))
    tube(gold,points,.028)
    for x,_,z in points[::3]:
        tube(steel,[(x,y,.56),(x,y,z)],.012)
    tube(steel,[(-8.8,y,.72),(8.8,y,.72)],.018)
for b in B.values():b.finish()
# Camera rail in the editable scene.
def aim(obj,point):obj.rotation_euler=(Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add()
cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=28
rail=[(1,(21,-31,18),(0,0,2.8)),(48,(16,-27,15),(0,0,3.5)),(96,(12,-23,13),(0,0,4.0))]
for frame,position,target in rail:
    cam.location=position;aim(cam,target)
    cam.keyframe_insert(data_path='location',frame=frame)
    cam.keyframe_insert(data_path='rotation_euler',frame=frame)
def area(name,loc,color,power,size,target):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object
    o.name=name;o.data.energy=power;o.data.color=color;o.data.shape='DISK';o.data.size=size;aim(o,target)
area('Golden key',(8,-10,17),(1,.68,.35),12000,9,(0,0,0))
area('Cyan rim',(-10,4,12),(.20,.78,1),9000,8,(0,0,1))
area('Soft fill',(0,-4,16),(.64,.77,1),4500,10,(0,0,0))
world=bpy.data.worlds.new('Dark studio') if not bpy.data.worlds else bpy.data.worlds[0]
scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=rgba((5,8,17))
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.4
scene.render.engine='CYCLES';scene.cycles.samples=cfg['samples'];scene.cycles.use_denoising=True
scene.render.threads_mode='FIXED';scene.render.threads=cfg['threads']
scene.render.resolution_x,scene.render.resolution_y=cfg['resolution']
scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.frame_end=96;scene.frame_set(48)
(out/'blender-camera-rail.json').write_text(json.dumps({'sourceEvent':cfg['sourceEvent'],'frames':[{'frame':f,'position':p,'target':t} for f,p,t in rail],'projection':'orthographic','scale':28},indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'newyork.blend'))
sys.path.insert(0,str(HERE))
from export_baked import export_geometry
export_geometry(geo,out/'webgl.glb')
for frame in (48,):
    scene.frame_set(frame);scene.render.filepath=str(out/'preview.png')
    bpy.ops.render.render(write_still=True)
