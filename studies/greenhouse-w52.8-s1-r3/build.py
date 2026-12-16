import bpy,math,random
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(name,c,metal=0,alpha=1):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,alpha);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.38
 n=m.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=45
 b=m.node_tree.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.16;b.inputs['Distance'].default_value=.03
 m.node_tree.links.new(n.outputs['Fac'],b.inputs['Height']);m.node_tree.links.new(b.outputs['Normal'],p.inputs['Normal'])
 return m
iron=mat('Patinated iron',(.034,.115,.095),.65)
brass=mat('Brass fittings',(.55,.29,.08),.7)
soil=mat('Rich soil',(.09,.038,.014))
stone=mat('Limestone',(.26,.19,.10))
leaf=mat('Sage foliage',(.07,.25,.12))
lime=mat('New growth',(.22,.38,.09))
clay=mat('Terracotta',(.36,.10,.045))
def box(n,loc,dim,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 b=o.modifiers.new('Rounded edges','BEVEL');b.width=.025;b.segments=2
 o.modifiers.new('Normals','WEIGHTED_NORMAL')
def tube(n,pts,r,m):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.resolution_u=12;cu.bevel_resolution=2
 sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,co in zip(sp.points,pts):p.co=(*co,1)
 o=bpy.data.objects.new(n,cu);bpy.context.collection.objects.link(o);o.data.materials.append(m)
 bpy.context.view_layer.objects.active=o;o.select_set(True)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.convert(target='MESH')
bpy.ops.mesh.primitive_cylinder_add(vertices=160,radius=5.1,depth=.5,location=(0,0,-.27));bpy.context.object.data.materials.append(stone)
bpy.ops.mesh.primitive_torus_add(major_radius=5.08,minor_radius=.04,major_segments=160,minor_segments=12,location=(0,0,-.03));bpy.context.object.data.materials.append(brass)
box('Stone base',(0,0,.08),(5.1,5.3,.15),stone)
for y in range(10):
 for x in range(9):
  box('Paving',(-2.2+x*.55,-2.35+y*.52,.17),(.53,.50,.035),stone)
# Open cutaway greenhouse ribs and longitudinal glazing bars.
for y in [-2.45,-1.2,0,1.2,2.45]:
 pts=[(-2.45,y,.2),(-2.45,y,1.85)]
 pts += [(2.45*math.cos(math.pi-i*math.pi/32),y,1.85+1.4*math.sin(math.pi-i*math.pi/32)) for i in range(33)]
 pts += [(2.45,y,.2)]
 tube('Arched iron rib',pts,.045,iron)
 for x in [-2.45,2.45]:box('Rib footing',(x,y,.26),(.22,.22,.18),brass)
for a in [0,.25,.5,.75,1]:
 t=a*math.pi;x=2.45*math.cos(t);z=1.85+1.4*math.sin(t)
 tube('Longitudinal glazing bar',[(x,-2.45,z),(x,2.45,z)],.027,iron)
for x in [-2.45,2.45]:
 for z in [.3,1,1.85]:tube('Side frame',[(x,-2.45,z),(x,2.45,z)],.03,iron)
rng=random.Random(52)
for x in [-1.6,1.6]:
 box('Raised planting bed',(x,0,.43),(.95,4.1,.44),iron)
 box('Planting soil',(x,0,.66),(.85,4,.05),soil)
 for i in range(14):
  y=-1.8+i*.275;h=rng.uniform(.22,.65)
  tube('Stem',[(x,y,.67),(x,y,.67+h)],.014,leaf)
  for j in range(5):
   ang=j*2.4+i;z=.72+h*j/6
   bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=4,location=(x+.1*math.cos(ang),y+.1*math.sin(ang),z))
   o=bpy.context.object;o.name='Leaf';o.scale=(.17,.055,.047);o.rotation_euler=(0,-.36,ang);o.data.materials.append(leaf if j%2 else lime)
box('Potting bench',(0,1.7,.84),(1.25,.65,.1),wood if False else stone)
for x in [-.5,.5]:
 for y in [1.45,1.95]:box('Bench leg',(x,y,.48),(.09,.09,.7),iron)
bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=.12,radius2=.18,depth=.24,location=(0,1.7,1.01));bpy.context.object.data.materials.append(clay)
# An original adult figure leans toward the potting bench.
skin=mat('Warm skin',(.36,.17,.09))
cloth=mat('Indigo linen',(.045,.075,.13))
apron=mat('Ochre apron',(.29,.16,.055))
hair=mat('Dark hair',(.038,.022,.016))
def oval(n,loc,scale,m,rotation=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=loc)
 o=bpy.context.object;o.name=n;o.scale=scale;o.data.materials.append(m)
 if rotation:o.rotation_euler=rotation
 for f in o.data.polygons:f.use_smooth=True
 return o
def limb(n,a,b,r,m):
 a,b=Vector(a),Vector(b);v=b-a
 o=oval(n,(a+b)/2,(r,r,v.length/2+r*.55),m)
 o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
figure_start=set(bpy.data.objects)
for x in [-.19,.19]:
 oval('Boot',(x,.78,.27),(.13,.23,.11),hair)
 limb('Trouser leg',(x,.82,.36),(x,.96,.96),.13,cloth)
oval('Torso',(0,1.06,1.22),(.32,.20,.40),cloth,(-.30,0,0))
oval('Apron',(0,1.23,1.20),(.25,.08,.32),apron,(-.30,0,0))
limb('Neck',(0,1.16,1.49),(0,1.23,1.61),.10,skin)
oval('Head',(0,1.25,1.74),(.18,.18,.23),skin)
oval('Hair',(0,1.22,1.86),(.19,.19,.14),hair)
oval('Hair bun',(0,1.06,1.86),(.12,.12,.12),hair)
for obj in set(bpy.data.objects)-figure_start:obj.location.x-=.53
for sign in [-1,1]:
 shoulder=(sign*.26-.53,1.14,1.42);elbow=(sign*.23-.37,1.39,1.18)
 hand=(sign*.10,1.67,1.16)
 limb('Sleeve',shoulder,elbow,.10,cloth)
 limb('Forearm',elbow,hand,.065,skin)
 oval('Hand',hand,(.075,.09,.06),skin)
oval('Seed held above pot',(0,1.70,1.14),(.024,.04,.024),brass)
def light(loc,c,p,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=p;o.data.color=c;o.data.size=size;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
light((0,-4,8),(1,.73,.4),1300,5);light((-5,0,4),(.1,.75,1),850,4)
bpy.ops.object.camera_add(location=(9,-13,10));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.2))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=15
s=bpy.context.scene;s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=24;s.render.threads_mode='FIXED';s.render.threads=4
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.007,1)
s.render.resolution_x=1280;s.render.resolution_y=800;s.render.resolution_percentage=100
s['source_event']='w52.8-s1';s['status']='PROVISIONAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'greenhouse.blend'))
s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
