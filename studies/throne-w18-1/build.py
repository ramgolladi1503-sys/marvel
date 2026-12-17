"""Build an interpretive, open-front ceremonial hall for the throne beat."""
import bpy, math, random
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
rng=random.Random(180101)
def material(name,color,metal=0,rough=.5,emission=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*color,1)
 p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emission
 return m
stone=material('Dark carved stone',(.065,.10,.105))
floor=material('Polished basalt',(.10,.15,.14),.22,.26)
gold=material('Brushed bronze',(.55,.31,.08),.72,.28)
pale=material('Ivory stone',(.52,.43,.27),.1,.38)
teal=material('Enamel',(.028,.19,.19),.42,.26)
glow=material('Cyan rim',(.012,.68,.76),.1,.28,2)
amber=material('Amber rim',(.9,.46,.06),.1,.28,2)
def box(name,loc,dim,mat,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
 o=bpy.context.object;o.name=name;o.dimensions=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(mat)
 if bevel:
  mod=o.modifiers.new('Edge light bevel','BEVEL');mod.width=bevel;mod.segments=2
  o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def disk(name,z,r,h,mat):
 bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=r,depth=h,location=(0,0,z))
 o=bpy.context.object;o.name=name;o.data.materials.append(mat);return o
def tube(name,pts,r,mat):
 v=[];f=[]
 for i,p in enumerate(pts):
  p=Vector(p);t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized()
  u=t.cross(Vector((0,0,1)))
  if u.length<.01:u=t.cross(Vector((1,0,0)))
  u.normalize();w=t.cross(u).normalized()
  for j in range(6):
   a=math.tau*j/6;v.append(tuple(p+r*(u*math.cos(a)+w*math.sin(a))))
 for i in range(len(pts)-1):
  for j in range(6):
   a=i*6+j;b=i*6+(j+1)%6;f.append((a,b,b+6,a+6))
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
 o=bpy.data.objects.new(name,me);s.collection.objects.link(o);me.materials.append(mat)
 for p in me.polygons:p.use_smooth=True
def arc(r,z,a,b,n=96):
 return [(r*math.cos(a+(b-a)*i/n),r*math.sin(a+(b-a)*i/n),z) for i in range(n+1)]
disk('Cutaway base',-.52,8,.85,stone)
disk('Hall floor',-.06,8,.12,floor)
tube('Cyan rim',arc(8.01,-.25,0,math.pi),.04,glow)
tube('Gold rim',arc(8.01,-.25,math.pi,math.tau),.04,amber)
for r in [1.3,2.6,3.9,5.2,6.5,7.6]:
 tube('Inlaid floor ring',arc(r,.009,0,math.tau),.018,gold)
for j in range(48):
 a=math.tau*j/48
 tube('Radial inlay',[(r*math.cos(a),r*math.sin(a),.01) for r in [2.7,7.7]],.013,teal)
# Rear colonnade and open arches leave the central sightline unobstructed.
angles=[math.radians(15+150*i/8) for i in range(9)]
for a in angles:
 x,y=6.5*math.cos(a),6.5*math.sin(a)
 box('Column foot',(x,y,.22),(.75,.75,.44),pale,.06)
 box('Column shaft',(x,y,2.55),(.48,.48,4.6),stone,.06)
 for z in [.53,1.0,4.55,4.87]:
  box('Bronze collar',(x,y,z),(.60,.60,.12),gold,.025)
 tube('Column inlay',[(x-.26,y-.26,z) for z in [.7,4.5]],.034,gold)
for z in [4.95,5.20]:
 tube('Curved entablature',arc(6.5,z,angles[0],angles[-1]),.13,gold if z>5 else stone)
for a,b in zip(angles,angles[1:]):
 for shift in [-.07,.07]:
  pts=[]
  for j in range(25):
   t=j/24;q=a+(b-a)*t
   pts.append(((6.5+shift)*math.cos(q),(6.5+shift)*math.sin(q),3.55+1.32*math.sin(math.pi*t)))
  tube('Carved arch',pts,.085,gold)
# Layered dais and a sculpted seat, facing the open foreground.
for z,r,h in [(.14,2.45,.28),(.38,2.1,.22),(.58,1.78,.18)]:
 o=disk('Dais terrace',z,r,h,pale);o.location.y=2.5
 tube('Terrace bronze edge',[(r*math.cos(math.tau*i/96),2.5+r*math.sin(math.tau*i/96),z+h/2) for i in range(97)],.032,gold)
box('Seat base',(0,2.65,.91),(1.35,1.15,.52),stone,.12)
box('Seat cushion',(0,2.58,1.23),(1.16,.94,.18),teal,.09)
box('Throne back',(0,3.12,2.16),(1.44,.24,2.12),stone,.12)
box('Back inset',(0,2.98,2.17),(1.15,.08,1.78),teal,.06)
for x in [-.72,.72]:
 box('Arm support',(x,2.55,1.32),(.19,.94,.64),gold,.05)
 box('Arm rest',(x,2.50,1.68),(.24,1.0,.15),pale,.05)
# Diamond carving on the seat back.
for z in [1.62,2.10,2.58,3.0]:
 for x in [-.36,0,.36]:
  tube('Diamond inlay',[(x,2.92,z+.18),(x+.14,2.92,z),(x,2.92,z-.18),(x-.14,2.92,z),(x,2.92,z+.18)],.022,gold)
# Narrow patterned panels along the rear of the colonnade.
for a in angles[1:-1]:
 x,y=7.12*math.cos(a),7.12*math.sin(a)
 for z in [1.2,2.0,2.8,3.6]:
  tangent=Vector((-math.sin(a),math.cos(a),0))
  c=Vector((x,y,z))
  tube('Rear relief', [c+Vector((0,0,.33)),c+tangent*.27,c-Vector((0,0,.33)),c-tangent*.27,c+Vector((0,0,.33))],.035,gold)
def area(loc,color,power,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object
 o.data.color=color;o.data.energy=power;o.data.size=size
 o.rotation_euler=(Vector((0,2,1))-o.location).to_track_quat('-Z','Y').to_euler()
area((4,-6,9),(1,.73,.38),3200,5);area((-7,1,6),(.18,.70,1),2200,4)
bpy.ops.object.camera_add(location=(8,-13,9));cam=bpy.context.object
cam.rotation_euler=(Vector((0,1,1.1))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=20;s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True
s.render.resolution_x=1440;s.render.resolution_y=900;s.render.resolution_percentage=100
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.006,1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'throne.blend'))
s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
