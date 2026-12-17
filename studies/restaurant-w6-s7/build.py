"""Build a held restaurant interior for the shared meal observation."""
import bpy, math, random
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene;rng=random.Random(607)
def material(name,c,metal=0,rough=.5,emit=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1)
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal
 p.inputs['Roughness'].default_value=rough;p.inputs['Emission Color'].default_value=(*c,1)
 p.inputs['Emission Strength'].default_value=emit
 return m
wood=material('Dark walnut',(.17,.065,.025));trim=material('Aged brass',(.53,.30,.09),.7,.28)
cream=material('Glazed cream tile',(.63,.49,.31),.05,.25)
tile=[material('Floor tile '+str(i),c) for i,c in enumerate([(.12,.16,.14),(.17,.21,.17),(.22,.24,.18)])]
seat=material('Oxblood upholstery',(.27,.045,.029),0,.37)
seam=material('Upholstery piping',(.48,.13,.065))
white=material('Porcelain',(.77,.70,.54),.02,.22)
glass=material('Window glass',(.065,.15,.17),.45,.19)
lamp=material('Warm lamp diffuser',(.95,.55,.22),0,.3,2.5)
dark=material('Painted iron',(.035,.043,.042),.45,.36)
food=material('Meal tones',(.43,.20,.055))
noodle=material('Warm noodles',(.68,.43,.13),0,.38)
herb=material('Herb greens',(.09,.23,.055),0,.55)
rim=material('Cutaway cyan edge',(.012,.56,.65),.2,.3,1.7)
def bowl(loc):
 x,y,z=loc
 profile=[(.07,0),(.10,.018),(.16,.06),(.19,.13),(.185,.15),(.17,.145),(.145,.07),(.08,.035)]
 v=[];f=[];n=40
 for r,h in profile:
  for i in range(n):
   a=math.tau*i/n;v.append((x+r*math.cos(a),y+r*math.sin(a),z+h))
 for j in range(len(profile)-1):
  for i in range(n):
   a=j*n+i;b=j*n+(i+1)%n;f.append((a,b,b+n,a+n))
 me=bpy.data.meshes.new('Porcelain bowl');me.from_pydata(v,[],f);me.update()
 o=bpy.data.objects.new('Porcelain bowl',me);s.collection.objects.link(o);me.materials.append(white)
 for p in me.polygons:p.use_smooth=True
 # Curved strands share a single mesh per bowl.
 v=[];f=[]
 for j in range(9):
  a0=rng.uniform(0,math.tau);rad=rng.uniform(.025,.12)
  pts=[Vector((x+rad*math.cos(a0+t*2.4),y+rad*math.sin(a0+t*2.4),z+.105+.012*math.sin(t*math.pi))) for t in [i/12 for i in range(13)]]
  start=len(v)
  for i,p in enumerate(pts):
   d=(pts[min(i+1,12)]-pts[max(i-1,0)]).normalized()
   u=d.cross(Vector((0,0,1))).normalized();w=d.cross(u).normalized()
   for k in range(5):
    q=math.tau*k/5;v.append(tuple(p+.008*(u*math.cos(q)+w*math.sin(q))))
  for i in range(12):
   for k in range(5):
    a=start+i*5+k;b=start+i*5+(k+1)%5;f.append((a,b,b+5,a+5))
 me=bpy.data.meshes.new('Meal strands');me.from_pydata(v,[],f);me.update()
 o=bpy.data.objects.new('Meal strands',me);s.collection.objects.link(o);me.materials.append(noodle)
 for p in me.polygons:p.use_smooth=True

def box(n,loc,dim,m,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  mod=o.modifiers.new('Rounded edges','BEVEL');mod.width=bevel;mod.segments=3
  o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
def cyl(n,loc,r,h,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=h,location=loc)
 o=bpy.context.object;o.name=n;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def tube(n,pts,r,m):
 for a,b in zip(pts,pts[1:]):
  v=Vector(b)-Vector(a)
  o=cyl(n,(Vector(a)+Vector(b))/2,r,v.length,m)
  o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
box('Cutaway base',(0,0,-.22),(9.3,7.2,.4),dark,.10)
box('Front edge light',(0,-3.59,-.25),(9.02,.025,.035),rim,.012)
box('Side edge light',(4.64,0,-.25),(.025,6.98,.035),rim,.012)
for i in range(18):
 for j in range(14):
  box('Glazed floor tile',(-4.25+i*.50,-3.25+j*.50,.015),(.487,.487,.06),rng.choice(tile),.008)
box('Rear wall',(0,3.48,1.85),(9.2,.18,3.7),cream,.025)
box('Side wall',(-4.52,0,1.85),(.18,6.9,3.7),cream,.025)
for row in range(7):
 z=.15+row*.22
 for i in range(31):
  x=-4.4+i*.29
  box('Rear ceramic tile',(x,3.365,z),(.28,.035,.205),cream,.008)
for z in [.12,1.55,3.55]:
 box('Rear trim',(0,3.29,z),(9,.12,.10),wood,.02)
 box('Side trim',(-4.38,0,z),(.12,6.7,.10),wood,.02)
# Repeated storefront windows and fluted pilasters.
for x in [-2.9,0,2.9]:
 box('Window casing',(x,3.27,2.53),(2.50,.20,1.83),wood,.045)
 box('Window pane',(x,3.15,2.54),(2.26,.06,1.57),glass,.02)
 for dx in [-.73,0,.73]:
  box('Mullion',(x+dx,3.09,2.54),(.045,.08,1.57),trim,.008)
 box('Transom',(x,3.09,2.84),(2.25,.08,.06),trim,.008)
 box('Window sill',(x,3.06,1.65),(2.56,.45,.11),wood,.02)
for y in [-2.1,.1,2.1]:
 box('Side panel',(-4.37,y,2.55),(.14,1.8,1.75),wood,.04)
 box('Side glazing',(-4.28,y,2.55),(.05,1.60,1.52),glass,.02)
# Booth seating along the back wall.
for x in [-2.9,0,2.9]:
 box('Banquette base',(x,2.68,.28),(2.45,.75,.50),wood,.04)
 box('Seat cushion',(x,2.62,.57),(2.42,.80,.18),seat,.08)
 box('Upholstered back',(x,2.99,.99),(2.42,.19,.79),seat,.08)
 for dx in [-.9,-.45,0,.45,.9]:
  box('Stitched channel',(x+dx,2.88,1.01),(.025,.035,.59),seam,.012)
# Shared tables and place settings. No character positions are implied.
for x,y in [(-2.9,1.45),(0,1.45),(2.9,1.45),(-1.4,-1.6),(1.6,-1.6)]:
 cyl('Table foot',(x,y,.12),.37,.12,dark)
 cyl('Pedestal',(x,y,.47),.095,.68,trim)
 box('Table top',(x,y,.84),(1.65,1.05,.12),wood,.09)
 for dx,dy in [(-.44,0),(.44,0)]:
  cyl('Plate',(x+dx,y+dy,.927),.22,.036,white)
  bowl((x+dx,y+dy,.95))
  cyl('Cup',(x+dx,y+.32,1.01),.08,.18,white)
 box('Napkin',(x,y-.30,.923),(.23,.18,.018),cream,.01)
 if y<0:
  for dx in [-.55,.55]:
   box('Chair seat',(x+dx,y-.85,.47),(.46,.44,.12),seat,.05)
   for lx in [-.16,.16]:
    box('Chair leg',(x+dx+lx,y-.85,.24),(.045,.32,.44),dark,.01)
# Pendant shades and warm illumination.
for x,y in [(-2.9,1.45),(0,1.45),(2.9,1.45),(-1.4,-1.6),(1.6,-1.6)]:
 cyl('Pendant cable',(x,y,3.35),.018,.65,dark)
 bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=.38,radius2=.15,depth=.26,location=(x,y,2.92))
 bpy.context.object.name='Pendant shade';bpy.context.object.data.materials.append(trim)
 cyl('Diffuser',(x,y,2.78),.32,.035,lamp)
def area(loc,col,power,size,target):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object
 o.data.color=col;o.data.energy=power;o.data.size=size
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area((1,-4,8),(1,.72,.40),2500,5,(0,0,0))
area((-5,1,5),(.20,.68,1),1400,4,(0,0,1))
bpy.ops.object.camera_add(location=(9,-13,10));cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,1.1))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=18;s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True
s.render.resolution_x=1440;s.render.resolution_y=900;s.render.resolution_percentage=100
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.006,1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'restaurant.blend'))
s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
