"""Export the complete proposed directing script as readable Markdown."""
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
out = root / 'docs/preproduction'
plan = json.loads((out / 'CINEMATIC_DIRECTOR.json').read_text())
lines = [
    '# Loreverse · proposed shooting and score script', '',
    'Private production review. All timing is proposed editorial pacing. Recap order follows the shooting Bible. '
    'Supplementary observations remain separate. Camera moves are 2D framing proposals. '
    'Unbuilt images require a source-specific art review before shooting.', '',
    '## Camera grammar', ''
]
for approach in plan['grammar']['approaches'].values():
    lines += [f"### {approach['reference']} · reference principle", '',
              approach['principle'] + ' ' + approach['camera'], '']
for path in plan['paths']:
    lines += [f"## {path['id']} · {path['title']}", '',
              f"Proposed recap duration {path['durationSeconds']} s. "
              f"Opening {path['opening'] or 'none'}. Ending {path['ending'] or 'none'}.", '',
              f"[Timed recap score]({path['scoreReel']})", '',
              'Score progression ' + ' → '.join(f"{c['atSeconds']}s {c['track']}" for c in path['soundArc']) + '.', '']
    for label, scenes in [('Ordered recap', path['recap']), ('Separate observations', path['observations'])]:
        if not scenes:
            continue
        lines += [f'### {label}', '']
        for s in scenes:
            lines += [f"#### {s['id']} · {s['sourceBeat']}", '',
                      f"Source page {s['sourcePage']} · title permission {s['permission']} · "
                      f"duration {s['durationSeconds']} s · {s['artStatus']}.", '',
                      f"- Start {s['opening']['time']} s. {s['opening']['direction']} "
                      f"Source setting {s['location'] or 'unspecified'}.",
                      f"- Progression {s['progression']['time']} s. {s['progression']['direction']} "
                      f"Reveal {s['sourceBeat']}.",
                      f"- End {s['ending']['time']} s. {s['ending']['direction']} {s['ending']['transition']}",
                      f"- Sound [{s['sound']['track']}]({s['sound']['file']}). "
                      f"Fade in {s['sound']['fadeInSeconds']} s and out {s['sound']['fadeOutSeconds']} s. "
                      'Play only after consent.',
                      f"- Artwork {s['art'] or 'UNBUILT'}. "
                      f"Next {s['nextInRail'] or 'end of this rail'}.", '']
(out / 'CINEMATIC_SHOOTING_SCRIPT.md').write_text('\n'.join(lines).rstrip() + '\n')
print('Exported', len(plan['paths']), 'story scripts')
