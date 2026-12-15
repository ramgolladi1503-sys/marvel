from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction'
read=lambda p:json.loads(p.read_text())
q=read(O/'EVENT_QUEUE.json');b=read(O/'qa/BOARD_CAPTURES.json');g=read(O/'qa/GEOMETRY_BROWSER.json')
data={
 'disposition':'HOLD','founder_approval':'PENDING',
 'screens':{'indexed':36,'editable_proposals':36,'desktop_captures':sum(x['device']=='desktop' for x in b),'mobile_captures':sum(x['device']=='mobile' for x in b),'high_fidelity_approved':0},
 'navigation':{'declared':107,'proposed_specs':len(read(O/'TRANSITIONS.json')),'verified_live_edges':0},
 'stories':{'indexed':205,'events':len(q),'recap':sum(x['kind']=='recap' for x in q),'observations':sum(x['kind']=='observation' for x in q),'individually_reviewed':0},
 'panels':{'required':3*len(q),'approved_actual':0,'unbuilt':3*len(q)},
 'assets':{'inherited_inventoried':86,'inherited_browser_views_pass':sum(x['status']=='GEOMETRY_RENDER_PASS' for x in g),'original_studies':2,'cinematic_approved':0},
 'event_webgl_evidence':{'certified':0,'reason':'Geometry study captures do not certify event-specific scene fidelity.'},
 'tests':['qa/REVIEW_TESTS.json','qa/PILOT_LOCAL_TESTS.json','qa/GEOMETRY_BROWSER.json','qa/BRIDGE_BROWSER.json','qa/WORKSHOP_BROWSER.json','qa/BOARD_CAPTURES.json'],
 'limitations':['No independent visual sign-off','No complete event-level visual coverage','No physical-device performance certification']
}
(O/'COVERAGE.json').write_text(json.dumps(data,indent=2))
