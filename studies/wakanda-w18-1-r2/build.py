import bpy, math, random
from mathutils import Vector
from pathlib import Path
p=Path(__file__).resolve().parent
root=p.parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'spatial/wakanda-exterior/wakanda-exterior.blend'))
scene=bpy.context.scene
def material(name,color,metal,rough):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*color,1)
 bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
 return m
jade=material('Carved dark jade',(.025,.18,.16),.32,.32)
gold=material('Engraved bronze',(.65,.35,.09),.72,.3)
def oval(loc,scale,mat,rot=(0,0,0)):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=loc)
 o=bpy.context.object;o.scale=scale;o.rotation_euler=rot;o.data.materials.append(mat)
 for f in o.data.polygons:f.use_smooth=True
 return o
# Sculptural landmark on a raised plinth beside the city.
bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=3,depth=1.3,location=(0,16,3))
bpy.context.object.data.materials.append(gold)
oval((0,16,5.5),(2.0,1.3,2.1),jade)
for side in [-1,1]:
 oval((side*1.35,16.1,7.1),(.52,.48,1.03),jade,(0,side*.35,0))
 oval((side*.85,14.95,5.9),(.62,.19,.24),gold,(0,side*.18,side*.15))
 oval((side*.63,14.85,4.9),(.79,.72,.62),jade)
oval((0,14.33,5.27),(.51,.32,.36),gold)
oval((0,14.95,4.43),(.79,.55,.31),jade)
# Thin gilded plinth grooves.
for z in [2.5,2.8,3.3,3.6]:
 bpy.ops.mesh.primitive_torus_add(major_radius=3.02,minor_radius=.045,location=(0,16,z))
 bpy.context.object.data.materials.append(jade)
scene.frame_set(36)
scene.render.resolution_x=1200;scene.render.resolution_y=816
scene.render.resolution_percentage=100;scene.cycles.samples=24
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'wakanda.blend'))
scene.render.filepath=str(p/'preview.png')
bpy.ops.render.render(write_still=True)
