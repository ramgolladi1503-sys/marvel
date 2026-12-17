"""Interpretive Oakland community outreach exterior. Exact site details remain unverified."""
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
# Rectilinear plaza joints clipped to the circular presentation base.
for i in range(-9,10):
 x=i*.70
 extent=math.sqrt(6.92**2-x*x)
 tube('Paving joint',[(x,-extent,.004),(x,extent,.004)],.008,dark,4)
 for j in range(-9,10):
  y=j*.70+(.35 if i%2 else 0)
  if x*x+y*y<6.8**2 and (x+.7)**2+y*y<6.8**2:
   tube('Paving cross joint',[(x,y,.004),(x+.7,y,.004)],.008,dark,4)
# Low-rise Oakland community building. This is an interpretation of the source
# location, not a surveyed reconstruction. Front faces negative Y.
brick=[mat('Terracotta masonry '+str(i),c) for i,c in enumerate([
 (.34,.105,.055),(.42,.15,.08),(.29,.085,.048),(.38,.12,.065)])]
trim=mat('Painted cream concrete',(.62,.52,.37))
steel=mat('Painted storefront metal',(.055,.13,.15),.55,.32)
wood=mat('Oiled timber',(.26,.13,.055))
window=mat('Blue grey storefront glass',(.045,.13,.17),.35,.17)
soil=mat('Planter soil',(.10,.065,.033))
def box(n,loc,dim,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
 o=bpy.context.object;o.name=n;o.dimensions=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(m)
 return o
def facade(cx,cy,width,depth,height):
 box('Masonry volume',(cx,cy,height/2),(width,depth,height),brick[0])
 front=cy-depth/2-.02
 # Shallow coursed brickwork on the street elevation.
 for row in range(int(height/.19)):
  z=.11+row*.19
  for col in range(int(width/.43)+1):
   x0=cx-width/2+col*.43-(.215 if row%2 else 0)
   left=max(cx-width/2,x0);right=min(cx+width/2,x0+.414)
   if right>left:
    box('Brick face',((left+right)/2,front,z),(right-left,.035,.168),rng.choice(brick))
 for z in [.16,height-.12]:
  box('Stone course',(cx,cy,z),(width+.12,depth+.12,.16),trim)
 box('Roof membrane',(cx,cy,height+.025),(width,depth,.08),dark)
 for y in [cy-depth/2,cy+depth/2]:
  box('Parapet',(cx,y,height+.20),(width+.10,.16,.36),brick[1])
 for x in [cx-width/2,cx+width/2]:
  box('Parapet',(x,cy,height+.20),(.16,depth,.36),brick[1])
 return front
front=facade(0,2.4,7.6,3.1,3.35)
for x in [-2.9,-1.65,1.65,2.9]:
 box('Window surround',(x,front-.05,1.85),(1.10,.14,1.65),trim)
 box('Inset glazing',(x,front-.14,1.85),(.94,.06,1.47),window)
 box('Window mullion',(x,front-.19,1.85),(.045,.07,1.48),steel)
 box('Window transom',(x,front-.19,2.18),(.96,.07,.045),steel)
 box('Window sill',(x,front-.18,1.00),(1.14,.32,.10),trim)
box('Entrance surround',(0,front-.06,1.22),(1.85,.18,2.44),trim)
box('Double glazed doors',(0,front-.18,1.16),(1.60,.08,2.25),window)
box('Door stile',(0,front-.24,1.16),(.06,.08,2.25),steel)
for x in [-.16,.16]:
 tube('Door pull',[(x,front-.32,.91),(x,front-.32,1.29)],.022,gold)
box('Entry canopy',(0,front-.62,2.62),(2.65,1.34,.14),steel)
for x in [-1.1,1.1]:
 tube('Canopy brace',[(x,front-.05,2.1),(x,front-1.15,2.55)],.035,steel)
box('Entry paving',(0,front-1.0,.04),(2.8,2.0,.08),trim)
# Side annex and roof vents lend the civic block a low urban silhouette.
facade(-4.35,2.0,1.5,2.5,2.65)
for x in [-2.3,2.2]:
 box('Rooftop ventilation housing',(x,2.6,3.62),(.70,.62,.42),steel)
 for j in range(4):
  box('Vent louvre',(x,2.29,3.48+j*.085),(.58,.05,.026),trim)
# Courtyard benches, planters and branching shade trees.
for x in [-2.6,2.6]:
 for dx in [-.55,.55]:
  box('Bench leg',(x+dx,-2.0,.22),(.10,.50,.44),steel)
 for j in range(4):
  box('Bench slat',(x,-2.22+j*.15,.46),(1.55,.11,.09),wood)
for x,y in [(-5,-.8),(5,-.8),(-4.4,-3.6),(4.4,-3.6)]:
 cylinder('Tree planter',(x,y,.14),.65,.28,trim)
 cylinder('Soil',(x,y,.29),.55,.04,soil)
 tube('Tree trunk',[(x,y,.3),(x+.08,y,1.25),(x-.08,y,1.85)],.10,wood)
 for j in range(9):
  a=math.tau*j/9
  ex=x+math.cos(a)*rng.uniform(.45,.85);ey=y+math.sin(a)*rng.uniform(.45,.85)
  ez=rng.uniform(1.85,2.5)
  tube('Branch',[(x+.05,y,1.15),(ex,ey,ez)],.045,wood)
  for tone,m in enumerate(leaf):
   v=[];f=[]
   for k in range(55):
    ang=rng.random()*math.tau
    start=Vector((ex+rng.uniform(-.34,.34),ey+rng.uniform(-.34,.34),ez+rng.uniform(-.23,.23)))
    d=Vector((math.cos(ang),math.sin(ang),rng.uniform(-.4,.6)))*rng.uniform(.09,.20)
    w=Vector((-math.sin(ang),math.cos(ang),0))*.043
    n=len(v);v.extend([tuple(start),tuple(start+d*.5-w),tuple(start+d*.5+Vector((0,0,.02))),tuple(start+d*.5+w),tuple(start+d)])
    f.extend([(n,n+1,n+2),(n,n+2,n+3),(n+1,n+4,n+2),(n+2,n+4,n+3)])
   mesh('Broadleaf foliage',v,f,m)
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
