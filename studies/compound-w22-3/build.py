"""Build an interpretive Compound meeting facility. No source performance is implied."""
import bpy, math, random
import numpy as np
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
def material(name,c,rough=.5,metal=0,emission=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1)
 p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if emission:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emission
 return m
concrete=material('Cast concrete',(.28,.29,.28),.76)
floor=material('Polished concrete',(.23,.24,.22),.34)
trim=material('Anodized metal',(.13,.18,.20),.29,.72)
glass=material('Smoked glazing',(.055,.17,.21),.18,.55)
wood=material('Warm composite',(.32,.20,.10),.38)
gold=material('Warm luminaires',(.90,.55,.20),.4,0,2)
cyan=material('Cool luminaires',(.025,.58,.70),.4,0,2)
dark=material('Graphite',(.045,.058,.065),.48)
# Packed, tileable mineral texture remains available in the exported GLB.
rng=np.random.default_rng(223);n=256
y,x=np.mgrid[0:n,0:n]/n
noise=np.zeros((n,n))
for k in range(30):
 a,b=rng.integers(-12,13,size=2)
 if a==0 and b==0:continue
 noise+=np.sin(math.tau*(a*x+b*y)+rng.uniform(0,math.tau))/(12+math.hypot(a,b)*4)
noise+=rng.normal(0,.014,(n,n))
rgba=np.ones((n,n,4),dtype=np.float32)
for i,c in enumerate([.47,.48,.46]):rgba[:,:,i]=np.clip(c+noise*.42,.25,.65)
im=bpy.data.images.new('Mineral aggregate',width=n,height=n)
im.pixels.foreach_set(rgba.ravel());im.pack()
for m in [concrete,floor]:
 nodes=m.node_tree.nodes;tex=nodes.new('ShaderNodeTexImage');tex.image=im
 m.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
def box(name,loc,dim,mat,bev=.025):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat)
 if bev:
  mod=o.modifiers.new('Chamfer','BEVEL');mod.width=bev;mod.segments=2
  bpy.ops.object.modifier_apply(modifier=mod.name)
 return o
def cyl(name,loc,r,depth,mat):
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=depth,location=loc)
 o=bpy.context.object;o.name=name;o.data.materials.append(mat);return o
o=cyl('Cutaway plinth',(0,0,-.48),1,.88,dark);o.scale=(7,5.9,1)
o=cyl('Facility deck',(0,0,-.06),1,.18,floor);o.scale=(7,5.9,1)
for a,b,m in [(0,math.pi,cyan),(math.pi,math.tau,gold)]:
 v=[];f=[]
 for j in range(129):
  t=a+(b-a)*j/128
  for z in [-.22,-.16]:v.append((7.01*math.cos(t),5.91*math.sin(t),z))
 for j in range(128):f.append((2*j,2*j+2,2*j+3,2*j+1))
 me=bpy.data.meshes.new('Rim');me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new('Rim',me);s.collection.objects.link(o);me.materials.append(m)
# Rear meeting hall, glazed facade, side ribs and recessed lights.
box('Rear wall',(0,3.2,1.75),(8,.28,3.5),concrete)
box('Roof slab',(0,2.1,3.52),(8.35,2.5,.22),concrete)
for x in np.linspace(-3.7,3.7,9):
 box('Glazed bay',(x,3.01,1.95),(.78,.07,2.45),glass)
 box('Vertical fin',(x-.43,2.90,1.94),(.085,.25,2.65),trim)
 for z in [.74,2.1,3.18]:box('Mullion',(x,2.93,z),(.82,.08,.045),trim,.01)
 box('Ceiling light',(x,2.1,3.38),(.60,.13,.035),gold,.01)
for x in [-3.95,3.95]:
 box('Side return',(x,2.1,1.73),(.20,2.35,3.46),concrete)
 for y in np.linspace(.95,3.15,7):box('Side rib',(x,y,1.7),(.29,.055,3.3),trim)
# Entry threshold and floor inlays lead from the foreground to the meeting area.
for x in [-2.8,2.8]:
 box('Guidance inlay',(x,-.65,.045),(.035,6.7,.015),cyan,.005)
for j in range(-10,10):
 y=j*.44
 span=7*math.sqrt(max(0,1-(y/5.9)**2))*.96
 box('Deck joint',(0,y,.037),(span*2,.012,.006),trim,0)
for x in np.arange(-5.5,5.6,.55):
 span=5.9*math.sqrt(max(0,1-(x/7)**2))*.96
 box('Deck joint',(x,0,.037),(.012,span*2,.006),trim,0)
# Conference table with beveled rim, inset surface, chairs and supports.
box('Meeting table rim',(0,.1,.80),(3.7,1.4,.16),trim,.12)
box('Table surface',(0,.1,.89),(3.48,1.23,.045),wood,.10)
for x in [-1.25,1.25]:box('Table pedestal',(x,.1,.42),(.20,.67,.78),dark,.05)
for x in [-1.35,-.45,.45,1.35]:
 for side in [-1,1]:
  y=.1+side*1.04
  box('Chair seat',(x,y,.46),(.57,.55,.12),dark,.07)
  box('Chair back',(x,y+side*.23,.77),(.57,.12,.62),dark,.06)
  for dx in [-.20,.20]:box('Chair support',(x+dx,y,.23),(.045,.36,.44),trim,.01)
# Raised entry threshold and low gallery rails.
box('Threshold',(0,-3.8,.08),(4.3,.48,.12),concrete)
for x in [-4.7,4.7]:
 for y in np.linspace(-2.5,1.5,7):box('Gallery post',(x,y,.56),(.05,.05,1.05),trim,.01)
 box('Gallery rail',(x,-.5,1.08),(.055,4.1,.055),trim,.015)
def area(loc,c,p,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.color=c;o.data.energy=p;o.data.size=size
 o.rotation_euler=(-o.location+Vector((0,0,1))).to_track_quat('-Z','Y').to_euler()
area((4,-5,9),(1,.73,.42),2300,5);area((-6,1,7),(.23,.69,1),1800,4)
bpy.ops.object.camera_add(location=((8,-12,9) if out.name.endswith('3') else (4,-8,6)));cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,1))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=18;s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True
s.render.resolution_x=1200;s.render.resolution_y=800;s.render.resolution_percentage=100
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.006,1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'compound.blend'))
s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
