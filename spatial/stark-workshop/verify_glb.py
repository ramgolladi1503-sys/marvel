"""Check exported GLB structure, embedded textures and source-linked hashes."""
from pathlib import Path
import struct,json,hashlib,math
root=Path(__file__).resolve().parents[2];out=Path(__file__).resolve().parent
file=out/'stark-workshop-detailed.glb';data=file.read_bytes()
magic,version,length=struct.unpack_from('<4sII',data)
assert magic==b'glTF' and version==2 and length==len(data)
n,t=struct.unpack_from('<I4s',data,12);assert t==b'JSON'
j=json.loads(data[20:20+n]);offset=20+n
bn,bt=struct.unpack_from('<I4s',data,offset);assert bt==b'BIN\0' and offset+8+bn==length
assert len(j['nodes'])==1 and j['nodes'][0].get('mesh')==0
assert not any(k in j['nodes'][0] for k in ('matrix','translation','rotation','scale','children'))
prims=j['meshes'][0]['primitives']
assert all(p.get('mode',4)==4 and 'indices' in p and 'POSITION' in p['attributes'] for p in prims)
for p in prims:
    for ai in [p['indices'],*p['attributes'].values()]:
        a=j['accessors'][ai];assert a['count']>0 and a['bufferView']<len(j['bufferViews'])
for view in j['bufferViews']:
    assert view.get('buffer',0)==0 and view.get('byteOffset',0)+view['byteLength']<=bn
assert j.get('images') and all('bufferView' in i and i.get('mimeType')=='image/png' for i in j['images'])
pos=[j['accessors'][p['attributes']['POSITION']] for p in prims]
bounds=[[min(a['min'][i] for a in pos) for i in range(3)],
        [max(a['max'][i] for a in pos) for i in range(3)]]
assert all(math.isfinite(x) for row in bounds for x in row)
files=['stark-workshop-detailed.glb','stark-workshop-editable.blend','build.py','render.py',
       'brushed-alloy-color.png','brushed-alloy-normal.png','cycles-frame-01.png',
       'cycles-frame-48.png','cycles-frame-72.png']
hashes={f:hashlib.sha256((out/f).read_bytes()).hexdigest() for f in files}
source=root/'assets/preproduction/workshop-sculpt/workshop-sculpt.glb'
result={'status':'PASS','scope':'GLB structure, embedded textures and file hashes',
        'sourceEvent':'w1-s2','sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'glbBoundsYUp':bounds,'nodeTransforms':'identity','meshes':1,'primitives':len(prims),
        'vertices':sum(a['count'] for a in pos),'embeddedPngs':len(j['images']),'sha256':hashes}
(out/'qa-glb.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='sha256'}))
