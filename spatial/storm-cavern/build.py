"""Original interpretive storm cavern for w2-s4. Blender 5.3."""
import bpy,bmesh,hashlib,random,math
from mathutils import Vector, noise as mn
from pathlib import Path
from math import sin,cos,pi,tau
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
assert hashlib.sha256((ROOT/'models/set_cavern.glb').read_bytes()).hexdigest()=='96d39304b3c3d7fb33dfcf9748f4dff40dffcf79cc2fa2a06a1cf98bbf7d7d60'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def material(name,col,rough,metal=0,tex=None):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1)
 p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if tex:
  for kind in ['color','normal']:
   im=bpy.data.images.load(str(OUT/'textures'/(tex+'-'+kind+'.png')),check_existing=True)
   n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im
   if kind=='color':m.node_tree.links.new(n.outputs['Color'],p.inputs['Base Color'])
   else:
    im.colorspace_settings.name='Non-Color';nm=m.node_tree.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.48
    m.node_tree.links.new(n.outputs['Color'],nm.inputs['Color']);m.node_tree.links.new(nm.outputs['Normal'],p.inputs['Normal'])
 return m
rock=material('Wet basalt',(.11,.13,.14),.48,.08,'basalt')
dry=material('Dry sediment',(.2,.15,.10),.86,0,'sediment')
water=material('Rain pools',(.07,.15,.17),.16,.38,'water')
seam=material('Mineral seams',(.24,.22,.17),.70,.1)
ripple=material('Rain ripples',(.23,.38,.40),.20,.4)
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
rng=random.Random(618)
def noise(x,y,z):
 p=Vector((x,y,z))
 return (mn.noise(p,noise_basis='PERLIN_ORIGINAL')
         +.48*mn.noise(p*2.3,noise_basis='PERLIN_ORIGINAL')
         +.22*mn.noise(p*5.1,noise_basis='PERLIN_ORIGINAL'))
# A continuous eroded vault with uneven transverse strata.
b=Batch();rows=[];N=96;K=100
for j in range(K+1):
 y=-7.4+16.0*j/K
 rx=5.6-1.5*(j/K)+.48*sin(y*.8)
 rz=6.1-1.7*(j/K)+.45*sin(y*.57)
 row=[]
 for i in range(N+1):
  t=pi*i/N;x=rx*cos(t)+.58*sin(y*.39)*sin(t);z=rz*sin(t)-.24
  d=noise(x*.38,y*.42,z*.38)
  stratum=.065*sin(z*8.7+y*.65+noise(x,y,z)*3)
  x+=(1.25*d+stratum)*cos(t);z+=(1.12*d+stratum)*sin(t)
  row.append((x,y+.18*d,z))
 rows.append(row)
for a,c in zip(rows,rows[1:]):
 for i in range(N):b.face([a[i],a[i+1],c[i+1],c[i]],rock)
b.finish('01 | Continuous eroded vault',True)
# Broken back wall closes the shelter.
b=Batch();grid=[]
for j in range(39):
 z=-.45+j*.16;row=[]
 for i in range(65):
  x=-5.2+i*.1625;y=8.4+.38*noise(x*.8,4,z*.9)+.18*sin(z*6)
  row.append((x,y,z))
 grid.append(row)
for a,c in zip(grid,grid[1:]):
 for i in range(64):b.face([a[i],c[i],c[i+1],a[i+1]],rock)
b.finish('02 | Back wall',True)
# Irregular rock mass at the mouth and floor edges. Layered faces avoid uniform spheres.
def boulder(b,x,y,z,rx,ry,rz,m):
 phase=rng.random()*tau;n=13;rings=[]
 for j in range(1,7):
  t=pi*j/7;ring=[]
  for i in range(n):
   a=tau*i/n;v=1+.17*noise(cos(a)*3+phase,sin(a)*3,j*.4)+rng.uniform(-.06,.06)
   ring.append((x+rx*sin(t)*cos(a)*v,y+ry*sin(t)*sin(a)*v,z+rz*cos(t)*v))
  rings.append(ring)
 for a,c in zip(rings,rings[1:]):
  for i in range(n):q=(i+1)%n;b.face([a[i],c[i],c[q],a[q]],m)
 for i in range(n):
  q=(i+1)%n;b.face([(x,y,z+rz),rings[0][i],rings[0][q]],m);b.face([(x,y,z-rz),rings[-1][q],rings[-1][i]],m)
b=Batch()
for side in [-1,1]:
 for j in range(38):
  y=rng.uniform(-8.2,8);x=side*rng.uniform(3.5,5.4)
  boulder(b,x,y,rng.uniform(-.2,.6),rng.uniform(.34,.96),rng.uniform(.45,1.3),rng.uniform(.30,1.0),rock)
for j in range(16):
 x=rng.uniform(-4,4);y=rng.uniform(6.9,8.4)
 boulder(b,x,y,.15,rng.uniform(.5,1.1),rng.uniform(.4,.9),rng.uniform(.25,.65),rock)
b.finish('03 | Fractured rock shelves',True)
# Uneven continuous sediment floor.
b=Batch();rows=[]
for j in range(111):
 y=-10+j*18.8/110;row=[]
 for i in range(81):
  x=-6.8+i*13.6/80
  z=-.14+.065*noise(x*.7,y*.7,0)+.028*sin(x*4+y*3)
  row.append((x,y,z))
 rows.append(row)
for a,c in zip(rows,rows[1:]):
 for i in range(80):b.face([a[i],a[i+1],c[i+1],c[i]],dry)
b.finish('04 | Sediment floor',True)
# Raised, dry sheltered shelf and scattered sediment fragments.
b=Batch()
# A low, continuous shelf emerges from the sediment with irregular eroded margins.
rows=[]
for j in range(41):
 y=1.25+j*4.9/40;row=[]
 for i in range(61):
  x=-3.4+i*6.8/60
  r=(x/3.3)**2+((y-3.7)/2.3)**2
  edge=max(0,min(1,(1.1-r)*2.7))
  z=-.23+edge*(.49+.08*noise(x*.8,y*.8,0))
  row.append((x,y,z))
 rows.append(row)
for a,c in zip(rows,rows[1:]):
 for i in range(60):b.face([a[i],a[i+1],c[i+1],c[i]],dry)
for j in range(360):
 x=rng.uniform(-4.4,4.4);y=rng.uniform(-8,7)
 if abs(x)<2.5 and y>-.5 and rng.random()<.8:continue
 r=rng.uniform(.025,.12)
 boulder(b,x,y,-.07,r,r*rng.uniform(.7,1.8),r*rng.uniform(.4,.9),rock if j%3 else dry)
b.finish('05 | Dry ledge and scree',True)
# Rain pools, with irregular shorelines and actual concentric ripple geometry.
b=Batch()
for x,y,rx,ry in [(-2.4,-6.7,1.5,1.3),(1.9,-6.5,1.55,1.2),(-.3,-4.5,1.6,.72)]:
 pts=[]
 for i in range(64):
  a=tau*i/64;v=1+.08*sin(5*a)+.045*sin(11*a)
  pts.append((x+rx*v*cos(a),y+ry*v*sin(a),-.042))
 for i in range(64):q=(i+1)%64;b.face([(x,y,-.042),pts[i],pts[q]],water)
 for k in range(6):
  a=rng.random()*tau;r=rng.uniform(0,.55)
  xx=x+rx*r*cos(a);yy=y+ry*r*sin(a)
  for rad in [.055,.10,.16]:
   b.tube([(xx+rad*cos(tau*i/24),yy+rad*sin(tau*i/24),-.035) for i in range(25)],.005,ripple,4)
b.finish('06 | Entrance pools and rain rings')
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1100;scene.render.resolution_y=700;scene.render.resolution_percentage=100
world=bpy.data.worlds.new('Storm ambience');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(.12,.20,.28,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.38
def area(name,loc,col,power,size,target):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=col;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Overcast entrance',(-1,-10,5.5),(.60,.76,.91),4500,7,(0,1,1.2))
area('Cool reflected fill',(3,-5,3.6),(.54,.71,.88),700,4,(0,3,2))
area('Warm mineral bounce',(-2,2,4.2),(1,.57,.29),850,3,(0,4,1))
camdata=bpy.data.cameras.new('Cavern camera');camdata.lens=40
cam=bpy.data.objects.new('Cavern camera',camdata);scene.collection.objects.link(cam);scene.camera=cam
focus=bpy.data.objects.new('Focus | sheltered ledge',None);scene.collection.objects.link(focus)
con=cam.constraints.new('TRACK_TO');con.target=focus;con.track_axis='TRACK_NEGATIVE_Z';con.up_axis='UP_Y'
rail=[(1,(5,-18,5),(0,-1,2.4)),(71,(2,-13,3.1),(0,2.8,1.3)),(108,(.7,-10.5,2.5),(0,3.6,1.0))]
for f,pos,look in rail:
 cam.location=pos;cam.keyframe_insert(data_path='location',frame=f)
 focus.location=look;focus.keyframe_insert(data_path='location',frame=f)
scene.frame_start=1;scene.frame_end=108;scene.render.fps=24;scene.frame_set(1)
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'storm-cavern.blend'))
objs=[o for o in scene.objects if o.type=='MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in objs:o.select_set(True)
bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join()
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.export_scene.gltf(filepath=str(OUT/'storm-cavern.glb'),export_format='GLB',use_selection=True,export_cameras=False,export_lights=False,export_animations=False)
bpy.ops.wm.open_mainfile(filepath=str(OUT/'storm-cavern.blend'))
scene=bpy.context.scene
for f in [1,71,108]:
 scene.frame_set(f);scene.render.filepath=str(OUT/('cycles-%03d.png'%f));bpy.ops.render.render(write_still=True)
