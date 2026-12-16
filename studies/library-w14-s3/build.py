import bpy, math, random
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
def mat(n,c,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal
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
box('Rear masonry',(0,1.95,1.75),(5.6,.2,3.5),stone)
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
    w=rng.uniform(.09,.15);h=rng.uniform(.43,.61)
    if bx+w>x+.55:break
    box('Bound volume',(bx+w/2,1.42,z+.06+h/2),(w-.012,.36,h),rng.choice(books))
    bx+=w
box('Reading table',(0,-.5,.83),(1.7,.9,.14),wood)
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
def light(loc,color,power,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.color=color;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
light((0,-4,7),(1,.77,.48),850,5)
light((-5,1,3),(.08,.7,1),500,4)
bpy.ops.object.camera_add(location=(8,-11,8))
cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.1))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=14
s=bpy.context.scene;s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=16
s.render.threads_mode='FIXED';s.render.threads=4
s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.003,.007,1)
s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1
s.render.resolution_x=1280;s.render.resolution_y=800;s.render.resolution_percentage=100
s['source_event']='w14-s3';s['status']='PROVISIONAL INTERPRETATION'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'library.blend'))
bpy.ops.export_scene.gltf(filepath=str(out/'library.glb'),export_format='GLB')
s.render.filepath=str(out/'preview.png')
bpy.ops.render.render(write_still=True)
