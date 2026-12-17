import bpy
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p/'laboratory.blend'))
deps=bpy.context.evaluated_depsgraph_get()
copies=[]
for obj in list(bpy.context.scene.objects):
 if obj.type!='MESH': continue
 ev=obj.evaluated_get(deps)
 mesh=bpy.data.meshes.new_from_object(ev, depsgraph=deps)
 clone=bpy.data.objects.new(obj.name+'_export',mesh)
 bpy.context.collection.objects.link(clone)
 clone.matrix_world=obj.matrix_world.copy()
 copies.append(clone)
for obj in list(bpy.context.scene.objects):
 if obj not in copies: bpy.data.objects.remove(obj,do_unlink=True)
groups={}
for obj in copies:
 key='all'
 groups.setdefault(key,[]).append(obj)
for group in groups.values():
 bpy.ops.object.select_all(action='DESELECT')
 for obj in group: obj.select_set(True)
 bpy.context.view_layer.objects.active=group[0]
 if len(group)>1: bpy.ops.object.join()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=str(p/'webgl.glb'),use_selection=True)

from mathutils import Vector
import json
pts=[o.matrix_world @ Vector(c) for o in bpy.context.scene.objects if o.type=='MESH' for c in o.bound_box]
pts=[(v.x,v.z,-v.y) for v in pts]
bounds={'min':[min(v[i] for v in pts) for i in range(3)],'max':[max(v[i] for v in pts) for i in range(3)]}
(p/'webgl.json').write_text(json.dumps({'file':'webgl.glb','bounds':bounds,'sourceId':'w18-s5'},indent=2)+'\n')
