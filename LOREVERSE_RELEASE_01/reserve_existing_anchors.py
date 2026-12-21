#!/usr/bin/env python3
"""Reserve inspected, source-specific existing artwork for empty anchor slots."""
import argparse, datetime, hashlib, json
from pathlib import Path
OUT=Path(__file__).resolve().parent
ROOT=OUT.parent

def read(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('plan',type=Path)
    args=ap.parse_args()
    plan=read(args.plan)
    index=read(OUT/'release-index.json')['events']
    queue=read(OUT/'visual-production-queue.json')['panels']
    reservations=read(OUT/'panel-reservations.json')
    holds={r['eventId'] for r in read(OUT/'generation-holds.json')}
    blocked=read(ROOT/'cinematic/blocked-scenes.json')
    policy=read(ROOT/'cinematic/source_audit_policy.json')
    exceptions={r['eventId'] for r in policy['eventExceptions']}
    excluded={r['sha256'] for r in read(ROOT/'cinematic/fidelity_exclusions.json')}
    excluded.update(r['sha256'] for r in read(OUT/'rejected-artwork.json'))
    art_policy=read(ROOT/'cinematic/art_policy.json')
    excluded.update(art_policy['blockedSha256'])
    excluded_paths=set(art_policy['blockedPaths'])
    decisions={}
    for line in (ROOT/'docs/preproduction/cinematic-qa/review-decisions.jsonl').read_text().splitlines():
        r=json.loads(line)
        if r.get('decision') in ('revise','reject'): decisions[r.get('sha256')]=r['decision']
    for job in plan:
        eid=job['eventId']; pid=eid+'/1'; event=index[eid]
        assert not event['panels'] and not event['artwork'] and queue[pid]['state']=='PREFLIGHT_REQUIRED'
        assert eid not in holds and eid not in blocked and eid not in exceptions
        assert not any(r['panelId']==pid and r['status']=='RESERVED' for r in reservations['reservations'])
        source=ROOT/job['image']; h=sha(source)
        assert h not in excluded and h not in decisions and job['image'] not in excluded_paths
        prov=read(ROOT/job['provenance'])
        row=next(r for r in prov if r.get('eventId')==eid and r.get('file')==source.name)
        assert row.get('flagReview') not in ('FAIL','REJECT')
        if row.get('sha256'): assert row['sha256']==h
        legacy=read(ROOT/job['legacyReview'])
        assert any((r if isinstance(r,str) else r['eventId'])==eid for r in legacy.get('skipped',[])) or any(r['eventId']==eid and r.get('visuallyInspected') is False and r.get('decision')=='NEEDS_REVIEW' for r in legacy.get('records',[]))
        reservations['reservations'].append(dict(eventId=eid,panelId=pid,status='RESERVED',
          reservedAtUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
          repositoryHead=job['repositoryHead'],releaseIndexSha256=sha(OUT/'release-index.json'),
          sourceDetail=event['source']['detail'],sourceDetailSha256=event['source']['detailSha256'],
          sourceEvidence=dict(url=event['source']['url'],supportedBeat=event['source']['detail'],scope='Source contract and plot reference; staging interpretive.'),
          existingCandidateReview=dict(status='EXISTING_MATCH',reason=job['observation']),
          intendedImage=event['source']['detail'],approval='NONE'))
        spec=dict(eventId=eid,name=job['name'],generatedFile=str(source),
          existingProvenance=job['provenance'],legacyReview=job['legacyReview'],
          observation=job['observation'],limits=job['limits'],prompt=row.get('prompt',''))
        dest=OUT/('anchor-spec-'+eid+'.json')
        assert not dest.exists()
        dest.write_text(json.dumps(spec,indent=2,ensure_ascii=False)+'\n')
    (OUT/'panel-reservations.json').write_text(json.dumps(reservations,indent=2,ensure_ascii=False)+'\n')
    print('Reserved',len(plan),'inspected existing anchors')
if __name__=='__main__': main()
