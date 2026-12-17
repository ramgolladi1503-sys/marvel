"""Build a lightweight private review index from held wave manifests."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'docs/preproduction'
CHECKPOINTS = BASE / 'nonproduction-art-checkpoints'
OUTPUT = BASE / 'CHECKPOINT_REVIEW_INDEX.json'


def read(path):
    return json.loads(path.read_text())


def build():
    contracts = read(ROOT / 'data/R15_scene_contracts.json')
    director = read(BASE / 'CINEMATIC_DIRECTOR.json')
    scenes, order = {}, {}
    for path in director['paths']:
        for key in ('recap', 'observations'):
            for scene in path[key]:
                scenes[scene['id']] = scene
                order[scene['id']] = (len(order), path['id'], path['title'])
    blocked = read(ROOT / 'cinematic/blocked-scenes.json')
    framing = read(ROOT / 'cinematic/checkpoint_framing.json')
    policy = read(ROOT / 'cinematic/art_policy.json')
    visual_notes = read(ROOT / 'cinematic/visual_review_notes.json')
    rows, excluded, seen = [], [], set()
    for manifest in sorted(CHECKPOINTS.glob('next-art-wave-20261217-*/manifest.json')):
        data = read(manifest)
        records = data.get('records') or data.get('images')
        if not isinstance(records, list):
            continue
        for record in records:
            eid = record.get('eventId') or record.get('event_id') or record.get('id')
            filename = record.get('file') or record.get('image') or record.get('filename')
            digest = record.get('sha256')
            if not eid or not filename or not digest:
                continue
            image = (manifest.parent / filename).resolve()
            if not image.is_relative_to(manifest.parent.resolve()) or image.suffix.lower() != '.png':
                raise ValueError('Invalid image path: ' + eid)
            if eid in seen or eid in blocked or eid not in contracts or eid not in scenes:
                raise ValueError('Duplicate, blocked or unknown event: ' + eid)
            if digest in policy['blockedSha256'] or str(image.relative_to(ROOT)) in policy['blockedPaths']:
                raise ValueError('Blocked image: ' + eid)
            if hashlib.sha256(image.read_bytes()).hexdigest() != digest:
                raise ValueError('Image hash mismatch: ' + eid)
            seen.add(eid)
            policy_text = contracts[eid]['source'].get('visible_set_policy', '')
            # Scene playback requires a provisional set study. Other policies
            # restrict the study to a slate, asset or artifact.
            if not policy_text.startswith('Provisional study'):
                excluded.append({'id': eid, 'reason': policy_text or 'Missing set policy',
                                 'manifest': str(manifest.relative_to(ROOT))})
                continue
            scene = scenes[eid]
            authored = framing.get(eid)
            if authored:
                if authored['sha256'] != digest:
                    raise ValueError('Framing image hash mismatch: ' + eid)
                focus = authored['focus']
                timing, scales = authored['timing'], authored['scale']
                if (len(focus) != 2 or not all(0 <= v <= 1 for v in focus)
                    or len(timing) != len(scales) or len(timing) < 2
                    or timing != sorted(timing) or timing[0] != 0 or timing[-1] != 1
                    or not all(1 <= v <= 1.12 for v in scales)):
                    raise ValueError('Invalid framing: ' + eid)
                proposal = {'method': '2D_STILL_CROP', 'status': 'PROPOSED',
                    'focus': scene['progression'].get('attentionAnchor') or scene['sourceBeat'],
                    'origin': focus, 'limits': {'maxScale': 1.12, 'maxOffsetPercent': 0},
                    'frames': [{'at': t, 'scale': scale, 'xPercent': 0, 'yPercent': 0}
                               for t, scale in zip(timing, scales)]}
            else:
                proposal = scene.get('cameraProposal')
            note = visual_notes.get(eid)
            if note and (note.get('sha256') != digest or note.get('productionApproved') is not False):
                raise ValueError('Visual review binding mismatch: ' + eid)
            rows.append({
                'visualReview': note,
                'id': eid, 'title': scene['sourceBeat'], 'unit': scene['unit'],
                'pathId': order[eid][1], 'pathTitle': order[eid][2],
                'kind': scene['kind'], 'location': scene['location'],
                'image': str(image.relative_to(ROOT)), 'sha256': digest,
                'manifest': str(manifest.relative_to(ROOT)),
                'opening': scene['opening'], 'progression': scene['progression'],
                'ending': scene['ending'], 'sound': scene['sound'],
                'cameraProposal': proposal,
                'durationSeconds': scene['durationSeconds'], 'sourceUrl': scene['sourceUrl'],
                'status': 'HOLD_SOURCE_FIDELITY_REVIEW',
            })
    rows.sort(key=lambda row: order[row['id']][0])
    def policy_kind(contract):
        value = contract['source'].get('visible_set_policy', '')
        for prefix, kind in [('Provisional study', 'provisional'),
                             ('Neutral production slate', 'neutralSlate'),
                             ('Isolated artifact study', 'isolatedArtifact'),
                             ('Existing environment/asset study', 'existingAsset')]:
            if value.startswith(prefix):
                return kind
        return 'other'
    counts = Counter(policy_kind(c) for c in contracts.values())
    slates = []
    for eid in sorted(contracts, key=lambda key: order[key][0]):
        source = contracts[eid]['source']
        if policy_kind(contracts[eid]) != 'neutralSlate' or eid in blocked:
            continue
        scene = scenes[eid]
        slates.append({'id': eid, 'title': scene['sourceBeat'], 'pathId': order[eid][1],
                       'pathTitle': order[eid][2], 'kind': scene['kind'], 'slate': True,
                       'durationSeconds': scene['durationSeconds'], 'sound': scene['sound'],
                       'revealAt': scene['progression']['time'][0], 'interaction': source['visitor_action'],
                       'transition': source['exit_transition'], 'sourceUrl': scene['sourceUrl']})
    coverage = {'sourceEvents': len(contracts), 'sourcePolicyCounts': dict(sorted(counts.items())),
                'playableHeldStudies': len(rows), 'excludedCheckpointStudies': len(excluded),
                'provisionalEventsWithoutCheckpointStudy': counts['provisional'] - len(rows),
                'approvedPanels': read(BASE / 'CINEMATIC_COVERAGE.json')['approvedPanels']}
    return {'status': 'PRIVATE_UNAPPROVED_2D_STUDIES', 'coverage': coverage,
            'records': rows, 'excluded': excluded, 'neutralSlates': slates}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    content = json.dumps(build(), indent=2, ensure_ascii=False) + '\n'
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_text() != content:
            raise SystemExit('Checkpoint review index is out of date')
    else:
        OUTPUT.write_text(content)
    print('Checkpoint review index verified' if args.check else 'Checkpoint review index written')


if __name__ == '__main__':
    main()
