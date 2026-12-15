"""Inspect inherited GLB structure and provenance without modifying source assets."""
from pathlib import Path
import hashlib,json,struct
R=Path(__file__).resolve().parents[1]
items=json.loads((R/'data/R7_asset_manifest.json').read_text())['assets']
rows=[]
for a in items:
 p=R/a['file'];raw=p.read_bytes()
 digest=hashlib.sha256(raw).hexdigest()
 magic,version,length=struct.unpack_from('<4sII',raw)
 if (magic,version,length)!=(b'glTF',2,len(raw)) or digest!=a['sha256']:
  raise ValueError('Invalid or changed source: '+a['id'])
 size,kind=struct.unpack_from('<II',raw,12)
 if kind!=0x4e4f534a:raise ValueError('Missing JSON chunk: '+a['id'])
 j=json.loads(raw[20:20+size])
 meshes=j.get('meshes',[]);prims=[p for m in meshes for p in m.get('primitives',[])]
 triangles=0
 for prim in prims:
  if prim.get('mode',4)==4:
   idx=prim.get('indices')
   n=j['accessors'][idx]['count'] if idx is not None else j['accessors'][prim['attributes']['POSITION']]['count']
   triangles+=n//3
 rows.append({'id':a['id'],'file':a['file'],'sha256':digest,'kind':a['kind'],
  'continuity':a.get('continuity'),'sourceEvents':a.get('production_events',[]),
  'meshCount':len(meshes),'primitiveCount':len(prims),'triangleCount':triangles,
  'materialCount':len(j.get('materials',[])),'embeddedImageCount':len(j.get('images',[])),
  'animationCount':len(j.get('animations',[])),
  'structuralHeader':'PASS','sourceFidelity':'UNVERIFIED',
  'visualReview':'PENDING','rights':'UNRESOLVED',
  'reportedQuality':a.get('quality'),'reportedAccuracy':a.get('visual_accuracy'),
  'requiredReview':['Check source-event and continuity match','Inspect silhouette, materials and scale',
                    'Author event-specific staging and locators','Review rights and visual fidelity']})
out=R/'docs/preproduction/qa/LEGACY_REVIEW.json'
out.write_text(json.dumps(rows,indent=2))
print('Verified headers and hashes for',len(rows),'inherited GLBs')
