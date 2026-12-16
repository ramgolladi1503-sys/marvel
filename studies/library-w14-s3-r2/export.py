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
sys.argv=['blender','--',str(out/'webgl.glb')]
runpy.run_path(str(root/'diorama/export_webgl.py'),run_name='__main__')
