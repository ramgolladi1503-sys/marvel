"""Bake world transforms for the lightweight GLB renderer. Preserve the editable source."""
import bpy, json
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(out/'waterfall.blend'))
bpy.ops.object.select_all(action='DESELECT')
objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
for o in objects:o.select_set(True)
bpy.context.view_layer.objects.active=objects[0]
bpy.ops.object.join()
o=bpy.context.object
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.export_scene.gltf(filepath=str(out/'webgl.glb'),export_format='GLB',use_selection=True,export_apply=True)
pts=[o.matrix_world@Vector(v) for v in o.bound_box]
pts=[(v.x,v.z,-v.y) for v in pts]
bounds={'min':[min(v[i] for v in pts) for i in range(3)],'max':[max(v[i] for v in pts) for i in range(3)]}
(out/'webgl.json').write_text(json.dumps({'file':'webgl.glb','bounds':bounds,'sourceId':'w18-s2'},indent=2)+'\n')
