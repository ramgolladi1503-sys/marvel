"""Architectural study for w2-s5. No samples, instruments or procedures are depicted."""
import bpy,bmesh,hashlib
from pathlib import Path
from math import sin,cos,pi,tau
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
assert hashlib.sha256((ROOT/'models/set_lab.glb').read_bytes()).hexdigest()=='175636738556dd7d6dba341556fdb0c4265b30f5024fd34bde785d13891c8d9f'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def material(name,col,rough=.5,metal=0,tex=None,emission=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if emission:p.inputs['Emission Color'].default_value=(*col,1);p.inputs['Emission Strength'].default_value=emission
 if tex:
  for kind in ['color','normal']:
   im=bpy.data.images.load(str(OUT/'textures'/(tex+'-'+kind+'.png')),check_existing=True)
   n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im
   if kind=='color':m.node_tree.links.new(n.outputs['Color'],p.inputs['Base Color'])
   else:
    im.colorspace_settings.name='Non-Color';q=m.node_tree.nodes.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=.15
    m.node_tree.links.new(n.outputs['Color'],q.inputs['Color']);m.node_tree.links.new(q.outputs['Normal'],p.inputs['Normal'])
 return m
ceramic=material('Ceramic floor',(.32,.38,.37),.38,.08,'ceramic')
wall=material('Pale architectural panels',(.40,.48,.48),.55,.10,'wall')
rubber=material('Dark resilient trim',(.05,.08,.08),.68,.08,'rubber')
steel=material('Brushed architectural metal',(.23,.28,.30),.33,.72,'steel')
glass=material('Opaque tinted partition',(.045,.14,.17),.26,.55)
cyan=material('Cyan rim light',(.035,.72,.88),.24,.45,emission=3)
gold=material('Gold rim light',(.95,.43,.055),.25,.55,emission=3)
class Batch:
 def __init__(self):self.v=[];self.f=[];self.mi=[];self.m=[]
 def face(self,pts,m):
  if m not in self.m:self.m.append(m)
  i=len(self.v);self.v.extend(tuple(p) for p in pts);self.f.append(tuple(range(i,i+len(pts))));self.mi.append(self.m.index(m))
 def box(self,x,y,z,w,d,h,m,b=.06):
  b=min(b,w/4,d/4,h/3)
  def ring(zz,s):
   X=w/2-s;Y=d/2-s;c=min(b,X/2,Y/2)
   return [(x+a,y+q,zz) for a,q in [(-X+c,-Y),(X-c,-Y),(X,-Y+c),(X,Y-c),(X-c,Y),(-X+c,Y),(-X,Y-c),(-X,-Y+c)]]
  r=[ring(z-h/2,b),ring(z-h/2+b,0),ring(z+h/2-b,0),ring(z+h/2,b)]
  self.face(r[0][::-1],m);self.face(r[-1],m)
  for a,c in zip(r,r[1:]):
   for i in range(8):j=(i+1)%8;self.face([a[i],a[j],c[j],c[i]],m)
 def tube(self,pts,r,m,n=8):
  rings=[]
  for i,p in enumerate(pts):
   t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized()
   u=t.cross(Vector((0,0,1)))
   if u.length<.001:u=t.cross(Vector((0,1,0)))
   u.normalize();v=t.cross(u).normalized()
   rings.append([Vector(p)+r*(u*cos(tau*k/n)+v*sin(tau*k/n)) for k in range(n)])
  for a,c in zip(rings,rings[1:]):
   for i in range(n):j=(i+1)%n;self.face([a[i],a[j],c[j],c[i]],m)
 def radial(self,x,y,z,profile,m,n=48):
  rings=[[(x+r*cos(tau*k/n),y+r*sin(tau*k/n),z+h) for k in range(n)] for h,r in profile]
  for a,c in zip(rings,rings[1:]):
   for i in range(n):j=(i+1)%n;self.face([a[i],a[j],c[j],c[i]],m)
  self.face(rings[0][::-1],m);self.face(rings[-1],m)
 def finish(self,name,smooth=False):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
  ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
  for m in self.m:me.materials.append(m)
  for p,i in zip(me.polygons,self.mi):p.material_index=i
  if smooth:
   bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);bm.to_mesh(me);bm.free();me.update()
   for p in me.polygons:p.use_smooth=True
  uv=me.uv_layers.new(name='UVMap')
  for poly in me.polygons:
   axis=max(range(3),key=lambda i:abs(poly.normal[i]))
   for li in poly.loop_indices:
    co=me.vertices[me.loops[li].vertex_index].co
    uv.data[li].uv=((co.y if axis==0 else co.x)*.7,(co.y if axis==2 else co.z)*.7)
  return ob
b=Batch()
# Circular deck and stepped underside.
b.radial(0,0,-1.4,[(0,7.5),(.25,8.0),(.62,8.7),(1.0,8.9),(1.24,9.0),(1.4,9.0)],rubber,160)
b.radial(0,0,0,[(0,9),(.08,8.95)],ceramic,160)
for side,m in [(0,cyan),(1,gold)]:
 b.tube([(9.02*cos(2.25+side*pi+pi*i/100),9.02*sin(2.25+side*pi+pi*i/100),-.08) for i in range(101)],.065,m,8)
for z,r in [(-1.1,8.05),(-.75,8.58),(-.39,8.90)]:
 b.tube([(r*cos(tau*i/160),r*sin(tau*i/160),z) for i in range(161)],.025,steel,6)
b.finish('01 | Floating circular cutaway')
# Inlaid modular floor surface. Wedges are separated by fine expansion joints.
b=Batch()
for ring in range(1,10):
 r0=(ring-1)*.92+.018;r1=ring*.92-.018
 count=max(8,ring*8)
 for j in range(count):
  a=tau*j/count+.003;c=tau*(j+1)/count-.003
  pts=[(r0*cos(a),r0*sin(a),.085),(r1*cos(a),r1*sin(a),.085),
       (r1*cos(c),r1*sin(c),.085),(r0*cos(c),r0*sin(c),.085)]
  b.face(pts,ceramic)
b.finish('02 | Modular ceramic deck')
# Rear semicircular enclosure with glazed sections and shallow ribbed frames.
def arc_panel(b,r0,r1,a,c,z0,z1,m,n=10):
 for j in range(n):
  t=a+(c-a)*j/n;u=a+(c-a)*(j+1)/n
  p=lambda r,t,z:(r*cos(t),r*sin(t),z)
  b.face([p(r0,t,z0),p(r0,u,z0),p(r0,u,z1),p(r0,t,z1)],m)
  b.face([p(r1,u,z0),p(r1,t,z0),p(r1,t,z1),p(r1,u,z1)],m)
  b.face([p(r0,t,z1),p(r0,u,z1),p(r1,u,z1),p(r1,t,z1)],m)
  b.face([p(r1,t,z0),p(r1,u,z0),p(r0,u,z0),p(r0,t,z0)],m)
  if j==0:b.face([p(r1,t,z0),p(r0,t,z0),p(r0,t,z1),p(r1,t,z1)],m)
  if j==n-1:b.face([p(r0,u,z0),p(r1,u,z0),p(r1,u,z1),p(r0,u,z1)],m)
b=Batch()
arc_panel(b,7.0,7.26,0,pi,.08,4.55,wall,96)
arc_panel(b,6.92,7.34,0,pi,.10,.32,steel,96)
arc_panel(b,6.88,7.36,0,pi,4.45,4.68,steel,96)
for j in range(12):
 a=pi*j/12+.018;c=pi*(j+1)/12-.018
 arc_panel(b,6.92,6.995,a,c,1.45,3.72,steel,8)
 arc_panel(b,6.87,6.93,a+.012,c-.012,1.55,3.62,glass,8)
 arc_panel(b,6.83,6.91,a,c,2.57,2.62,steel,8)
 # Wall base panels.
 arc_panel(b,6.88,6.99,a,c,.37,1.34,wall,8)
b.finish('03 | Curved architectural enclosure')
# Closed cabinetry and bare work surfaces only.
b=Batch()
for x in [-3.9,3.9]:
 y=4.25
 b.box(x,y,.56,2.15,.83,.92,wall,.06)
 b.box(x,y,1.07,2.28,.98,.15,steel,.04)
 for dx in [-.51,.51]:
  b.box(x+dx,y-.44,.58,.99,.055,.78,rubber,.02)
  b.box(x+dx,y-.48,.58,.94,.035,.73,wall,.015)
  b.tube([(x+dx-.15,y-.52,.78),(x+dx+.15,y-.52,.78)],.019,steel,6)
# Central architectural island, intentionally empty.
b.box(0,.25,.56,4.6,1.55,.95,wall,.08)
b.box(0,.25,1.10,4.9,1.80,.16,steel,.05)
for x in [-1.6,0,1.6]:
 b.box(x,-.54,.58,1.49,.05,.79,rubber,.02)
 b.box(x,-.58,.58,1.43,.035,.73,wall,.015)
 b.tube([(x-.20,-.62,.81),(x+.20,-.62,.81)],.018,steel,6)
b.finish('04 | Closed storage and bare island')
# Central architectural access doors, set into the curved enclosure.
b=Batch()
b.box(0,6.70,1.65,2.38,.21,3.15,steel,.04)
for x in [-.56,.56]:
 b.box(x,6.56,1.64,1.08,.11,2.96,wall,.03)
 b.box(x,6.49,2.13,.74,.045,1.40,glass,.02)
 b.tube([(x+(.35 if x<0 else -.35),6.43,1.15),(x+(.35 if x<0 else -.35),6.43,1.57)],.028,steel)
b.box(0,6.44,.15,2.37,.46,.09,steel,.02)
# Floor inlay follows the open area, with a quiet inset border around the island.
for x in [-2.65,2.65]:
 b.box(x,.25,.091,.036,2.35,.012,steel,.003)
for y in [-.92,1.42]:
 b.box(0,y,.091,5.3,.036,.012,steel,.003)
# Ribbed end caps on the open cutaway wall.
for x in [-7.05,7.05]:
 b.box(x,.02,2.35,.34,.30,4.50,steel,.035)
 for j in range(4):b.box(x+(j-1.5)*.075,-.15,2.35,.023,.045,4.25,wall,.008)
b.finish('06 | Access doors and architectural trim')
# Wall-mounted linear luminaires.
b=Batch()
for j in range(6):
 a=pi*(j+.14)/6;c=pi*(j+.86)/6
 arc_panel(b,6.78,6.91,a,c,4.05,4.14,cyan,12)
b.finish('05 | Wall lighting')
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1100;scene.render.resolution_y=700;scene.render.resolution_percentage=100
world=bpy.data.worlds.new('Studio ambience');scene.world=world;world.use_nodes=True
nodes=world.node_tree.nodes;links=world.node_tree.links;bg=nodes.get('Background')
bg.inputs['Color'].default_value=(.24,.32,.40,1);bg.inputs['Strength'].default_value=.5
dark=nodes.new('ShaderNodeBackground');dark.inputs['Color'].default_value=(.00152,.00243,.0056,1)
lp=nodes.new('ShaderNodeLightPath');mix=nodes.new('ShaderNodeMixShader')
links.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);links.new(bg.outputs[0],mix.inputs[1]);links.new(dark.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],nodes.get('World Output').inputs['Surface'])
def area(name,loc,col,power,size,target):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=col;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Cyan edge key',(-10,-3,8),(.15,.75,1),2000,6,(0,0,0))
area('Gold edge key',(10,3,9),(1,.65,.28),2500,6,(0,0,0))
area('Soft overhead',(0,-2,10),(.75,.88,1),1800,7,(0,1,0))
camdata=bpy.data.cameras.new('Cutaway camera');camdata.lens=37
cam=bpy.data.objects.new('Cutaway camera',camdata);scene.collection.objects.link(cam);scene.camera=cam
focus=bpy.data.objects.new('Focus | interior',None);scene.collection.objects.link(focus)
con=cam.constraints.new('TRACK_TO');con.target=focus;con.track_axis='TRACK_NEGATIVE_Z';con.up_axis='UP_Y'
rail=[(1,(17,-22,16),(0,0,1.2)),(71,(9,-14,10),(0,1.5,1.4)),(108,(5,-9,6),(0,1.7,1.5))]
for f,pos,look in rail:
 cam.location=pos;cam.keyframe_insert(data_path='location',frame=f)
 focus.location=look;focus.keyframe_insert(data_path='location',frame=f)
scene.frame_start=1;scene.frame_end=108;scene.render.fps=24;scene.frame_set(1)
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'lab-interior.blend'))
objs=[o for o in scene.objects if o.type=='MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in objs:o.select_set(True)
bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join()
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.export_scene.gltf(filepath=str(OUT/'lab-interior.glb'),export_format='GLB',use_selection=True,export_cameras=False,export_lights=False,export_animations=False)
bpy.ops.wm.open_mainfile(filepath=str(OUT/'lab-interior.blend'))
scene=bpy.context.scene
for f in [1,71,108]:
 scene.frame_set(f);scene.render.filepath=str(OUT/('cycles-%03d.png'%f));bpy.ops.render.render(write_still=True)
