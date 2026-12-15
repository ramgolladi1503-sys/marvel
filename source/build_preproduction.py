from pathlib import Path
import json, hashlib, csv, math, collections, re, itertools
import numpy as np
import trimesh as tm
from trimesh.visual.material import PBRMaterial
from trimesh.visual.texture import TextureVisuals
ROOT=Path(__file__).resolve().parents[1]; D=ROOT/'data'
read=lambda n:json.loads((D/n).read_text()); r=read('r6_shooting_registry.json'); a=read('source_atlas.json'); m=read('r5_manifest.json'); scenes=r['scenes']; assets={x['id']:x for x in m['assets']}
def save(n,x): (D/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def csvsave(n,rows):
 with (D/n).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
# Geometry studies: independent props, no film-exact claim. Y-up; bake transforms.
colors={'iron':([.29,.31,.33,1],.75,.36),'dark':([.07,.09,.12,1],.65,.45),'copper':([.61,.29,.10,1],.75,.37),'ceramic':([.72,.69,.62,1],.1,.65),'blue':([.05,.56,.8,1],.2,.22),'leaf':([.19,.30,.12,1],0,.85),'wood':([.36,.21,.11,1],0,.8),'gold':([.83,.55,.19,1],.7,.32)}
class Forge:
 def __init__(self): self.s=tm.Scene();self.i=0
 def mesh(self,g,pos=(0,0,0),c='iron',rot=None,name='part'):
  if rot is not None:g.apply_transform(rot)
  g.apply_translation(pos); b,me,ro=colors[c];mat=PBRMaterial(name=c,baseColorFactor=b,metallicFactor=me,roughnessFactor=ro,emissiveFactor=[.04,.38,.6] if c=='blue' else [0,0,0]);g.visual=TextureVisuals(uv=np.zeros((len(g.vertices),2)),material=mat);self.i+=1;self.s.add_geometry(g,geom_name=f'{name}_{self.i:03}',node_name=f'{name}_{self.i:03}')
 def box(self,pos,dim,c='iron',name='box'):self.mesh(tm.creation.box(dim),pos,c,name=name)
 def cyl(self,pos,rad,h,c='iron',name='cylinder',axis='y'):
  rot=tm.transformations.rotation_matrix(-math.pi/2,[1,0,0]) if axis=='y' else (tm.transformations.rotation_matrix(math.pi/2,[0,1,0]) if axis=='x' else None);self.mesh(tm.creation.cylinder(rad,h,sections=40),pos,c,rot,name)
 def tor(self,pos,rad,tube,c='copper',name='ring',axis='y'):
  rot=tm.transformations.rotation_matrix(-math.pi/2,[1,0,0]) if axis=='y' else None;self.mesh(tm.creation.torus(rad,tube,major_sections=64,minor_sections=12),pos,c,rot,name)
 def ell(self,pos,sc,c='iron',name='shell'):
  g=tm.creation.icosphere(subdivisions=2);g.apply_scale(sc);self.mesh(g,pos,c,name=name)
 def rod(self,a,b,r,c='iron',name='rod'):
  a,b=np.array(a),np.array(b);d=b-a;g=tm.creation.cylinder(r,np.linalg.norm(d),sections=16);g.apply_transform(tm.geometry.align_vectors([0,0,1],d/np.linalg.norm(d)));self.mesh(g,(a+b)/2,c,name=name)
 def export(self,id,name,events,description):
  path=ROOT/'models'/f'{id}.glb';path.write_bytes(self.s.export(file_type='glb',include_normals=True));s=tm.load(path,force='scene');bounds=s.bounds.tolist();mid=s.bounds.mean(axis=0);rad=float(np.linalg.norm(s.extents)/2);assets[id]={'id':id,'name':name,'kind':'prop','file':f'models/{id}.glb','event_ids':events,'description':description,'bounds':bounds,'triangle_count':sum(len(g.faces) for g in s.geometry.values()),'mesh_count':len(s.geometry),'bytes':path.stat().st_size,'sha256':sha(path),'units':'local study units; placement scale explicit','up_axis':'Y','camera':{'target':mid.tolist(),'orbit_radius':rad*2.6,'near':rad*.001,'far':rad*20},'quality':'R11 procedural prop study; art approval pending','rights':'original procedural geometry; underlying franchise IP not cleared','asset_role':'R11_pilot_prop_study','capture_verified':False,'browser_capture':None,'continuity':'pilot source event scoped; not exact screen reconstruction'}
f=Forge();f.cyl((0,.08,0),.48,.16,'dark','base');f.cyl((0,.2,0),.39,.13,'ceramic','insulator');f.cyl((0,.28,0),.23,.12,'iron','core');
for y in np.linspace(.18,.33,8): f.tor((0,float(y),0),.32,.023,'copper','coil')
for x in [-.33,.33]:f.cyl((x,.35,0),.05,.09,'copper','terminal');f.rod((x,.36,0),(x*1.8,.12,-.3),.023,'dark','lead')
f.export('early_electromagnet','Early electromagnet · device study',['w1-2'],'Distinct non-luminous coil device, not the later arc reactor.')
f=Forge();f.box((0,.08,0),(1.1,.16,.7),'wood','base');f.box((0,.6,-.24),(.96,1.0,.12),'dark','frame_back');
for x in [-.51,.51]:f.box((x,.61,-.15),(.09,1.06,.15),'iron','frame_side')
for y in [.1,1.12]:f.box((0,y,-.15),(1.1,.08,.15),'iron','frame_edge')
f.tor((0,.62,.02),.33,.075,'iron','reactor_ring','z');f.tor((0,.62,.12),.26,.035,'blue','reactor_glow','z');f.cyl((0,.62,.08),.16,.16,'blue','core','z');
for t in np.linspace(0,2*math.pi,10,endpoint=False):f.box((.31*math.cos(t),.62+.31*math.sin(t),.1),(.07,.07,.10),'copper','coil_module')
f.export('framed_reactor_study','Framed reactor · display study',['w1-s7'],'Interpretive frame and reactor; no copied inscription.')
f=Forge();f.box((0,.1,0),(1.9,.2,1.4),'dark','base');f.cyl((0,.31,0),.6,.2,'iron','plinth');f.tor((0,.49,0),.52,.08,'copper','ring');f.ell((0,.85,0),(.24,.24,.24),'blue','sample');
for t in np.linspace(0,2*math.pi,6,endpoint=False):
 x,z=.7*math.cos(t),.7*math.sin(t);f.rod((x,.22,z),(x,.88,z),.07,'iron','support');f.rod((x,.88,z),(x*.45,.86,z*.45),.045,'gold','probe')
f.export('element_apparatus_study','Replacement-element apparatus · blocking study',['w3-6'],'Abstract research apparatus, not a film-accurate accelerator.')
f=Forge();f.tor((0,.06,0),.55,.12,'wood','floating_ring');
for i,t in enumerate(np.linspace(0,2*math.pi,48,endpoint=False)):
 f.ell((.54*math.cos(t),.14,.54*math.sin(t)),(.09,.06,.14),'leaf','foliage')
f.cyl((0,.12,0),.21,.12,'iron','device_base');f.tor((0,.21,0),.15,.035,'blue','device_ring');f.cyl((0,.19,0),.08,.065,'blue','device_core');f.export('memorial_reactor_study','Floating memorial reactor · study',['w22-s7'],'Symbolic floating arrangement; not an exact prop replica.')
f=Forge();f.box((0,.08,0),(1.5,.16,1.0),'dark','stand');f.ell((0,1.4,0),(.38,.47,.23),'iron','torso');f.box((0,1.12,.01),(.63,.40,.4),'iron','waist');f.ell((0,2.05,0),(.24,.28,.22),'iron','helmet');f.box((0,2.08,.20),(.31,.045,.03),'dark','visor');f.cyl((0,1.55,.24),.115,.06,'blue','chest_device','z');
for side in [-1,1]:
 x=side*.48;f.ell((x,1.73,0),(.19,.22,.19),'iron','shoulder');f.rod((x,1.63,0),(side*.57,1.17,0),.12,'iron','arm');f.box((side*.58,1.12,.02),(.26,.32,.3),'dark','forearm');f.rod((side*.19,1.02,0),(side*.23,.48,0),.15,'iron','thigh');f.box((side*.23,.32,0),(.34,.43,.36),'iron','shin');f.box((side*.23,.12,.12),(.35,.17,.59),'dark','boot')
f.export('early_armour_study','Early armour · silhouette study',['w1-4'],'Static mechanical suit study. Not rigged, not exact Mark I.')
# Geography: set IDs are event-scoped unless explicit shared model. Never equate a generic kit with a location.
places={}; geoevents={}; unknown=[]
world_parents={'asgard':'realm_asgard','bifrost_observatory':'realm_asgard','new_asgard':'earth','wakanda':'earth','wakanda_coast':'earth','wakanda_battlefield':'earth','new_york_2012':'earth','malibu_house':'earth','stark_workshop':'earth','stark_expo':'earth','afghanistan_cave':'earth','stark_lakeside_cabin':'earth','avengers_compound':'earth','avengers_compound_ruined':'earth','leipzig_airport':'earth','titan':'planet_titan','thanos_garden':'realm_unassigned','tva':'realm_tva','temporal_loom':'realm_tva','earth_828':'earth_828','quantum_realm':'realm_quantum','universe_stage':'multiverse'}
for id,s in scenes.items():
 aid=s['primary_asset']; loc=s['location']; asset=assets.get(aid); generic=aid and aid.startswith('set_'); exact=asset and asset['kind']=='environment' and not generic and s['model_status'] in ['MANIFEST_ANCHOR_STUDY','AUTHORED_STUDY']
 if exact: pid='study:'+aid; parent=world_parents.get(aid,'realm_unassigned'); kind='shared_model_study_not_verified_location'
 elif loc.startswith('Location not supplied') or loc.startswith('Setting unresolved'):pid=None;unknown.append(id);parent=None;kind='unresolved'
 else:pid='event:'+id;parent=None;kind='generic_or_candidate_event_location'
 if pid:
  p=places.setdefault(pid,{'id':pid,'label':asset['name'] if exact else loc,'kind':kind,'parent':parent,'asset':aid,'events':[],'coordinate_status':'local geometry only; geographic coordinates unknown','continuity':'source unit scoped on each instance'});p['events'].append(id)
 geoevents[id]={'place_id':pid,'location_as_supplied':loc,'model_status':s['model_status'],'primary_asset':aid,'source_unit':s['unit']}
roots=[{'id':i,'label':l,'parent':None if i=='multiverse' else 'multiverse','coordinates':None,'status':'editorial navigation domain; not physical coordinates'} for i,l in [('multiverse','Multiverse'),('earth','Earth / source-scoped histories'),('realm_asgard','Asgard'),('planet_titan','Titan'),('realm_tva','TVA'),('earth_828','Earth-828'),('realm_quantum','Quantum Realm'),('realm_unassigned','Unassigned realm')]]
# Editorial sectors: not astronomical distances. 13 source catalogue nodes + priority stops.
layout_ids=list(dict.fromkeys(list(m['catalogue'].values())+['titan','stark_workshop','avengers_compound_ruined','stark_lakeside_cabin']))
layout=[{'asset':id,'position':[round(20*math.cos(i*2*math.pi/len(layout_ids)),3),round(2*math.sin(i*4*math.pi/len(layout_ids)),3),round(20*math.sin(i*2*math.pi/len(layout_ids)),3)],'meaning':'navigation-only layout; not canonical adjacency'} for i,id in enumerate(layout_ids)]
save('R7_geography.json',{'roots':roots,'places':list(places.values()),'events':geoevents,'unresolved_events':unknown,'navigation_layout':layout,'scale_policy':'L0 editorial graph, L1 realm, L2 settlement, L3 building, L4 interior, L5 prop; no cross-model continuous traversal without shared metric transform.'})
# Full character / variant register: credits are not scene attendance.
people=[]
for name,p in a['people'].items():
 units=list(dict.fromkeys(a['credits'][i]['unit'] for i in p.get('credits',[]) if 0<=i<len(a['credits'])));people.append({'id':p['id'],'name':name,'aliases':p.get('aliases',[]),'guide':p.get('guide'),'credited_units':units,'variants':p.get('variants',[]),'role':p.get('role'),'model':None,'rig_status':'UNBUILT','scene_presence':'requires event-level review; cast credits do not prove presence','rights':'no actor likeness clearance'})
save('R10_characters.json',{'characters':people,'versions':[dict(v,model=None,costume_status='REVIEW_REQUIRED',rig_status='UNBUILT') for v in a['versions']],'credits':a['credits']})
# Event-level production contracts. preserve all R6 authored prose verbatim and keep drafts.
byasset=collections.defaultdict(list); need=[]; contracts={}; storyboards=[]; state_rows=[]; camera={}; interactions={}; sound={}
for id,s in scenes.items():
 aid=s['primary_asset']; related=list(dict.fromkeys(s['related_props']+s['other_associated_assets']+s['manifest_asset_associations'])); ids=list(dict.fromkeys(([aid] if aid else [])+related));
 for x in ids:
  if x in assets:byasset[x].append(id)
 status=s['model_status']; isobs=s['kind']=='observation'; c=s['camera_blocking']; camera[id]={'status':'BOUNDS_BLOCKING_DRAFT' if aid else 'NO_MODEL','asset':aid,'source':c,'collision_certified':False,'semantic_locator':None,'transition':'CUT_AFTER_READY' if aid else 'NEUTRAL_SLATE','reduced_motion':'final keyframe'}
 interactions[id]={'title_gate':s['unit'],'discover':s['visitor_action'],'next':s['next'],'previous':s['previous'],'related':s['source_links'],'object_binding':'REVIEW_REQUIRED','return_policy':'restore prior event and camera; no implicit next'}
 sound[id]={'direction':s['atmosphere'],'audio_asset':None,'default':'silent','rights':'original or cleared only','mix':'voice optional; no autoplay'}
 state_rows.append({'event_id':id,'source_unit':s['unit'],'state_id':'state:'+id,'geometry':aid or '', 'status':'EVENT_STATE_NOT_AUTHORED','observation':isobs,'world_state_policy':s['state_policy']})
 panels=[{'phase':'establish','caption':s['opening_frame'],'capture':f'qa/r5/{aid}.png' if aid else None},{'phase':'move','caption':s['camera_movement'],'capture':None},{'phase':'hold','caption':s['hold_frame'],'capture':None}]
 storyboards.append({'event_id':id,'title':s['title'],'direction_status':s['direction_status'],'panels':panels,'status':'R6 prose storyboard; only pilot gets fresh shot captures; R5 asset captures not event frames'})
 req={'event_id':id,'title':s['title'],'source_unit':s['unit'],'source_page':s['source_page'],'event':s['source_detail'],'location':s['location'],'primary_asset':aid or '', 'existing_assets':';'.join(ids),'model_status':status,'geometry_requirement':s['build_requirements'],'character_rig_status':'REVIEW_REQUIRED','animation_status':'UNBUILT','state_status':'REVIEW_REQUIRED','art_status':'NOT_APPROVED','priority':'P0' if id in set(r['curated_routes'][2]['stops']) else 'P1' if s['direction_status']=='INDIVIDUALLY_AUTHORED_PROPOSAL' else 'P2'};need.append(req)
 contracts[id]={'source':s,'geography':geoevents[id],'state_id':'state:'+id,'camera':camera[id],'interaction':interactions[id],'audio':sound[id],'production_status':'NOT_RELEASE_READY'}
for id,asset in assets.items():asset['production_events']=list(dict.fromkeys(byasset[id]+asset.get('event_ids',[])))
save('R7_asset_manifest.json',{'version':'R7-R16 draft','asset_count':len(assets),'assets':list(assets.values())});csvsave('R7_event_bill_of_materials.csv',need)
save('R8_storyboards.json',storyboards);save('R9_camera_registry.json',camera);save('R10_interactions.json',interactions);csvsave('R10_world_states.csv',state_rows);save('R10_sound_cues.json',sound);save('R15_scene_contracts.json',contracts)
# World art direction (proposed, not approved).
art={'asgard':{'palette':['aged gold','ivory stone','deep indigo'],'materials':['brushed alloy','weathered masonry','water'],'light':'warm key / cool sky','density':'layered skyline and palace details'},'stark_workshop':{'palette':['graphite','neutral steel','cold cyan'],'materials':['anodized alloy','rubber','powder coat'],'light':'practical task lights, restrained blue interface','density':'workbench cables tools and distinct armour stations'},'malibu_house':{'palette':['limestone','warm timber','ocean blue'],'materials':['glass','concrete','stone'],'light':'natural coastal sky','density':'furnished rooms, coastal strata'},'new_york_2012':{'palette':['slate','sandstone','glass blue'],'materials':['concrete','steel','glazing'],'light':'neutral daylight; portal light separately controlled','density':'individual facade rhythms'},'titan':{'palette':['ochre','rust','dust gray'],'materials':['fractured rock','oxidized alloy'],'light':'diffuse amber sky','density':'ruined layers and distant structures'},'avengers_compound_ruined':{'palette':['charcoal','dust gray','muted amber'],'materials':['concrete','rebar','broken asphalt'],'light':'overcast; no permanent portal glow in unrelated states','density':'crater and broken structures'},'stark_lakeside_cabin':{'palette':['pine','warm wood','water blue'],'materials':['timber','water','foliage'],'light':'soft quiet daylight','density':'preserve negative space and waterline'},'tva':{'palette':['amber','olive','brown'],'materials':['brass','stone','laminate'],'light':'practical institutional fixtures','density':'repeating corridors'},'wakanda':{'palette':['vegetation green','earth','gold'],'materials':['stone','metal','vegetation'],'light':'bright diffuse sky','density':'terrain-integrated city'},'default':{'palette':['source-reviewed'], 'materials':['source-reviewed'],'light':'neutral study lighting until review','density':'review required'}}
save('R8_art_direction.json',art)
# Explicit pilot shot coordinates in asset-local coordinates, measured against mesh bounds. Geometry-space studies, not screen reconstructions.
# pos/target arrays, then optional prop instances with explicit scale and origin, click to inspect via projected anchor.
pilot=[]
def shot(id,asset,label,frames,focus=None,prop=None,place=None,scale=None,notes='',event=None,seconds=5,excursion=False):
 s=scenes.get(event or id); p={'id':id,'event_id':None if excursion else (event or id),'title_gate':s['unit'] if s else 'w1','label':label,'asset':asset,'frames':[{'time':round(i*seconds/(len(frames)-1),3),'eye':x[0],'target':x[1]} for i,x in enumerate(frames)],'fov':50,'duration':seconds,'focus':focus,'prop':{'id':prop,'position':place,'scale':scale} if prop else None,'note':notes,'state_status':'BLOCKING_ONLY','transition':'CUT_AFTER_READY','source_kind':'excursion' if excursion else s['kind'],'opening':s['opening_frame'] if s and not excursion else 'Optional editorial location study; not an asserted recap event.','interaction':s['visitor_action'] if s and not excursion else 'Inspect location; return to the curated route.','source_detail':s['source_detail'] if s and not excursion else None,'source_page':s['source_page'] if s and not excursion else None};pilot.append(p)
shot('w1-2','afghanistan_cave','The first device',[([1,3,9],[-2,.8,-1]),([-1,2,4],[-2.8,1,-1]),([-1.5,1.8,2.5],[-3,1,-1])],[-3,1.2,-1],'early_electromagnet',[-3,.9,-1],.55,'New device proxy on existing workbench; no medical reenactment.')
shot('w1-4','afghanistan_cave','An armour takes shape',[([4,2.6,7],[0,1,1]),([2.5,2.0,4],[0,1,1]),([1.8,1.8,3.3],[0,1.1,1])],[0,1.2,1],'early_armour_study',[0,.12,1],.9,'Static prototype suit on existing platform; no character animation.')
shot('malibu-excursion','malibu_house','Malibu · location excursion',[([20,12,26],[0,1,0]),([12,7,17],[0,1,0]),([8,5.5,10],[0,1.2,0])],[0,2,0],notes='Optional location study. Intentional cut to separate workshop asset.',event='w1-2',excursion=True)
shot('w1-s2','stark_workshop','A device exchanged',[([5,2.5,5],[0,1,.9]),([3,1.9,4],[0,1,.9]),([1.5,1.7,3.8],[0,1.0,.9])],[0,1,.9],'arc_reactor',[0,.94,1.2],.23,'Existing reactor is a study, not exact exchange variant.')
shot('w1-s3','stark_workshop','The test floor',[([6,2.6,5],[0,.8,0]),([4,1.9,4],[0,.8,0]),([2.6,1.7,4],[0,.6,0])],[0,.5,0],notes='Assembly platform geometry; boot thrust animation missing.')
shot('w1-s7','stark_workshop','The old reactor',[([5,2.2,5],[2,1.2,1]),([3.5,1.8,3.7],[2,1.2,1]),([2.7,1.7,2.9],[2,1.2,1])],[2,1.25,1],'framed_reactor_study',[2,.91,1],.62,'New display study on bench; frame is interpretive.')
shot('w3-6','stark_workshop','A new element',[([-5,2.3,5],[-2,1.4,1]),([-3,1.8,4],[-2,1.4,1]),([-2.8,1.7,3.3],[-2,1.3,1])],[-2,1.5,1],'element_apparatus_study',[-2,.91,1],.65,'New research apparatus study, no exact film reconstruction.')
shot('w6-8','new_york_2012','The skyline opens',[([20,16,24],[0,4,0]),([11,13,17],[0,5,0]),([6,11,13],[0,6,0])],[0,7.5,0],notes='Portal already present in base mesh; independent pre-portal state pending.')
shot('w19-7','titan','A ruined world',[([23,12,23],[0,1,0]),([12,6,14],[0,2,0]),([8,3.6,10],[0,2,0])],[0,1,0],notes='Ruins study; no characters or battle reenactment.')
shot('w19-9','titan','A critical exchange',[([14,7,16],[0,2,0]),([8,4,10],[0,1.4,0]),([6,3.1,8],[0,1.3,0])],[0,1.2,0],notes='No exact Time Stone handoff rig; focus remains contextual.')
shot('w22-5','avengers_compound','A navigation problem',[([24,12,25],[0,1,0]),([15,7,16],[0,1,0]),([10,4.8,11],[0,1,0])],[0,1.5,0],notes='Exterior context only; source does not certify lab location.')
shot('w22-12','avengers_compound_ruined','The final battlefield',[([25,15,25],[0,1,0]),([14,7,16],[0,1,0]),([8,4,10],[0,1,0])],[0,.4,0],notes='Earth battlefield study. No exact action, character or Stone state.')
shot('w22-13','avengers_compound_ruined','The consequence',[([11,5,12],[0,.8,0]),([8,3.3,10],[0,.8,0]),([6,2.4,8],[0,.8,0])],[0,.6,0],notes='Hold on environment, no actor likeness or implied exact location.',seconds=6)
shot('w22-s7','stark_lakeside_cabin','The memorial',[([14,8,16],[0,.2,4]),([6,3.5,10],[1.2,.2,6]),([3,1.5,8],[1.2,.2,6])],[1.2,.1,6],'memorial_reactor_study',[1.2,-.17,6],.7,'Symbolic floating reactor next to dock; static blocking only.',seconds=6)
save('R11_pilot_shots.json',{'title':'Tony Stark · engineering and consequence','shots':pilot,'policy':'Curated editorial journey; companions not chronological; no automatic advancement. Every title independently allowed.'})
# Exact structural checks, source equality, asset checksums, coverage totals.
assert len(scenes)==2139 and len(r['chapters'])==205 and set(scenes)==set(a['events']);assert all(s['source_detail']==a['events'][id]['detail'] for id,s in scenes.items());assert all(x['sha256']==sha(ROOT/x['file']) for x in assets.values());assert all(p['asset'] in assets and (not p['prop'] or p['prop']['id'] in assets) for p in pilot)
assert all(x is None or x in scenes for s in scenes.values() for x in [s['next'],s['previous']]);assert all(p['event_id'] is None or p['event_id'] in scenes for p in pilot)
summary={'chapters':len(r['chapters']),'events':len(scenes),'recap':sum(s['kind']=='recap' for s in scenes.values()),'observations':sum(s['kind']=='observation' for s in scenes.values()),'distinct_nonempty_location_labels':len(set(s['location'] for s in scenes.values())),'geography_place_records':len(places),'geography_unresolved':len(unknown),'source_no_location_label':sum(s['location']=='Location not supplied in source beat' for s in scenes.values()),'characters':len(people),'versions':len(a['versions']),'credits':len(a['credits']),'assets':len(assets),'new_pilot_props':5,'pilot_shots':len(pilot),'events_with_original_primary':sum(bool(s['primary_asset']) for s in scenes.values()),'events_without_original_primary':sum(not s['primary_asset'] for s in scenes.values()),'individual_directions':r['counts']['authored_events'],'source_integrity':'PASS','checksum_integrity':'PASS','source_links':len(r['source_links']),'cross_story_connections':len(r['cross_story_connections']),'source_sha256':sha(D/'r6_shooting_registry.json')}
save('validation.json',summary);print(summary)
