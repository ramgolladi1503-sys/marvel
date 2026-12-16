"""Export a portable material version of the editable Cycles study."""
import bpy,runpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parent
for m in bpy.data.materials:
 if not m.use_nodes:continue
 p=m.node_tree.nodes.get('Principled BSDF')
 if not p:continue
 for socket in ['Base Color','Normal']:
  for link in list(p.inputs[socket].links):m.node_tree.links.remove(link)
 p.inputs['Base Color'].default_value=m.diffuse_color
groups={}
for obj in list(bpy.context.scene.objects):
 if obj.type=='MESH' and obj.data.materials:groups.setdefault(obj.data.materials[0].name,[]).append(obj)
for objects in groups.values():
 bpy.ops.object.select_all(action='DESELECT')
 for obj in objects:obj.select_set(True)
 bpy.context.view_layer.objects.active=objects[0]
 if len(objects)>1:bpy.ops.object.join()
sys.argv=['blender','--',str(out/'webgl.glb')]
runpy.run_path(str(root/'diorama/export_webgl.py'),run_name='__main__')
