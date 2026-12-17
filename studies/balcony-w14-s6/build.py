"""Interpretive hospital balcony, modeled in metres. Run with Blender."""
import bpy, math
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
def material(name, color, rough=.5, metal=0, emission=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*color,1)
 p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if emission:
  p.inputs['Emission Color'].default_value=(*color,1)
  p.inputs['Emission Strength'].default_value=emission
 return m
stone=material('Pale limestone',(.44,.39,.31))
tile=material('Warm terrazzo',(.32,.29,.23),.32)
steel=material('Brushed bronze',(.26,.19,.10),.27,.7)
blue=material('Blue-grey enamel',(.09,.19,.23),.32,.3)
glass=material('Opaque blue glazing',(.075,.18,.22),.17,.55)
light=material('Warm light',(.95,.58,.22),.3,0,2.2)
leaf=material('Planter foliage',(.10,.23,.10))
dark=material('Basalt',(.052,.07,.085))
def box(name,loc,dim,mat,bevel=.025):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
 o=bpy.context.object;o.name=name;o.scale=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(mat)
 if bevel:
  mod=o.modifiers.new('Edge highlights','BEVEL');mod.width=bevel;mod.segments=2
  bpy.ops.object.modifier_apply(modifier=mod.name)
 return o
def oval(name,loc,scale,mat):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=loc)
 o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(mat)
 for p in o.data.polygons:p.use_smooth=True
 return o
# Elliptical floating geological base and luminous edge.
N=96
verts=[];faces=[]
for r,z in [(1,-.20),(1,-.48),(.96,-.8),(.85,-1.02),(.64,-1.14)]:
 for i in range(N):
  a=math.tau*i/N;verts.append((5.4*r*math.cos(a),4.1*r*math.sin(a),z))
for j in range(4):
 for i in range(N):
  a=j*N+i;b=j*N+(i+1)%N;faces.append((a,b,b+N,a+N))
mesh=bpy.data.meshes.new('Cutaway shell');mesh.from_pydata(verts,[],faces);mesh.update()
o=bpy.data.objects.new(mesh.name,mesh);s.collection.objects.link(o);mesh.materials.append(dark)
bpy.ops.mesh.primitive_cylinder_add(vertices=N,radius=1,depth=.20,location=(0,0,-.1))
o=bpy.context.object;o.name='Terrace platform';o.scale=(5.4,4.1,1);o.data.materials.append(tile)
bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.007,major_segments=N,minor_segments=8,location=(0,0,-.18))
o=bpy.context.object;o.name='Continuous edge light';o.scale=(5.4,4.1,1);o.data.materials.append(light)
# Hospital room facing an open terrace, with recessed glazing and warm ceiling.
box('Rear wall',(0,2.35,1.35),(6.8,.22,2.7),stone)
box('Canopy',(0,1.78,2.75),(7.15,1.5,.18),stone)
for x in [-2.7,-1.35,0,1.35,2.7]:
 box('Window surround',(x,2.20,1.52),(1.21,.13,1.75),steel)
 box('Window glass',(x,2.11,1.52),(1.07,.06,1.59),glass)
 box('Window mullion',(x,2.06,1.52),(.035,.04,1.60),steel,.01)
 box('Recessed ceiling light',(x,1.78,2.64),(.72,.16,.035),light)
# Side return walls and hospital room doorway.
box('East return',(3.36,1.62,1.34),(.18,1.5,2.68),stone)
box('West return',(-3.36,1.62,1.34),(.18,1.5,2.68),stone)
for x in [-3.3,-2.2,-1.1,0,1.1,2.2,3.3]:
 box('Balcony post',(x,-2.35,.55),(.055,.055,1.10),steel,.012)
for z in [.20,1.09]:
 box('Balcony rail',(0,-2.35,z),(6.65,.055,.055),steel,.012)
for x in [-2.75,-1.65,-.55,.55,1.65,2.75]:
 box('Balustrade panel',(x,-2.35,.62),(1.01,.024,.76),glass,.01)
# Waiting chairs, table and planted edges.
for x in [-1.9,-.9,1.35,2.35]:
 y=.25
 box('Seat',(x,y,.48),(.68,.65,.13),blue,.06)
 box('Back',(x,y+.28,.80),(.68,.11,.58),blue,.05)
 for dx in [-.25,.25]:
  for dy in [-.23,.23]:box('Chair leg',(x+dx,y+dy,.23),(.045,.045,.46),steel,.01)
box('Side table',(.2,.15,.57),(.72,.70,.10),stone,.04)
box('Table support',(.2,.15,.28),(.16,.16,.55),steel)
for x in [-4.1,4.1]:
 box('Planter',(x,.15,.23),(.68,1.15,.46),stone,.06)

# A distant architectural skyline stays subordinate to the balcony.
for i in range(14):
 x=-3.6+i*.55;h=.55+(.5+.5*math.sin(i*2.3))*1.1
 box('Distant facade',(x,3.0,h/2),(.43,.34,h),blue,.015)
# Fine architectural joints, metal screens and layered planting.
import random
rng=random.Random(14)
grout=material('Terrazzo joints',(.14,.13,.11))
cream=material('Porcelain trim',(.63,.56,.43),.4)
foliage=[material('Leaf tone '+str(i),c,.58) for i,c in enumerate([
 (.055,.16,.085),(.12,.26,.11),(.22,.34,.12),(.075,.22,.15)])]
cyan=material('Cyan rim',(.015,.72,.82),.28,.25,2.5)
gold=material('Gold rim',(.98,.46,.065),.28,.25,2.5)
# Thin seams terminate inside the elliptical platform.
for i in range(-10,11):
 x=i*.48
 extent=4.1*math.sqrt(max(0,1-(x/5.4)**2))*.96
 box('Terrazzo joint',(x,0,.003),(.008,extent*2,.006),grout,0)
for j in range(-8,9):
 y=j*.46
 extent=5.4*math.sqrt(max(0,1-(y/4.1)**2))*.96
 box('Terrazzo joint',(0,y,.004),(extent*2,.008,.006),grout,0)
# Layered frames and thin sun screens distinguish the hospital facade.
for x in [-2.7,-1.35,0,1.35,2.7]:
 for z in [.70,2.34]:
  box('Window sill',(x,2.00,z),(1.22,.20,.055),cream,.018)
 for dx in [-.47,-.31,.31,.47]:
  box('Facade fin',(x+dx,1.99,1.52),(.022,.13,1.55),steel,.006)
for z in [.23,.42,2.55]:
 box('Facade band',(0,2.18,z),(6.75,.16,.035),cream,.01)
for x in [-1.9,-.9,1.35,2.35]:
 for dx in [-.35,.35]:
  box('Chair arm',(x+dx,.22,.70),(.045,.57,.045),steel,.015)
  box('Chair arm support',(x+dx,.04,.59),(.035,.035,.22),steel,.008)
# Individual curved leaves, in a single mesh per planter and color.
for side in [-1,1]:
 x0=side*4.1
 for tone,leafmat in enumerate(foliage):
  vv=[];ff=[]
  for n in range(42):
   a=rng.random()*math.tau
   root=Vector((x0+rng.uniform(-.21,.21),.15+rng.uniform(-.4,.4),.47))
   direction=Vector((math.cos(a),math.sin(a),rng.uniform(.65,1.7))).normalized()
   across=Vector((-math.sin(a),math.cos(a),0))
   length=rng.uniform(.27,.62);width=rng.uniform(.035,.075)
   start=len(vv)
   for j in range(5):
    t=j/4;mid=root+direction*length*t+Vector((0,0,.12*math.sin(math.pi*t)))
    w=width*math.sin(math.pi*t)
    vv.extend([tuple(mid-across*w),tuple(mid+Vector((0,0,w*.20))),tuple(mid+across*w)])
   for j in range(4):
    k=start+j*3;ff.extend([(k,k+3,k+4,k+1),(k+1,k+4,k+5,k+2)])
  me=bpy.data.meshes.new('Curved foliage');me.from_pydata(vv,[],ff);me.update()
  ob=bpy.data.objects.new(me.name,me);s.collection.objects.link(ob);me.materials.append(leafmat)
  for face in me.polygons:face.use_smooth=True
# Two colored illuminated arcs follow the platform circumference.
for start,end,mat in [(0,math.pi,cyan),(math.pi,math.tau,gold)]:
 vv=[];ff=[]
 for i in range(97):
  a=start+(end-start)*i/96
  for z in [-.20,-.145]:
   vv.append((5.415*math.cos(a),4.115*math.sin(a),z))
 for i in range(96):ff.append((2*i,2*i+2,2*i+3,2*i+1))
 me=bpy.data.meshes.new('Rim arc');me.from_pydata(vv,[],ff);me.update()
 ob=bpy.data.objects.new(me.name,me);s.collection.objects.link(ob);me.materials.append(mat)
def area(loc,color,power,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object
 o.data.color=color;o.data.energy=power;o.data.size=size
 o.rotation_euler=(-o.location+Vector((0,0,.7))).to_track_quat('-Z','Y').to_euler()
area((5,-5,8),(1,.73,.42),1800,5)
area((-6,1,5),(.30,.68,1),1500,4)
bpy.ops.object.camera_add(location=(8,-12,9));cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,.7))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=14;s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True
s.render.resolution_x=1200;s.render.resolution_y=800;s.render.resolution_percentage=100
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.006,1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'balcony.blend'))
s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
