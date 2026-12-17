"""Export an existing editable diorama as a transform-baked WebGL GLB."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector,Matrix
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
deps=bpy.context.evaluated_depsgraph_get()
copies=[]
for obj in list(bpy.context.scene.objects):
 if obj.type!='MESH':continue
 evaluated=obj.evaluated_get(deps)
 mesh=bpy.data.meshes.new_from_object(evaluated,depsgraph=deps)
 mesh.transform(evaluated.matrix_world)
 copy=bpy.data.objects.new(obj.name+' baked',mesh)
 bpy.context.collection.objects.link(copy);copies.append(copy)
if not copies:raise RuntimeError('No mesh geometry')
# Optional batching keeps the editable source objects intact while reducing
# draw calls for repeated, static terrain details in the exported GLB.
if '--batch-terrain' in sys.argv:
 groups={}
 for obj in copies:
  name=obj.name
  if not name.startswith(('Weathered outcrop','Tree trunk','Layered canopy')):
   continue
  key=(name.split('.')[0],tuple(m.name for m in obj.data.materials))
  groups.setdefault(key,[]).append(obj)
 for group in groups.values():
  if len(group)<2:continue
  bpy.ops.object.select_all(action='DESELECT')
  for obj in group:obj.select_set(True)
  bpy.context.view_layer.objects.active=group[0]
  bpy.ops.object.join()
  for obj in group[1:]:copies.remove(obj)

bpy.ops.object.select_all(action='DESELECT')
for obj in copies:obj.select_set(True)
bpy.context.view_layer.objects.active=copies[0]
out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True)
points=[Vector(c) for o in copies for c in o.bound_box]
# Blender Z-up to glTF Y-up.
pts=[(p.x,p.z,-p.y) for p in points]
lo=[min(p[i] for p in pts) for i in range(3)]
hi=[max(p[i] for p in pts) for i in range(3)]
out.with_suffix('.json').write_text(json.dumps({'file':out.name,'bounds':{'min':lo,'max':hi},'meshes':len(copies),'sourceId':bpy.context.scene.get('source_asset')},indent=2))
