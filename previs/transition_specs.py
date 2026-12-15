"""Proposed navigation behavior for the declared S0 edges."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction'
screens=json.loads((R/'previs/input/screen_work_orders.json').read_text())['screens']
def behavior(label):
 s=label.lower()
 if any(x in s for x in ['back','return','previous','restore','cancel','close','stay']):
  return 'restore',0,'Restore saved selection, camera and focus; discard pending navigation.'
 if any(x in s for x in ['allow','permission','watched','apply','continue','reveal']):
  return 'consent',160,'Show the permission sheet or commit the explicitly permitted destination. Keep other titles locked.'
 if any(x in s for x in ['play','arrive','enter','next scene','next story','next','replay','crossing']):
  return 'rail',2800,'Hold outgoing view until destination is ready. Play the authored rail only after explicit action.'
 if any(x in s for x in ['search','inspect','evidence','settings','journal','characters','artifacts','stories','map','atlas']):
  return 'panel',180,'Open contextual panel; preserve scene pose and move keyboard focus to the panel.'
 if any(x in s for x in ['loading','retry','unavailable','fallback','detail','3d']):
  return 'recovery',0,'Preserve current scene until ready; expose retry and text fallback on failure.'
 return 'cut',0,'Cut to the ready destination and retain the source in history.'
edges=[]
for s in screens:
 for e in s['edge_work_orders']:
  kind,ms,action=behavior(e['label'])
  edges.append({'id':e['edge_id'],'source':s['id'],'destination':e['target'],'action':e['label'],'mode':kind,'duration_ms':ms,'phases':[{'phase':'start','view':s['id']},{'phase':'change','instruction':action},{'phase':'hold','view':e['target'],'advance':'explicit visitor action'}],'reduced_motion':'Immediate state change; preserve focus and permission gates.','status':'PROPOSED_REVIEW_REQUIRED'})
assert len(edges)==107 and len({e['id'] for e in edges})==107
(O/'TRANSITIONS.json').write_text(json.dumps(edges,indent=2))
