import bpy, math, random
from mathutils import Vector
from pathlib import Path
out=Path(__file__).resolve().parent
random.seed(18)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
def mat(name,c,metal=0):
 m=bpy.data.materials.new(name); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Metallic'].default_value=metal
 return m
stone=mat('Basalt',(.065,.09,.12)); gold=mat('Brass',(.6,.32,.08),.7); jade=mat('Jade',(.015,.28,.25),.3)
def mesh(obj,m):
 obj.data.materials.append(m); return obj
def box(loc,scale,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); mesh(o,m)
 b=o.modifiers.new('Edge bevel','BEVEL'); b.width=.06; b.segments=3
 o.modifiers.new('Normals','WEIGHTED_NORMAL'); return o
def disk(z,r,d,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=d,location=(0,0,z)); return mesh(bpy.context.object,m)
disk(-.45,7,.8,stone); disk(-.02,7.03,.06,gold); disk(.05,6.9,.1,stone)
for i in range(4):
 box((0,1,.22+i*.22),(5-i*.45,4-i*.4,.22),stone)
for x in [-4.5,4.5]:
 for y in [-1,2,4]:
  box((x,y,1.8),(.7,.7,3.6),stone)
  for z in [.4,2.9,3.5]: box((x,y,z),(.88,.88,.12),gold)
  box((x,y,3.9),(.95,.95,.5),jade)
box((0,2.2,1.5),(1.7,1.4,.4),gold)
box((0,2.2,1.8),(1.45,1.25,.25),jade)
box((0,2.8,2.7),(1.7,.3,2),stone)
for i in range(9):
 box((0,2.6,1.95+i*.18),(1.25,.09,.045),gold)
for j in range(-8,9):
 for k in range(-8,9):
  x=j*.72;y=k*.72
  if x*x+y*y<40 and abs(x)>2.65:
   box((x,y,.115),(.67,.67,.035),random.choice([stone,stone,jade]))
def aim(o,p): o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(10,-14,10)); cam=bpy.context.object; aim(cam,(0,0,1)); bpy.context.scene.camera=cam
for loc,color,power in [((1,-4,9),(1,.66,.32),1800),((-7,2,5),(.05,.75,1),1500),((6,4,6),(1,.48,.12),1800)]:
 bpy.ops.object.light_add(type='AREA',location=loc); o=bpy.context.object; o.data.energy=power; o.data.color=color; o.data.shape='DISK';o.data.size=5;aim(o,(0,0,0))
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.world.color=(.015,.015,.015)
s.render.resolution_x=1200;s.render.resolution_y=900;s.render.resolution_percentage=100
bpy.ops.wm.save_as_mainfile(filepath=str(out/'wakanda.blend'))
bpy.ops.object.select_all(action='DESELECT')
for o in s.objects:
 if o.type=='MESH': o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'webgl.glb'),use_selection=True,export_apply=True)
s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
