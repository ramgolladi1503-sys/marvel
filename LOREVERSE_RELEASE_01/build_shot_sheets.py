#!/usr/bin/env python3
"""Build or verify private contact sheets for independently generated cuts."""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from build_contact_sheets import label_file

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'LOREVERSE_RELEASE_01'
SHEETS = OUT / 'shot-contact-sheets'


def render(event):
    panels = event['panels']
    shots = [p for i, p in enumerate(panels) if i == 0 or p.get('independentShot')]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        args = ['ffmpeg', '-v', 'error', '-filter_complex_threads', '1']
        filters = []
        for i, panel in enumerate(shots):
            path = ROOT / (panel.get('renderedPanel') or panel['image'])
            args += ['-threads', '1', '-i', str(path)]
        for i, panel in enumerate(shots):
            label = tmp / f'label-{i}.ppm'
            label_file(label, event['id'] + ' ' + str(i + 1) + ' hold')
            args += ['-threads', '1', '-i', str(label)]
            filters.append(f'[{i}:v]scale=360:240:force_original_aspect_ratio=decrease,'
                           f'pad=360:240:(ow-iw)/2:(oh-ih)/2:color=0x050811,setsar=1[v{i}]')
            filters.append(f'[v{i}][{len(shots)+i}:v]vstack=inputs=2[t{i}]')
        filters.append(''.join(f'[t{i}]' for i in range(len(shots))) + f'hstack=inputs={len(shots)}[out]')
        target = tmp / 'sheet.jpg'
        subprocess.run(args + ['-filter_complex', ';'.join(filters), '-map', '[out]', '-frames:v', '1',
                               '-q:v', '3', '-threads', '1', str(target)], check=True)
        return target.read_bytes()


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--write', action='store_true')
    group.add_argument('--check', action='store_true')
    args = parser.parse_args()
    events = json.loads((OUT / 'release-index.json').read_text())['events']
    selected = [e for e in events.values() if any(p.get('independentShot') for p in e['panels'])]
    failures = []
    if args.write:
        SHEETS.mkdir(exist_ok=True)
    for event in selected:
        path = SHEETS / (event['id'] + '.jpg')
        content = render(event)
        if args.write:
            path.write_bytes(content)
        elif not path.is_file() or path.read_bytes() != content:
            failures.append(event['id'])
    if failures:
        print('FAIL: shot sheets', ', '.join(failures))
        return 1
    print(f'PASS: {len(selected)} distinct-shot sheets')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
