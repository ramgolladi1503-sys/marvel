"""Interpretive apartment interior for w2-s2. Blender 5.3."""
import bpy,bmesh,hashlib,math
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi,tau
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
assert hashlib.sha256((ROOT/'models/set_apartment.glb').read_bytes()).hexdigest()=='04d9328bcdb63eb13966470c78e588342a8cc36c20167858d9acbfea83e26371'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def material(name,col,metal=0,rough=.6,texture=None):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if texture:
  for kind in ['color','normal']:
   image=bpy.data.images.load(str(OUT/'textures'/(texture+'-'+kind+'.png')),check_existing=True)
   n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=image
   if kind=='color':m.node_tree.links.new(n.outputs['Color'],p.inputs['Base Color'])
   else:
    image.colorspace_settings.name='Non-Color';normal=m.node_tree.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.08
    m.node_tree.links.new(n.outputs['Color'],normal.inputs['Color']);m.node_tree.links.new(normal.outputs['Normal'],p.inputs['Normal'])
 return m
wood=material('Oiled wood',(.19,.09,.04),.08,.5,'wood')
wall=material('Warm plaster',(.43,.36,.26),0,.86,'plaster')
fabric=material('Muted teal upholstery',(.06,.15,.13),0,.84,'fabric')
linen=material('Woven linen',(.35,.25,.14),0,.85,'linen')
metal=material('Dull metal',(.21,.23,.22),.68,.38)
white=material('Ceramic enamel',(.63,.61,.53),.06,.36)
dark=material('Dark painted wood',(.048,.036,.025),.1,.61)
leaf=material('Foliage',(.075,.22,.065),0,.8)
tile=material('Faded tile',(.19,.27,.24),.1,.42)
light=material('Lamp shade',(.70,.39,.14),0,.7)
lp=light.node_tree.nodes.get('Principled BSDF');lp.inputs['Emission Color'].default_value=(1,.53,.20,1);lp.inputs['Emission Strength'].default_value=1.1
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
# Open-sided set section. Surface finishes and fittings are original interpretations.
b=Batch()
b.box(0,0,-.22,8.1,8.8,.4,dark,.08)
b.box(0,0,-.025,8.0,8.7,.06,wood,.02)
# Staggered floorboards with fine reveal lines.
for i in range(32):
 x=-3.85+i*.245
 for j in range(5):
  y=-4.15+j*1.72+(i%2)*.08
  b.box(x,y+.86,.020,.244,1.718,.032,wood,.002)
b.finish('01 | Floor and slab')
b=Batch()
# Back wall leaves genuine openings for the window and entry.
b.box(-3.15,4.18,1.62,1.5,.18,3.24,wall)
b.box(.675,4.18,1.62,1.31,.18,3.24,wall)
b.box(3.68,4.18,1.62,.5,.18,3.24,wall)
b.box(2.37,4.18,2.92,2.10,.18,.64,wall)
b.box(-1.22,4.18,.46,2.48,.18,.92,wall)
b.box(-1.22,4.18,3.07,2.48,.18,.35,wall)
b.box(-3.93,0,1.62,.18,8.5,3.24,wall)
b.box(3.93,2.5,1.62,.18,3.45,3.24,wall)
for x in [-3.80,3.80]:
 b.box(x,0 if x<0 else 2.5,.11,.09,8.25 if x<0 else 3.4,.17,wood,.015)
b.box(-1.22,4.04,.14,5.1,.10,.18,wood,.015)
# Door and trim.
b.box(2.37,4.13,1.31,1.87,.12,2.60,wood)
for x in [1.37,3.37]:b.box(x,4.01,1.36,.10,.14,2.72,dark,.02)
b.box(2.37,4.01,2.72,2.1,.14,.11,dark,.02)
for z,h in [( .77,1.16),(1.99,.99)]:
 b.box(2.37,4.045,z,1.48,.055,h,dark,.02)
 b.box(2.37,4.005,z,1.40,.035,h-.08,wood,.015)
b.tube([(1.70,3.92,1.20),(1.92,3.92,1.20)],.035,metal)
# Recessed window frame, sill and crossbars.
for x in [-2.47,.03,-1.22]:b.box(x,4.04,1.94,.075,.15,2.12,wood,.018)
for z in [.94,2.92,1.99]:b.box(-1.22,4.04,z,2.58,.15,.07,wood,.016)
b.box(-1.22,3.94,.91,2.7,.38,.09,white,.025)
# Narrow drapes, modeled with folds.
for side in [-1,1]:
 center=-1.22+side*1.32
 for i in range(36):
  x=center-.21+i*.42/36;xx=x+.42/36
  y=lambda v:3.92+.045*cos((v-center)*48)
  b.face([(x,y(x),.83),(xx,y(xx),.83),(xx,y(xx),2.98),(x,y(x),2.98)],linen)
b.tube([(-2.83,3.90,3.02),(.40,3.90,3.02)],.035,metal)
# Frosted glass and slatted upper blind keep the interior study self-contained.
glass=material('Frosted daylight glazing',(.35,.48,.51),.08,.30)
gp=glass.node_tree.nodes.get('Principled BSDF');gp.inputs['Emission Color'].default_value=(.29,.39,.42,1);gp.inputs['Emission Strength'].default_value=.45
for x in [-1.84,-.60]:
 for z in [1.46,2.46]:b.box(x,4.145,z,1.16,.025,.91,glass,.005)
for i in range(7):
 b.box(-1.22,3.93,2.87-i*.065,2.38,.065,.025,linen,.004)
b.finish('02 | Plaster walls, door, window and drapes')
# Interior furniture and simple everyday fixtures.
b=Batch()
# Counter against the left wall.
b.box(-3.37,.05,.45,.91,2.75,.80,wood)
b.box(-3.34,.05,.88,1.0,2.85,.12,white)
for y in [-.92,-.02,.88]:
 b.box(-2.895,y,.49,.06,.82,.64,wood,.018)
 b.tube([(-2.84,y-.16,.67),(-2.84,y+.16,.67)],.018,metal)
# Basin and faucet.
b.box(-3.30,.50,.958,.60,.72,.025,metal,.01)
b.box(-3.30,.50,.972,.46,.57,.022,dark,.007)
b.tube([(-3.64,.50,.96),(-3.64,.50,1.20),(-3.56,.50,1.29),(-3.38,.50,1.29)],.025,metal)
b.box(-3.63,.1,1.86,.48,2.7,.12,wood)
for y in [-.80,.05,.90]:b.box(-3.78,y,1.57,.25,.09,.48,wood)
# Simple cups and bowls on the shelf.
for y in [-.78,-.35,.18]:
 b.radial(-3.55,y,1.93,[(0,.09),(.025,.09),(.05,.07),(.19,.075),(.20,.078)],white,24)
# A short stack of unlabelled books.
for j in range(3):
 b.box(-3.52,.89,1.95+j*.065,.34,.47,.058,[fabric,linen,dark][j],.01)
# Sofa along right wall, with distinct cushions.
b.box(3.05,1.40,.31,1.24,2.64,.39,wood)
b.box(3.50,1.40,.72,.25,2.68,.71,fabric)
for y in [.56,1.40,2.24]:b.box(3.00,y,.54,.94,.80,.25,fabric,.09)
for y in [.10,2.70]:b.box(3.00,y,.66,1.2,.18,.52,fabric,.07)
for x in [2.58,3.49]:
 for y in [.33,2.45]:b.box(x,y,.15,.11,.11,.25,dark,.02)
# Small side table and lamp.
b.box(2.78,3.32,.65,.70,.64,.10,wood)
for x in [2.51,3.05]:
 for y in [3.09,3.55]:b.box(x,y,.33,.055,.055,.59,wood)
b.radial(2.78,3.32,.71,[(0,.19),(.05,.19),(.07,.11),(.37,.045),(.42,.05)],metal)
b.radial(2.78,3.32,1.10,[(0,.25),(.04,.25),(.37,.14),(.39,.13)],light)
# Empty mat in a clear part of the room. It is an interpretive locator.
b.box(-.10,1.55,.078,1.15,2.05,.055,fabric,.025)
for x in [-.63,.43]:b.box(x,1.55,.11,.018,1.96,.008,linen,.002)
for y in [.60,2.50]:b.box(-.10,y,.11,1.06,.018,.008,linen,.002)
for j in range(22):
 y=.68+j*.081
 for x in [-.56,.36]:b.box(x,y,.11,.018,.037,.008,linen,.002)
# Potted plant beside window.
b.radial(-2.93,3.30,.06,[(0,.20),(.06,.21),(.39,.29),(.43,.30),(.46,.27)],wood)
for j in range(14):
 a=j*2.39996;h=.45+.40*((j*7)%11)/10;dx=.29*cos(a);dy=.29*sin(a)
 b.tube([(-2.93,3.30,.46),(-2.93+dx*.5,3.30+dy*.5,.66+h*.45),(-2.93+dx,3.30+dy,.48+h)],.009,leaf,5)
 tip=Vector((-2.93+dx,3.30+dy,.48+h))
 b.face([tip-Vector((.08*cos(a+pi/2),.08*sin(a+pi/2),.07)),tip+Vector((dx*.35,dy*.35,.13)),tip+Vector((.08*cos(a+pi/2),.08*sin(a+pi/2),-.07)),tip-Vector((dx*.3,dy*.3,.13))],leaf)
b.finish('03 | Furnishings and quiet focal area')
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1100;scene.render.resolution_y=700;scene.render.resolution_percentage=100
world=bpy.data.worlds.new('Daylight ambience');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(.20,.26,.34,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.45
def area(name,loc,col,power,size,target):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=col;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Window daylight',(-1.2,3.70,2.85),(.70,.84,1),850,3,(-.5,0,0))
area('Soft open-side fill',(2,-4,5),(.84,.90,1),450,5,(0,1,1))
area('Warm practical',(2.78,3.32,1.32),(1,.56,.26),25,.22,(2.6,2.7,.5))
camdata=bpy.data.cameras.new('Apartment camera');camdata.lens=40
cam=bpy.data.objects.new('Apartment camera',camdata);scene.collection.objects.link(cam);scene.camera=cam
focus=bpy.data.objects.new('Focus | quiet area',None);scene.collection.objects.link(focus)
con=cam.constraints.new('TRACK_TO');con.target=focus;con.track_axis='TRACK_NEGATIVE_Z';con.up_axis='UP_Y'
rail=[(1,(5.8,-7,4.8),(0,0,1.1)),(71,(3.1,-4.8,2.7),(-.1,1.3,1.15)),(108,(2.3,-3.7,1.85),(-.4,1.5,1.15))]
for f,pos,look in rail:
 cam.location=pos;cam.keyframe_insert(data_path='location',frame=f)
 focus.location=look;focus.keyframe_insert(data_path='location',frame=f)
scene.frame_start=1;scene.frame_end=108;scene.render.fps=24;scene.frame_set(1)
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'apartment-breathing.blend'))
objs=[o for o in scene.objects if o.type=='MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in objs:o.select_set(True)
bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join()
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.export_scene.gltf(filepath=str(OUT/'apartment-breathing.glb'),export_format='GLB',use_selection=True,export_cameras=False,export_lights=False,export_animations=False)
bpy.ops.wm.open_mainfile(filepath=str(OUT/'apartment-breathing.blend'))
scene=bpy.context.scene
for f in [1,71,108]:
 scene.frame_set(f);scene.render.filepath=str(OUT/('cycles-%03d.png'%f));bpy.ops.render.render(write_still=True)
