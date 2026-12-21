#!/usr/bin/env python3
"""Reproduce a private framing study for the held w1-2 image. No approval changes."""
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/preproduction/cinematic-qa/w1-2-shot-study-r1'
IMAGE = 'docs/preproduction/cinematic-art/generated-20261218-opening/diorama/w1-2-electromagnet-cave.png'
IMAGE_SHA = '08304abeab4db44b29c7b6e5a0e015a1fbeca39189bb30c0fa5b6e31be518cff'
EVENT = 'w1-2'
DETAIL = 'Yinsen fits an electromagnet'
# Coordinates are editorial estimates in the source still, measured from its top left.
ROI = [0.32, 0.12, 0.82, 0.73]
FRAMES = [
    {'phase': 'Establish', 'at': 0, 'scale': 1, 'centerOffsetX': 0},
    {'phase': 'Approach sample', 'at': 0.5, 'scale': 1.025, 'centerOffsetX': 0.01},
    {'phase': 'Hold', 'at': 0.7143, 'scale': 1.05, 'centerOffsetX': 0.02},
]

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def load(path):
    return json.loads((ROOT / path).read_text())

def inputs():
    contract = load('data/R15_scene_contracts.json')[EVENT]['source']
    index = load('docs/preproduction/CINEMATIC_INDEX.json')['events'][EVENT]
    master = next(e for e in load('docs/preproduction/MASTER_STORYBOARD.json')['events'] if e['eventId'] == EVENT)
    if contract['source_detail'] != DETAIL or index['detail'] != DETAIL:
        raise ValueError('Source detail changed')
    if EVENT in load('cinematic/blocked-scenes.json'):
        raise ValueError('Event is blocked')
    if sha(ROOT / IMAGE) != IMAGE_SHA:
        raise ValueError('Source image hash changed')
    if not any(a['image'] == IMAGE and a['sha256'] == IMAGE_SHA and
               a['status'] == 'HOLD_SOURCE_FIDELITY_REVIEW' for a in index['art']):
        raise ValueError('Image is not linked to source index')
    panels = master['assets']['storyboardPanels']
    if not panels or any(p['image'] != IMAGE or p['imageSha256'] != IMAGE_SHA for p in panels):
        raise ValueError('Storyboard panel association changed')
    if load('cinematic/reviewed-art.json').get(IMAGE) != IMAGE_SHA:
        raise ValueError('Image seal changed')
    return contract, panels

def crop_box(width, height, frame):
    w = int(width / frame['scale']) // 2 * 2
    h = int(height / frame['scale']) // 2 * 2
    x = int((width - w) / 2 + frame['centerOffsetX'] * width) // 2 * 2
    y = (height - h) // 4 * 2
    if not (0 <= x and 0 <= y and x+w <= width and y+h <= height):
        raise ValueError('Crop outside source')
    if not (x/width <= ROI[0] and y/height <= ROI[1] and
            (x+w)/width >= ROI[2] and (y+h)/height >= ROI[3]):
        raise ValueError('Crop cuts the estimated subject region')
    return [x, y, w, h]

def make():
    contract, panels = inputs()
    if OUT.exists():
        raise FileExistsError('Study directory already exists; preserve it')
    probe = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height',
                            '-of', 'json', str(ROOT / IMAGE)], check=True, capture_output=True, text=True)
    stream = json.loads(probe.stdout)['streams'][0]
    width, height = stream['width'], stream['height']
    frames = [{**f, 'cropPixels': crop_box(width, height, f)} for f in FRAMES]
    filters = ['[0:v]split=3[a][b][c]']
    for label, frame, i in zip('abc', frames, range(3)):
        x,y,w,h = frame['cropPixels']
        filters.append(f'[{label}]crop={w}:{h}:{x}:{y},scale=480:320,setsar=1[p{i}]')
    filters.append('[p0][p1][p2]hstack=inputs=3[out]')
    # Render into a temporary directory inside A, then create the new study directory.
    with tempfile.TemporaryDirectory(dir=OUT.parent) as tmp:
        contact = Path(tmp) / 'framing.png'
        subprocess.run(['ffmpeg','-v','error','-i',str(ROOT / IMAGE),'-filter_complex_threads','1',
                        '-filter_complex',';'.join(filters),'-map','[out]','-frames:v','1',str(contact)],check=True)
        record = {
            'eventId': EVENT, 'status': 'EDITORIAL_STUDY_REVIEW_REQUIRED', 'approval': 'NONE',
            'source': {'contract': 'data/R15_scene_contracts.json', 'page': contract['source_page'],
                       'detail': DETAIL, 'plot': contract['plot_source'], 'location': contract['location']},
            'image': IMAGE, 'imageSha256': IMAGE_SHA, 'sourceStatus': 'HOLD_SOURCE_FIDELITY_REVIEW',
            'provenance': {'index': 'docs/preproduction/CINEMATIC_INDEX.json',
                           'seal': 'cinematic/reviewed-art.json',
                           'origin': 'AI-generated as recorded in the index; generation receipt not verified'},
            'sourceDetailSha256': hashlib.sha256(DETAIL.encode()).hexdigest(),
            'proposedRevealRegion': [0.58, 0.38, 0.66, 0.52],
            'storyboard': 'docs/preproduction/MASTER_STORYBOARD.json',
            'panelIds': [p['panelId'] for p in panels], 'sourceDimensions': [width,height],
            'subjectRegionNormalized': ROI, 'frames': frames,
            'durationSeconds': 4.5, 'motion': 'Proposed still crop only. Establish to 1.2857s, ease to hold at 3.2144s, then wait.',
            'focus': 'Yinsen on the left, Tony on the right and the visible coil at Tony’s chest.',
            'editorialNote': 'The existing camera cue mentions a table. This image shows the coil at the chest. Device placement and likeness remain interpretive.',
            'interaction': 'After title permission, select the coil to reveal the source beat. Return to this image. Next to w1-3 requires its own permitted state.',
            'reducedMotion': 'Show the entire source still. Reveal and Next remain explicit actions.',
            'sound': 'Existing sound cue has silence for ambience, no SFX and optional unapproved cave-resolve music. Default silent.',
            'limitations': ['Contact sheet contains three crops of one still.', 'No independent shots or spatial movement.',
                            'Source fidelity, likeness and rights remain unapproved.'],
            'contactSheet': 'framing.png', 'contactSheetSha256': sha(contact),
            'layout': 'Left to right: establish, approach sample, hold.'}
        OUT.mkdir()
        shutil.copyfile(contact, OUT / 'framing.png')
        (OUT / 'review.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')

def check():
    _, panels = inputs()
    record = json.loads((OUT / 'review.json').read_text())
    if record['imageSha256'] != IMAGE_SHA or record['panelIds'] != [p['panelId'] for p in panels]:
        raise ValueError('Study source association changed')
    if record['approval'] != 'NONE' or sha(OUT / 'framing.png') != record['contactSheetSha256']:
        raise ValueError('Study approval or contact sheet changed')
    if record['sourceDetailSha256'] != hashlib.sha256(DETAIL.encode()).hexdigest():
        raise ValueError('Source detail hash changed')
    for f, saved in zip(FRAMES, record['frames'], strict=True):
        if crop_box(*record['sourceDimensions'], f) != saved['cropPixels']:
            raise ValueError('Crop geometry changed')
    print('PASS: w1-2 source, image seal, panel links, crop bounds and contact sheet hash')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--write', action='store_true')
    group.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.write:
        make()
    check()
