#!/usr/bin/env python3
"""Run release checks and record their actual local output."""
import collections
import datetime
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'LOREVERSE_RELEASE_01'


def main():
    checks = {}
    for name, command in (
        ('release', ['python3', str(OUT / 'validate_release.py')]),
        ('contactSheets', ['python3', str(OUT / 'build_contact_sheets.py'), '--check']),
        ('shotContactSheets', ['python3', str(OUT / 'build_shot_sheets.py'), '--check']),
        ('navigation', ['python3', str(OUT / 'check_navigation.py')]),
        ('browser', ['node', str(OUT / 'validate_browser.mjs')]),
    ):
        run = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
        checks[name] = {'exitCode': run.returncode, 'output': run.stdout.strip(),
                        'stderr': run.stderr.strip()}
    index = json.loads((OUT / 'release-index.json').read_text())
    events = index['events']
    result = {
        'checkedAtUtc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'sourceRevision': index['sourceRevision'],
        'checks': checks,
        'coverage': {
            'events': len(events), 'paths': len(index['paths']),
            'statuses': dict(collections.Counter(e['status'] for e in events.values())),
            'eventsWithHeldArtwork': sum(bool(e['artwork']) for e in events.values()),
            'associatedPanels': sum(len(e['panels']) for e in events.values()),
            'neutralTextStudies': sum('neutralTreatment' in e for e in events.values()),
            'sourceSceneConnections': sum(len(e['direction']['interaction'].get('links', []))
                                          for e in events.values()),
            'founderApproved': sum(e['approval'] != 'NONE' for e in events.values()),
            'independentShotPanels': sum(bool(p.get('independentShot')) for e in events.values() for p in e['panels']),
            'eventsWithThreeDistinctShots': sum(
                len({p['sha256'] for p in e['panels'] if p.get('independentShot') or p['id'].endswith('/1')}) >= 3
                for e in events.values()),
            'panelSlotStatuses': dict(collections.Counter(s['status'] for e in events.values() for s in e['panelSlots'])),
        },
    }
    (OUT / 'validation-results.json').write_text(json.dumps(result, indent=2) + '\n')
    return int(any(check['exitCode'] for check in checks.values()))


if __name__ == '__main__':
    raise SystemExit(main())
