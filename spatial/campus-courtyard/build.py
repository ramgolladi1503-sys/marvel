"""Interpretive campus courtyard for w2-s3. Blender 5.3."""
import bpy,bmesh,hashlib,random
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi,tau
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
assert hashlib.sha256((ROOT/'models/set_school.glb').read_bytes()).hexdigest()=='4a978cfb68adb010d006aa26024434cf9ba1ce7e053de5a4fb2667b432714635'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def material(name,col,rough=.6,metal=0,tex=None):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1)
 p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if tex:
  for kind in ['color','normal']:
   im=bpy.data.images.load(str(OUT/'textures'/(tex+'-'+kind+'.png')),check_existing=True)
   n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im
   if kind=='color':m.node_tree.links.new(n.outputs['Color'],p.inputs['Base Color'])
   else:
    im.colorspace_settings.name='Non-Color';nm=m.node_tree.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.25
    m.node_tree.links.new(n.outputs['Color'],nm.inputs['Color']);m.node_tree.links.new(nm.outputs['Normal'],p.inputs['Normal'])
 return m
brick=material('Weathered brick',(.3,.13,.07),.78,tex='brick')
stone=material('Cut limestone',(.48,.36,.21),.65,tex='limestone')
pave=material('Courtyard paving',(.23,.21,.17),.8,tex='paving')
slate=material('Slate roof',(.06,.08,.09),.65,tex='slate')
wood=material('Oiled bench timber',(.17,.09,.04),.58,tex='wood')
metal=material('Dark bronze',(.085,.10,.08),.4,.65)
glass=material('Window glass',(.065,.16,.18),.23,.5)
soil=material('Garden soil',(.095,.064,.035),.96)
grass=material('Grass',(.12,.24,.055),.87)
leaf=material('Leaves',(.14,.30,.063),.78)
leaf2=material('Leaves in shade',(.055,.17,.035),.84)
bark=material('Bark',(.13,.07,.035),.95)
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
b.box(0,0,-.28,20,16,.5,metal,.08)
b.box(0,0,-.035,19.8,15.8,.11,stone,.03)
# Paving courses and border strips.
for i in range(22):
 x=-9.45+i*.88
 for j in range(13):
  y=-7.25+j*.87
  if abs(x)>3.0 and -4.7<y<.3:continue
  b.box(x,y,.027,.866,.856,.035,pave,.008)
# Planted beds with raised stone curbs.
for x in [-6.1,6.1]:
 b.box(x,-2.25,.13,5.25,5.35,.22,stone)
 b.box(x,-2.25,.24,4.95,5.05,.10,soil)
 b.box(x,-2.25,.30,4.81,4.91,.10,grass)
b.finish('01 | Courtyard and planted beds')
b=Batch()
# Rear academic building, stone foundation and brick facade.
b.box(0,6.20,2.75,19.5,2.45,5.4,brick)
b.box(0,6.15,.25,19.7,2.65,.42,stone)
b.box(0,6.15,3.32,19.7,2.63,.17,stone)
b.box(0,6.15,5.45,19.9,2.82,.25,stone)
# Pitched slate roof with ridge and eaves.
b.face([(-10,4.72,5.55),(10,4.72,5.55),(10,6.2,6.65),(-10,6.2,6.65)],slate)
b.face([(-10,6.2,6.65),(10,6.2,6.65),(10,7.68,5.55),(-10,7.68,5.55)],slate)
b.face([(-10,4.72,5.55),(-10,6.2,6.65),(-10,7.68,5.55)],brick)
b.face([(10,7.68,5.55),(10,6.2,6.65),(10,4.72,5.55)],brick)
b.tube([(-10,6.2,6.66),(10,6.2,6.66)],.09,slate)
# Upper windows and lower glazed doors, each recessed behind the arcade.
for x in [-8.4,-6,-3.6,-1.2,1.2,3.6,6,8.4]:
 for z in [1.78,4.40]:
  b.box(x,4.94,z,1.30,.11,1.52,metal,.03)
  b.box(x,4.865,z,1.15,.055,1.36,glass,.02)
  b.box(x,4.82,z,.04,.05,1.39,stone,.01)
  b.box(x,4.82,z,1.18,.05,.035,stone,.008)
  b.box(x,4.78,z-.80,1.55,.30,.12,stone,.025)
  b.box(x,4.85,z+.81,1.53,.22,.13,stone,.02)
# Arcade columns and voussoir arches, open through to the facade.
for x in [-9.5,-7.1,-4.7,-2.3,.1,2.5,4.9,7.3,9.5]:
 b.box(x,3.83,.20,.70,1.00,.32,stone)
 b.box(x,3.83,1.24,.49,.78,1.85,brick)
 b.box(x,3.83,2.21,.69,.94,.20,stone)
for x in [-8.3,-5.9,-3.5,-1.1,1.3,3.7,6.1,8.4]:
 # Individual wedge blocks make a structural arch.
 for j in range(13):
  a=pi*j/13+.008;c=pi*(j+1)/13-.008
  inner=.95;outer=1.19
  ring=lambda r,t,y:(x+r*cos(t),y,2.20+r*sin(t))
  v=[ring(inner,a,3.36),ring(inner,c,3.36),ring(outer,c,3.36),ring(outer,a,3.36)]
  w=[(p[0],4.29,p[2]) for p in v]
  b.face(v,stone if j==6 else brick);b.face(w[::-1],brick)
  for k in range(4):q=(k+1)%4;b.face([v[k],w[k],w[q],v[q]],stone if j==6 else brick)
b.box(0,3.83,3.51,19.75,1.04,.27,stone)
b.box(0,4.12,.08,19.75,1.55,.14,stone)
b.finish('02 | Academic facade and open arcade')
b=Batch()
# Benches along the walkway. Central bench is an interpretive locator.
def bench(x,y):
 for dx in [-.64,.64]:
  for dy in [-.20,.20]:b.box(x+dx,y+dy,.27,.075,.075,.46,metal,.015)
  b.tube([(x+dx,y+.22,.20),(x+dx,y+.22,.98)],.04,metal)
 for k in range(5):b.box(x,y-.23+k*.11,.49,1.70,.093,.065,wood,.018)
 for k in range(3):b.box(x,y+.25,.70+k*.12,1.70,.065,.095,wood,.016)
 for dx in [-.72,.72]:
  b.tube([(x+dx,y-.23,.49),(x+dx,y-.23,.73),(x+dx,y+.24,.73)],.03,metal)
for x,y in [(-2.3,2.1),(2.2,2.1),(-7.9,-5.5),(7.9,-5.5)]:bench(x,y)
b.finish('03 | Timber benches')
b=Batch();rng=random.Random(77)
# Real branch structure and individual folded leaves.
for x in [-6.1,6.1]:
 y=-2.15
 b.tube([(x,y,.3),(x+.10,y,1.6),(x-.08,y,2.7),(x,y,3.8)],.13,bark,10)
 clusters=[]
 for j in range(9):
  a=tau*j/9;xx=x+1.25*cos(a);yy=y+1.25*sin(a);zz=3.10+rng.uniform(0,.85)
  b.tube([(x+.03,y,1.9),(x+.7*cos(a),y+.7*sin(a),2.8),(xx,yy,zz)],.052,bark,7)
  for k in range(3):
   q=a+(k-1)*.85;ex=xx+.42*cos(q);ey=yy+.42*sin(q);ez=zz+rng.uniform(.05,.55)
   b.tube([(xx,yy,zz),(ex,ey,ez)],.023,bark,5);clusters.append((ex,ey,ez))
 clusters.extend([(x,y,4.2),(x-.45,y+.3,4.1),(x+.45,y-.3,4.2)])
 b.finish('04 | Branches '+str(x),True);b=Batch()
 for cx,cy,cz in clusters:
  for k in range(150):
   a=rng.random()*tau;r=rng.random()**.5*.66
   c=Vector((cx+r*cos(a),cy+r*sin(a),cz+rng.uniform(-.36,.45)))
   t=rng.random()*tau;v=Vector((cos(t),sin(t),rng.uniform(-.7,.7))).normalized()*rng.uniform(.09,.16)
   w=Vector((-sin(t),cos(t),0))*rng.uniform(.035,.065)
   ridge=c+Vector((0,0,.018));v0=c-v;v1=c+v
   m=leaf if rng.random()>.32 else leaf2
   b.face([v0,c-w,ridge],m);b.face([c-w,v1,ridge],m)
   b.face([v1,c+w,ridge],m);b.face([c+w,v0,ridge],m)
 b.finish('05 | Folded leaves '+str(x));b=Batch()
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1100;scene.render.resolution_y=700;scene.render.resolution_percentage=100
world=bpy.data.worlds.new('Daylight');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(.32,.44,.58,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.55
sun=bpy.data.lights.new('Late afternoon sun','SUN');sun.energy=2.5;sun.angle=.06;sun.color=(1,.78,.48)
o=bpy.data.objects.new('Late afternoon sun',sun);scene.collection.objects.link(o);o.rotation_euler=(Vector((0,0,0))-Vector((6,-9,13))).to_track_quat('-Z','Y').to_euler()
camdata=bpy.data.cameras.new('Courtyard camera');camdata.lens=40
cam=bpy.data.objects.new('Courtyard camera',camdata);scene.collection.objects.link(cam);scene.camera=cam
focus=bpy.data.objects.new('Focus | walkway',None);scene.collection.objects.link(focus)
con=cam.constraints.new('TRACK_TO');con.target=focus;con.track_axis='TRACK_NEGATIVE_Z';con.up_axis='UP_Y'
rail=[(1,(12,-16,10),(0,1,1.8)),(79,(5,-8,5.1),(1.2,2.1,1.5)),(120,(4,-5.5,3.6),(2.2,2.1,1.0))]
for f,pos,look in rail:
 cam.location=pos;cam.keyframe_insert(data_path='location',frame=f)
 focus.location=look;focus.keyframe_insert(data_path='location',frame=f)
scene.frame_start=1;scene.frame_end=120;scene.render.fps=24;scene.frame_set(1)
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'campus-courtyard.blend'))
objs=[o for o in scene.objects if o.type=='MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in objs:o.select_set(True)
bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join()
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.export_scene.gltf(filepath=str(OUT/'campus-courtyard.glb'),export_format='GLB',use_selection=True,export_cameras=False,export_lights=False,export_animations=False)
bpy.ops.wm.open_mainfile(filepath=str(OUT/'campus-courtyard.blend'))
scene=bpy.context.scene
for f in [1,79,120]:
 scene.frame_set(f);scene.render.filepath=str(OUT/('cycles-%03d.png'%f));bpy.ops.render.render(write_still=True)
