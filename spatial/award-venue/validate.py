"""Validate the exported venue GLB and actual Cycles image files."""
from pathlib import Path
import json,hashlib,struct
root=Path(__file__).resolve().parent
raw=(root/'award-venue.glb').read_bytes()
def sha(data):return hashlib.sha256(data).hexdigest()
magic,version,length=struct.unpack_from('<4sII',raw)
assert magic==b'glTF' and version==2 and length==len(raw)
n,t=struct.unpack_from('<II',raw,12);assert t==0x4e4f534a
g=json.loads(raw[20:20+n]);assert len(g['meshes'])==1
for node in g['nodes']:
 assert 'matrix' not in node and node.get('translation',[0,0,0])==[0,0,0] and node.get('rotation',[0,0,0,1])==[0,0,0,1] and node.get('scale',[1,1,1])==[1,1,1]
prims=g['meshes'][0]['primitives'];a=g['accessors'];tri=0
mins=[float('inf')]*3;maxs=[-float('inf')]*3
for p in prims:
 assert p.get('mode',4)==4 and 'indices' in p
 for k in ('POSITION','NORMAL','TEXCOORD_0'):assert k in p['attributes']
 pos=a[p['attributes']['POSITION']];tri+=a[p['indices']]['count']//3
 for i in range(3):mins[i]=min(mins[i],pos['min'][i]);maxs[i]=max(maxs[i],pos['max'][i])
assert tri>10000 and all('bufferView' in i and i['mimeType']=='image/png' for i in g['images'])
frames=[]
for f in [1,86,132]:
 p=root/f'cycles-{f:02}.png';assert p.read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
 frames.append({'file':p.name,'sha256':sha(p.read_bytes())})
report={'sourceEvent':'w1-s1','source':'data/R15_scene_contracts.json','scope':'Interpretive casino ballroom and abstract award. Exact venue, award design and people unverified or unmodeled.','inputLegacySha256':'7ede1158d72d238ad4a35b2ed5a31c721dbf269828db0cce31cb9f3ba43ea749','glb':'award-venue.glb','sha256':sha(raw),'boundsYUp':[mins,maxs],'triangles':tri,'primitiveCount':len(prims),'embeddedPngs':len(g['images']),'identityTransforms':True,'cyclesFrames':frames,'presentation':'Circular floating cutaway with cyan and gold rim geometry.','visualApproval':'PENDING','rights':'UNVERIFIED'}
(root/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
