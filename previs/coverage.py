"""Report actual captured and approved coverage separately."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction'
read=lambda p:json.loads(p.read_text())
q=read(O/'EVENT_QUEUE.json');b=read(O/'qa/BOARD_CAPTURES.json');g=read(O/'qa/GEOMETRY_BROWSER.json')
manifests=[read(p) for p in (O/'events').glob('*/manifest.json')]
captured=sum(len(m['panels']) for m in manifests)
data={
 'disposition':'HOLD','founder_approval':'PENDING',
 'screens':{'indexed':len(read(O/'SCREEN_MANIFEST.json')),'editable_proposals':36,'desktop_captures':sum(x['device']=='desktop' for x in b),'mobile_captures':sum(x['device']=='mobile' for x in b),'high_fidelity_approved':0},
 'navigation':{'declared':107,'proposed_specs':len(read(O/'TRANSITIONS.json')),'proposed_strips':2*sum('strips' in x for x in read(O/'TRANSITIONS.json')),'verified_live_edges':0},
 'stories':{'indexed':205,'events':len(q),'recap':sum(x['kind']=='recap' for x in q),'observations':sum(x['kind']=='observation' for x in q),'events_with_proposed_frames':len(manifests),'individually_reviewed':0},
 'panels':{'required':3*len(q),'captured_proposals':captured,'approved_actual':0,'unbuilt':3*len(q)-captured},
 'assets':{'inherited_inventoried':86,'inherited_browser_views_pass':sum(x['status']=='GEOMETRY_RENDER_PASS' for x in g),'original_studies':len(read(O/'qa/STUDY_GLBS.json')),'cinematic_approved':0},
 'event_webgl_evidence':{'proposed':len(manifests),'certified':0,'reason':'Captured geometry remains subject to source, artistic and technical review.'},
 'tests':['qa/REVIEW_TESTS.json','qa/PILOT_LOCAL_TESTS.json','qa/GEOMETRY_BROWSER.json','qa/STUDY_GLBS.json','qa/JOURNEY_V2_TESTS.json','qa/BOARD_CAPTURES.json','qa/EVIDENCE_REVEAL_TEST.json','qa/BREATHING_MORPH_TEST.json','qa/STORM_MOTION_TEST.json'],
 'limitations':['No independent visual sign-off','Incomplete event-level visual coverage','No physical-device performance certification']
}
dioramas=read(O/'DIORAMA_INDEX.json') if (O/'DIORAMA_INDEX.json').exists() else {}
webgl=read(O/'qa/DIORAMA_WEBGL.json') if (O/'qa/DIORAMA_WEBGL.json').exists() else {}
nav=read(O/'qa/NAVIGATION_REVIEW_TEST.json') if (O/'qa/NAVIGATION_REVIEW_TEST.json').exists() else {}
data['dioramas']={'cyclesStudies':len(dioramas),'full8kViews':sum(bool(x.get('full')) for x in dioramas.values()),
 'overviewFrames':sum(len(x.get('shots',[])) for x in dioramas.values()),
 'webglStudies':len(webgl),'webglFrames':sum(len(x['frames']) for x in webgl.values()),
 'octaneRenders':0,'artisticApproval':0}
data['navigation']['reduced_motion_review_edges']=len(nav.get('edges',[]))
(O/'COVERAGE.json').write_text(json.dumps(data,indent=2))
