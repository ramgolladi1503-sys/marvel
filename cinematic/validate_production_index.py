"""Validate the unified review index against source records and local artifacts."""
import argparse, hashlib, json
from functools import lru_cache
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'docs/preproduction/production-review'
def load(path):return json.loads(path.read_text())
@lru_cache(maxsize=None)
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
@lru_cache(maxsize=None)
def file(name):
    p=(ROOT/name).resolve()
    if not p.is_relative_to(ROOT) or not p.is_file():raise ValueError('Missing local file: '+name)
    return p
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify-media',action='store_true',help='Hash every linked image and score')
    args=parser.parse_args()
    catalog=load(BASE/'catalog.json')
    for name,pin in catalog['sources'].items():
        if sha(file(name))!=pin:raise ValueError('Stale source: '+name)
    blocked=load(ROOT/'cinematic/blocked-scenes.json')
    policy=load(ROOT/'cinematic/art_policy.json')
    index=load(ROOT/'docs/preproduction/CINEMATIC_INDEX.json')
    board=load(ROOT/'docs/preproduction/CINEMATIC_STORYBOARD.json')
    source_panels={p['id']:p for path in board['paths'] for p in path['panels']}
    director=load(ROOT/'docs/preproduction/CINEMATIC_DIRECTOR.json')
    expected={s['id'] for p in director['paths'] for s in p['recap']+p['observations']}
    audit_policy=load(ROOT/'cinematic/source_audit_policy.json')
    for ref in audit_policy['holdAudits']:
        if 'held-candidate-audit-20261217-' not in ref['file']:continue
        audit=load(file(ref['file']))
        if sha(file(audit['reviewFile']))!=audit['reviewSha256']:raise ValueError('Review snapshot hash')
        if sha(file(audit['packageManifest']))!=audit['packageManifestSha256']:raise ValueError('Package snapshot hash')
        findings={r['eventId']:r for r in audit['reviewRecords']}
        package=load(file(audit['packageManifest']))
        candidates={r['eventId']:r for r in package['records']}
        if set(findings)!=set(candidates):raise ValueError('Review IDs differ from package')
        for row in audit['records']:
            eid=row['eventId'];finding=findings[eid]
            if (finding['decision']!='ELIGIBLE_HOLD' or finding['flagReview']!='PASS'
                or row['sha256']!=finding['sha256'] or row['sha256']!=candidates[eid]['sha256']):
                raise ValueError('Review provenance mismatch: '+eid)
    scores=load(ROOT/'docs/preproduction/cinematic-editorial-audio/manifest.json')['scores']
    source_scenes={s['id']:s for p in director['paths'] for s in p['recap']+p['observations']}
    seen=set();panels=set();images=0
    for path in catalog['paths']:
        p=BASE/'paths'/(path['id']+'.json')
        if sha(p)!=path['sha256']:raise ValueError('Path hash mismatch: '+path['id'])
        data=load(p)
        if data['id']!=path['id'] or len(data['events'])!=path['events']:raise ValueError('Path mismatch')
        reel=file(data['reel'])
        if data.get('reelEditorialEvents') != path.get('reelEditorialEvents'):
            raise ValueError('Reel score list mismatch: '+path['id'])
        reel_manifest=load(ROOT/'docs/preproduction/cinematic-reels/manifest.json')
        reel_row=next((r for r in reel_manifest['paths'] if r['pathId']==path['id']),None)
        if reel_row is None or reel_row.get('editorialEvents',[])!=path['reelEditorialEvents']:
            raise ValueError('Reel manifest mismatch: '+path['id'])
        if path['reelEditorialEvents'] and reel_row.get('sha256')!=data['reelSha256']:
            raise ValueError('Reel manifest hash mismatch: '+path['id'])
        if args.verify_media and sha(reel)!=data['reelSha256']:raise ValueError('Reel hash: '+path['id'])
        for event in data['events']:
            eid=event['id']
            if eid in seen or event['permission']!=path['id']:raise ValueError('Invalid event '+eid)
            seen.add(eid)
            if eid in blocked and (event['art'] or any(p['file'] for p in event['panels'])):
                raise ValueError('Blocked imagery exposed: '+eid)
            eligible={(a['image'],a['sha256']) for a in index['events'][eid]['art'] if a.get('flagReview')=='PASS' and a.get('status') in ('HOLD_SOURCE_FIDELITY_REVIEW','INDEXED')}
            for panel in event['panels']:
                if panel['id'] in panels:raise ValueError('Duplicate panel '+panel['id'])
                panels.add(panel['id'])
                original=source_panels[panel['id']]
                if original['eventId']!=eid or original['phase']!=panel['phase']:raise ValueError('Panel source mismatch: '+panel['id'])
                if panel['file']:
                    rendered=original.get('renderedPanel') or {}
                    if ((original.get('image'),original.get('imageSha256')) not in eligible or
                        (rendered.get('file'),rendered.get('sha256'))!=(panel['file'],panel['sha256'])):
                        raise ValueError('Panel provenance mismatch: '+panel['id'])
                    p=file(panel['file']);images+=1
                    if args.verify_media and sha(p)!=panel['sha256']:raise ValueError('Panel hash: '+panel['id'])
            if index['events'][eid]['unit']!=path['id']:raise ValueError('Index permission mismatch: '+eid)
            for art in event['art']:
                if (art['file'],art['sha256']) not in eligible:raise ValueError('Unreviewed image: '+eid)
                p=file(art['file']);images+=1
                if art['file'] in policy['blockedPaths'] or art['sha256'] in policy['blockedSha256']:
                    raise ValueError('Blocked image: '+eid)
                if args.verify_media and sha(p)!=art['sha256']:raise ValueError('Art hash: '+eid)
            audio=event['sound'];p=file('docs/preproduction/'+audio['file'])
            if args.verify_media and sha(p)!=audio['sha256']:raise ValueError('Score hash: '+eid)
            if audio.get('editorialScore'):
                score=scores[eid];source=source_scenes[eid]
                bounds=[0,source['opening']['time'][1],source['progression']['time'][1],source['ending']['time'][1]]
                if score['sourceBeat']!=source['sourceBeat'] or score['boundariesSeconds']!=bounds:
                    raise ValueError('Score timing mismatch: '+eid)
                if set(audio['stems'])!={'pad','keys','pulse'}:raise ValueError('Missing stems: '+eid)
                for name,stem in audio['stems'].items():
                    stem_expected=score['files'][name]
                    if (stem['file'],stem['sha256'])!=('cinematic-editorial-audio/'+stem_expected['file'],stem_expected['sha256']):
                        raise ValueError('Stem provenance mismatch: '+eid)
                    p=file('docs/preproduction/'+stem['file'])
                    if args.verify_media and sha(p)!=stem['sha256']:raise ValueError('Stem hash: '+eid)
            for asset in event['assets']:
                p=file(asset['file'])
                if args.verify_media and sha(p)!=asset['sha256']:raise ValueError('Legacy asset hash: '+asset['id'])
            for study in event['spatial']:
                file(study['viewer']);file(study['evidence'])
    if seen!=expected or len(panels)!=catalog['counts']['panels']:raise ValueError('Event or panel coverage differs')
    edges=set()
    for screen in catalog['screens'].values():
        file(screen['study'])
        if set(screen['captures'])!={'desktop','mobile'}:raise ValueError('Missing screen captures')
        for capture in screen['captures'].values():
            p=file(capture['file'])
            if args.verify_media and sha(p)!=capture['sha256']:raise ValueError('Screen capture hash: '+str(p))
        for edge in screen['edges']:
            t=catalog['transitions'][edge['id']]
            if t['source']!=screen['id'] or t['destination']!=edge['target'] or edge['target'] not in catalog['screens']:
                raise ValueError('Invalid transition: '+edge['id'])
            edges.add(edge['id'])
    if edges!=set(catalog['transitions']):raise ValueError('Transition coverage differs')
    print('PASS',len(seen),'events,',len(panels),'panels,',len(edges),'transitions,',images,'image links',
          'with media hashes' if args.verify_media else 'with existence checks')
if __name__=='__main__':main()
