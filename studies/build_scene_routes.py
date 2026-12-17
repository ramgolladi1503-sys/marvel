"""Index only declared source links to available, source-matched spatial studies."""
import argparse, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'studies/scene_routes.json'
def read(p):return json.loads(p.read_text())
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def build():
    index=read(ROOT/'studies/index.json')
    contracts=read(ROOT/'data/R15_scene_contracts.json')
    blocked=read(ROOT/'cinematic/blocked-scenes.json')
    latest={}
    for study in index['studies']:
        if study.get('supersededBy') or study['eventId'] in blocked:continue
        event=study['eventId']
        if event in latest:raise ValueError('Ambiguous active study '+event)
        latest[event]=study['id']
    routes={}
    for study in index['studies']:
        event,sid=study['eventId'],study['id']
        if event in blocked:continue
        source=contracts[event]
        path=ROOT/'studies'/sid/'source.json'
        if read(path)['source']!=source:raise ValueError('Source mismatch '+sid)
        links=[]
        for link in source['source'].get('source_links',[]):
            target=link.get('target');gate=link.get('gate');unit=link.get('target_unit')
            valid=target in contracts and gate in ('current_title_permission','independent_title_permission')
            if valid:
                dest=contracts[target]['source']
                valid=(unit==dest['unit'] and link.get('target_title')==dest['title']
                       and (gate!='current_title_permission' or unit==source['source']['unit']))
            available=bool(valid and target in latest and target not in blocked)
            links.append({'target':target,'title':link.get('target_title'),'gate':gate,
                'relationship':link.get('relationship'),'study':latest.get(target) if available else None,
                'status':'PROVISIONAL' if available else 'UNAVAILABLE'})
        routes[sid]={'eventId':event,'sourceSha256':digest(path),
                     'next':source['interaction'].get('next'),'links':links}
    return {'status':'HOLD','scope':'Declared source links only; visitor permission required before loading destination geometry.',
            'routes':routes}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
    data=build();s=json.dumps(data,indent=2,ensure_ascii=False)+'\n'
    if args.check:
        if not OUT.exists() or OUT.read_text()!=s:raise SystemExit('Scene routes stale')
    else:OUT.write_text(s)
    print('PASS',len(data['routes']),'studies',sum(l['status']=='PROVISIONAL' for r in data['routes'].values() for l in r['links']),'available declared links')
if __name__=='__main__':main()
