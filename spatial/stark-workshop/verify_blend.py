"""Verify editable scene geometry and camera movement in Blender."""
from pathlib import Path
import bpy,json,math
out=Path(__file__).resolve().parent
scene=bpy.context.scene
assert scene.get('source_event')=='w1-s2'
assert scene.camera and scene.camera.type=='CAMERA'
assert bpy.data.objects.get('LOCATOR_device')
mesh=[o for o in scene.objects if o.type=='MESH']
assert len(mesh)>=47 and all(len(o.data.vertices)>0 for o in mesh)
samples=[]
for frame in [1,48,72]:
    scene.frame_set(frame)
    deps=bpy.context.evaluated_depsgraph_get()
    cam=scene.camera.evaluated_get(deps)
    samples.append({'frame':frame,'positionBlender':[round(v,6) for v in cam.matrix_world.translation],
                    'rotationQuaternion':[round(v,6) for v in cam.matrix_world.to_quaternion()]})
assert len({tuple(x['positionBlender']) for x in samples})==3
assert all(math.isfinite(v) for s in samples for v in s['positionBlender'])
result={'status':'PASS','scope':'Editable scene structure and camera motion only',
        'sourceEvent':'w1-s2','meshObjects':len(mesh),'cameraSamples':samples,
        'frameRange':[scene.frame_start,scene.frame_end],'fps':scene.render.fps,
        'locatorBlender':list(bpy.data.objects['LOCATOR_device'].location)}
(out/'qa-blender.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
