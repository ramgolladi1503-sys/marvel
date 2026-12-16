import bpy, math, random, struct, zlib
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,tau
p=Path(__file__).resolve().parent
rng=random.Random(142)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
# Small deterministic surface texture for the court.
def png(path):
 w=h=256;raw=bytearray()
 for y in range(h):
  raw.append(0)
  for x in range(w):
   n=rng.randrange(-12,13);raw.extend((max(0,128+n),max(0,75+n),max(0,50+n)))
 def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
png(p/'court-grain.png')
def mat(n,c,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=metal
 return m
court=mat('Weathered clay court',(.32,.14,.07));node=court.node_tree.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(p/'court-grain.png'));node.image.pack()
court.node_tree.links.new(node.outputs['Color'],court.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
line=mat('Paint',(.83,.75,.52));steel=mat('Steel',(.12,.19,.21),.65);grass=mat('Grass',(.08,.17,.06));leaf=mat('Leaves',(.13,.25,.08));wood=mat('Bark',(.13,.08,.04));skin=mat('Figure skin',(.34,.19,.12));cloth=mat('Sportswear',(.06,.17,.22));ball=mat('Basketball',(.72,.25,.035))
def box(loc,sz,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.scale=sz;o.data.materials.append(m);return o
def oval(loc,sz,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,location=loc);o=bpy.context.object;o.scale=sz;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def tube(a,b,r,m):
 v=Vector(b)-Vector(a);bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=r,depth=v.length,location=(Vector(a)+Vector(b))/2)
 o=bpy.context.object;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
def arc(x,y,r,a,b):
 pts=[(x+r*cos(a+(b-a)*i/48),y+r*sin(a+(b-a)*i/48),.081) for i in range(49)]
 for u,v in zip(pts,pts[1:]):tube(u,v,.026,line)
box((0,0,-.38),(26,19,.6),grass);box((0,0,0),(23,14,.12),court)
for y in [-6.7,6.7]:box((0,y,.071),(22.5,.065,.018),line)
for x in [-11.2,11.2,0]:box((x,0,.071),(.065,13.4,.018),line)
arc(0,0,1.8,0,tau)
for side in [-1,1]:
 x=side*11
 tube((x,0,0),(x,0,3.6),.10,steel)
 box((x,0,3.35),(.11,1.8,1.05),line)
 bpy.ops.mesh.primitive_torus_add(major_radius=.38,minor_radius=.036,location=(x-side*.58,0,3.0))
 bpy.context.object.data.materials.append(ball)
 for j in range(6):
  a=tau*j/6;tube((x-side*.58+.34*cos(a),.34*sin(a),3),(x-side*.58+.23*cos(a),.23*sin(a),2.65),.012,line)
# Chain link perimeter on the far side.
for x in range(-12,13,3):tube((x,8,0),(x,8,2.8),.055,steel)
for z in [0.2,2.7]:tube((-12,8,z),(12,8,z),.045,steel)
for x in range(-24,25):
 for sign in [-1,1]:
  a=x*.5; b=a+sign*2.5
  if -12<=b<=12:tube((a,8,.2),(b,8,2.7),.012,steel)
for i in range(32):
 x=rng.uniform(-12,12);y=rng.uniform(8.5,9.2);h=rng.uniform(1.5,3.1)
 tube((x,y,-.1),(x,y,h),.10,wood)
 for j in range(3):
  a=tau*j/3;oval((x+.45*cos(a),y+.45*sin(a),h),(.7,.65,.65),leaf)
# Original adult figure in an athletic stance, holding a basketball.
oval((0,0,1.28),(.27,.19,.38),cloth);oval((0,0,1.77),(.18,.17,.22),skin)
oval((0,0,1.94),(.18,.17,.09),wood)
for side in [-1,1]:
 hip=(side*.13,0,1.02);knee=(side*.23,-side*.13,.62);ank=(side*.28,side*.12,.17)
 tube(hip,knee,.115,cloth);tube(knee,ank,.081,skin);oval((ank[0],ank[1]-.09,.12),(.11,.22,.10),line)
 shoulder=(side*.24,0,1.52);elbow=(side*.38,-.16,1.25);hand=(side*.20,-.38,1.38)
 tube(shoulder,elbow,.085,skin);tube(elbow,hand,.072,skin);oval(hand,(.08,.08,.08),skin)
oval((0,-.43,1.42),(.22,.22,.22),ball)
def aim(o,v):o.rotation_euler=(Vector(v)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(18,-26,19));cam=bpy.context.object;aim(cam,(0,0,.7));cam.data.type='ORTHO';cam.data.ortho_scale=34
s=bpy.context.scene;s.camera=cam
for loc,col,power in [((-10,-6,16),(.08,.7,1),14000),((8,4,15),(1,.59,.23),22000)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.color=col;o.data.size=9;aim(o,(0,0,0))
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=True;s.world.color=(.025,.025,.025)
s.render.resolution_x=1200;s.render.resolution_y=816;s.render.resolution_percentage=100
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'court.blend'))
s.render.filepath=str(p/'preview.png');bpy.ops.render.render(write_still=True)
