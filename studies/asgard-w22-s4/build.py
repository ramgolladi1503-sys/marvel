import bpy, math
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(n,c,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.34
 noise=m.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=65
 bump=m.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.018
 m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],p.inputs['Normal']);return m
stone=mat('Warm sandstone',(.48,.26,.09));gold=mat('Chased gold',(.65,.36,.08),.72);jade=mat('Jade enamel',(.028,.13,.13),.4);base=mat('Basalt',(.043,.055,.072))
def finish(o,m):
 o.data.materials.append(m);return o
def box(n,loc,dim,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 b=o.modifiers.new('Edge bevel','BEVEL');b.width=.04;b.segments=3;o.modifiers.new('Normals','WEIGHTED_NORMAL');return finish(o,m)
def cyl(n,loc,r,d,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=d,location=loc);o=bpy.context.object;o.name=n;return finish(o,m)
cyl('Floating basalt cutaway',(0,0,-.38),5.3,.65,base)
bpy.ops.mesh.primitive_torus_add(major_radius=5.25,minor_radius=.045,major_segments=160,minor_segments=12,location=(0,0,-.05));finish(bpy.context.object,gold)
for i in range(-7,8):
 for j in range(-7,8):
  x,y=i*.65,j*.65
  if x*x+y*y<23:box('Inlaid courtyard paving',(x,y,.015),(.635,.635,.09),stone if (i+j)%3 else jade)
for x in [-3.4,0,3.4]:
 for z,r,d,m in [(0.19,.56,.25,gold),(.4,.44,.2,stone),(1.85,.29,2.8,stone),(3.25,.45,.18,gold),(3.45,.56,.22,stone)]:
  cyl('Palace colonnade', (x,2.55,z),r,d,m)
 for z in [.65,1.1,2.8,3.1]:cyl('Column collar',(x,2.55,z),.32,.055,gold)
for cx in [-1.7,1.7]:
 for i in range(21):
  a=math.pi*i/20
  o=box('Arch voussoir',(cx+1.52*math.cos(a),2.55,3.45+1.35*math.sin(a)),(.28,.55,.29),gold if i%4==0 else stone)
  o.rotation_euler.y=-a
box('Rear cornice',(0,2.55,4.92),(7.7,.7,.26),gold)
for x in [-3.4,0,3.4]:
 cyl('Roof finial',(x,2.55,5.25),.15,.45,gold)
for x in [-3.7,3.7]:
 for y in [-1.8,-.6,.6,1.8]:
  cyl('Baluster',(x,y,.53),.12,.9,stone);cyl('Cap',(x,y,1),.18,.12,gold)
 box('Balustrade',(x,0,1.1),(.24,4.4,.15),gold)
# Helical relief carved around the columns.
def strand(name,points,r,material):
 curve=bpy.data.curves.new(name,'CURVE');curve.dimensions='3D';curve.bevel_depth=r;curve.resolution_u=2;curve.bevel_resolution=2
 spline=curve.splines.new('POLY');spline.points.add(len(points)-1)
 for pt,co in zip(spline.points,points):pt.co=(*co,1)
 obj=bpy.data.objects.new(name,curve);bpy.context.collection.objects.link(obj);obj.data.materials.append(material)
 bpy.context.view_layer.objects.active=obj;obj.select_set(True)
 bpy.ops.object.convert(target='MESH');obj.select_set(False)
for x in [-3.4,0,3.4]:
 for phase in [0,math.pi]:
  pts=[]
  for i in range(101):
   t=i/100;a=phase+t*math.pi*5
   pts.append((x+.295*math.cos(a),2.55+.295*math.sin(a),.75+2.0*t))
  strand('Twined gilt relief',pts,.019,gold)
for cx in [-1.7,1.7]:
 for i in range(31):
  a=math.pi*i/30
  x=cx+1.52*math.cos(a);z=3.45+1.35*math.sin(a)
  bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.058,location=(x,2.245,z))
  finish(bpy.context.object,jade)
# Stepped palace wings and deep recessed galleries frame the courtyard.
for side in [-1,1]:
 x=side*4.0
 box('Gallery foundation',(x,1.0,.22),(.85,3.5,.35),stone)
 box('Gallery outer wall',(x+side*.33,1.1,1.7),(.22,3.5,3.1),stone)
 box('Gallery roof',(x,1.1,3.35),(1.1,3.8,.25),gold)
 box('Gallery roof crown',(x,1.1,3.55),(.82,3.7,.18),jade)
 for y in [-.45,.4,1.25,2.1]:
  cyl('Gallery pillar',(x-side*.28,y,1.75),.15,2.8,stone)
  for z in [.45,2.9,3.12]:cyl('Gilt collar',(x-side*.28,y,z),.22,.12,gold)
  box('Recessed enamel panel',(x+side*.19,y+.32,1.7),(.08,.49,1.7),jade)
# Behind the arcade, layered facades form a continuous inhabited palace.
box('Palace rear wall',(0,3.42,2.25),(7.35,.35,4.5),stone)
for x in [-2.55,-.85,.85,2.55]:
 box('Recessed portal',(x,3.20,1.63),(1.08,.12,2.55),jade)
 for xx in [x-.57,x+.57]:
  box('Portal jamb',(xx,3.10,1.62),(.10,.18,2.65),gold)
 box('Portal lintel',(x,3.09,2.98),(1.27,.2,.16),gold)
 for z in [.7,1.3,1.9,2.5]:
  o=box('Enamel lozenge',(x,3.105,z),(.22,.08,.22),gold);o.rotation_euler.y=math.pi/4
for z,w in [(3.4,7.5),(4.25,7.7),(4.5,7.9)]:
 box('Palace horizontal frieze',(0,3.35,z),(w,.52,.15),gold)
for i in range(25):
 x=-3.5+i*7/24
 o=box('Frieze tessera',(x,3.08,3.85),(.15,.12,.32),jade);o.rotation_euler.y=math.pi/4
# Radial inlays break up the courtyard paving.
for r in [1.05,1.16,1.9]:
 bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.022,major_segments=128,minor_segments=8,location=(0,-.65,.085))
 finish(bpy.context.object,gold)
for i in range(24):
 a=2*math.pi*i/24
 o=box('Compass inlay',(1.52*math.cos(a),-.65+1.52*math.sin(a),.084),(.12,.12,.025),jade);o.rotation_euler.z=a+math.pi/4
def light(loc,c,p,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=p;o.data.color=c;o.data.size=size;o.rotation_euler=(Vector((0,1,2))-o.location).to_track_quat('-Z','Y').to_euler()
light((1,-5,8),(1,.72,.39),1600,5);light((-5,1,5),(.08,.7,1),1000,4)
bpy.ops.object.camera_add(location=(8,-13,9));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.6))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=15
s=bpy.context.scene;s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=16;s.render.threads_mode='FIXED';s.render.threads=4
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.007,1)
s.render.resolution_x=1280;s.render.resolution_y=800;s.render.resolution_percentage=100;s['source_event']='w22-s4';s['status']='HOLD'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'asgard.blend'));s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
