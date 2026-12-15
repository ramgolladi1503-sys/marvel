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
for folder,name in [('bridge','bridge'),('workshop','workshop'),('asgard','asgard-v2'),('wakanda','wakanda-v2'),('manhattan','manhattan-v2'),('cave','cave-w1-2'),('asgard-severed','asgard-v2'),('cave-armor','cave-w1-2'),('framed-reactor','cave-w1-2'),('press-room','cave-w1-2'),('roadside','cave-w1-2'),('workshop-replacement','cave-w1-2'),('awards-hall','cave-w1-2'),('evidence-table','cave-w1-2'),('sealed-prop','cave-w1-2'),('breathing-apartment','cave-w1-2'),('factory-observation','cave-w1-2'),('campus-recognition','cave-w1-2'),('storm-shelter','cave-w1-2'),('bar-observation','cave-w1-2'),('expo-kitchen','cave-w1-2'),('diner-encounter','cave-w1-2'),('radio-bedroom','cave-w1-2'),('westview-dinner','cave-w1-2'),('restored-school','cave-w1-2')]:
 a=read(R/f'assets/preproduction/{folder}/manifest.json')
 audit.append(dict(a,meshes=1,materials=6,images=1,event_ids=['w4-9'] if folder=='bridge' else [],status='ORIGINAL_STUDY_REVIEW_REQUIRED'))
 if folder in ('westview-dinner','restored-school'):
  eid={'westview-dinner':'w39.1-4','restored-school':'w68-8'}[folder]
  audit[-1]['event_ids']=[eid];passed[a['id']]=f'events/{eid}/1.png'
 elif folder in ('expo-kitchen','diner-encounter','radio-bedroom'):
  eid={'expo-kitchen':'w3-s5','diner-encounter':'w3-s7','radio-bedroom':'w5-s7'}[folder]
  audit[-1]['event_ids']=[eid];passed[a['id']]=f'events/{eid}/1.png'
 elif folder=='bar-observation':
  audit[-1]['event_ids']=['w2-s7'];passed[a['id']]='events/w2-s7/1.png'
 elif folder=='storm-shelter':
  audit[-1]['event_ids']=['w2-s4'];passed[a['id']]='events/w2-s4/1.png'
 elif folder=='campus-recognition':
  audit[-1]['event_ids']=['w2-s3'];passed[a['id']]='events/w2-s3/1.png'
 elif folder=='factory-observation':
  audit[-1]['event_ids']=['w2-s1'];passed[a['id']]='events/w2-s1/1.png'
 elif folder=='breathing-apartment':
  audit[-1]['event_ids']=['w2-s2'];passed[a['id']]='events/w2-s2/1.png'
 elif folder=='sealed-prop':
  audit[-1]['event_ids']=['w1-9'];passed[a['id']]='events/w1-9/1.png'
 elif folder=='evidence-table':
  audit[-1]['event_ids']=['w1-8'];passed[a['id']]='events/w1-8/1.png'
 elif folder=='awards-hall':
  audit[-1]['event_ids']=['w1-s1'];passed[a['id']]='events/w1-s1/1.png'
 elif folder=='workshop-replacement':
  audit[-1]['event_ids']=['w1-s2'];passed[a['id']]='events/w1-s2/1.png'
 elif folder=='roadside':
  audit[-1]['event_ids']=['w1-1'];passed[a['id']]='events/w1-1/1.png'
 elif folder=='press-room':
  audit[-1]['event_ids']=['w1-7','w1-11'];passed[a['id']]='events/w1-7/1.png'
 elif folder in ('cave-armor','framed-reactor'):
  eid='w1-4' if folder=='cave-armor' else 'w1-s7'
  audit[-1]['event_ids']=[eid];passed[a['id']]=f'events/{eid}/1.png'
 elif folder=='asgard-severed':
  audit[-1]['event_ids']=['w4-9'];passed[a['id']]='events/w4-9/1.png'
 else:
  if folder=='cave':audit[-1]['event_ids']=['w1-2']
  passed[a['id']]=f'captures/{name}-0.png'
trans={e['id']:e for e in read(O/'TRANSITIONS.json')}
for screen in screens:
 screen['edges']=[trans[e['id']] for e in screen['edges']]
data={'screens':screens,'chapters':reg['chapters'],'scenes':reg['scenes'],'assets':audit,'captures':passed}
# Escape script delimiters even though this is a private full-spoiler tool.
(O/'book-data.js').write_text('window.BOOK='+json.dumps(data,ensure_ascii=True).replace('<','\\u003c')+';\n')
