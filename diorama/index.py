"""Index only rendered files that exist and record their actual resolutions."""
from pathlib import Path
import json,struct,hashlib
R=Path(__file__).resolve().parents[1]
items={}
for status in sorted((R/'assets/dioramas').glob('*/render-status.json')):
 m=json.loads(status.read_text());d=status.parent
 preview=d/'preview.png'
 if not preview.exists():continue
 m.update(folder=d.name,preview=str(preview.relative_to(R)),
          blend=str((d/'diorama.blend').relative_to(R)),
          viewer='../../diorama/view.html?id='+d.name)
 full=d/'diorama-8k.png'
 if full.exists():
  with full.open('rb') as f:header=f.read(24)
  m['fullSize']=list(struct.unpack('>II',header[16:24]))
  m['full']=str(full.relative_to(R))
 shot_manifest=d/'shot-manifest.json'
 if shot_manifest.exists():
  shots=json.loads(shot_manifest.read_text())['shots']
  m['shots']=[dict(x,preview=str((d/x['preview']).relative_to(R))) for x in shots if (d/x['preview']).exists()]
 qa=R/'docs/preproduction/qa/DIORAMA_WEBGL.json'
 if qa.exists():
  evidence=json.loads(qa.read_text()).get(m['sourceId'])
  if evidence:m['webglEvidence']=evidence
 items[m['sourceId']]=m
O=R/'docs/preproduction'
(O/'DIORAMA_INDEX.json').write_text(json.dumps(items,indent=2))
(O/'diorama-data.js').write_text('window.DIORAMAS='+json.dumps(items,separators=(',',':'))+';')
print('Indexed',len(items),'actual Cycles studies')
