import bpy, math, random
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
def mat(n,c,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal
 noise=m.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=32
 bump=m.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.19;bump.inputs['Distance'].default_value=.035
 m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
 ramp=m.node_tree.nodes.new('ShaderNodeValToRGB')
 ramp.color_ramp.elements[0].color=(*[v*.68 for v in c],1)
 ramp.color_ramp.elements[1].color=(*[min(1,v*1.22) for v in c],1)
 m.node_tree.links.new(noise.outputs['Fac'],ramp.inputs[0]);m.node_tree.links.new(ramp.outputs['Color'],p.inputs['Base Color'])
 return m
stone=mat('Warm sandstone',(.28,.16,.075))
wood=mat('Dark carved timber',(.12,.045,.018))
gold=mat('Aged brass',(.65,.36,.09),.7)
books=[mat('Leather '+str(i),c) for i,c in enumerate([(.22,.045,.025),(.035,.13,.13),(.14,.065,.025),(.1,.045,.09)])]
def box(n,loc,sz,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
 o=bpy.context.object;o.name=n;o.scale=sz;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(m)
 b=o.modifiers.new('Soft carved edges','BEVEL');b.width=.025;b.segments=3
 o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=4,depth=.5,location=(0,0,-.27))
bpy.context.object.data.materials.append(stone)
box('Library floor',(0,0,.01),(5.5,4.2,.1),stone)
for ix in range(11):
 for iy in range(8):
  box('Inset limestone paving',(-2.5+ix*.5,-1.75+iy*.5,.077),(.487,.487,.025),stone if (ix+iy)%3 else wood)
box('Rear masonry',(0,1.95,1.75),(5.6,.2,3.5),stone)
for row in range(7):
 for col in range(9):
  box('Dressed sandstone block',(-2.5+col*.625,2.05,.25+row*.49),(.61,.16,.47),stone)
rng=random.Random(14)
for bay in range(4):
 x=-2.05+bay*1.37
 box('Shelf backing',(x,1.68,1.65),(1.28,.16,3.2),wood)
 for dx in [-.63,.63]:
  box('Carved upright',(x+dx,1.42,1.65),(.1,.52,3.3),wood)
 for level in range(5):
  z=.16+level*.75
  box('Shelf',(x,1.4,z),(1.3,.58,.11),wood)
  box('Brass shelf trim',(x,1.10,z),(1.3,.035,.035),gold)
  if level<4:
   bx=x-.53
   while bx<x+.45:
    w=rng.uniform(.07,.17);h=rng.uniform(.35,.63)
    if bx+w>x+.55:break
    bookmat=rng.choice(books)
    box('Bound volume',(bx+w/2,1.42,z+.06+h/2),(w-.012,.36,h),bookmat)
    for frac in [.15,.78]:
     box('Gilt spine band',(bx+w/2,1.235,z+.06+h*frac),(w-.022,.012,.012),gold)
    bx+=w
for x in [-2.7,-1.37,0,1.37,2.7]:
 for z in [.18,3.25]:
  box('Carved pilaster capital',(x,1.11,z),(.24,.23,.16),gold)
box('Reading table',(0,-.5,.83),(1.7,.9,.14),wood)
box('Reading folio cover',(.1,-.5,.93),(.57,.42,.045),wood)
box('Folio pages',(.1,-.5,.965),(.53,.39,.04),stone)
for x in [-.68,.68]:
 for y in [-.82,-.18]:box('Table leg',(x,y,.43),(.12,.12,.78),wood)
for x in [-2.65,2.65]:
 box('Pilaster',(x,1.75,1.75),(.24,.35,3.5),gold)
rim=mat('Cyan luminous rim',(.015,.55,.8),.35)
p=rim.node_tree.nodes.get('Principled BSDF')
p.inputs['Emission Color'].default_value=(.015,.55,.8,1)
p.inputs['Emission Strength'].default_value=2
bpy.ops.mesh.primitive_torus_add(major_radius=3.98,minor_radius=.035,major_segments=128,minor_segments=12,location=(0,0,-.02))
bpy.context.object.data.materials.append(rim)
# Original adult custodian stands between the entrance and the shelves.
skin=mat('Warm skin',(.32,.15,.075))
cloth=mat('Indigo linen',(.035,.075,.12))
trim=mat('Woven trim',(.30,.16,.055),.25)
hair=mat('Dark hair',(.04,.024,.015))
def oval(n,loc,scale,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=loc)
 o=bpy.context.object;o.name=n;o.scale=scale;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def limb(n,a,b,r,m):
 a,b=Vector(a),Vector(b);v=b-a
 o=oval(n,(a+b)/2,(r,r,v.length/2+r*.55),m)
 o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
cx=-1.4;cy=.15
for dx in [-.16,.16]:
 oval('Boot',(cx+dx,cy-.06,.20),(.12,.21,.10),hair)
 limb('Trouser leg',(cx+dx,cy,.27),(cx+dx,cy,.87),.12,cloth)
oval('Robe hem',(cx,cy,.92),(.33,.22,.23),cloth)
oval('Torso',(cx,cy,1.19),(.30,.19,.35),cloth)
oval('Collar',(cx,cy,1.48),(.17,.16,.08),trim)
oval('Head',(cx,cy-.015,1.69),(.17,.17,.22),skin)
oval('Hair',(cx,cy+.025,1.82),(.18,.18,.13),hair)
for sign in [-1,1]:
 shoulder=(cx+sign*.25,cy,1.39)
 elbow=(cx+sign*.33,cy-.08,1.12)
 hand=(cx+sign*.17,cy-.20,1.08)
 limb('Sleeve',shoulder,elbow,.10,cloth)
 limb('Sleeve cuff',elbow,hand,.075,trim)
 oval('Hand',hand,(.075,.075,.09),skin)
def light(loc,color,power,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.color=color;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
light((0,-4,7),(1,.77,.48),850,5)
light((-5,1,3),(.08,.7,1),500,4)
bpy.ops.object.camera_add(location=(8,-11,8))
cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.1))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=14
s=bpy.context.scene;s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=32
s.render.threads_mode='FIXED';s.render.threads=4
s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.007,1)
s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1
s.render.resolution_x=1280;s.render.resolution_y=800;s.render.resolution_percentage=100
s['source_event']='w14-s3';s['status']='PROVISIONAL INTERPRETATION'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'library.blend'))
bpy.ops.export_scene.gltf(filepath=str(out/'library.glb'),export_format='GLB')
s.render.filepath=str(out/'preview.png')
bpy.ops.render.render(write_still=True)
