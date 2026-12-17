"""Build an interpretive Hong Kong street and an alternate reassembly state."""
import bpy, math, random
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
def mat(name,c,metal=0,emit=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1)
 p.inputs['Roughness'].default_value=.48;p.inputs['Metallic'].default_value=metal
 if emit:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
 return m
wall=[mat('Plaster '+str(i),c) for i,c in enumerate([(.39,.23,.16),(.19,.34,.34),(.42,.35,.24),(.32,.25,.30)])]
trim=mat('Stone trim',(.51,.43,.32));metal=mat('Oxidized metal',(.12,.19,.19),.55)
glass=mat('Window glazing',(.035,.13,.18),.55);road=mat('Roadway',(.09,.105,.115))
pave=mat('Paving',(.28,.27,.23));line=mat('Paving joints',(.14,.14,.12))
warm=mat('Warm interiors',(.85,.49,.18),.1,1.1)
cyan=mat('Cyan edge',(.01,.65,.74),.2,2.0);gold=mat('Gold edge',(.92,.41,.05),.2,2.0)
def box(n,loc,dim,m,bev=.015):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.scale=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bev:
  mod=o.modifiers.new('Chamfer','BEVEL');mod.width=bev;mod.segments=2
  bpy.ops.object.modifier_apply(modifier=mod.name)
 return o
def arc(r,z,m):
 v=[];f=[]
 for i in range(97):
  a=r[0]+(r[1]-r[0])*i/96
  for zz in [z,z+.04]:v.append((7.15*math.cos(a),6.0*math.sin(a),zz))
 for i in range(96):f.append((2*i,2*i+2,2*i+3,2*i+1))
 me=bpy.data.meshes.new('Edge');me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new('Edge',me);s.collection.objects.link(o);me.materials.append(m)
bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=1,depth=.75,location=(0,0,-.39))
o=bpy.context.object;o.name='Cutaway';o.scale=(7.1,5.95,1);o.data.materials.append(metal)
bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=1,depth=.16,location=(0,0,-.07))
o=bpy.context.object;o.scale=(7.1,5.95,1);o.data.materials.append(road)
arc((0,math.pi),-.20,cyan);arc((math.pi,math.tau),-.20,gold)
for x in [-3.2,3.2]:
 box('Sidewalk',(x,0,.06),(2.5,8,.15),pave)
 for j in range(-8,9):
  box('Paving seam',(x,j*.45,.14),(2.45,.014,.008),line,0)
for j in range(-5,6):
 box('Road marking',(0,j*.85,.02),(.045,.38,.012),trim,0)
# Two rows of narrow, varied shop houses with recessed windows and balconies.
for side in [-1,1]:
 for j in range(4):
  y=-2.8+j*1.9;x=side*4.12;h=3.2+((j+(side>0))%3)*.72;m=wall[(j+(side>0))%4]
  box('Shop house',(x,y,h/2+.15),(1.75,1.82,h),m,.04)
  box('Roof cornice',(x,y,h+.16),(1.95,1.95,.18),trim)
  box('Roof parapet',(x,y,h+.34),(1.76,1.78,.22),m)
  front=x-side*.9
  box('Shop opening',(front,y,.95),(.06,1.48,1.55),glass)
  box('Awning',(front-side*.32,y,1.73),(.72,1.75,.12),metal)
  for z in [2.35,3.12,3.89,4.66]:
   if z>h-.1:continue
   box('Window surround',(front,y,z),(.09,1.52,.65),trim)
   box('Window',(front-side*.055,y,z),(.04,1.32,.51),glass)
   for dy in [-.42,0,.42]:
    box('Mullion',(front-side*.08,y+dy,z),(.04,.028,.53),metal,0)
   box('Balcony ledge',(front-side*.18,y,z-.34),(.44,1.65,.08),trim)
   for k in range(7):
    box('Balcony baluster',(front-side*.37,y-.69+k*.23,z-.17),(.03,.03,.28),metal,0)
   box('Balcony rail',(front-side*.37,y,z-.03),(.04,1.52,.04),metal,0)
  box('Facade light',(front-side*.05,y,1.5),(.04,.53,.07),warm)
# A rear intersection and overhead architectural details frame the street.
box('End facade',(0,3.8,1.7),(4.8,.8,3.4),wall[2])
for x in [-1.8,-.9,0,.9,1.8]:
 for z in [1,2.35]:
  box('End window',(x,3.37,z),(.63,.08,.81),glass)
# Layered shopfront details and rooftop services.
oxide=mat('Deep teal shutters',(.065,.20,.19),.38)
red=mat('Faded vermilion',(.48,.13,.085))
cloth=mat('Canvas ochre',(.65,.42,.17))
concrete=mat('Weathered concrete',(.29,.30,.26))
leaf=mat('Potted leaves',(.11,.25,.12))
def cylinder(n,loc,r,depth,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=depth,location=loc)
 o=bpy.context.object;o.name=n;o.data.materials.append(m);return o
for side in [-1,1]:
 for j in range(4):
  y=-2.8+j*1.9;x=side*4.12;h=3.2+((j+(side>0))%3)*.72
  front=x-side*.9
  # Sliding shutters, street-level frames and alternating fabric awnings.
  for k in range(12):
   box('Shutter slat',(front-side*.045,y,.28+k*.112),(.035,1.39,.026),oxide,0)
  for dy in [-.76,.76]:
   box('Door jamb',(front-side*.08,y+dy,.96),(.12,.065,1.62),trim)
  for k in range(9):
   box('Awning stripe',(front-side*.34,y-.76+k*.19,1.81),(.75,.185,.055),
       cloth if k%2 else (red if j%2 else oxide),.01)
  box('Sign fascia',(front-side*.07,y,1.99),(.14,1.53,.22),red if j%2 else oxide)
  for k in range(5):
   box('Fascia inset',(front-side*.15,y-.50+k*.25,1.99),(.025,.13,.045),trim,0)
  for z in [2.35,3.12,3.89,4.66]:
   if z>h-.1:continue
   box('Air conditioning casing',(front-side*.17,y+.51,z-.22),(.31,.32,.24),concrete)
   for k in range(4):
    box('Vent grille',(front-side*.33,y+.51,z-.30+k*.05),(.015,.24,.014),metal,0)
  cylinder('Roof water tank',(x,y,h+.66),.26,.52,metal)
  cylinder('Tank cap',(x,y,h+.94),.28,.06,trim)
  # Narrow downpipes and brackets give the facades a consistent scale.
  cylinder('Rain pipe',(front-side*.10,y+.86,h/2),.032,h,metal)
  for z in [.35,1.8,3.0]:
   box('Pipe bracket',(front-side*.08,y+.86,z),(.16,.09,.04),trim,0)
  px=front-side*.46;py=y+.68
  cylinder('Terracotta planter',(px,py,.26),.13,.26,red)
  for k in range(5):
   a=k*math.tau/5
   bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=4,radius=1,
      location=(px+.07*math.cos(a),py+.07*math.sin(a),.48))
   o=bpy.context.object;o.name='Potted leaf';o.scale=(.045,.055,.18)
   o.rotation_euler=(.32*math.sin(a),.32*math.cos(a),0);o.data.materials.append(leaf)
# Cables hang across the street, following a shallow catenary.
for y,z in [(-.8,3.25),(1.5,3.75)]:
 for k in range(20):
  x1=-3.25+6.5*k/20;x2=-3.25+6.5*(k+1)/20
  z1=z-.32*math.sin(math.pi*k/20);z2=z-.32*math.sin(math.pi*(k+1)/20)
  a=Vector((x1,y,z1));b=Vector((x2,y,z2))
  o=box('Suspended cable',(a+b)/2,(.018,.018,(b-a).length+.01),metal,0)
  o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
# Reassembly fragments are isolated in a named collection for separate export.
coll=bpy.data.collections.new('Reassembly fragments');s.collection.children.link(coll)
rng=random.Random(147)
for j in range(55):
 o=box('Suspended masonry',(rng.uniform(-1.8,1.8),rng.uniform(-2.8,3.0),rng.uniform(.55,3.6)),
       (rng.uniform(.07,.26),rng.uniform(.08,.24),rng.uniform(.06,.22)),wall[j%4],.01)
 o.rotation_euler=[rng.random() for _ in range(3)]
 for c in list(o.users_collection):c.objects.unlink(o)
 coll.objects.link(o)
def area(loc,c,p,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.color=c;o.data.energy=p;o.data.size=size
 o.rotation_euler=(-o.location+Vector((0,0,1))).to_track_quat('-Z','Y').to_euler()
area((5,-7,10),(1,.72,.42),2200,5);area((-7,2,7),(.28,.7,1),1600,4)
bpy.ops.object.camera_add(location=(8,-12,10));cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,1.3))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=18;s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True
s.render.resolution_x=1200;s.render.resolution_y=800;s.render.resolution_percentage=100
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.006,1)
coll.hide_render=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'street.blend'))
s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
