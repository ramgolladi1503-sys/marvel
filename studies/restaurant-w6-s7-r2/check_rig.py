"""Verify actual pose deformation and exported skin/animation inventory."""
import bpy, json, struct, hashlib
from pathlib import Path
out=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(out/'restaurant.blend'))
scene=bpy.context.scene
rigs=[o for o in scene.objects if o.type=='ARMATURE']
assert len(rigs)==3
def positions(frame):
    scene.frame_set(frame)
    deps=bpy.context.evaluated_depsgraph_get()
    points=[]
    for rig in sorted(rigs,key=lambda o:o.name):
        head=rig.pose.bones['Head']
        points.extend(rig.matrix_world@head.tail)
    return points
heads=sorted((o for o in scene.objects if o.type=='MESH' and o.name.startswith('Head sculpt')),key=lambda o:o.name)
assert len(heads)==3
def vertices(frame):
    scene.frame_set(frame)
    deps=bpy.context.evaluated_depsgraph_get()
    result=[]
    for obj in heads:
        evaluated=obj.evaluated_get(deps)
        result.extend(v for point in evaluated.data.vertices for v in evaluated.matrix_world@point.co)
    return result
before=vertices(1);after=vertices(48)
delta=max(abs(a-b) for a,b in zip(before,after))
assert delta>.001
start=positions(1);middle=positions(48)
assert max(abs(a-b) for a,b in zip(start,middle))>.001
with (out/'rigged.glb').open('rb') as f:
    magic,version,total=struct.unpack('<4sII',f.read(12))
    length,kind=struct.unpack('<II',f.read(8))
    assert magic==b'glTF' and version==2 and kind==0x4e4f534a
    data=json.loads(f.read(length))
assert len(data.get('skins',[]))==3
assert data.get('animations') and any(a.get('channels') for a in data['animations'])
with (out/'rigged.glb').open('rb') as f:
    digest=hashlib.file_digest(f,'sha256').hexdigest()
(out/'rig-evidence.json').write_text(json.dumps({'status':'PASS','rigs':len(rigs),
    'skins':len(data['skins']),'animations':len(data['animations']),
    'maxHeadVertexDisplacement':round(delta,6),'glbSha256':digest,
    'scope':'Anonymous blocking deformation and GLB inventory only'},indent=2)+'\n')
print('PASS',len(rigs),'deforming rigs,',len(data['skins']),'skins,',len(data['animations']),'animations')
