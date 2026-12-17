"""Build a held Wakanda laboratory cutaway. No treatment procedure is depicted."""
import bpy, math
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
def mat(n,c,metal=0,rough=.5,emit=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1)
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal
 p.inputs['Roughness'].default_value=rough;p.inputs['Emission Color'].default_value=(*c,1)
 p.inputs['Emission Strength'].default_value=emit
 return m
shell=mat('Carved dark stone',(.07,.10,.11))
porcelain=mat('Pale ceramic',(.57,.54,.42),.1,.28)
bronze=mat('Brushed bronze',(.51,.29,.08),.7,.27)
teal=mat('Enamel',(.025,.17,.18),.4,.26)
pad=mat('Soft upholstery',(.11,.26,.25),0,.53)
cyan=mat('Cyan light',(.012,.60,.72),.1,.25,2)
amber=mat('Amber light',(.9,.43,.05),.1,.25,2)
def box(n,loc,dim,m,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
 o=bpy.context.object;o.name=n;o.dimensions=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(m)
 if bevel:
  b=o.modifiers.new('Soft edges','BEVEL');b.width=bevel;b.segments=3
  o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def disk(n,loc,r,h,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=h,location=loc)
 o=bpy.context.object;o.name=n;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def tube(n,pts,r,m):
 v=[];f=[]
 for i,p in enumerate(pts):
  p=Vector(p);t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)])).normalized()
  u=t.cross(Vector((0,0,1)))
  if u.length<.01:u=t.cross(Vector((1,0,0)))
  u.normalize();w=t.cross(u).normalized()
  for j in range(6):
   a=math.tau*j/6;v.append(tuple(p+r*(u*math.cos(a)+w*math.sin(a))))
 for i in range(len(pts)-1):
  for j in range(6):
   a=i*6+j;b=i*6+(j+1)%6;f.append((a,b,b+6,a+6))
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update()
 o=bpy.data.objects.new(n,me);s.collection.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
def arc(r,z,a,b,n=96):
 return [(r*math.cos(a+(b-a)*i/n),r*math.sin(a+(b-a)*i/n),z) for i in range(n+1)]
disk('Cutaway stone', (0,0,-.5),8,.9,shell)
disk('Ceramic floor',(0,0,-.04),7.95,.12,porcelain)
tube('Cyan cutaway edge',arc(8.01,-.27,0,math.pi),.035,cyan)
tube('Amber cutaway edge',arc(8.01,-.27,math.pi,math.tau),.035,amber)
for r in [2.0,3.5,5.0,6.5,7.7]:
 tube('Inlaid floor seam',arc(r,.028,0,math.tau),.018,bronze)
# Curved rear shell, with vertical relief ribs and inset enamel panels.
for i in range(18):
 a=math.radians(12+156*(i+.5)/18)
 x,y=6.9*math.cos(a),6.9*math.sin(a)
 o=box('Curved wall section',(x,y,2.1),(1.12,.27,4.2),shell,.08)
 o.rotation_euler.z=a+math.pi/2
 o=box('Enamel wall inset',(6.70*math.cos(a),6.70*math.sin(a),2.15),(.91,.10,2.8),teal,.045)
 o.rotation_euler.z=a+math.pi/2
 tube('Vertical bronze rib',[(6.60*math.cos(a),6.60*math.sin(a),z) for z in [.3,4.0]],.035,bronze)
for z in [.22,4.22]:
 tube('Wall cornice',arc(6.9,z,math.radians(8),math.radians(172)),.10,bronze)
# A central examination couch, pedestal and surrounding consoles.
disk('Couch platform',(0,1,.14),2.35,.24,shell)
tube('Platform light',[(2.35*math.cos(math.tau*i/96),1+2.35*math.sin(math.tau*i/96),.26) for i in range(97)],.035,cyan)
box('Couch base',(0,1,.50),(1.05,2.8,.47),shell,.18)
box('Couch rim',(0,1,.79),(1.30,3.12,.20),bronze,.10)
box('Couch cushion',(0,1,.94),(1.16,2.95,.20),pad,.10)
box('Head cushion',(0,2.05,1.09),(1.05,.65,.22),pad,.10)
for x,y in [(-2.9,1.0),(2.9,1.0),(-3.7,-2.5),(3.7,-2.5)]:
 disk('Console foot',(x,y,.10),.48,.18,shell)
 disk('Console pedestal',(x,y,.52),.16,.72,bronze)
 box('Console housing',(x,y,.95),(1.0,.75,.23),shell,.13)
 box('Console inset',(x,y,1.08),(.79,.54,.04),teal,.035)
 for j in range(3):
  box('Display line',(x-.25+j*.22,y,1.106),(.11,.32,.012),cyan,.006)
# Upholstery seams and the couch's layered perimeter.
for y in [-.04,.77,1.56]:
 box('Cushion seam',(0,y,1.049),(1.03,.018,.012),teal,.005)
for x in [-.66,.66]:
 tube('Couch edge rail',[(x,y,.82) for y in [-.45,2.45]],.038,bronze)
# Curved wall relief and inset illuminated strips.
for i in range(18):
 a=math.radians(12+156*(i+.5)/18)
 tangent=Vector((-math.sin(a),math.cos(a),0))
 c=Vector((6.58*math.cos(a),6.58*math.sin(a),2.1))
 for z in [1.0,3.15]:
  p=Vector((c.x,c.y,z))
  tube('Wall panel relief',[p-tangent*.32,p+tangent*.32],.025,bronze)
# Recessed console rims and simple, abstract status graphics.
for x,y in [(-2.9,1.0),(2.9,1.0),(-3.7,-2.5),(3.7,-2.5)]:
 for dx in [-.39,.39]:
  box('Console bezel',(x+dx,y,1.11),(.035,.54,.05),bronze,.01)
 for dy in [-.27,.27]:
  box('Console bezel',(x,y+dy,1.11),(.78,.035,.05),bronze,.01)
 for j in range(5):
  box('Abstract display ticks',(x-.28+j*.14,y-.19,1.115),(.065,.055,.016),cyan,.005)
# Floor segments add a fine radial surface hierarchy.
for i in range(36):
 a=math.tau*i/36
 tube('Floor joint',[(r*math.cos(a),r*math.sin(a),.025) for r in [3.55,7.65]],.009,teal)
# Overhead light ring remains open to the camera.
tube('Light ring',[(1.65*math.cos(math.tau*i/96),1+1.65*math.sin(math.tau*i/96),3.65) for i in range(97)],.095,cyan)
for x in [-1.45,1.45]:
 tube('Suspension',[(x,1,3.65),(x,1,4.65)],.045,bronze)
def area(loc,col,power,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object
 o.data.color=col;o.data.energy=power;o.data.size=size
 o.rotation_euler=(Vector((0,1,1))-o.location).to_track_quat('-Z','Y').to_euler()
area((4,-6,9),(1,.77,.43),3000,5);area((-7,2,7),(.2,.70,1),2200,4)
bpy.ops.object.camera_add(location=(8,-13,9));cam=bpy.context.object
cam.rotation_euler=(Vector((0,1,1))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=20;s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True
s.render.resolution_x=1440;s.render.resolution_y=900;s.render.resolution_percentage=100
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.006,1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'laboratory.blend'))
s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
