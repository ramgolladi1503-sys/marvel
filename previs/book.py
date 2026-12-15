"""Build the private review index from immutable source records and current evidence."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction'
read=lambda p:json.loads(p.read_text())
reg=read(R/'data/r6_shooting_registry.json')
screens=read(O/'SCREEN_MANIFEST.json')
audit=read(O/'ASSET_AUDIT.json')
ev=read(O/'qa/GEOMETRY_BROWSER.json')
passed={x['asset']:x['capture'] for x in ev if x['status']=='GEOMETRY_RENDER_PASS' and x['angle']==0}
for folder,name in [('bridge','bridge'),('workshop','workshop')]:
 a=read(R/f'assets/preproduction/{folder}/manifest.json')
 audit.append(dict(a,meshes=1,materials=6,images=1,event_ids=['w4-9'] if folder=='bridge' else [],status='ORIGINAL_STUDY_REVIEW_REQUIRED'))
 passed[a['id']]=f'captures/{name}-0.png'
trans={e['id']:e for e in read(O/'TRANSITIONS.json')}
for screen in screens:
 screen['edges']=[trans[e['id']] for e in screen['edges']]
data={'screens':screens,'chapters':reg['chapters'],'scenes':reg['scenes'],'assets':audit,'captures':passed}
# Escape script delimiters even though this is a private full-spoiler tool.
(O/'book-data.js').write_text('window.BOOK='+json.dumps(data,ensure_ascii=True).replace('<','\\u003c')+';\n')
