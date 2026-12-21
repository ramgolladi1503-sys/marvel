#!/usr/bin/env python3
"""Build the private release index from the existing source and review evidence."""
import argparse
import hashlib
import json
import subprocess
from datetime import datetime
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'LOREVERSE_RELEASE_01'
BASE = 'docs/preproduction/'
INPUTS = [
    'data/source_atlas.json', 'data/R15_scene_contracts.json', 'data/R16_scene_contracts.json', 'data/R8_storyboards.json', BASE+'MASTER_STORYBOARD.json',
    BASE+'CINEMATIC_INDEX.json', BASE+'CAMERA_CUES.json', BASE+'SOUND_CUES.json',
    BASE+'cinematic-panels/manifest.json', 'cinematic/reviewed-art.json',
    'cinematic/art_policy.json', 'cinematic/fidelity_exclusions.json',
    'cinematic/blocked-scenes.json', BASE+'cinematic-qa/review-decisions.jsonl',
    'cinematic/source_audit_policy.json', 'LOREVERSE_RELEASE_01/new-artwork.json',
    'LOREVERSE_RELEASE_01/rejected-artwork.json',
    'LOREVERSE_RELEASE_01/study-direction.json',
    'LOREVERSE_RELEASE_01/source-clarifications.json',
    'LOREVERSE_RELEASE_01/generation-holds.json',
    'LOREVERSE_RELEASE_01/shot-studies.json',
    'LOREVERSE_RELEASE_01/sealed-panel-associations.json',
    'LOREVERSE_RELEASE_01/bottleneck-review.json',
    'LOREVERSE_RELEASE_01/visual-coverage-verification.json',
]
REVIEW_FILES = sorted(p.relative_to(ROOT).as_posix() for p in OUT.glob('reviews-*.json'))

def read(path):
    return json.loads((ROOT / path).read_text())

@lru_cache(maxsize=None)
def digest(path):
    p = (ROOT / path).resolve()
    if not p.is_relative_to(ROOT) or not p.is_file():
        raise ValueError('Missing or unsafe file: '+str(path))
    with p.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def write(name, value):
    p = OUT / name
    temporary = p.with_suffix(p.suffix+'.tmp')
    temporary.write_text(value)
    temporary.replace(p)

def build():
    from r16_policy import ART_STATUS, INDIVIDUAL_PREFLIGHT, classification, validate_policy
    contracts = read('data/R15_scene_contracts.json')
    r16 = read('data/R16_scene_contracts.json')
    atlas = read('data/source_atlas.json')
    master = read(BASE+'MASTER_STORYBOARD.json')
    index = read(BASE+'CINEMATIC_INDEX.json')['events']
    cameras = {x['eventId']: x for x in read(BASE+'CAMERA_CUES.json')['events']}
    sounds = read(BASE+'SOUND_CUES.json')['events']
    crops = read(BASE+'cinematic-panels/manifest.json')['events']
    seals = read('cinematic/reviewed-art.json')
    policy = read('cinematic/art_policy.json')
    blocked = read('cinematic/blocked-scenes.json')
    exceptions = read('cinematic/source_audit_policy.json').get('eventExceptions', [])
    exceptions = {x['eventId']: x for x in exceptions}
    new_art = {x['eventId']: x for x in read('LOREVERSE_RELEASE_01/new-artwork.json')}
    visual_reviews = {p['panelId']: p for r in read('LOREVERSE_RELEASE_01/visual-coverage-verification.json')['records'] for p in r['panels']}
    study_direction = read('LOREVERSE_RELEASE_01/study-direction.json')
    clarifications = read('LOREVERSE_RELEASE_01/source-clarifications.json')
    generation_holds = {x['eventId']: x for x in read('LOREVERSE_RELEASE_01/generation-holds.json')}
    validate_policy(r16, contracts, digest('data/R15_scene_contracts.json'),
                    provider_holds=set(blocked) | set(generation_holds), flag_policy=policy)
    for eid, study in new_art.items():
        hold = generation_holds.get(eid)
        if hold and datetime.fromisoformat(study['createdAtUtc']) >= datetime.fromisoformat(hold['recordedAtUtc']):
            raise ValueError('Study generated after safety hold: '+eid)
    shot_studies = {x['slotId']: x for x in read('LOREVERSE_RELEASE_01/shot-studies.json')}
    associations = {x['slotId']: x for x in read('LOREVERSE_RELEASE_01/sealed-panel-associations.json')}
    bottlenecks = {x['eventId']: x for x in read('LOREVERSE_RELEASE_01/bottleneck-review.json')['records']}
    for shot in shot_studies.values():
        hold = generation_holds.get(shot['eventId'])
        if hold and datetime.fromisoformat(shot['createdAtUtc']) >= datetime.fromisoformat(hold['recordedAtUtc']):
            raise ValueError('Shot generated after safety hold: '+shot['slotId'])
    rejected_art = read('LOREVERSE_RELEASE_01/rejected-artwork.json')
    rejected_hashes = {x['sha256'] for x in rejected_art}
    excluded = {(x['eventId'], x['image'], x['sha256']) for x in read('cinematic/fidelity_exclusions.json')}
    excluded_hashes = {x[2] for x in excluded}
    decisions = {}
    for line in (ROOT/(BASE+'cinematic-qa/review-decisions.jsonl')).read_text().splitlines():
        row = json.loads(line)
        decisions[(row['eventId'], row['image'], row['sha256'])] = row['decision']
    editorial, skipped = {}, set()
    # Targeted follow-up evidence is considered after the original review.
    review_order = sorted(REVIEW_FILES, key=lambda p: (p.endswith('/reviews-extra-odd.json'), p))
    for path in review_order:
        review = read(path)
        skipped.update(x if isinstance(x, str) else x['eventId'] for x in review.get('skipped', []))
        for row in review.get('records', review.get('reviews', [])):
            key = (row['eventId'], row['image'], row['sha256'])
            if row['sourceDetail'] != contracts[row['eventId']]['source']['source_detail']:
                raise ValueError('Editorial source mismatch: '+row['eventId'])
            if not any(a['image'] == row['image'] and a['sha256'] == row['sha256']
                       for a in index[row['eventId']].get('art', [])):
                raise ValueError('Editorial image mismatch: '+row['eventId'])
            decision = row.get('decision', row.get('recommendation'))
            previous = editorial.get(key)
            if previous and path.endswith('/reviews-extra-odd.json'):
                if previous.get('decision') != 'NEEDS_REVIEW':
                    continue
                row = {**row, 'priorReview': {'file': previous['evidenceFile'],
                                              'decision': previous['decision']}}
            editorial[key] = {**row, 'evidenceFile': path, 'decision': decision}
            if row.get('visuallyInspected') is False:
                skipped.add(row['eventId'])
    master_events = {x['eventId']: x for x in master['events']}
    if not (set(contracts) == set(atlas['events']) == set(master_events) == set(index) == set(cameras) == set(sounds)):
        raise ValueError('Source event sets differ')
    provenance, events = {}, {}
    for eid, record in master_events.items():
        source = contracts[eid]['source']
        detail = source['source_detail']
        if detail != atlas['events'][eid]['detail'] or detail != index[eid]['detail']:
            raise ValueError('Source detail mismatch: '+eid)
        detail_hash = hashlib.sha256(detail.encode()).hexdigest()
        assets = record['assets']
        slate = source.get('visible_set_policy', '').strip().lower().startswith('neutral production slate only')
        r16_class = classification(eid, r16)
        r16_preflight = r16_class == INDIVIDUAL_PREFLIGHT
        legacy_slate_only = slate and not r16_preflight
        explicit_block = eid in blocked or eid == 'w22-8'
        blockers = []
        if explicit_block:
            blockers.append({'code': 'GENERATION_OR_EDITORIAL_BLOCK', 'evidence': blocked.get(eid, 'Recovery decision holds w22-8 pending provenance, source fidelity and editorial review.')})
        if slate and not r16_preflight:
            blockers.append({'code': 'NEUTRAL_SLATE_ONLY', 'evidence': source['visible_set_policy']})
        if r16_preflight:
            blockers.append({'code': INDIVIDUAL_PREFLIGHT,
                             'evidence': 'R16 permits interpretive staging; this event still requires individual source, safety, rights and editorial preflight. Generation is not authorized by this classification.'})
        if eid in exceptions:
            blockers.append({'code': 'SOURCE_CLARIFICATION', 'evidence': exceptions[eid]})
        study = new_art.get(eid)
        r16_study_reviewed = bool(
            r16_preflight and study and study.get('visualPolicyVersion') == 'R16'
            and study.get('visualStatus') == ART_STATUS
            and study.get('visualReview', {}).get('decision') == 'ACCEPT_PROVISIONAL_ANCHOR'
            and study.get('visualReview', {}).get('visuallyInspected') is True
            and study.get('sourceEvidence')
            and visual_reviews.get(eid + '/1', {}).get('decision') == 'VERIFIED_VISUAL_INTERPRETIVE')
        if eid in clarifications and study and not r16_study_reviewed:
            raise ValueError('R16 study lacks event-specific preflight evidence: '+eid)
        retained_clarification_hold = eid in clarifications and not r16_study_reviewed
        artwork = []
        excluded_count = 0
        for art in index[eid].get('art', []):
            path, sha = art['image'], art['sha256']
            key = (eid, path, sha)
            if (explicit_block or legacy_slate_only or eid in exceptions or path in policy['blockedPaths']
                or sha in policy['blockedSha256'] or key in excluded or sha in excluded_hashes
                or eid in skipped or editorial.get(key, {}).get('decision') == 'EXCLUDE'
                or decisions.get(key) in ('revise', 'reject') or art.get('flagReview') != 'PASS'
                or seals.get(path) != sha):
                excluded_count += 1
                continue
            if digest(path) != sha:
                raise ValueError('Artwork hash mismatch: '+path)
            pid = eid + ':' + sha
            provenance[pid] = {'eventId': eid, 'path': path, 'sha256': sha,
                               'origin': art.get('origin', 'UNKNOWN'), 'sourceNote': art.get('sourceNote'),
                               'prompt': art.get('prompt'), 'seal': 'cinematic/reviewed-art.json',
                               'index': BASE+'CINEMATIC_INDEX.json', 'rights': 'UNVERIFIED',
                               'approval': 'NONE', 'reviewDecision': decisions.get(key, 'NO_DECISION'),
                               'editorialReview': editorial.get(key)}
            asset = {'path': path, 'sha256': sha, 'status': 'HOLD_SOURCE_FIDELITY_REVIEW', 'provenanceId': pid}
            if retained_clarification_hold:
                asset['reviewMode'] = 'COMPARISON_ONLY'
            artwork.append(asset)
        if study and study.get('origin') == 'EXISTING_AI_GENERATED_HELD_STUDY':
            asset = study.get('sourceAsset', {})
            if (asset.get('path') != study['path'] or asset.get('sha256') != study['sha256']
                    or seals.get(study['path']) != study['sha256']):
                raise ValueError('Unsealed existing study: '+eid)
        if study and 'activePanelIds' in study:
            active = study['activePanelIds']
            if len(active) != len(set(active)) or not set(active) <= {f['id'] for f in study['frames']}:
                raise ValueError('Invalid active study panels: '+eid)
        study_panels = bool(study and (not study.get('alternateForSha256') or study.get('useForPanels') is True))
        if study:
            if study.get('useForPanels') and not (study.get('alternateForSha256') and
                    study.get('alternateReason') and study.get('sourceEvidence')):
                raise ValueError('Alternate panel selection lacks rationale: '+eid)
            if study.get('alternateForSha256') and not any(
                    a['sha256'] == study['alternateForSha256'] for a in artwork):
                raise ValueError('Missing original held artwork for alternate: '+eid)
            # A skipped legacy review remains in force for the original artwork.
            # A separately inspected study can carry its own source and visual review.
            fresh_review = study.get('reviewAfterLegacySkip', {})
            reviewed_after_skip = (fresh_review.get('legacyScope') == 'BOUNDED_REVIEW_SKIPPED'
                                   and bool(fresh_review.get('evidence'))
                                   and bool(study.get('sourceEvidence'))
                                   and bool(study.get('visualReview', {}).get('observation')))
            if reviewed_after_skip:
                review_path = fresh_review['evidence'].split(' ', 1)[0]
                if review_path not in REVIEW_FILES:
                    raise ValueError('Legacy skip evidence mismatch: '+eid)
                prior_review = read(review_path)
                skipped_entry = any((item if isinstance(item, str) else item['eventId']) == eid
                                    for item in prior_review.get('skipped', []))
                deferred_entry = any(row['eventId'] == eid and row.get('visuallyInspected') is False
                                     and row.get('decision') == 'NEEDS_REVIEW'
                                     for row in prior_review.get('records', []))
                if not (skipped_entry or deferred_entry):
                    raise ValueError('Legacy skip evidence mismatch: '+eid)
            if (explicit_block or legacy_slate_only or eid in exceptions or (eid in skipped and not reviewed_after_skip) or
                study['sourceDetail'] != detail or study['sourcePolicy'] != source['visible_set_policy'] or
                study['previewMode'] != 'PRODUCTION_ONLY' or study['approval'] != 'NONE' or
                (r16_preflight and (study.get('visualPolicyVersion') != 'R16' or
                                    study.get('visualStatus') != ART_STATUS or
                                    not study.get('interpretiveDetails'))) or
                digest(study['path']) != study['sha256'] or
                study['path'] in policy['blockedPaths'] or study['sha256'] in policy['blockedSha256'] or
                study['sha256'] in excluded_hashes or study['sha256'] in rejected_hashes):
                raise ValueError('Ineligible provisional study: '+eid)
            if study.get('origin') == 'EXISTING_AI_GENERATED_HELD_STUDY':
                # Keep the original sealed candidate in the manifest, but require
                # explicit private-study consent before either copy can render.
                for original in artwork:
                    if original['path'] == study['path'] and original['sha256'] == study['sha256']:
                        original['reviewMode'] = 'COMPARISON_ONLY'
            # R16 events still require their explicit R16 preflight. For other
            # source-contract events, an already-held study may become a local
            # provisional anchor only after an explicit source-hash-bound visual
            # acceptance. This records visual fit; it does not grant rights or
            # founder approval.
            locally_reviewed_source_match = bool(
                study.get('sourceDetailSha256') == hashlib.sha256(
                    contracts[eid]['source']['source_detail'].encode()).hexdigest()
                and study.get('visualReview', {}).get('decision') == 'ACCEPT_PROVISIONAL_ANCHOR'
                and study.get('visualReview', {}).get('visuallyInspected') is True
                and study.get('visualReview', {}).get('observation')
                and study.get('sourceEvidence'))
            pid = eid + ':' + study['sha256']
            visual_status = (ART_STATUS if r16_preflight or locally_reviewed_source_match
                             else 'HOLD_SOURCE_FIDELITY_REVIEW')
            provenance[pid] = {**study, 'seal': 'LOREVERSE_RELEASE_01/new-artwork.json',
                               'visualStatus': visual_status,
                               'visualPolicyVersion': 'R16' if r16_preflight else 'R15',
                               'rights': 'UNVERIFIED', 'approval': 'NONE',
                               'reviewDecision': ('ACCEPT_PROVISIONAL_ANCHOR' if locally_reviewed_source_match
                                                  else 'HOLD_SOURCE_FIDELITY_REVIEW')}
            artwork.append({'path': study['path'], 'sha256': study['sha256'],
                            'status': visual_status, 'provenanceId': pid,
                            'reviewMode': 'PRODUCTION_ONLY'})
            if study.get('useForPanels'):
                for asset in artwork[:-1]:
                    asset['reviewMode'] = 'COMPARISON_ONLY'
        if excluded_count:
            blockers.append({'code': 'EXCLUDED_OR_UNVERIFIED_ART', 'evidence': 'Existing candidate excluded by source, review, safety or seal policy.', 'count': excluded_count})
        if eid in skipped:
            blockers.append({'code': 'VISUAL_REVIEW_SKIPPED', 'evidence':
                'Legacy artwork review was skipped. The selected study has separate provisional evidence; other legacy holds remain.'
                if study and study.get('reviewAfterLegacySkip') else
                'Independent review withheld this scene. Preserve the hold.'})
        if not artwork:
            evidence = ('R16 individual preflight required; no artwork has been generated or accepted.'
                        if r16_preflight else assets.get('imageCoverageException') or 'No eligible sealed image linked.')
            blockers.append({'code': 'NO_ELIGIBLE_SCENE_ART', 'evidence': evidence})
        else:
            blockers.append({'code': 'SOURCE_AND_RIGHTS_REVIEW', 'evidence': 'Held image. Source fidelity, likeness and rights require review.'})
        allowed = {(a['path'], a['sha256']) for a in artwork}
        panels = []
        for p in assets['storyboardPanels']:
            if retained_clarification_hold:
                continue
            if study and (study.get('useForPanels') or study.get('origin') == 'EXISTING_AI_GENERATED_HELD_STUDY'):
                continue
            if (p.get('image'), p.get('imageSha256')) not in allowed:
                continue
            rendered = p.get('renderedPanel')
            matching = next((f for f in crops.get(eid, {}).get('frames', []) if f['file'] == rendered), None)
            if rendered and (not matching or digest(rendered) != matching['sha256']):
                raise ValueError('Panel render missing or stale: '+eid)
            panels.append({'id': p['panelId'], 'phase': p['phase'], 'image': p['image'],
                           'sha256': p['imageSha256'], 'renderedPanel': rendered,
                           'renderedSha256': matching['sha256'] if matching else None,
                           'crop': matching['crop'] if matching else None, 'independentShot': False})
        for slot in assets['storyboardPanels']:
            if retained_clarification_hold:
                continue
            assoc = associations.get(slot['panelId'])
            if not assoc or (study and (study.get('useForPanels') or study.get('origin') == 'EXISTING_AI_GENERATED_HELD_STUDY')):
                continue
            if (assoc['eventId'] != eid or assoc['sourceDetail'] != detail or assoc['approval'] != 'NONE'
                    or (assoc['image'], assoc['sha256']) not in allowed
                    or any(p['id'] == slot['panelId'] for p in panels)):
                raise ValueError('Invalid sealed association: '+slot['panelId'])
            panels.append({'id': slot['panelId'], 'phase': slot['phase'], 'image': assoc['image'],
                           'sha256': assoc['sha256'], 'renderedPanel': None, 'renderedSha256': None,
                           'crop': None, 'independentShot': False, 'sealedAssociation': True,
                           'reviewMode': 'PRODUCTION_ONLY'})
        if study_panels:
            slots = {p['panelId']: p for p in assets['storyboardPanels']}
            for frame in study['frames']:
                if study.get('activePanelIds') is not None and frame['id'] not in study['activePanelIds']:
                    continue
                if frame['id'] not in slots or digest(frame['path']) != frame['sha256']:
                    raise ValueError('Invalid provisional frame: '+eid)
                shot = shot_studies.get(frame['id'])
                if (shot and study.get('useForPanels') and
                        shot['sourceImageSha256'] == study.get('alternateForSha256')):
                    # Retain the original cut in the shot register as an unselected comparison.
                    shot = None
                if shot:
                    if (shot['eventId'] != eid or shot['sourceImageSha256'] != study['sha256']
                            or shot['sourceDetail'] != detail or digest(shot['path']) != shot['sha256']
                            or shot['approval'] != 'NONE' or shot['previewMode'] != 'PRODUCTION_ONLY'):
                        raise ValueError('Invalid distinct shot study: '+eid)
                    pid = eid + ':' + shot['sha256'] + (':' + frame['id'] if shot.get('reusedFromPanel') else '')
                    provenance[pid] = {**shot, 'seal': 'LOREVERSE_RELEASE_01/shot-studies.json'}
                    panels.append({'id': frame['id'], 'phase': slots[frame['id']]['phase'],
                                   'image': shot['path'], 'sha256': shot['sha256'],
                                   'renderedPanel': shot['path'], 'renderedSha256': shot['sha256'],
                                   'crop': None, 'independentShot': not bool(shot.get('reusedFromPanel')),
                                   'reusedFromPanel': shot.get('reusedFromPanel'), 'reviewMode': 'PRODUCTION_ONLY',
                                   'shotStatus': 'PROVISIONAL_CONTINUITY_REVIEW', 'provenanceId': pid,
                                   'shotCue': shot['shotCue'], 'independentReview': shot.get('independentReview')})
                    continue
                panels.append({'id': frame['id'], 'phase': slots[frame['id']]['phase'],
                               'image': study['path'], 'sha256': study['sha256'],
                               'renderedPanel': frame['path'], 'renderedSha256': frame['sha256'],
                               'crop': frame['crop'], 'independentShot': False, 'reusedFromPanel': frame.get('reusedFromPanel'),
                               'reviewMode': 'PRODUCTION_ONLY'})
        camera = cameras[eid]
        sound = sounds[eid]
        direction = record['direction']
        proposal = camera.get('imageCameraProposal')
        if proposal and (proposal.get('image'), proposal.get('imageSha256')) not in allowed:
            proposal = None
        if not proposal:
            for slot in assets['storyboardPanels']:
                assoc = associations.get(slot['panelId'], {})
                candidate = assoc.get('cameraProposal')
                if candidate:
                    if (assoc.get('eventId') != eid or assoc.get('sourceDetail') != detail or
                            (candidate.get('image'), candidate.get('imageSha256')) not in allowed):
                        raise ValueError('Invalid associated camera proposal: '+eid)
                    proposal = candidate
                    break
        if study:
            from struct import unpack
            with (ROOT / study['path']).open('rb') as stream:
                header = stream.read(24)
            width, height = unpack('>II', header[16:24])
            direction_study = study_direction.get(eid)
            if not direction_study:
                raise ValueError('Missing study direction: '+eid)
            x, y, w, h = study['frames'][-1]['crop'] or [0, 0, width, height]
            # Keep the full viewport covered while moving toward the reviewed crop.
            dx = round(max(-4, min(4, (0.5 - (x+w/2)/width)*8)), 2)
            dy = round(max(-4, min(4, (0.5 - (y+h/2)/height)*8)), 2)
            proposal = {'status': 'PROPOSED_REVIEW_REQUIRED', 'image': study['path'],
                        'imageSha256': study['sha256'], 'method': '2D_STILL_CROP',
                        'focus': study.get('cameraFocus', 'The open palm and cracked glass in the provisional still.'),
                        'durationSeconds': 4.5, 'keyframes': [
                            {'at': 0, 'scale': 1, 'xPercent': 0, 'yPercent': 0},
                            {'at': 0.4, 'scale': 1, 'xPercent': 0, 'yPercent': 0},
                            {'at': 1, 'scale': 1.08, 'xPercent': dx, 'yPercent': dy}],
                        'reducedMotion': 'Hold the full still.'}
        # Add proposed cuts to sealed artwork, including events with alternate studies.
        if not study_panels:
            for i, panel in enumerate(panels):
                shot = shot_studies.get(panel['id'])
                if not shot:
                    continue
                if (shot['eventId'] != eid or shot['sourceDetail'] != detail
                        or not any(a['sha256'] == shot['sourceImageSha256'] for a in artwork)
                        or digest(shot['path']) != shot['sha256'] or shot['approval'] != 'NONE'
                        or shot['previewMode'] != 'PRODUCTION_ONLY'):
                    raise ValueError('Invalid sealed-source shot: '+eid)
                pid = eid + ':' + shot['sha256']
                provenance[pid] = {**shot, 'seal': 'LOREVERSE_RELEASE_01/shot-studies.json'}
                panels[i] = {'id': panel['id'], 'phase': panel['phase'], 'image': shot['path'],
                             'sha256': shot['sha256'], 'renderedPanel': shot['path'],
                             'renderedSha256': shot['sha256'], 'crop': None, 'independentShot': True,
                             'reviewMode': 'PRODUCTION_ONLY', 'shotStatus': 'PROVISIONAL_CONTINUITY_REVIEW',
                             'provenanceId': pid, 'shotCue': shot['shotCue'],
                             'independentReview': shot.get('independentReview')}
        if artwork and len(panels) != 3:
            blockers.append({'code': 'PANEL_ASSOCIATION_GAP', 'evidence': 'Not all three slots have an eligible image.'})
        # Source-provided requirements are retained as a brief for editorial work.
        # Restricted scenes receive no invented staging or image-generation instruction.
        requirements = source.get('build_requirements') or 'No build requirements supplied.'
        if explicit_block:
            action = 'Keep generation blocked. Resolve the recorded provenance or safety restriction before any editorial decision.'
        elif r16_preflight:
            action = ('Confirm the central beat from the cited source, check safety, rights and exact-asset exclusions, '
                      'then document creative staging as interpretive before generation or mapping.')
        elif slate or eid in exceptions:
            action = ('Check the cited source for the setting and continuity of “'+detail+'”. '
                      'Record the evidence or retain the neutral treatment if the source is silent.')
        elif eid in skipped and not (study and study.get('reviewAfterLegacySkip')):
            action = 'Retain the review hold. Resolve the recorded review restriction before showing any candidate.'
        elif not artwork:
            action = 'Resolve the listed source requirements and candidate exclusions before proposing a replacement.'
        else:
            action = 'Review the held image against the source requirements and clear rights before approval.'
        panel_by_id = {p['id']: p for p in panels}
        def panel_status(slot):
            panel = panel_by_id.get(slot)
            if not panel:
                return 'UNBUILT_OR_RESTRICTED'
            if panel.get('independentShot'):
                return 'HELD_DISTINCT_SHOT'
            return 'HELD_CROP' if panel.get('crop') else 'HELD_STILL'
        brief = {'sourceBeat': detail, 'locationAsSupplied': source.get('location'),
                 'visibleSetPolicy': source.get('visible_set_policy'),
                 'requiredEvidence': requirements, 'nextAction': action,
                 'sourcePage': source['source_page'], 'sourceUrl': source['plot_source'],
                 'sourceCue': source.get('source_cue'),
                 'questions': ([
                     'What source passage establishes the location and time of “'+detail+'”?',
                     'Which visible action or consequence is explicitly supported for this event?',
                     'Can the source restriction be resolved without inventing staging?']
                     if slate else [
                     'Does the held visual show “'+detail+'” without assuming unrecorded details?',
                     'What evidence resolves the listed staging and continuity requirements?']),
                 'generationAllowed': False}
        if r16_preflight:
            brief.update({'visualPolicyVersion': 'R16',
                          'classification': INDIVIDUAL_PREFLIGHT,
                          'provisionalArtworkStatus': ART_STATUS,
                          'interpretiveStagingAllowed': True,
                          'generationAuthorized': False,
                          'questions': [
                              'Does the cited source adequately establish the central narrative beat?',
                              'Are the characters, relationships, chronology, important action and outcome supported?',
                              'Which visible staging details are creative interpretation and will be labeled as such?',
                              'Do provider safety, exact-asset, no-flag, rights and editorial checks permit a candidate?']})
        reviewed = [editorial.get((eid, a['path'], a['sha256'])) for a in artwork]
        held_review = next((r for r in reviewed if r and r.get('decision') == 'NEEDS_REVIEW'), None)
        if held_review:
            brief['reviewEvidence'] = held_review['evidenceFile']
            brief['unresolvedVisualQuestion'] = held_review.get('limitations') or held_review.get('limits')
            brief['nextAction'] = ('Resolve the recorded visual limitation against the source before '
                                   'advancing the held study. Retain the existing image and review history.')
        recommendation = next((r for r in reviewed if r and r.get('decision') == 'RECOMMEND_HELD'
                               and r.get('visuallyInspected', True)), None)
        status = 'PARTIAL' if artwork and panels else 'BLOCKED'
        if (recommendation and len(panels) == 3 and proposal and
                proposal['imageSha256'] == recommendation['sha256']):
            status = 'COMPLETE_FOR_REVIEW'
        bottleneck = bottlenecks.get(eid)
        if bottleneck:
            if (bottleneck['sourceDetail'] != detail or bottleneck['approval'] != 'NONE'
                    or not proposal or bottleneck['image'] != proposal['image']
                    or bottleneck['sha256'] != proposal['imageSha256']):
                raise ValueError('Stale bottleneck review: '+eid)
            if bottleneck['decision'] == 'RECOMMEND_HELD':
                if not (study and study.get('sha256') == bottleneck['sha256']
                        and len(panels) == 3 and bottleneck.get('evidence')
                        and not explicit_block and not legacy_slate_only and eid not in skipped):
                    raise ValueError('Ineligible bottleneck promotion: '+eid)
                status = 'COMPLETE_FOR_REVIEW'
                recommendation = {'image': bottleneck['image'], 'sha256': bottleneck['sha256'],
                                  'visibleEvidence': bottleneck['observation'],
                                  'limitations': bottleneck['remainingRequirement'],
                                  'evidenceFile': 'LOREVERSE_RELEASE_01/bottleneck-review.json#'+eid}
        events[eid] = {
            'id': eid, 'source': {'detail': detail, 'page': source['source_page'], 'url': source['plot_source'],
                                   'detailSha256': detail_hash, 'contract': 'data/R15_scene_contracts.json',
                                   'timelineKind': source['kind'], 'unit': source['unit']},
            'status': status, 'approval': 'NONE', 'blockers': blockers, 'artwork': artwork, 'panels': panels,
            **({'visualPolicy': {'version': 'R16', 'classification': r16_class,
                                 'provisionalArtworkStatus': ART_STATUS,
                                 'interpretiveStaging': 'PERMITTED_AFTER_INDIVIDUAL_PREFLIGHT',
                                 'generationAuthorized': False,
                                 'rights': 'UNVERIFIED', 'founderApproval': 'NONE'}}
               if r16_class else {}),
            'panelSlots': [{'id': p['panelId'], 'phase': p['phase'], 'status': panel_status(p['panelId'])}
                           for p in assets['storyboardPanels']],
            'direction': {
                'camera': {'status': 'PROPOSED_REVIEW_REQUIRED' if proposal else 'SOURCE_CLARIFICATION_REQUIRED',
                           'proposal': proposal, 'sourceContract': 'data/R15_scene_contracts.json#'+eid},
                'interaction': {'status': 'PROPOSED_REVIEW_REQUIRED', 'sourceInstruction': source.get('visitor_action'),
                                'permissionUnit': source['unit'], 'links': source.get('source_links', []),
                                'default': 'Require title permission before revealing source or art.'},
                'sound': {'status': 'PROPOSED_REVIEW_REQUIRED', 'ambience': sound['ambience'], 'sfx': sound['sfx'],
                          'music': sound['music'], 'timing': sound['timing'], 'transition': sound['transition']},
                'framing': {'status': ('HELD_STILL_AND_CUTS' if any(p.get('independentShot') for p in panels)
                                      else 'HELD_CROPS' if panels else 'UNBUILT_OR_RESTRICTED'), 'panels': [p['id'] for p in panels],
                            'reducedMotion': 'Use full still when available. Hold until visitor action.'}},
            'shotBrief': brief, 'continuity': {'previous': source.get('previous'), 'next': source.get('next'),
                                               'return': source.get('return'), 'kind': source['kind']}}
        if study and study.get('sourceResolution'):
            events[eid]['sourceResolution'] = {**study['sourceResolution'], 'evidence': study['sourceEvidence']}
        for panel in events[eid]['panels']:
            review = visual_reviews.get(panel['id'])
            if review:
                if (panel['sha256'] != review['imageSha256'] or
                    (panel.get('renderedSha256') or panel['sha256']) != review['renderedSha256']):
                    raise ValueError('Visual review seal mismatch: '+panel['id'])
                panel['visualVerification'] = {'decision': review['decision'], 'observation': review['observation'],
                                               'approval': 'NONE', 'rights': 'UNVERIFIED'}
        shot_rejections = [r for r in rejected_art if r['eventId'] == eid and r.get('slotId')]
        if bottleneck:
            events[eid]['bottleneckReview'] = bottleneck
        if shot_rejections:
            events[eid]['shotReviewIssues'] = [
                {'slotId': r['slotId'], 'reason': r['reason'], 'decision': 'REJECT',
                 'sourceLocation': source.get('location'), 'approval': 'NONE'}
                for r in shot_rejections]
        if eid == 'w39.5-s1' and shot_rejections:
            brief['nextAction'] = ('Resolve the kitchen versus living-room staging against the cited source. '
                                   'Confirm the episode and location before proposing a corrected shot.')
        if study:
            events[eid]['studyProgression'] = {
                'status': 'PROPOSED_REVIEW_REQUIRED',
                'approval': 'NONE',
                'imageSha256': study['sha256'],
                'frames': study['frames'],
                'alternateForSha256': study.get('alternateForSha256'),
                'alternateReason': study.get('alternateReason'),
                'sourceContract': 'data/R15_scene_contracts.json#'+eid,
                'progression': {
                    'mode': 'VISITOR_DRIVEN_STILL_STUDY',
                    'steps': [
                        {'phase': 'Establish', 'action': direction_study['establish']},
                        {'phase': 'Focus', 'action': direction_study['focus'],
                         'focus': proposal['focus'], 'durationSeconds': proposal['durationSeconds']},
                        {'phase': 'Reveal', 'action': direction_study['reveal'], 'sourceBeat': detail},
                        {'phase': 'Hold', 'action': direction_study['exit'],
                         'sourceNext': source.get('next')}
                    ],
                    'automaticAdvance': False, 'reducedMotion': 'Full still throughout.'
                },
                'soundProposal': {
                    'status': 'UNAPPROVED_STUDY', 'default': 'SILENT',
                    'ambience': direction_study['ambience'],
                    'reveal': 'No automatic sound. '+direction_study['sound'],
                    'music': 'Optional existing original motif only after explicit playback.',
                    'onExit': 'Stop playback immediately on navigation.'
                }
            }
        if status == 'PARTIAL' and (not study or study.get('alternateForSha256')):
            comparisons = []
            for asset in artwork:
                record = provenance[asset['provenanceId']]
                review = record.get('editorialReview')
                if not review or not review.get('visuallyInspected'):
                    continue
                evidence = review.get('visibleEvidence')
                limits = review.get('limitations') or review.get('limits')
                if not evidence or not limits:
                    continue
                comparisons.append({
                    'image': asset['path'], 'sha256': asset['sha256'],
                    'visibleEvidence': evidence, 'unresolved': limits,
                    'reviewEvidence': record.get('reviewDecision') and review.get('evidenceFile'),
                    'decision': 'HOLD_SOURCE_FIDELITY_REVIEW'
                })
            if comparisons:
                events[eid]['editorialComparison'] = {
                    'sourceContract': 'data/R15_scene_contracts.json#'+eid,
                    'sourceBeat': detail, 'approval': 'NONE',
                    'comparisons': comparisons,
                    'nextAction': 'Compare the source beat with the recorded visible evidence and resolve each stated limitation before promotion.'
                }
        if status == 'BLOCKED':
            codes = {b['code'] for b in blockers}
            tasks = []
            if INDIVIDUAL_PREFLIGHT in codes:
                tasks.append({'kind': 'R16_EVENT_PREFLIGHT',
                              'evidenceNeeded': ('Verify the source-supported central beat, character identities and relationships, chronology, important action and consequence against the cited source; check provider safety, exact-asset exclusions, the no-national-flags rule, rights and editorial constraints.'),
                              'condition': ('Record event-specific source evidence and identify all creative staging as interpretive. Keep the event blocked and do not generate or map art until this preflight is complete; retain approval NONE and rights UNVERIFIED.')})
            if 'GENERATION_OR_EDITORIAL_BLOCK' in codes:
                tasks.append({'kind': 'PRESERVE_HOLD',
                              'evidenceNeeded': 'Resolve the recorded restriction with the responsible source or rights reviewer before any visual work.',
                              'condition': 'Written clearance under the existing policy.'})
            if 'NEUTRAL_SLATE_ONLY' in codes or 'SOURCE_CLARIFICATION' in codes:
                tasks.append({'kind': 'SOURCE_CLARIFICATION',
                              'evidenceNeeded': 'Locate the passage supporting the setting, time and visible state for “'+detail+'”.',
                              'condition': 'Record a specific source citation and reconcile it with the existing visible-set policy.'})
            if 'VISUAL_REVIEW_SKIPPED' in codes or 'EXCLUDED_OR_UNVERIFIED_ART' in codes:
                tasks.append({'kind': 'PRESERVE_EXCLUSIONS',
                              'evidenceNeeded': 'Inspect the recorded exclusion or review restriction for this event and its exact asset hash.',
                              'condition': 'A permitted editorial decision with provenance is recorded. Keep excluded assets withheld.'})
            if 'NO_ELIGIBLE_SCENE_ART' in codes and not (explicit_block or slate or eid in exceptions or eid in skipped):
                tasks.append({'kind': 'ELIGIBLE_ART_REVIEW',
                              'evidenceNeeded': 'Check the source requirement “'+requirements+'” against the cited event before proposing a scene study.',
                              'condition': 'Confirm source-supported staging and applicable rights and safety rules. Index a reviewed candidate only after inspection.'})
            if 'SOURCE_AND_RIGHTS_REVIEW' in codes:
                tasks.append({'kind': 'SOURCE_AND_RIGHTS_REVIEW',
                              'evidenceNeeded': 'Compare the held image to the source beat and establish provenance and permitted use.',
                              'condition': 'Document fidelity and rights decisions separately from founder approval.'})
            events[eid]['resolutionPlan'] = {
                'status': 'EVIDENCE_REQUIRED', 'sourceContract': 'data/R15_scene_contracts.json#'+eid,
                'sourceBeat': detail, 'sourceUrl': source['plot_source'],
                'sourcePage': source['source_page'], 'tasks': tasks, 'approval': 'NONE'
            }
        if eid in clarifications:
            note = clarifications[eid]
            if note['sourceDetail'] != detail or not slate or note['decision'] != 'RETAIN_NEUTRAL_SLATE':
                raise ValueError('Invalid source clarification: '+eid)
            events[eid]['supplementaryEvidence'] = note
            events[eid]['supplementaryEvidenceStatus'] = (
                'R16_PREFLIGHT_REVIEWED; R15_NOTE_PRESERVED_AS_HISTORY'
                if r16_study_reviewed else
                'R16_PREFLIGHT_REQUIRED; R15_NEUTRAL_SLATE_NOTE_RETAINED')
            if note.get('textStudy') and events[eid].get('resolutionPlan'):
                events[eid]['resolutionPlan']['tasks'].append({
                    'kind': 'REVIEW_SUPPLEMENTARY_EVIDENCE',
                    'evidenceNeeded': note['openQuestion'],
                    'condition': ('Historical R15 note retained. Under R16, exact staging may be interpreted '
                                  'after individual source, safety, rights and editorial preflight.')
                })
        if eid in generation_holds:
            events[eid]['generationHold'] = generation_holds[eid]
        if slate and not r16_preflight and not explicit_block:
            # A source-prescribed textual slate. These steps are review controls,
            # not rendered artwork, spatial staging, or independent shot panels.
            events[eid]['neutralTreatment'] = {
                'status': 'SOURCE_RESTRICTED_TEXT_STUDY',
                'sourceContract': 'data/R15_scene_contracts.json#'+eid,
                'policy': source['visible_set_policy'],
                'steps': [
                    {'label': 'Establish source beat', 'text': detail, 'evidencePage': source['source_page']},
                    {'label': 'Inspect evidence requirement', 'text': requirements,
                     'question': 'Which cited passage supports the required staging?'},
                    {'label': 'Hold for editorial decision',
                     'text': 'Keep the neutral slate until source evidence permits a change.',
                     'returnTo': eid}
                ],
                'camera': 'Fixed text slate. No location geometry or camera path asserted.',
                'sound': 'Silent',
                'interaction': 'Advance or return manually. No automatic reveal.',
                'approval': 'NONE'
            }
        if eid == 'w1-2':
            events[eid]['contactSheet'] = 'docs/preproduction/cinematic-qa/w1-2-shot-study-r1/framing.png'
            if not (ROOT/events[eid]['contactSheet']).is_file():
                events[eid].pop('contactSheet')
            events[eid]['editorialStudy'] = 'docs/preproduction/cinematic-qa/w1-2-shot-study-r1/review.json'
            if proposal and proposal.get('imageSha256') == '08304abeab4db44b29c7b6e5a0e015a1fbeca39189bb30c0fa5b6e31be518cff':
                proposal['focus'] = 'Yinsen, Tony and the visible coil at Tony’s chest.'
                proposal['editorialNote'] = 'The existing table cue does not match this still. See the linked study.'
        if status == 'COMPLETE_FOR_REVIEW':
            events[eid]['reviewPackage'] = {
                'status': 'COMPLETE_FOR_REVIEW', 'approval': 'NONE',
                'image': recommendation['image'], 'imageSha256': recommendation['sha256'],
                'visualEvidence': recommendation.get('visibleEvidence'),
                'limits': recommendation.get('limitations', recommendation.get('limits')),
                'reviewEvidence': recommendation['evidenceFile'],
                'camera': {'method': 'FULL_STILL_WITH_OPTIONAL_CROP',
                           'durationSeconds': camera['durationSeconds'],
                           'sequence': ['Establish the full held image.',
                                        'Review the linked crop proposal against the visible evidence.',
                                        'Hold the full image until the visitor chooses Next.'],
                           'optionalCrop': proposal, 'default': 'Full still',
                           'reducedMotion': 'Full still'},
                'interaction': {'reveal': 'Reveal the source beat after title permission.',
                                'text': detail, 'return': 'Return to the same held image.',
                                'next': source.get('next'), 'autoAdvance': False,
                                'relatedLinks': source.get('source_links', [])},
                'sound': {'ambience': sound['ambience'], 'sfx': sound['sfx'],
                          'music': sound['music'], 'timing': sound['timing'], 'default': 'SILENT'},
                'framing': {'sourceImage': recommendation['image'], 'panels': [p['id'] for p in panels],
                            'independentShots': False, 'reviewRequired': True},
                'progression': {
                    'mode': 'VISITOR_DRIVEN_STILL_STUDY',
                    'steps': [
                        {'phase': 'establish', 'action': 'Show the full held still.'},
                        {'phase': 'focus', 'action': 'Preview the proposed crop.',
                         'focus': proposal.get('focus'), 'durationSeconds': proposal.get('durationSeconds')},
                        {'phase': 'reveal', 'action': 'Reveal the recorded source beat.', 'sourceBeat': detail},
                        {'phase': 'exit', 'action': 'Hold until the visitor chooses the next event.',
                         'sourceNext': source.get('next')}
                    ],
                    'automaticAdvance': False, 'reducedMotion': 'Full still throughout.'
                }}
    paths = []
    for p in master['paths']:
        recap, observations = p['recapEventIds'], p['observationEventIds']
        paths.append({'id': p['pathId'], 'title': p['title'], 'eventIds': recap + observations,
                      'recapEventIds': recap, 'observationEventIds': observations,
                      'navigationNote': 'Separate source rails. Combined IDs are for selection only.'})
        for rail, ids in [('recap', recap), ('observation', observations)]:
            for i, eid in enumerate(ids):
                events[eid].setdefault('sourceRails', []).append({
                    'pathId': p['pathId'], 'rail': rail, 'position': i + 1, 'length': len(ids),
                    'previous': ids[i-1] if i else None,
                    'next': ids[i+1] if i+1 < len(ids) else None
                })
    revision = subprocess.check_output(['git','--no-optional-locks','rev-parse','HEAD'], cwd=ROOT, text=True).strip()
    studies = {e['direction']['sound']['music']['asset'] for e in events.values()
               if e['direction']['sound']['music'].get('mode') == 'OPTIONAL_ORIGINAL_STUDY'
               and e['direction']['sound']['music'].get('status') == 'UNAPPROVED_STUDY'
               and e['direction']['sound']['music'].get('asset')}
    studies.update(s['shotCue']['musicProposal']['asset'] for s in shot_studies.values()
                   if s.get('shotCue', {}).get('musicProposal'))
    result = {'schemaVersion': '1.0', 'sourceRevision': revision,
              'sourceHashes': {p: digest(p) for p in INPUTS + REVIEW_FILES + sorted(studies)}, 'paths': paths, 'events': events,
              'policy': 'Private review only. No founder approval or publication rights are inferred.'}
    return result, provenance

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', required=True)
    parser.parse_args()
    index, provenance = build()
    previous_index = OUT / 'release-index.json'
    if previous_index.is_file():
        old = json.loads(previous_index.read_text())
        def identity(data):
            return [(eid, a['path'], a['sha256']) for eid, e in data['events'].items()
                    for a in e['artwork'] if a.get('reviewMode') != 'PRODUCTION_ONLY']
        if identity(old) == identity(index):
            old_art = [a for e in old['events'].values() for a in e['artwork']
                       if a.get('reviewMode') != 'PRODUCTION_ONLY']
            if all(a.get('contactSheet') and a.get('sheetSha256') and a.get('sheetCell')
                   and digest(a['contactSheet']) == a['sheetSha256'] for a in old_art):
                new_art = [a for e in index['events'].values() for a in e['artwork']
                           if a.get('reviewMode') != 'PRODUCTION_ONLY']
                for before, after in zip(old_art, new_art):
                    for key in ('contactSheet', 'sheetSha256', 'sheetCell'):
                        after[key] = before[key]
                for eid, event in index['events'].items():
                    sheet = next((a['contactSheet'] for a in event['artwork'] if a.get('contactSheet')), None)
                    if sheet and 'contactSheet' not in event:
                        event['contactSheet'] = sheet
    write('release-index.json', json.dumps(index, ensure_ascii=False, separators=(',', ':'))+'\n')
    write('artwork-provenance.json', json.dumps(provenance, ensure_ascii=False, separators=(',', ':'))+'\n')
    lines = ['# Release blocker register', '', 'All records remain private and unapproved. The master index holds the evidence for each event.', '']
    for eid, e in index['events'].items():
        lines.append('## '+eid+' · '+e['status'])
        lines.append('Source page '+str(e['source']['page'])+' · '+e['source']['detail'])
        for b in e['blockers']:
            lines.append('- '+b['code']+' — '+str(b['evidence']))
        lines.append('- Next action — '+e['shotBrief']['nextAction'])
        lines.append('')
    write('BLOCKERS.md', '\n'.join(lines))
    from collections import Counter
    print(json.dumps({'paths': len(index['paths']), 'events': len(index['events']),
                      'statuses': Counter(e['status'] for e in index['events'].values()),
                      'artworkAssociations': len(provenance),
                      'panels': sum(len(e['panels']) for e in index['events'].values())}, indent=2))

if __name__ == '__main__':
    main()
