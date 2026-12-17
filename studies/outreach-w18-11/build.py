"""Interpretive civic pavilion for the outreach beat. Site details remain unverified."""
import bpy, math, random
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
rng=random.Random(1811)
def mat(n,c,metal=0,rough=.5,emit=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1)
 p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if emit:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
 return m
stone=mat('Warm stone',(.39,.34,.25));dark=mat('Basalt',(.065,.09,.09))
gold=mat('Woven bronze',(.58,.34,.095),.65,.27)
glass=mat('Deep teal glazing',(.04,.18,.20),.52,.20)
leaf=[mat('Canopy '+str(i),c) for i,c in enumerate([(.08,.22,.10),(.18,.32,.10),(.24,.37,.13)])]
light=mat('Cyan edge',(.015,.68,.78),.2,.28,2)
warm=mat('Gold edge',(.9,.45,.055),.2,.28,2)
def mesh(n,v,f,m,smooth=False):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update()
 o=bpy.data.objects.new(n,me);s.collection.objects.link(o);me.materials.append(m)
 if smooth:
  for p in me.polygons:p.use_smooth=True
 return o
def cylinder(n,loc,r,h,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=h,location=loc)
 o=bpy.context.object;o.name=n;o.data.materials.append(m);return o
def tube(n,points,r,m,sides=6):
 v=[];f=[]
 for i,p in enumerate(points):
  p=Vector(p);t=Vector(points[min(i+1,len(points)-1)])-Vector(points[max(i-1,0)])
  t.normalize();u=t.cross(Vector((0,0,1)))
  if u.length<.01:u=t.cross(Vector((1,0,0)))
  u.normalize();w=t.cross(u).normalized()
  for j in range(sides):
   a=math.tau*j/sides;v.append(tuple(p+r*(u*math.cos(a)+w*math.sin(a))))
 for i in range(len(points)-1):
  for j in range(sides):
   a=i*sides+j;b=i*sides+(j+1)%sides;f.append((a,b,b+sides,a+sides))
 return mesh(n,v,f,m,True)
def circle(x,y,z,r,n=128):
 return [(x+r*math.cos(math.tau*i/n),y+r*math.sin(math.tau*i/n),z) for i in range(n+1)]
cylinder('Cutaway stone',(0,0,-.57),7,.85,dark)
cylinder('Civic deck',(0,0,-.10),7,.18,stone)
for a,b,m in [(0,math.pi,light),(math.pi,math.tau,warm)]:
 tube('Luminous rim',[(7.01*math.cos(a+(b-a)*i/96),7.01*math.sin(a+(b-a)*i/96),-.24) for i in range(97)],.035,m)
for r in [1.0,1.7,2.4,3.1,3.8,4.5,5.2,5.9,6.6]:
 tube('Paving joint',circle(0,0,.003,r),.012,dark,4)
for i in range(48):
 a=math.tau*i/48
 tube('Radial joint',[(r*math.cos(a),r*math.sin(a),.005) for r in [1,6.8]],.009,dark,4)
# Tapered glazed pavilions with a crossing bronze lattice.
for cx,cy,r,h in [(-2.65,1.4,1.32,3.5),(0,2.45,1.55,4.5),(2.65,1.4,1.32,3.5)]:
 cylinder('Pavilion foundation',(cx,cy,.12),r*1.12,.24,stone)
 def radius(t):return r*(.78+.23*math.sin(math.pi*t)-.10*t)
 v=[];f=[];N=64;L=20
 for j in range(L+1):
  t=j/L;rr=radius(t)
  for i in range(N):
   a=math.tau*i/N;v.append((cx+rr*math.cos(a),cy+rr*math.sin(a),.24+h*t))
 for j in range(L):
  for i in range(N):
   a=j*N+i;b=j*N+(i+1)%N;f.append((a,b,b+N,a+N))
 mesh('Curved glazing',v,f,glass,True)
 for sign in [-1,1]:
  for i in range(18):
   points=[]
   for j in range(33):
    t=j/32;a=math.tau*i/18+sign*t*1.15;rr=radius(t)+.035
    points.append((cx+rr*math.cos(a),cy+rr*math.sin(a),.24+h*t))
   tube('Crossing bronze rib',points,.023,gold,5)
 for t in [0,.25,.50,.75,1]:
  tube('Horizontal band',circle(cx,cy,.24+h*t,radius(t)+.04,80),.03,gold)
 cylinder('Crown',(cx,cy,h+.28),radius(1)*1.08,.12,gold)
# Open gathering canopy and radial seating.
for i in range(12):
 a=math.tau*i/12;x=1.85*math.cos(a);y=-2.1+1.85*math.sin(a)
 tube('Canopy column',[(x,y,.06),(x,y,2.35)],.055,gold)
for i in range(24):
 a=math.tau*i/24
 points=[(1.98*(1-t)*math.cos(a),-2.1+1.98*(1-t)*math.sin(a),2.35+.63*math.sin(t*math.pi/2)) for t in [j/16 for j in range(17)]]
 tube('Canopy rib',points,.035,gold)
for r in [.5,1,1.5,1.98]:
 tube('Canopy weave',circle(0,-2.1,2.35+.63*math.sin((1-r/1.98)*math.pi/2),r,80),.025,gold)
for side in [-1,1]:
 for j in range(4):
  x=side*(2.5+.45*j);y=-2.7+.18*j
  cylinder('Seat support',(x,y,.20),.10,.40,dark)
  cylinder('Round seat',(x,y,.43),.24,.10,stone)
# Planted margins use individual curved leaves in grouped meshes.
for side in [-1,1]:
 for j in range(4):
  x=side*(4.9+.18*(j%2));y=-1.9+j*1.25
  cylinder('Planter',(x,y,.13),.43,.26,stone)
  tube('Trunk',[(x,y,.2),(x+.06,y,1.1)],.045,dark)
  for tone,m in enumerate(leaf):
   v=[];f=[]
   for k in range(38):
    a=rng.random()*math.tau;z=rng.uniform(.85,1.35)
    start=Vector((x+.08*math.cos(a),y+.08*math.sin(a),z))
    d=Vector((math.cos(a),math.sin(a),rng.uniform(-.2,.6)))*rng.uniform(.18,.48)
    w=Vector((-math.sin(a),math.cos(a),0))*rng.uniform(.025,.06)
    n=len(v)
    for t in [0,.33,.67,1]:
     c=start+d*t+Vector((0,0,.07*math.sin(math.pi*t)));q=math.sin(math.pi*t)
     v.extend([tuple(c-w*q),tuple(c+Vector((0,0,.01*q))),tuple(c+w*q)])
    for q in range(3):
     a0=n+q*3;f.extend([(a0,a0+3,a0+4,a0+1),(a0+1,a0+4,a0+5,a0+2)])
   mesh('Leaf canopy',v,f,m,True)
def area(loc,c,p,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.color=c;o.data.energy=p;o.data.size=size
 o.rotation_euler=(-o.location+Vector((0,0,1))).to_track_quat('-Z','Y').to_euler()
area((5,-7,10),(1,.75,.42),2600,5);area((-7,1,7),(.25,.72,1),1700,4)
bpy.ops.object.camera_add(location=(8,-13,9));cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,1))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=18;s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True
s.render.resolution_x=1200;s.render.resolution_y=800;s.render.resolution_percentage=100
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.006,1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'outreach.blend'))
s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
