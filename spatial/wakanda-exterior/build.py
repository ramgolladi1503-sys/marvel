"""Wakanda exterior study. Blender 5.3; source-pinned, non-canonical architecture interpretation."""
import bpy, bmesh, math, random, hashlib, json
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,tau
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
base=ROOT/'assets/preproduction/wakanda/wakanda-valley.glb'
legacy=ROOT/'models/wakanda.glb'
assert sha(base)=='625ba3ad16296a9697c80a6af28e9470ca3b217edf38d18381af7b7c5644f9f7'
assert sha(legacy)=='629e6381c44c1fb273b4346416b05b98974b6cb47aaee21416953876681dff4a'
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(base))
terrain=next(o for o in bpy.context.scene.objects if o.type=='MESH')
terrain.name='01 | Valley terrain and river • inherited study'
bm=bmesh.new(); bm.from_mesh(terrain.data)
names=[m.name for m in terrain.data.materials]
bad=[]
for f in bm.faces:
 c=f.calc_center_median()
 r=(c.x/59)**2+((c.y-12)/55)**2
 if names[f.material_index].split('.')[0] not in ('Rock','Grass','River') or r>.96**2: bad.append(f)
bmesh.ops.delete(bm,geom=bad,context='FACES')
bm.to_mesh(terrain.data); bm.free(); terrain.data.update()
for p in terrain.data.polygons:p.use_smooth=True
rng=random.Random(315)
def mat(name,col,metal=0,rough=.6,emit=0,alpha=1,texture=None):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,alpha);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1)
 p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 p.inputs['Alpha'].default_value=alpha
 if emit:
  p.inputs['Emission Color'].default_value=(*col,1);p.inputs['Emission Strength'].default_value=emit
 if texture:
  for kind,filename in [('color',texture+'-albedo.png'),('normal',texture+'-normal.png')]:
   img=bpy.data.images.load(str(base.parent/filename),check_existing=True)
   n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=img;n.location=(-600,200 if kind=='color' else -100)
   if kind=='color':m.node_tree.links.new(n.outputs['Color'],p.inputs['Base Color'])
   else:
    img.colorspace_settings.name='Non-Color';q=m.node_tree.nodes.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=.35
    m.node_tree.links.new(n.outputs['Color'],q.inputs['Color']);m.node_tree.links.new(q.outputs['Normal'],p.inputs['Normal'])
 return m
stone=mat('Terracotta limestone | sandstone texture',(.52,.32,.15),.12,.64,texture='sandstone')
bronze=mat('Patinated bronze | metal texture',(.3,.22,.09),.7,.32,texture='metal')
basalt=mat('Basalt strata',(.16,.14,.105),.08,.85)
moss=mat('Canopy | olive foliage',(.19,.32,.055),.0,.83)
glass=mat('Deep teal glazing',(.025,.12,.14),.57,.23)
gold=mat('Champagne gold inlay',(.68,.39,.11),.74,.28)
cyan=mat('Cyan edge light',(.025,.69,.83),.4,.28,3)
amber=mat('Amber edge light',(.94,.42,.06),.5,.27,3)
water=mat('Falls | flowing water',(.05,.29,.34),.38,.19,texture='water')
foam=mat('Water glints',(.29,.62,.64),.3,.26,.25)
class Builder:
 def __init__(self):self.v=[];self.f=[];self.mi=[];self.m=[];self.uv=[]
 def face(self,pts,m):
  if m not in self.m:self.m.append(m)
  idx=len(self.v);self.v.extend(tuple(p) for p in pts);self.f.append(tuple(range(idx,idx+len(pts))));self.mi.append(self.m.index(m))
  a,b,c=map(Vector,pts[:3]);n=(b-a).cross(c-a);axis=max(range(3),key=lambda i:abs(n[i]))
  for p in pts:
   self.uv.append(((p[1] if axis==0 else p[0])*.23,(p[1] if axis==2 else p[2])*.23))
 def finish(self,name,smooth=False):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
  ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
  for m in self.m:me.materials.append(m)
  for p,i in zip(me.polygons,self.mi):p.material_index=i;p.use_smooth=smooth
  layer=me.uv_layers.new(name='UVMap')
  for loop in me.loops:layer.data[loop.index].uv=self.uv[loop.vertex_index]
  if smooth:
   bm=bmesh.new();bm.from_mesh(me)
   bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001)
   bm.to_mesh(me);bm.free();me.update()
   for poly in me.polygons:poly.use_smooth=True
  return ob
def tube(b,pts,r,m,n=6):
 rings=[]
 for i,p in enumerate(pts):
  t=Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)]);t.normalize()
  u=t.cross(Vector((0,0,1)))
  if u.length<.001:u=t.cross(Vector((0,1,0)))
  u.normalize();v=t.cross(u).normalized()
  rings.append([Vector(p)+r*(u*cos(k*tau/n)+v*sin(k*tau/n)) for k in range(n)])
 for a,c in zip(rings,rings[1:]):
  for k in range(n):j=(k+1)%n;b.face([a[k],a[j],c[j],c[k]],m)
def ellipse(b,x,y,z,rx,ry,h,m,n=48):
 a=[(x+rx*cos(tau*i/n),y+ry*sin(tau*i/n),z) for i in range(n)]
 c=[(p[0],p[1],z+h) for p in a]
 b.face(a[::-1],m);b.face(c,m)
 for i in range(n):j=(i+1)%n;b.face([a[i],a[j],c[j],c[i]],m)
# Cutaway geology. Alternating horizontal strata and irregular edge follow the source terrain.
def noise(x,z):
 return sin(x*1.71+cos(z*1.39))*cos(z*1.27+sin(x*.92))+.5*sin(x*3.1+z*2.7)*cos(z*3.8-x*.8)+.25*sin(x*7.3-z*4.1)*cos(z*6.4+x*2.3)
def smooth(a,b,x):
 u=max(0,min(1,(x-a)/(b-a)));return u*u*(3-2*u)
def height(x,y):
 z=-y;rim=max(smooth(24,52,abs(x)),smooth(27,59,-z))
 cut=1-smooth(1.8,4.8,abs(x-(-8+4*sin(z*.075))))
 return -.5+rim*(9+4*noise(x*.19,z*.19))+rim*.7*noise(x*.61,z*.61)-3.3*cut
b=Builder();N=192
rings=[]
# Shoulder descends from the imported terrain to a continuous, level cutaway rim.
for t in [0,.25,.55,.8,1]:
 ring=[]
 for i in range(N):
  a=tau*i/N
  x=(59*.94*(1-t)+65*t)*cos(a);y=12+(55*.94*(1-t)+60*t)*sin(a)
  z=height(x,y)*(1-t)+(-4.4)*t
  ring.append((x,y,z))
 rings.append(ring)
for a,c in zip(rings,rings[1:]):
 for i in range(N):j=(i+1)%N;b.face([a[i],c[i],c[j],a[j]],basalt)
rings=[]
for scale,z in [(1,-4.4),(1.003,-4.8),(1.0,-5.8),(.987,-7.0),(.98,-7.3),(.96,-8.8),(.92,-11.2),(.81,-15.0)]:
 ring=[]
 for i in range(N):
  a=tau*i/N;v=0 if z>-5 else .21*sin(17*a)+.14*sin(31*a)
  ring.append((65*scale*cos(a),12+60*scale*sin(a),z+v))
 rings.append(ring)
for ri,(a,c) in enumerate(zip(rings,rings[1:])):
 for i in range(N):
  j=(i+1)%N;b.face([a[i],c[i],c[j],a[j]],bronze if ri==0 else stone if ri==3 else basalt)
b.face(rings[-1][::-1],basalt)
b.finish('02 | Layered geological cutaway')
b=Builder()
for side,m in [(0,cyan),(1,amber)]:
 pts=[]
 for i in range(97):
  t=side*pi+i*pi/96;pts.append((65.04*cos(t),12+60.04*sin(t),-4.32))
 tube(b,pts,.10,m)
b.finish('03 | Two-colour cutaway rim',True)
# Terraced city built on the east bank. These are interpretive forms.
def tower(x,y,h,r,lean,phase):
 b=Builder();n=48;steps=22
 def pt(t,a,scale=1):
  rr=r*(.82+.27*sin(pi*t)-.40*t**3)*scale
  return (x+lean*t*t+rr*cos(a),y+rr*.83*sin(a),-.3+h*t)
 rows=[[pt(j/steps,tau*i/n) for i in range(n)] for j in range(steps+1)]
 for j in range(steps):
  for i in range(n):
   k=(i+1)%n;b.face([rows[j][i],rows[j][k],rows[j+1][k],rows[j+1][i]],glass)
 for i in range(24):
  a=tau*i/24+phase
  tube(b,[pt(j/steps,a,1.027) for j in range(steps+1)],.065 if i%3 else .13,bronze if i%3 else gold,5)
 for j in range(1,steps,2):
  t=j/steps;tube(b,[pt(t,tau*i/48,1.018) for i in range(49)],.045,gold,5)
 # Overhanging crown and planted roof.
 xx=x+lean
 ellipse(b,xx,y,h-.36,r*.72,r*.60,.22,stone)
 ellipse(b,xx,y,h-.13,r*.59,r*.49,.15,moss)
 tube(b,[pt(1,tau*i/48,1.14) for i in range(49)],.14,gold)
 ellipse(b,x,y,-.65,r*1.35,r*1.12,.55,stone)
 b.finish('04 | Curved ribbed tower %02d'%phase,True)
for i,(x,y,h,r,l) in enumerate([(5,12,17,2.5,-1),(13,15,25,3.2,1.5),(20,12,19,2.4,1),(6,23,21,2.7,-1.2),(16,25,28,3,1.6),(24,22,22,2.4,1),(23,4,15,2.2,.7),(11,4,13,2,-.6)]):
 tower(x,y,h,r,l,i)
# Terraces, curving pedestrian bridges, circular pavilion.
b=Builder()
for x,y,r in [(13,16,13),(13,16,11.8),(13,16,10.6)]:
 ellipse(b,x,y,-.8+(13-r)*.13,r,r*.9,.16,stone)
for x,y in [(5,12),(13,15),(20,12),(6,23),(16,25),(24,22),(23,4),(11,4)]:
 ellipse(b,x,y,-.2,2.7,2.3,.26,bronze)
for a,c in [((5,12,5),(13,15,5.5)),((13,15,7),(16,25,7.5)),((20,12,4),(24,22,4.5)),((11,4,3),(20,12,4))]:
 pts=[]
 for i in range(33):
  t=i/32;pts.append(tuple(a[k]*(1-t)+c[k]*t+(1.0*sin(pi*t) if k==2 else 0) for k in range(3)))
 for d in [-.44,.44]:
  tube(b,[(p[0],p[1]+d,p[2]) for p in pts],.12,stone)
  tube(b,[(p[0],p[1]+d,p[2]+.7) for p in pts],.035,gold)
 for i in range(0,33,4):
  p=pts[i]
  for d in [-.44,.44]:tube(b,[(p[0],p[1]+d,p[2]),(p[0],p[1]+d,p[2]+.7)],.035,bronze)
 for i in range(32):
  a,c=pts[i:i+2];b.face([(a[0],a[1]-.44,a[2]),(c[0],c[1]-.44,c[2]),(c[0],c[1]+.44,c[2]),(a[0],a[1]+.44,a[2])],stone)
b.finish('05 | City terraces and pedestrian bridges',True)
def leaf(b,c,r,m):
 x,y,z=c;rx,ry,rz=r; n=9;rows=[]
 for j in range(1,5):
  ph=pi*j/5
  rows.append([(x+rx*sin(ph)*cos(tau*i/n)*rng.uniform(.87,1.12),y+ry*sin(ph)*sin(tau*i/n)*rng.uniform(.87,1.12),z+rz*cos(ph)) for i in range(n)])
 for a,c in zip(rows,rows[1:]):
  for i in range(n):j=(i+1)%n;b.face([a[i],c[i],c[j],a[j]],m)
 for i in range(n):
  j=(i+1)%n;b.face([(x,y,z+rz),rows[0][j],rows[0][i]],m);b.face([(x,y,z-rz),rows[-1][i],rows[-1][j]],m)
b=Builder()
for i in range(180):
 x=rng.uniform(-45,45);y=rng.uniform(-28,49)
 if (x/54)**2+((y-12)/50)**2>.9 or (-1<x<30 and -2<y<31):continue
 z=height(x,y)
 if z>5 or abs(x-(-8+4*sin(-y*.075)))<4:continue
 h=rng.uniform(1.3,3.2); lean=rng.uniform(-.5,.5)
 tube(b,[(x,y,z-.2),(x+lean*.3,y,z+h*.55),(x+lean,y,z+h)],.10,bronze,5)
 for j in range(4):
  a=tau*j/4+rng.random()*.3;xx=x+lean+cos(a)*h*.24;yy=y+sin(a)*h*.24
  tube(b,[(x+lean*.3,y,z+h*.55),(xx,yy,z+h)],.05,bronze,4)
  leaf(b,(xx,yy,z+h),(h*.32,h*.29,h*.20),moss)
b.finish('06 | Valley grove and branches',True)
b=Builder()
for x,y,h,r,l in [(5,12,17,2.5,-1),(13,15,25,3.2,1.5),(20,12,19,2.4,1),(6,23,21,2.7,-1.2),(16,25,28,3,1.6),(24,22,22,2.4,1),(23,4,15,2.2,.7),(11,4,13,2,-.6)]:
 for k in range(4):
  a=tau*k/4;leaf(b,(x+l+cos(a)*r*.28,y+sin(a)*r*.23,h+.28),(r*.30,r*.26,.35),moss)
b.finish('07 | Planted roof terraces',True)
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.samples=24
scene.cycles.use_denoising=True
scene.render.resolution_x=1000;scene.render.resolution_y=680;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Dark studio');scene.world=world;world.use_nodes=True
bg=world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.00152,.00243,.0056,1);bg.inputs['Strength'].default_value=.8
# Separate studio ambience from the camera-visible dark background.
nodes=world.node_tree.nodes;links=world.node_tree.links
ambient=nodes.new('ShaderNodeBackground');ambient.inputs['Color'].default_value=(.32,.42,.52,1);ambient.inputs['Strength'].default_value=.55
lightpath=nodes.new('ShaderNodeLightPath');mix=nodes.new('ShaderNodeMixShader')
links.new(lightpath.outputs['Is Camera Ray'],mix.inputs[0]);links.new(ambient.outputs[0],mix.inputs[1]);links.new(bg.outputs[0],mix.inputs[2])
links.new(mix.outputs[0],nodes.get('World Output').inputs['Surface'])
def area(name,loc,col,power,size,target):
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.color=col;data.shape='DISK';data.size=size
 o=bpy.data.objects.new(name,data);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Cyan rim',(-38,-18,40),(.10,.70,1),22000,26,(0,12,0))
area('Gold key',(28,20,52),(1,.60,.22),38000,30,(0,12,0))
sun=bpy.data.lights.new('Warm directional sun','SUN');sun.energy=2.4;sun.angle=.12;sun.color=(1,.79,.48)
so=bpy.data.objects.new('Warm directional sun',sun);scene.collection.objects.link(so)
so.rotation_euler=(Vector((0,0,0))-Vector((35,20,50))).to_track_quat('-Z','Y').to_euler()
area('Soft frontal fill',(10,-30,32),(.72,.85,1),10000,32,(0,12,0))
camdata=bpy.data.cameras.new('Exterior camera');cam=bpy.data.objects.new('Exterior camera',camdata);scene.collection.objects.link(cam);scene.camera=cam
camdata.type='ORTHO'
target=bpy.data.objects.new('Camera focus | city',None);scene.collection.objects.link(target)
constraint=cam.constraints.new('TRACK_TO');constraint.target=target;constraint.track_axis='TRACK_NEGATIVE_Z';constraint.up_axis='UP_Y'
rail=[(1,(63,-78,43),(0,12,-1),160),(36,(53,-58,39),(5,13,2),112),(72,(40,-36,32),(12,16,8),73)]
for f,pos,look,scale in rail:
 cam.location=pos;cam.keyframe_insert(data_path='location',frame=f)
 target.location=look;target.keyframe_insert(data_path='location',frame=f)
 camdata.ortho_scale=scale;camdata.keyframe_insert(data_path='ortho_scale',frame=f)
scene.frame_start=1;scene.frame_end=72;scene.render.fps=24
scene.frame_set(1)
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'wakanda-exterior.blend'))
# Flatten for a conservative browser importer. The .blend retains editable objects.
objs=[o for o in scene.objects if o.type=='MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in objs:o.select_set(True)
bpy.context.view_layer.objects.active=terrain
bpy.ops.object.convert(target='MESH')
bpy.ops.object.join()
joined=bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
joined.name='Wakanda exterior | study'
bpy.ops.export_scene.gltf(filepath=str(OUT/'wakanda-exterior.glb'),export_format='GLB',use_selection=True,export_apply=True,export_cameras=False,export_lights=False,export_animations=False)
print('EXPORTED',len(joined.data.vertices),len(joined.data.polygons),flush=True)
# Reload editable master before rendering so the joined export cannot affect the render.
bpy.ops.wm.open_mainfile(filepath=str(OUT/'wakanda-exterior.blend'))
scene=bpy.context.scene
for f in [1,36,72]:
 scene.frame_set(f);scene.render.filepath=str(OUT/('cycles-%02d.png'%f))
 bpy.ops.render.render(write_still=True)
