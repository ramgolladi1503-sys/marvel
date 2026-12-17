"""Export two aligned, baked street states without altering the editable source."""
import bpy, json, hashlib
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parent
bounds=None
for state,file in [('rebuilt','webgl.glb'),('reassembling','street-reassembling.glb')]:
 bpy.ops.wm.open_mainfile(filepath=str(out/'street.blend'))
 for o in list(bpy.context.scene.objects):
  fragment=any(c.name=='Reassembly fragments' for c in o.users_collection)
  if (state=='rebuilt' and fragment) or (state=='reassembling' and o.name.startswith(('End facade','End window'))):
   bpy.data.objects.remove(o,do_unlink=True)
 bpy.data.collections['Reassembly fragments'].hide_render=False
 bpy.ops.object.select_all(action='DESELECT')
 objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
 for o in objects:o.select_set(True)
 bpy.context.view_layer.objects.active=objects[0]
 bpy.ops.object.join()
 o=bpy.context.object
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 pts=[o.matrix_world@Vector(v) for v in o.bound_box]
 pts=[(v.x,v.z,-v.y) for v in pts]
 if bounds is None:bounds={'min':[min(v[i] for v in pts) for i in range(3)],'max':[max(v[i] for v in pts) for i in range(3)]}
 bpy.ops.export_scene.gltf(filepath=str(out/file),export_format='GLB',use_selection=True,export_apply=True)
def digest(file):return hashlib.sha256((out/file).read_bytes()).hexdigest()
(out/'webgl.json').write_text(json.dumps({'file':'webgl.glb','bounds':bounds,'sourceId':'w14-s7'},indent=2)+'\n')
(out/'states.json').write_text(json.dumps({'eventId':'w14-s7','status':'HOLD','states':[
 {'id':'rebuilt','file':'webgl.glb','sha256':digest('webgl.glb')},
 {'id':'reassembling','file':'street-reassembling.glb','sha256':digest('street-reassembling.glb')}]},indent=2)+'\n')
