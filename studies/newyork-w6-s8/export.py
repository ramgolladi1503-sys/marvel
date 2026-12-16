import bpy
from pathlib import Path
out=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(out/'newyork.blend'))
dg=bpy.context.evaluated_depsgraph_get()
groups={}
for obj in list(bpy.context.scene.objects):
 if obj.type!='MESH':continue
 ev=obj.evaluated_get(dg)
 mesh=bpy.data.meshes.new_from_object(ev)
 clone=bpy.data.objects.new('Export '+obj.name,mesh)
 bpy.context.collection.objects.link(clone);clone.matrix_world=obj.matrix_world
 groups.setdefault(mesh.materials[0].name,[]).append(clone)
for obj in list(bpy.context.scene.objects):
 if obj.type=='MESH' and not obj.name.startswith('Export '):
  bpy.data.objects.remove(obj,do_unlink=True)
for name,objects in groups.items():
 bpy.ops.object.select_all(action='DESELECT')
 for o in objects:o.select_set(True)
 bpy.context.view_layer.objects.active=objects[0]
 bpy.ops.object.join()
bpy.ops.export_scene.gltf(filepath=str(out/'webgl.glb'),export_format='GLB',use_selection=False)
