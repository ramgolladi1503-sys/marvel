"""Read-only structural checks for the exported glTF binary."""
from pathlib import Path
import json,struct,hashlib,math
root=Path(__file__).resolve().parent
p=root/'wakanda-exterior.glb'
raw=p.read_bytes()
magic,version,length=struct.unpack_from('<4sII',raw)
assert magic==b'glTF' and version==2 and length==len(raw)
n,t=struct.unpack_from('<II',raw,12)
assert t==0x4e4f534a
g=json.loads(raw[20:20+n])
assert len(g['meshes'])==1
for node in g['nodes']:
 assert 'matrix' not in node
 assert node.get('translation',[0,0,0])==[0,0,0]
 assert node.get('rotation',[0,0,0,1])==[0,0,0,1]
 assert node.get('scale',[1,1,1])==[1,1,1]
prims=g['meshes'][0]['primitives']; acc=g['accessors']
mins=[float('inf')]*3;maxs=[-float('inf')]*3;tri=0;verts=0
for prim in prims:
 assert prim.get('mode',4)==4 and 'indices' in prim
 for k in ('POSITION','NORMAL','TEXCOORD_0'):assert k in prim['attributes']
 pos=acc[prim['attributes']['POSITION']]
 verts+=pos['count'];tri+=acc[prim['indices']]['count']//3
 for i in range(3):mins[i]=min(mins[i],pos['min'][i]);maxs[i]=max(maxs[i],pos['max'][i])
assert tri>10000 and all(math.isfinite(v) for v in mins+maxs)
assert all('bufferView' in img and img.get('mimeType')=='image/png' for img in g.get('images',[]))
frames=[]
for f in (1,36,72):
 path=root/f'cycles-{f:02}.png'
 assert path.exists() and path.read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
 frames.append({'file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
report={'sourceEvent':'w18-1','source':'data/R15_scene_contracts.json','scope':'Exterior context for T’Challa takes the throne; ceremony and actors not built. Architecture is interpretive, not verified canonical geometry.','inputBaseSha256':'625ba3ad16296a9697c80a6af28e9470ca3b217edf38d18381af7b7c5644f9f7','legacySha256':'629e6381c44c1fb273b4346416b05b98974b6cb47aaee21416953876681dff4a','glb':p.name,'sha256':hashlib.sha256(raw).hexdigest(),'boundsYUp':[mins,maxs],'primitiveCount':len(prims),'triangles':tri,'verticesAcrossPrimitives':verts,'embeddedPngs':len(g.get('images',[])),'identityTransforms':True,'cyclesFrames':frames,'visualApproval':'PENDING','browserEvidence':'PENDING'}
(root/'validation.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(report,indent=2,ensure_ascii=False))
