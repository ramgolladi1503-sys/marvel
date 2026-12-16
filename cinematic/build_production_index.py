"""Join existing review evidence without promoting proposed or blocked artwork."""
import argparse, hashlib, json, re
from functools import lru_cache
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'docs/preproduction'
OUT=BASE/'production-review'
SOURCES=['docs/preproduction/CINEMATIC_DIRECTOR.json',
 'docs/preproduction/CINEMATIC_STORYBOARD.json','docs/preproduction/CINEMATIC_INDEX.json',
 'docs/preproduction/SCREEN_MANIFEST.json','docs/preproduction/SCREEN_STUDIES.json',
 'docs/preproduction/SPATIAL_COVERAGE.json','spatial/manifest.json','spatial/ASSET_AUDIT.json',
 'cinematic/blocked-scenes.json','cinematic/art_policy.json',
 'docs/preproduction/qa/NAVIGATION_REVIEW_TEST.json']
CAPTURES='docs/preproduction/screen-studies-qa/manifest.json'
ADDENDA='cinematic/review_direction_addenda.json'
SCORE_MANIFEST='docs/preproduction/cinematic-editorial-audio/manifest.json'
REEL_MANIFEST='docs/preproduction/cinematic-reels/manifest.json'
def read(p):return json.loads((ROOT/p).read_text())
@lru_cache(maxsize=None)
def digest(p):
    with (ROOT/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def encode(data):return json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n'
@lru_cache(maxsize=None)
def local_file(p):
    if not isinstance(p,str) or not p or not (ROOT/p).resolve().is_relative_to(ROOT):
        raise ValueError('Invalid local file')
    return p

def build():
    director,board,index,screen,studies,coverage,spatial,audit,blocked,policy,nav=map(read,SOURCES)
    assets={a["id"]:a for a in audit["assets"]}
    addenda=read(ADDENDA);used_addenda=set()
    scores=read(SCORE_MANIFEST)["scores"];used_scores=set()
    reels={r["pathId"]:r for r in read(REEL_MANIFEST)["paths"]}
    if nav['status']!='PASS':raise ValueError('Navigation evidence not passing')
    for name,pin in nav['sources'].items():
        if digest(local_file(name))!=pin:raise ValueError('Stale navigation evidence: '+name)
    by_study={s['id']:s for s in spatial['studies']}
    screen_studies={s['screen']:s for s in studies['screens']}
    path_titles={p['id']:p['title'] for p in director['paths']}
    captures={}
    for row in read(CAPTURES)['rows']:
        sid,device=row['screen'],row['device']
        board_file=f'docs/preproduction/screens/{sid}/study.html'
        image=f'docs/preproduction/screen-studies-qa/{row["screenshot"]}'
        if digest(board_file)!=row['boardSha256'] or digest(image)!=row['sha256']:
            raise ValueError('Stale screen capture: '+sid+' '+device)
        captures.setdefault(sid,{})[device]={'file':local_file(image),'sha256':row['sha256']}
    screens={}
    for s in screen:
        sid=s['id']; study=screen_studies[sid]
        if set(captures.get(sid,{}))!={'desktop','mobile'}:raise ValueError('Incomplete captures: '+sid)
        capture_units=set()
        for art in study['displayedArt']:
            event_ids=[art['eventId']] if art.get('eventId') else index['worldLinks'].get(art.get('world'),[])
            for eid in event_ids:capture_units.add(index['events'][eid]['unit'])
        screens[sid]={'id':sid,'title':s['title'],'captures':captures[sid],
            'capturePermissions':[{'id':u,'title':path_titles[u]} for u in sorted(capture_units)],
            'study':f'docs/preproduction/screens/{sid}/study.html',
            'edges':s['edges'],'sampleEvents':[x['eventId'] for x in study['displayedArt']]}
    transitions={t['id']:t for t in board['transitions']}
    paths={}
    events_seen=set()
    board_paths={p['id']:p for p in board['paths']}
    for path in director['paths']:
        pid=path['id']
        if not re.fullmatch(r'[A-Za-z0-9_.-]+',pid):raise ValueError('Unsafe path ID')
        panels={}
        for panel in board_paths[pid]['panels']:
            panels.setdefault(panel['eventId'],[]).append(panel)
        events=[]
        for scene in path['recap']+path['observations']:
            eid=scene['id']
            if eid in events_seen or scene['permission']!=pid:raise ValueError('Invalid event permission '+eid)
            events_seen.add(eid)
            cv=coverage['events'][eid]
            if eid not in index['events']:raise ValueError('Missing index event '+eid)
            if index['events'][eid]['unit']!=pid:raise ValueError('Index permission mismatch '+eid)
            is_blocked=eid in blocked
            proposal=addenda.get(eid)
            if proposal:
                if is_blocked or proposal['sourceBeat']!=scene['sourceBeat']:
                    raise ValueError('Invalid editorial proposal: '+eid)
                used_addenda.add(eid)
            pictures=[]
            for art in index['events'][eid]['art']:
                file=art['image']
                if (not is_blocked and art.get('status') in ('HOLD_SOURCE_FIDELITY_REVIEW','INDEXED')
                    and art.get('flagReview')=='PASS'
                    and file not in policy['blockedPaths'] and art['sha256'] not in policy['blockedSha256']):
                    pictures.append({'file':local_file(file),'sha256':art['sha256'],'status':art['status']})
            eligible={(a['file'],a['sha256']) for a in pictures}
            frames=[]
            for p in panels.get(eid,[]):
                render=p.get('renderedPanel')
                permitted=(not is_blocked and p['status'] in ('HOLD_SOURCE_FIDELITY_REVIEW','INDEXED')
                    and (p.get('image'),p.get('imageSha256')) in eligible)
                frames.append({'id':p['id'],'phase':p['phase'],'status':p['status'],
                    'independentShot':p['independentShot'],
                    'file':local_file(render['file']) if render and permitted else None,
                    'sha256':render['sha256'] if render and permitted else None,
                    'cue':p['directorCue']})
            links=[]
            for link in cv['spatialStudyLinks']:
                st=by_study[link['id']]
                links.append({'id':st['id'],'role':link['role'],
                    'viewer':local_file(st['viewer']['path']),
                    'evidence':local_file(st['evidence']['report']['path']),
                    'limitations':st['limitations']})
            sound={**scene['sound'],'sha256':digest('docs/preproduction/'+scene['sound']['file'])}
            if eid in scores:
                score=scores[eid]
                if is_blocked or score['sourceBeat']!=scene['sourceBeat'] or eid not in addenda:
                    raise ValueError('Invalid editorial score: '+eid)
                bounds=[0,scene['opening']['time'][1],scene['progression']['time'][1],scene['ending']['time'][1]]
                if score['boundariesSeconds']!=bounds:raise ValueError('Stale score timing: '+eid)
                prefix='cinematic-editorial-audio/'
                mix=score['files']['mix']
                if digest('docs/preproduction/'+prefix+mix['file'])!=mix['sha256']:
                    raise ValueError('Stale editorial score: '+eid)
                sound={**sound,'sourceSound':sound.copy(),'track':'editorial-'+eid,
                    'file':prefix+mix['file'],'sha256':mix['sha256'],'default':'OFF',
                    'fadeInSeconds':0.12,'fadeOutSeconds':0.65,'editorialScore':True,
                    'stems':{k:{'file':prefix+v['file'],'sha256':v['sha256']} for k,v in score['files'].items() if k!='mix'}}
                used_scores.add(eid)
            events.append({'id':eid,'kind':scene['kind'],'permission':pid,
                'source':{'page':scene['sourcePage'],'url':scene['sourceUrl'],'beat':scene['sourceBeat'],
                          'location':scene['location']},
                'status':scene['status'],'blocked':is_blocked,'blockReason':blocked.get(eid) or scene.get('blockReason'),
                'art':pictures,'panels':frames,'spatial':links,
                'assets':[{'id':aid,'file':local_file(assets[aid]['file']),'sha256':assets[aid]['sha256'],
                    'declaredEventLink':eid in assets[aid]['sourceEvents']} for aid in cv['declaredAssetIds']],
                'proposedLegacyAsset':cv['proposedPrimaryLegacyAsset'],
                'legacyDeclared':cv['primaryHasDeclaredEventLink'],
                'direction':{k:scene[k] for k in ('offsetSeconds','durationSeconds','opening','progression','ending')},
                'interaction':scene['sourceInteraction'],'sound':sound,
                'sourceCamera':scene.get('sourceCamera'),'cameraProposal':scene.get('cameraProposal'),
                'editorialProposal':proposal})
        reel=reels[pid]
        expected_reel_events=[e['id'] for e in path['recap'] if e['id'] in scores]
        if reel.get('editorialEvents',[])!=expected_reel_events:
            raise ValueError('Stale reel score selection: '+pid)
        if expected_reel_events and reel.get('sha256')!=digest('docs/preproduction/cinematic-reels/'+reel['file']):
            raise ValueError('Stale editorial reel: '+pid)
        paths[pid]={'id':pid,'title':path['title'],'events':events,
                    'reel':f'docs/preproduction/cinematic-reels/{pid}.m4a',
                    'reelSha256':digest(f'docs/preproduction/cinematic-reels/{pid}.m4a'),
                    'reelEditorialEvents':expected_reel_events}
    if events_seen!=set(index['events']) or events_seen!=set(coverage['events']):
        raise ValueError('Source event coverage differs')
    if used_addenda!=set(addenda):raise ValueError('Unused editorial proposal')
    if used_scores!=set(scores):raise ValueError('Unused editorial score')
    events=[e for p in paths.values() for e in p['events']]
    all_panels=[p for path in paths.values() for e in path['events'] for p in e['panels']]
    coverage_summary={
        'indexedArtworkEvents':coverage['counts']['eventsWithHeldArtwork'],
        'displayableArtworkEvents':sum(bool(e['art']) for e in events),
        'withheldIndexedEvents':sum(bool(index['events'][e['id']]['art']) and not e['art'] for e in events),
        'displayableCropSlots':sum(bool(p['file']) for p in all_panels),
        'independentShotSlots':sum(bool(p['independentShot']) for p in all_panels),
        'editorialAddenda':len(used_addenda),'editorialScores':len(used_scores),
        'sourceAuthoredDirections':sum(e['direction']['opening'].get('sourceStoryboardStatus')=='INDIVIDUALLY_AUTHORED_PROPOSAL' for e in events),
        'spatialStudies':len(spatial['studies']),
        'approvedEvents':coverage['counts']['approvedEvents']}
    catalog={'version':1,'coverage':coverage_summary,'scope':'Private review. All imagery and timing remain proposed unless separately approved.',
        'sources':{p:digest(p) for p in SOURCES+[CAPTURES,ADDENDA,SCORE_MANIFEST,REEL_MANIFEST]},
        'paths':[{'id':p['id'],'title':p['title'],'events':len(p['events']),
                  'sha256':hashlib.sha256(encode(p).encode()).hexdigest(),
                  'reelEditorialEvents':p['reelEditorialEvents']} for p in paths.values()],
        'screens':screens,'transitions':transitions,
        'counts':{'paths':len(paths),'events':len(events_seen),'panels':sum(len(e['panels']) for p in paths.values() for e in p['events']),
                  'screens':len(screens),'transitions':len(transitions)}}
    return catalog,paths

def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args()
    catalog,paths=build()
    files={OUT/'catalog.json':catalog}
    files.update({OUT/'paths'/(pid+'.json'):data for pid,data in paths.items()})
    for path,data in sorted(files.items(),key=lambda item: item[0].name=='catalog.json'):
        content=encode(data)
        if a.check:
            if not path.is_file() or path.read_text()!=content:raise SystemExit('Stale: '+str(path))
        else:
            if path.is_file() and path.read_text()==content:continue
            path.parent.mkdir(parents=True,exist_ok=True)
            temporary=path.with_suffix(path.suffix+'.partial')
            temporary.write_text(content);temporary.replace(path)
    print(('PASS' if a.check else 'Built'),catalog['counts'])
if __name__=='__main__':main()
