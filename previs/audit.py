"""Inventory immutable GLB headers and source IDs without changing source data."""
from pathlib import Path
import json, hashlib, struct, collections
R=Path(__file__).resolve().parents[1]
O=R/'docs/preproduction'
def read(p): return json.loads(p.read_text())
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v): p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
m=read(R/'data/R7_asset_manifest.json')
atlas=read(R/'data/source_atlas.json')
reg=read(R/'data/r6_shooting_registry.json')
screens=read(R/'previs/input/screen_work_orders.json')['screens']
assets=[]
for a in m['assets']:
 p=R/a['file']; b=p.read_bytes(); magic,version,length=struct.unpack_from('<4sII',b)
 assert magic==b'glTF' and version==2 and length==len(b),p
 n,tag=struct.unpack_from('<II',b,12);assert tag==0x4e4f534a
 j=json.loads(b[20:20+n]); sha=digest(p);assert sha==a['sha256'],p
 assets.append(dict(id=a['id'],file=a['file'],sha256=sha,meshes=len(j.get('meshes',[])),materials=len(j.get('materials',[])),images=len(j.get('images',[])),animations=len(j.get('animations',[])),bounds=a['bounds'],units=a.get('units','UNVERIFIED'),up=a.get('up_axis','UNVERIFIED'),forward=a.get('approach_axis','UNVERIFIED'),status='SOURCE_REVIEW_REQUIRED',event_ids=a.get('production_events',[])))
scenes=reg['scenes']; chapters=reg['chapters']
assert len(screens)==36 and len(chapters)==205 and len(scenes)==2139
assert sum(len(s['choices']) for s in screens)==107
assert len({s['id'] for s in screens})==36
assert all(c['target'] in {s['id'] for s in screens} for s in screens for c in s['choices'])
write(O/'ASSET_AUDIT.json',assets)
write(O/'SOURCE_LOCK.json',{'files':{str(p.relative_to(R)):digest(p) for p in [R/'data/source_atlas.json',R/'data/r6_shooting_registry.json',R/'data/R7_asset_manifest.json',R/'previs/input/screen_work_orders.json']},'counts':{'titles':len(chapters),'events':len(scenes),'screens':len(screens),'edges':107}})
queue=[]
for k,v in scenes.items():
 mp=O/'events'/k/'manifest.json'
 if mp.exists():
  study=read(mp)
  panels=[{'slot':p['slot'],'status':p['status'],'capture':f"events/{k}/{p['frame']}"} for p in study['panels']]
 else:panels=[{'slot':i,'status':'UNBUILT'} for i in range(1,4)]
 queue.append({'id':k,'unit':v['unit'],'kind':v['kind'],'primary_asset':v.get('primary_asset'),'direction':'REVIEW_REQUIRED','panels':panels})
write(O/'EVENT_QUEUE.json',queue)
write(O/'SCREEN_CONTRACTS.json',screens)
print('Audited',len(assets),'GLBs;',len(scenes),'events;',len(screens),'screens')
