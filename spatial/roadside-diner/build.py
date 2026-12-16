"""Interpretive diner architecture for w4-s3; no character/action simulation."""
import bpy,bmesh,hashlib
from pathlib import Path
from math import sin,cos,pi,tau
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
assert hashlib.sha256((ROOT/'models/set_diner.glb').read_bytes()).hexdigest()=='64b136c32a460df963a2c240d851affeea99890d67c2436648fe6c2008b1229f'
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
cream=material('Ivory enamel',(.58,.49,.34),.30,.10,'enamel')
red=material('Oxblood vinyl',(.26,.035,.028),.52,.08,'vinyl')
wood=material('Walnut counter',(.17,.065,.025),.39,.08,'wood')
light=material('Warm practical',(.95,.61,.24),.3,.1,emission=3)
chrome=material('Satin chrome',(.48,.53,.55),.22,.82)
black=material('Charcoal tile',(.045,.05,.047),.50,.10)
white=material('Porcelain tile',(.43,.39,.30),.45,.08)
glass=material('Opaque window tint',(.035,.11,.14),.24,.45)
cyan=material('Cyan rim',(.035,.72,.88),.24,.45,emission=3)
gold=material('Gold rim',(.95,.43,.055),.25,.55,emission=3)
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
# Floating circular plinth, layered edge and illuminated rim.
b.radial(0,0,-1.45,[(0,8.4),(.22,8.9),(.60,9.6),(1.05,10.05),(1.37,10.2),(1.45,10.2)],black,160)
b.radial(0,0,0,[(0,10.2),(.08,10.12)],cream,160)
for side,m in [(0,cyan),(1,gold)]:
 b.tube([(10.2*cos(2.25+side*pi+pi*i/100),10.2*sin(2.25+side*pi+pi*i/100),-.09) for i in range(101)],.055,m)
for z,r in [(-1.15,8.95),(-.82,9.5),(-.43,10.0)]:
 b.tube([(r*cos(tau*i/160),r*sin(tau*i/160),z) for i in range(161)],.023,chrome)
b.finish('01 | Floating circular cutaway')
b=Batch()
# Individually laid checker tiles with narrow grout joints.
for i in range(28):
 for j in range(15):
  x=-7+(i+.5)*.5;y=-3.75+(j+.5)*.5
  b.box(x,y,.095,.492,.492,.035,white if (i+j)%2 else black,.005)
b.finish('02 | Checker tile floor')
b=Batch()
# Window wall, mullions and architectural ribbing; the front remains open.
b.box(0,3.72,.58,14,.22,.96,cream)
b.box(0,3.72,4.24,14,.25,.37,cream)
b.box(0,3.72,4.47,14.25,.37,.12,chrome)
for i in range(7):
 x=-6+i*2
 b.box(x,3.72,2.55,1.86,.085,2.92,glass,.025)
 b.box(x-1,3.67,2.55,.13,.23,3.10,chrome)
 b.box(x,3.62,2.70,1.92,.09,.065,chrome,.015)
 b.box(x,3.59,1.06,1.94,.14,.10,wood)
b.box(7,3.67,2.55,.13,.23,3.10,chrome)
for x in [-6.95,6.95]:
 b.box(x,2.35,2.23,.18,2.8,4.25,cream)
 for y in [1.1,1.6,2.1,2.6,3.1]:
  b.box(x+(-.10 if x<0 else .10),y,.58,.05,.035,.85,chrome,.01)
b.finish('03 | Window facade and open cutaway')
b=Batch()
# Long walnut counter, inset panels and chrome rail.
b.box(0,2.02,.62,11.8,.87,1.0,cream)
b.box(0,2.02,1.15,12.05,1.07,.18,wood)
b.box(0,1.49,1.10,12.0,.055,.10,chrome)
for x in [i*.83-5.4 for i in range(14)]:
 b.box(x,1.57,.59,.72,.035,.72,red,.025)
 b.box(x,1.54,.59,.65,.035,.65,cream,.025)
b.tube([(-5.8,1.30,.30),(5.8,1.30,.30)],.035,chrome)
for x in [i*1.35-4.7 for i in range(8)]:
 b.radial(x,.93,.12,[(0,.26),(.045,.28),(.08,.19),(.12,.065),(.74,.055),(.79,.22)],chrome,32)
 b.radial(x,.93,.91,[(0,.23),(.035,.27),(.12,.27),(.15,.23)],red,32)
b.finish('04 | Counter and upholstered stools')
b=Batch()
# Paired booths with stitched cushions, chrome legs and laminated tables.
for x in [-5.3,-2.7,2.7,5.3]:
 y=-2.38
 for yy,sign in [(y-.70,1),(y+.70,-1)]:
  b.box(x,yy,.42,1.66,.57,.56,chrome)
  b.box(x,yy,.72,1.72,.60,.20,red,.085)
  b.box(x,yy-sign*.24,1.05,1.72,.17,.67,red,.065)
  for dx in [-.6,-.3,0,.3,.6]:
   b.tube([(x+dx,yy-sign*.145,.80),(x+dx,yy-sign*.145,1.32)],.009,cream,5)
 b.radial(x,y,.12,[(0,.25),(.06,.29),(.10,.07),(.77,.07)],chrome,32)
 b.box(x,y,.91,1.52,.72,.13,wood,.05)
b.finish('05 | Booths and tables')
b=Batch()
# Pendant shades and warm practicals.
for x in [-4.6,-2.3,0,2.3,4.6]:
 b.tube([(x,2.02,4.45),(x,2.02,3.68)],.022,chrome)
 b.radial(x,2.02,3.30,[(0,.30),(.06,.31),(.18,.25),(.32,.12),(.39,.08)],chrome,32)
 b.radial(x,2.02,3.28,[(0,.23),(.025,.24)],light,32)
b.finish('06 | Suspended practical lighting')
b=Batch()
# A static ceramic consequence on the counter. No action simulation.
cx,cy=0,1.90
b.radial(cx,cy,1.25,[(0,.18),(.025,.25),(.045,.26),(.06,.21)],cream,48)
# Open cup wall with a missing segment and a separated handle.
for j in range(34):
 a=tau*j/40;c=tau*(j+1)/40
 p=lambda r,t,z:(cx+r*cos(t),cy+r*sin(t),z)
 for r0,r1,z0,z1 in [(.10,.145,1.31,1.53),(.126,.083,1.53,1.33)]:
  b.face([p(r0,a,z0),p(r0,c,z0),p(r1,c,z1),p(r1,a,z1)],cream)
 b.face([p(.145,a,1.53),p(.145,c,1.53),p(.126,c,1.53),p(.126,a,1.53)],cream)
 b.face([p(.135,a,1.47),p(.135,c,1.47),p(.14,c,1.485),p(.14,a,1.485)],red)
b.tube([(cx+.29+.065*cos(tau*i/32),cy+.06*sin(tau*i/32),1.31) for i in range(33)],.018,cream)
for dx,dy,ang in [(-.27,-.05,.3),(-.18,.23,1.2),(.19,-.22,2.1),(.34,.15,.6)]:
 pts=[(cx+dx+.055*cos(ang+t),cy+dy+.055*sin(ang+t),1.252) for t in [0,1.8,4.0]]
 b.face(pts,cream)
b.finish('07 | Static cup and ceramic fragments')
b=Batch()
# Art-deco window mullion insets, dado tile, and fluted counter toe.
for x in range(-6,7):
 for j in range(4):
  b.box(x,3.585,.23+j*.185,.97,.045,.17,white if (x+j)%5 else cream,.008)
 for dx in [-.035,.035]:
  b.box(x-1+dx,3.535,2.54,.018,.04,2.93,chrome,.004)
for z in [1.27,3.79,4.05]:
 b.box(0,3.53,z,13.9,.09,.045,chrome,.01)
for x in [i*.18-5.75 for i in range(65)]:
 b.box(x,1.525,.20,.045,.055,.12,chrome,.01)
# Ceramic coffee service and countertop details.
for x in [-4.8,-4.2,-3.6,3.6,4.2,4.8]:
 b.radial(x,2.17,1.25,[(0,.115),(.018,.145),(.028,.14)],cream,28)
 b.radial(x,2.17,1.28,[(0,.067),(.11,.09),(.12,.09)],cream,28)
 b.tube([(x+.09+.042*cos(tau*i/24),2.17,1.34+.045*sin(tau*i/24)) for i in range(25)],.012,cream,6)
for x in [-5.45,5.45]:
 b.radial(x,2.13,1.25,[(0,.14),(.04,.16),(.08,.13),(.36,.13),(.40,.11),(.43,.045)],chrome,32)
# Upholstery piping and narrow chrome strips on booth backs.
for x in [-5.3,-2.7,2.7,5.3]:
 for yy,sign in [(-3.08,1),(-1.68,-1)]:
  for z in [.85,1.32]:
   b.tube([(x-.78,yy-sign*.145,z),(x+.78,yy-sign*.145,z)],.015,cream,6)
  b.tube([(x-.74,yy-sign*.25,1.39),(x+.74,yy-sign*.25,1.39)],.022,chrome,8)
b.finish('08 | Dado tiles, trim and ceramic service')
b=Batch()
# Inlaid radial divisions in the display plinth, clear of the architectural footprint.
for j in range(120):
 a=tau*j/120
 b.tube([(9.65*cos(a),9.65*sin(a),.086),(10.05*cos(a),10.05*sin(a),.086)],.013,chrome,5)
for r in [9.52,10.07]:
 b.tube([(r*cos(tau*i/160),r*sin(tau*i/160),.088) for i in range(161)],.022,chrome,6)
b.finish('09 | Engraved display rim')
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True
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
area('Cyan edge',(-10,-3,8),(.15,.75,1),2500,6,(0,0,0))
area('Gold edge',(10,3,9),(1,.65,.28),3000,6,(0,0,0))
area('Soft overhead',(0,-2,10),(.75,.88,1),2200,7,(0,1,0))
camdata=bpy.data.cameras.new('Diner camera');camdata.lens=37
cam=bpy.data.objects.new('Diner camera',camdata);scene.collection.objects.link(cam);scene.camera=cam
focus=bpy.data.objects.new('Focus | ceramic locator',None);scene.collection.objects.link(focus)
con=cam.constraints.new('TRACK_TO');con.target=focus;con.track_axis='TRACK_NEGATIVE_Z';con.up_axis='UP_Y'
rail=[(1,(17,-22,16),(0,0,1.2)),(71,(5,-8,5.8),(0,1.5,1.4)),(108,(2,-1,3.15),(0,1.9,1.43))]
for f,pos,look in rail:
 cam.location=pos;cam.keyframe_insert(data_path='location',frame=f)
 focus.location=look;focus.keyframe_insert(data_path='location',frame=f)
scene.frame_start=1;scene.frame_end=108;scene.render.fps=24;scene.frame_set(1)
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'roadside-diner.blend'))
objs=[o for o in scene.objects if o.type=='MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in objs:o.select_set(True)
bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join()
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.export_scene.gltf(filepath=str(OUT/'roadside-diner.glb'),export_format='GLB',use_selection=True,export_cameras=False,export_lights=False,export_animations=False)
bpy.ops.wm.open_mainfile(filepath=str(OUT/'roadside-diner.blend'))
scene=bpy.context.scene
for f in [1,71,108]:
 scene.frame_set(f);scene.render.filepath=str(OUT/('cycles-%03d.png'%f));bpy.ops.render.render(write_still=True)
