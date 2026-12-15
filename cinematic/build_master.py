"""Build the visitor programme and screen transition cue sheet."""
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
out = root / 'docs/preproduction'
read = lambda p: json.loads(p.read_text())
screens = read(out / 'SCREEN_MANIFEST.json')
edges = read(out / 'TRANSITIONS.json')
score = read(out / 'cinematic-audio/manifest.json')
tracks = {x['id']:x for x in score['tracks']}
programme = {
    'status':'PROPOSED',
    'opening':['Asgard','Wakanda','Manhattan · 2012'],
    'openingDirection':'Dissolve through three world studies, then wait at the atlas.',
    'openingSound':'Sound remains off until enabled. Use the wonder, arrival and discovery studies in order.',
    'journey':'The visitor chooses a world or story. Request title permission before revealing a scene.',
    'ending':'Hold the final permitted recap beat, fade the score and offer the atlas or a chosen related title.',
    'continuity':'The atlas branches by visitor choice. Title histories and separate observations remain distinct.',
    'screens':[], 'transitions':[]
}
for s in screens:
    programme['screens'].append({'id':s['id'],'title':s['title'],'direction':s['camera_brief'],
        'desktop':s['desktop'],'mobile':s['mobile'],'board':s['board'],'approval':s['visual_approval']})
for edge in edges:
    cue = 'transition' if edge['duration_ms'] > 0 else None
    programme['transitions'].append({'id':edge['id'],'source':edge['source'],
      'destination':edge['destination'],'action':edge['action'],'mode':edge['mode'],
      'durationMs':edge['duration_ms'],'direction':edge['phases'][1]['instruction'],
      'sound':{'track':cue,'file':'cinematic-audio/'+tracks[cue]['mix'] if cue else None,
               'default':'OFF'},'status':'PROPOSED_REVIEW_REQUIRED'})
(out / 'CINEMATIC_MASTER_PROGRAMME.json').write_text(json.dumps(programme,indent=2)+'\n')
lines = ['# Loreverse · master directing programme','',
         'Private proposal. Timings and cues require creative approval.','',
         '## Opening','',programme['openingDirection'],programme['openingSound'],'',
         '## Visitor progression','',programme['journey'],programme['continuity'],'',
         '## Ending','',programme['ending'],'','## Screen direction','']
for s in programme['screens']:
    lines += [f"### {s['id']} · {s['title']}",'',
              s['direction'],f" [Desktop]({s['desktop']}) · [Mobile]({s['mobile']})",'']
lines += ['## Transition and sound cues','']
for e in programme['transitions']:
    sound = e['sound']['track'] or 'silent'
    lines += [f"- {e['id']} · {e['source']} → {e['destination']} · {e['action']} · "
              f"{e['durationMs']} ms · {sound}. {e['direction']}"]
(out / 'CINEMATIC_MASTER_PROGRAMME.md').write_text('\n'.join(lines).rstrip()+'\n')
print('Mapped',len(screens),'screen directions and',len(edges),'transition cues')
