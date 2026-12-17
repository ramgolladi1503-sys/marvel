"""Interpretive waterfall cutaway for the source setting, with no character action."""
import bpy, math, random, struct, zlib
import numpy as np
from pathlib import Path
from mathutils import Vector, noise
out=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene;rng=random.Random(180102)
def material(name,c,metal=0,rough=.7,emit=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal
 p.inputs['Roughness'].default_value=rough;p.inputs['Emission Color'].default_value=(*c,1)
 p.inputs['Emission Strength'].default_value=emit
 return m
def texture(name, kind):
 # Periodic, deterministic surface textures for Blender and the exported GLB.
 size=512
 y,x=np.mgrid[0:size,0:size]/size*math.tau
 if kind=='water':
  randoms=np.random.default_rng(18029)
  q=np.zeros((size,size))
  warp=.50*np.sin(3*x+2*y)+.35*np.cos(2*x-4*y)
  for k in range(2,42):
   for _ in range(4):
    a=int(randoms.integers(-k,k+1));b=int(randoms.integers(-k,k+1))
    q+=np.sin(a*x+b*y+randoms.uniform(0,math.tau)+warp)/k**1.15
  q=np.clip(q,-3,3)/3
  rgb=np.stack([.10+.024*q,.39+.043*q,.42+.047*q],axis=-1)
 else:
  randoms=np.random.default_rng(1802)
  q=np.zeros((size,size))
  for k in range(1,18):
   for _ in range(3):
    a,b=randoms.integers(-k,k+1,2)
    q+=np.cos(a*x+b*y+randoms.uniform(0,math.tau))/k**1.35
  q=np.clip(q,-3,3)/3
  rgb=np.stack([.31+.085*q,.34+.078*q,.28+.065*q],axis=-1)
 pixels=np.rint(np.clip(rgb,0,1)*255).astype('uint8')
 def chunk(tag,data):
  return struct.pack('!I',len(data))+tag+data+struct.pack('!I',zlib.crc32(tag+data)&0xffffffff)
 raw=b''.join(b'\0'+row.tobytes() for row in pixels)
 path=out/(name+'.png')
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!2I5B',size,size,8,2,0,0,0))
                  +chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
 image=bpy.data.images.load(str(path),check_existing=False);image.pack()
 return image
water_image=texture('water-surface','water')
rock_image=texture('basalt-surface','rock')
def apply_texture(mat,image):
 nodes=mat.node_tree.nodes;links=mat.node_tree.links
 tex=nodes.new('ShaderNodeTexImage');tex.image=image
 links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
rock=[material('Basalt '+str(i),c) for i,c in enumerate([
 (.065,.085,.08),(.10,.13,.11),(.16,.17,.13),(.21,.20,.15)])]
moss=material('Moss',(.11,.22,.055));leaf=[material('Foliage '+str(i),c) for i,c in enumerate([
 (.055,.15,.055),(.10,.23,.065),(.20,.30,.08)])]
water=material('Deep turquoise water',(.025,.23,.25),.35,.20)
foam=material('Aerated water',(.36,.64,.59),.08,.33)
apply_texture(rock[1],rock_image)
apply_texture(rock[2],rock_image)
apply_texture(water,water_image)
bark=material('Tree bark',(.14,.075,.035))
cyan=material('Cyan edge',(.01,.65,.76),.1,.25,2)
gold=material('Gold edge',(.9,.43,.045),.1,.25,2)
def mesh(name,v,f,m,smooth=False):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
 uv=me.uv_layers.new(name='Surface coordinates')
 for loop in me.loops:
  p=me.vertices[loop.vertex_index].co
  uv.data[loop.index].uv=((p.x+.27*p.z)/3,(p.y+.83*p.z)/3)
 o=bpy.data.objects.new(name,me);s.collection.objects.link(o);me.materials.append(m)
 if smooth:
  for p in me.polygons:p.use_smooth=True
 return o
def disk(name,z,r,h,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=r,depth=h,location=(0,0,z))
 o=bpy.context.object;o.name=name;o.data.materials.append(m);return o
def tube(name,points,r,m):
 v=[];f=[]
 for i,p in enumerate(points):
  p=Vector(p);t=(Vector(points[min(i+1,len(points)-1)])-Vector(points[max(0,i-1)])).normalized()
  u=t.cross(Vector((0,0,1)))
  if u.length<.01:u=t.cross(Vector((1,0,0)))
  u.normalize();w=t.cross(u).normalized()
  for j in range(5):
   a=math.tau*j/5;v.append(tuple(p+r*(u*math.cos(a)+w*math.sin(a))))
 for i in range(len(points)-1):
  for j in range(5):
   a=i*5+j;b=i*5+(j+1)%5;f.append((a,b,b+5,a+5))
 return mesh(name,v,f,m,True)
disk('Cutaway basalt',-.6,8,.95,rock[0]);disk('Pool bed',-.08,7.9,.15,rock[1])
for a,b,m in [(0,math.pi,cyan),(math.pi,math.tau,gold)]:
 tube('Luminous rim',[(8.01*math.cos(a+(b-a)*i/96),8.01*math.sin(a+(b-a)*i/96),-.27) for i in range(97)],.035,m)
v=[(0,0,.04)];f=[];segments=192;rings=48
for j in range(1,rings+1):
 r=7.65*j/rings
 for i in range(segments):
  a=math.tau*i/segments;x=r*math.cos(a);y=r*math.sin(a)
  z=.04+.012*noise.fractal(Vector((x*2,y*3,1.4)),1,2,3)
  v.append((x,y,z))
for i in range(segments):f.append((0,1+i,1+(i+1)%segments))
for j in range(rings-1):
 for i in range(segments):
  a=1+j*segments+i;b=1+j*segments+(i+1)%segments
  f.append((a,a+segments,b+segments,b))
mesh('Rippled pool surface',v,f,water,True)
# Continuous irregular cliff face with a curved horseshoe plan.
N=112;L=28;v=[];f=[]
for j in range(L+1):
 t=j/L
 for i in range(N+1):
  a=math.radians(12+156*i/N)
  n=noise.fractal(Vector((math.cos(a)*3,math.sin(a)*3,t*3)),1,2,3)
  r=5.8+1.0*t+.38*n+.12*math.sin(i*.73)
  h=(3.1+1.0*math.sin(a)+.45*math.sin(5*a)+.30*n)*t
  v.append((r*math.cos(a),r*math.sin(a),h))
for j in range(L):
 for i in range(N):
  k=j*(N+1)+i;f.append((k,k+1,k+N+2,k+N+1))
cliff=mesh('Eroded amphitheatre',v,f,rock[0])
for m in rock[1:]+[moss]:cliff.data.materials.append(m)
for p in cliff.data.polygons:
 c=p.center
 q=noise.noise(Vector((c.x*1.5,c.y*1.5,c.z*2)))
 p.material_index=4 if c.z>3.7 and q>-.2 else max(0,min(3,int(1.6+q*2)))
# Water sheets follow the front of the rock, with fine streaks and spray rings.
for cx,width,top in [(-2.7,1.05,3.7),(.1,1.75,4.3),(2.7,.85,3.6)]:
 v=[];f=[]
 for j in range(31):
  t=j/30
  for i in range(13):
   u=i/12
   x=cx+(u-.5)*width*(1+.20*(1-t))
   y=4.3+.72*t+.06*math.sin(u*19+t*4)
   z=.06+top*t
   v.append((x,y,z))
 for j in range(30):
  for i in range(12):
   k=j*13+i;f.append((k,k+1,k+14,k+13))
 mesh('Cascade sheet',v,f,water,True)
 for i in range(15):
  x=cx+(i/14-.5)*width
  pts=[(x+.024*math.sin(t*12+i),4.26+.72*t+.06*math.sin(i/14*19+t*4),.10+top*t)
       for t in [j/22 for j in range(23)]]
  tube('Cascade glint',pts,.012 if i%3 else .025,foam)
 for r in [.35,.62,.95]:
  tube('Impact ripple',[(cx+r*math.cos(math.tau*i/64),4.1+.55*r*math.sin(math.tau*i/64),.052) for i in range(65)],.012,foam)
# Rocky island shelves and broadleaf trees around the pool.
for x,y,scale in [(-5,-1,1.1),(5,-.8,1.2),(-4,-4,.8),(4,-4,.9)]:
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x,y,.05))
 o=bpy.context.object;o.name='Basalt shelf';o.scale=(scale*1.2,scale,.38);o.data.materials.append(rock[2])
 for j in range(5):
  a=math.tau*j/5;bx=x+.55*scale*math.cos(a);by=y+.45*scale*math.sin(a)
  h=rng.uniform(.9,1.7)*scale
  tube('Tree trunk',[(bx,by,.2),(bx+.08,by,h)],.055,bark)
  for k in range(4):
   q=math.tau*k/4
   pos=Vector((bx+.30*math.cos(q),by+.30*math.sin(q),h+rng.uniform(-.03,.23)))
   tube('Branch',[(bx,by,h*.65),pos],.025,bark)
   for m in leaf:
    v=[];f=[]
    for leaf_i in range(42):
     a=rng.random()*math.tau
     start=pos+Vector((rng.uniform(-.25,.25)*scale,rng.uniform(-.25,.25)*scale,rng.uniform(-.12,.16)*scale))
     d=Vector((math.cos(a),math.sin(a),rng.uniform(-.2,.7)))*rng.uniform(.09,.18)*scale
     w=Vector((-math.sin(a),math.cos(a),0))*.035*scale
     n=len(v);v.extend([tuple(start),tuple(start+d*.5-w),tuple(start+d*.5+Vector((0,0,.018))),tuple(start+d*.5+w),tuple(start+d)])
     f.extend([(n,n+1,n+2),(n,n+2,n+3),(n+1,n+4,n+2),(n+2,n+4,n+3)])
    mesh('Leaf sprays',v,f,m,True)

def area(loc,col,power,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.color=col;o.data.energy=power;o.data.size=size
 o.rotation_euler=(Vector((0,1,1))-o.location).to_track_quat('-Z','Y').to_euler()
area((4,-6,10),(1,.76,.43),3200,5);area((-7,2,7),(.22,.70,1),2200,4)
bpy.ops.object.camera_add(location=(8,-13,9));cam=bpy.context.object
cam.rotation_euler=(Vector((0,1,1))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=20;s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True
s.render.resolution_x=1440;s.render.resolution_y=900;s.render.resolution_percentage=100
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.006,1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'waterfall.blend'))
s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
