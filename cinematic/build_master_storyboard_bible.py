"""Build a compact, source-linked visitor storyboard Bible from canonical indexes."""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/preproduction'


def read(relative):
    return json.loads((ROOT / relative).read_text())


def relpath(value):
    if not isinstance(value, str) or not value:
        return None
    p = Path(value)
    if p.is_absolute():
        try:
            return p.relative_to(ROOT).as_posix()
        except ValueError:
            return value
    return p.as_posix()


def build_path_sequences(storyboard_paths):
    """Derive ordered neighbors without crossing story or timeline rails."""
    result = defaultdict(list)
    for path_id, path in storyboard_paths.items():
        for rail in ('recap', 'observations'):
            event_ids = path.get(rail, [])
            for position, eid in enumerate(event_ids):
                result[eid].append({
                    'pathId': path_id,
                    'rail': rail,
                    'position': position,
                    'previousEventId': event_ids[position - 1] if position else None,
                    'nextEventId': event_ids[position + 1] if position + 1 < len(event_ids) else None
                })
    return result


def image_coverage_exception(event_id, artwork, slate, blocked_scenes, art_queue,
                             event_exceptions=None):
    """Preserve editorial/source holds even when an image candidate exists."""
    if slate:
        return 'NEUTRAL_SLATE_ONLY'
    if event_id in blocked_scenes:
        return 'BLOCKED'
    queue_row = art_queue.get(event_id, {})
    reason = queue_row.get('blockReason') or ''
    if 'IMAGE_GENERATION_SAFETY_REJECTED_NO_RETRY' in reason:
        return 'SAFETY_NO_RETRY'
    if (event_exceptions or {}).get(event_id) == 'MANUAL_CLARIFICATION_REQUIRED':
        return 'MANUAL_CLARIFICATION_REQUIRED'
    if artwork:
        return None
    return 'MANUAL_CLARIFICATION_REQUIRED'


def build():
    index = read('docs/preproduction/CINEMATIC_INDEX.json')
    contracts = read('data/R15_scene_contracts.json')
    character_catalog = read('data/R10_characters.json')['characters']
    character_name_patterns = []
    for character in character_catalog:
        for name in [character.get('name', '')] + character.get('aliases', []):
            if name:
                character_name_patterns.append((character, name, re.compile(
                    r'(?<![A-Za-z0-9])' + re.escape(name) + r'(?![A-Za-z0-9])')))
    storyboard = read('docs/preproduction/CINEMATIC_STORYBOARD.json')
    director = read('docs/preproduction/CINEMATIC_DIRECTOR.json')
    production = read('docs/preproduction/production-review/catalog.json')
    screen_manifest = read('docs/preproduction/SCREEN_MANIFEST.json')
    screen_studies = read('docs/preproduction/SCREEN_STUDIES.json')['screens']
    transitions = read('docs/preproduction/TRANSITIONS.json')
    neutral_slates = {row['eventId']: row for row in read('docs/preproduction/NEUTRAL_SLATES.json')['slates']}
    art_queue = {row['eventId']: row for row in read('docs/preproduction/CINEMATIC_ART_QUEUE.json')['jobs']}
    source_audit_policy = read('cinematic/source_audit_policy.json')
    event_exceptions = {
        row['eventId']: row['status']
        for row in source_audit_policy.get('eventExceptions', [])
        if row.get('eventId') and row.get('status')
    }
    blocked_scenes = read('cinematic/blocked-scenes.json')
    paths = {p['id']: p for p in director['paths']}
    storyboard_paths = {p['id']: p for p in storyboard['paths']}
    production_paths = {p['id']: p for p in production['paths']}

    memberships = defaultdict(list)
    director_events = {}
    storyboard_panels = defaultdict(list)
    path_sequences = build_path_sequences(storyboard_paths)
    for path_id, path in storyboard_paths.items():
        for eid in path.get('recap', []) + path.get('observations', []):
            memberships[eid].append(path_id)
        for panel in path.get('panels', []):
            storyboard_panels[panel['eventId']].append(panel)
    for path_id, path in paths.items():
        for kind in ('recap', 'observations'):
            for item in path.get(kind, []):
                director_events[item['id']] = (path_id, kind, item)

    records = []
    missing_contract = []
    missing_membership = []
    missing_director = []
    for eid, event in index['events'].items():
        contract_doc = contracts.get(eid)
        if not contract_doc:
            missing_contract.append(eid)
            contract_doc = {}
        source = contract_doc.get('source', {})
        direction = contract_doc.get('direction', {})
        idx_art = event.get('art', [])
        slate = neutral_slates.get(eid)
        image_exception = image_coverage_exception(
            eid, idx_art, slate, blocked_scenes, art_queue, event_exceptions)
        art = [{
            'imageId': f"{eid}:{i+1}", 'path': relpath(a.get('image')),
            'sha256': a.get('sha256'), 'status': a.get('status', 'UNSPECIFIED'),
            'flagReview': a.get('flagReview'), 'sourceNote': a.get('sourceNote'),
            'prompt': a.get('prompt'), 'sourceAudit': relpath(a.get('sourceAudit')),
            'exists': bool(a.get('image') and (ROOT / relpath(a['image'])).is_file()),
            'approval': 'NOT_APPROVED'
        } for i, a in enumerate(idx_art)]
        panels = storyboard_panels.get(eid, [])
        panel_refs = [{
            'panelId': p.get('id'), 'phase': p.get('phase'),
            'image': relpath(p.get('image')), 'imageSha256': p.get('imageSha256'),
            'renderedPanel': relpath((p.get('renderedPanel') or {}).get('file')),
            'independentShot': p.get('independentShot', False),
            'status': p.get('status'),
            'camera': p.get('camera'), 'directorCue': p.get('directorCue'),
            'sound': p.get('sound'), 'visitorAction': p.get('visitorAction')
        } for p in panels]
        director_ref = director_events.get(eid)
        if not director_ref:
            missing_director.append(eid)
        path_ids = memberships.get(eid, [])
        if not path_ids:
            missing_membership.append(eid)
        sequences = path_sequences.get(eid, [])
        primary_sequence = next((sequence for sequence in sequences
                                 if director_ref and sequence['pathId'] == director_ref[0]
                                 and sequence['rail'] == director_ref[1]),
                                sequences[0] if sequences else None)
        slate_only = source.get('visible_set_policy', '').strip().lower().startswith(
            'neutral production slate only')
        camera = ({'status': 'STATIC_SLATE_ONLY', 'asset': None,
                   'collision_certified': False, 'semantic_locator': None}
                  if slate_only else (event.get('sourceCamera') or contract_doc.get('camera_blocking')))
        audio = event.get('sourceAudio') or {}
        visitor_script = {
            'text': source.get('source_detail') or event.get('detail'),
            'basis': 'SOURCE_EVENT_DETAIL_VERBATIM',
            'revealGate': source.get('unit') or event.get('unit'),
            'availableOnlyAfterPermission': True
        }
        source_text = source.get('source_detail') or event.get('detail') or ''
        character_mentions = []
        for character, name, pattern in character_name_patterns:
            if pattern.search(source_text):
                character_mentions.append({
                    'characterId': character['id'], 'matchedNameOrAlias': name,
                    'presence': 'TEXT_REFERENCE_ONLY',
                    'variants': character.get('variants', []),
                    'variantOrState': 'UNVERIFIED',
                    'actorLikenessClearance': 'UNRESOLVED'
                })
        related = source.get('source_links', event.get('related', []))
        record = {
            'eventId': eid,
            'pathIds': path_ids,
            'source': {
                'title': source.get('title') or event.get('title'),
                'sourceUnit': source.get('unit') or event.get('unit'),
                'timelineKind': source.get('kind') or event.get('kind'),
                'recapOrder': source.get('order'),
                'observationIndex': source.get('observation_index'),
                'sourceEventText': source.get('source_detail') or event.get('detail'),
                'sourceCue': source.get('source_cue'),
                'sourcePage': source.get('source_page') or event.get('sourcePage'),
                'sourceUrl': source.get('plot_source') or event.get('sourceUrl'),
                'locatorType': 'BIBLE_PAGE_AND_PLOT_SOURCE_POINTER; NO FILM TIMECODE CLAIM'
            },
            'narrativeContext': {
                'sourceEventText': source.get('source_detail') or event.get('detail'),
                'sourceLocationAsSupplied': source.get('location') or event.get('location'),
                'sourceSupportedContextOnly': True,
                'crossTimelineMerge': False
            },
            'visitorScript': visitor_script,
            'assets': {
                'imageCandidates': art,
                'neutralVisualTreatment': ({
                    'path': relpath(slate['file']), 'sha256': slate['sha256'],
                    'status': 'NEUTRAL_SLATE_ONLY_REVIEW_REQUIRED',
                    'countsAsEventArtwork': False, 'approval': 'NOT_APPROVED',
                    'depictedLocation': None, 'depictedAction': None, 'cameraPath': None
                } if slate else None),
                'imageCoverageException': image_exception,
                'storyboardPanels': panel_refs,
                'primaryAssetId': source.get('primary_asset') or (event.get('geography') or {}).get('primary_asset'),
                'relatedAssetIds': source.get('other_associated_assets', []),
                'visibleSetPolicy': source.get('visible_set_policy'),
                'modelStatus': source.get('model_status')
            },
            'direction': {
                'visualDirection': ('Show only the neutral production slate and source event label.'
                                    if slate_only else source.get('opening_frame')),
                'cameraMovement': ('Static slate; no scene camera path, pan, zoom, or parallax.'
                                   if slate_only else source.get('camera_movement')),
                'holdFrame': ('Hold the neutral slate unchanged until visitor action.'
                              if slate_only else source.get('hold_frame')),
                'cameraContract': camera,
                'cameraContractLink': 'data/R15_scene_contracts.json#' + eid,
                'soundDirection': source.get('atmosphere') or audio.get('direction'),
                'soundLink': audio,
                'visitorInteraction': event.get('interaction') or source.get('visitor_action'),
                'transition': source.get('exit_transition'),
                'nextEvent': ((primary_sequence or {}).get('nextEventId')
                              or source.get('next') or event.get('next')),
                'previousEvent': ((primary_sequence or {}).get('previousEventId')
                                  or source.get('previous')),
                'sourceNextEvent': source.get('next') or event.get('next'),
                'sourcePreviousEvent': source.get('previous')
            },
            'continuity': {
                'sourceTimeline': source.get('unit') or event.get('unit'),
                'kind': source.get('kind') or event.get('kind'),
                'pathSequences': sequences,
                'previousInPath': (primary_sequence or {}).get('previousEventId'),
                'nextInPath': (primary_sequence or {}).get('nextEventId'),
                'branchLinks': related if isinstance(related, list) else [],
                'characterAndAssetState': {
                    'statePolicy': source.get('state_policy'),
                    'characterReferences': character_mentions,
                    'presenceConclusion': ('TEXT_REFERENCE_ONLY; not proof of depicted presence' if character_mentions else
                                           'NO_EVENT_LEVEL_CHARACTER_PRESENCE_ESTABLISHED'),
                    'primaryAssetId': source.get('primary_asset'),
                    'relatedProps': source.get('related_props', []),
                    'associatedAssets': source.get('other_associated_assets', []),
                    'identityAndStateCertification': 'NOT_ESTABLISHED_BY_THIS_BIBLE'
                },
                'continuityScope': source.get('continuity_scope') or 'Preserve source unit and timeline; no inferred cross-continuity merge.'
            },
            'readiness': {
                'status': event.get('status') or 'NOT_ASSESSED',
                'imageCoverageException': image_exception,
                'sourceDirectionStatus': source.get('direction_status'),
                'cameraExecutableStatus': source.get('camera_executable_status'),
                'assetState': source.get('model_status'),
                'imageApproval': 'NOT_APPROVED',
                'release': 'NOT_READY',
                'unresolvedDependencies': [x for x in [
                    source.get('visible_set_policy'), source.get('build_requirements'),
                    source.get('evidence_policy'), source.get('spoiler_policy')
                ] if x]
            }
        }
        records.append(record)

    path_records = []
    for path_id, path in storyboard_paths.items():
        source_path = paths.get(path_id, {})
        path_records.append({
            'pathId': path_id, 'title': path.get('title'),
            'recapEventIds': path.get('recap', []),
            'observationEventIds': path.get('observations', []),
            'openingEvent': source_path.get('opening'), 'endingEvent': source_path.get('ending'),
            'progression': source_path.get('progression', []),
            'soundArc': source_path.get('soundArc', []),
            'scoreReel': relpath(source_path.get('scoreReel')),
            'continuityPolicy': 'Recap rail and observations remain distinct; source relationships and permission gates are preserved.'
        })
    data = {
        'title': 'Loreverse Master Illustrated Storyboard Bible',
        'version': 1,
        'status': 'PRIVATE_PREPRODUCTION_PROPOSAL_NOT_APPROVED',
        'scope': {'paths': len(path_records), 'events': len(records), 'requiredPanelSlots': 6417},
        'sourceFiles': [
            'docs/preproduction/CINEMATIC_INDEX.json', 'data/R15_scene_contracts.json',
            'data/R10_characters.json',
            'docs/preproduction/CINEMATIC_STORYBOARD.json', 'docs/preproduction/CINEMATIC_DIRECTOR.json',
            'docs/preproduction/production-review/catalog.json', 'docs/preproduction/NEUTRAL_SLATES.json',
            'docs/preproduction/CINEMATIC_ART_QUEUE.json', 'cinematic/blocked-scenes.json'
        ],
        'policy': 'No fabricated narrative. Source event text is quoted verbatim and only revealed after permission. All image candidates remain unapproved. Camera, sound and transitions preserve source review status.',
        'audit': {
            'indexedEvents': len(index['events']), 'contractRecords': len(contracts),
            'eventsMissingContract': missing_contract,
            'eventsMissingPathMembership': missing_membership,
            'eventsMissingDirectorEntry': missing_director,
            'eventsWithImageCandidate': sum(bool(r['assets']['imageCandidates']) for r in records),
            'eventsWithEffectiveSceneImageCandidate': sum(
                bool(r['assets']['imageCandidates']) and
                not str(r['assets'].get('visibleSetPolicy') or '').strip().lower().startswith(
                    'neutral production slate only') for r in records),
            'eventsWithNeutralSlateOnly': sum(bool(r['assets']['neutralVisualTreatment']) for r in records),
            'eventsNeedingManualClarification': sum(r['assets']['imageCoverageException'] == 'MANUAL_CLARIFICATION_REQUIRED' for r in records),
            'eventsBlocked': sum(r['assets']['imageCoverageException'] == 'BLOCKED' for r in records),
            'eventsSafetyNoRetry': sum(r['assets']['imageCoverageException'] == 'SAFETY_NO_RETRY' for r in records),
            'eventsWithStoryboardPanels': sum(bool(r['assets']['storyboardPanels']) for r in records),
            'eventsWithCameraContract': sum(bool(r['direction']['cameraContract']) for r in records),
            'eventsWithSoundDirection': sum(bool(r['direction']['soundDirection'] or r['direction']['soundLink']) for r in records),
            'eventsWithoutSourcePage': [r['eventId'] for r in records if not r['source']['sourcePage']],
            'eventsWithoutSourceUrl': [r['eventId'] for r in records if not r['source']['sourceUrl']],
            'approvedImages': 0,
            'approvedPanels': 0
        },
        'paths': path_records,
        'events': records
    }
    return data


def main():
    data = build()
    screen_manifest = read('docs/preproduction/SCREEN_MANIFEST.json')
    screen_studies = read('docs/preproduction/SCREEN_STUDIES.json')['screens']
    transitions = read('docs/preproduction/TRANSITIONS.json')
    (OUT / 'MASTER_STORYBOARD.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n')
    lines = [
        '# Loreverse · Master Illustrated Storyboard Bible', '',
        '**Private pre-production proposal. Images and panels are not approved.**', '',
        f"Coverage: {data['audit']['indexedEvents']} indexed events across {len(data['paths'])} paths.",
        f"Events with image candidates: {data['audit']['eventsWithImageCandidate']}; with storyboard panels: {data['audit']['eventsWithStoryboardPanels']}; approved: 0.", '',
        'Each event row preserves source text, timeline placement, character/asset references, held image candidates, camera/sound direction, visitor interaction, transition and unresolved gates. Narrative reveal uses only the verbatim source event detail after title permission.', '',
        '## Paths', ''
    ]
    for path in data['paths']:
        lines.append(f"- **{path['pathId']} · {path['title']}** — {len(path['recapEventIds'])} recap beats, {len(path['observationEventIds'])} separate observations; ending `{path['endingEvent']}`.")
    lines += ['', '## Scene-by-scene Bible', '',
              'All scene details below come from the linked source contracts. Source event text is verbatim; no additional narrative is invented. Visitor reveals remain behind the title permission gate. Camera and sound are proposals unless their linked evidence says otherwise. Images remain unapproved.', '']
    for event in data['events']:
        src = event['source']
        direction = event['direction']
        continuity = event['continuity']
        readiness = event['readiness']
        timeline = src['timelineKind'] or 'unspecified'
        position = (f"recap order {src['recapOrder']}" if src['recapOrder'] is not None else
                    f"observation {src['observationIndex']}" if src['observationIndex'] is not None else
                    'position unspecified')
        image_entries = event['assets']['imageCandidates']
        if image_entries:
            image_status = '; '.join(
                f"{a['status']} — `{a['path']}` ({'file present' if a['exists'] else 'file missing'})"
                for a in image_entries)
        else:
            image_status = 'No indexed image candidate; see source policy and unresolved dependencies.'
        camera = direction.get('cameraContract') or {}
        camera_source = camera.get('source') if isinstance(camera, dict) else None
        keyframes = camera_source.get('keyframes', []) if isinstance(camera_source, dict) else []
        start_frame = keyframes[0] if keyframes else None
        end_frame = keyframes[-1] if keyframes else None
        duration = camera_source.get('duration_seconds') if isinstance(camera_source, dict) else None
        camera_summary = (
            f"start `{json.dumps(start_frame, separators=(',', ':'))}`; "
            f"move {direction.get('cameraMovement') or 'not specified in source contract'}; "
            f"end `{json.dumps(end_frame, separators=(',', ':'))}`; "
            f"duration {duration if duration is not None else 'unspecified'} s; "
            f"contract `{direction.get('cameraContractLink')}`"
        )
        sound = direction.get('soundDirection') or 'No event-specific sound direction supplied.'
        sound_link = direction.get('soundLink') or 'No event-specific audio asset linked.'
        branches = continuity.get('branchLinks') or []
        branch_text = ', '.join(
            f"{b.get('target')} ({b.get('relationship')}; gate {b.get('gate')})"
            for b in branches if isinstance(b, dict)) or 'none explicitly linked'
        deps = readiness.get('unresolvedDependencies') or ['No specific dependency listed; full programme approval remains open.']
        lines += [
            f"### `{event['eventId']}` · {src['title']} · {timeline}, {position}", '',
            f"- **Source beat/context:** {src['sourceEventText'] or 'No source event text recorded.'} Location as supplied: {event['narrativeContext']['sourceLocationAsSupplied'] or 'not supplied.'}",
            f"- **Source locator:** [{src['sourceUrl'] or 'No source URL'}]({src['sourceUrl']}) · page {src['sourcePage'] if src['sourcePage'] is not None else 'unspecified'} · unit `{src['sourceUnit'] or 'unspecified'}`. No film timecode is asserted.",
            f"- **Image:** {image_status} Coverage exception: `{event['assets']['imageCoverageException'] or 'NONE'}`. " +
            (f"Neutral visual treatment: [{event['assets']['neutralVisualTreatment']['path']}]({event['assets']['neutralVisualTreatment']['path']}) — `{event['assets']['neutralVisualTreatment']['status']}`, not event artwork and not approved." if event['assets']['neutralVisualTreatment'] else 'No neutral slate linked.'),
            f"- **Camera:** {camera_summary}",
            f"- **Sound:** {sound} Asset/cue: `{sound_link}` (sound remains off by default unless linked cue specifies otherwise).",
            f"- **Visitor action / transition:** {direction.get('visitorInteraction') or 'not specified'} Transition: {direction.get('transition') or 'not specified'}. Previous `{continuity.get('previousInPath') or 'none'}`; next `{continuity.get('nextInPath') or direction.get('nextEvent') or 'none'}`.",
            f"- **Branches:** {branch_text}.",
            f"- **Continuity:** {continuity.get('continuityScope')} Character/asset state: `{json.dumps(continuity.get('characterAndAssetState'), ensure_ascii=False, separators=(',', ':'))}`.",
            f"- **Readiness:** `{readiness.get('status')}`; image exception `{readiness.get('imageCoverageException')}`; image approval `{readiness.get('imageApproval')}`; release `{readiness.get('release')}`. Unresolved: {'; '.join(str(x) for x in deps)}.", ''
        ]
    lines += ['', '## Website navigation storyboard appendix', '',
              'Screen and transition direction is a separate review appendix; it does not replace the event-by-event story Bible above. Compositions and transitions remain proposed until visual and interaction approval.', '',
              '### Screen states', '']
    studies_by_id = {s['screen']: s for s in screen_studies}
    for screen in screen_manifest:
        study = studies_by_id.get(screen['id'], {})
        art = study.get('displayedArt', [])
        art_summary = ', '.join(
            f"{a.get('eventId') or a.get('world')} ({a.get('status', 'unspecified')})" for a in art
        ) or 'no displayed art study recorded'
        edge_ids = ', '.join(e['id'] for e in screen.get('edges', [])) or 'none'
        lines += [
            f"#### Screen {screen['id']} · {screen['title']}", '',
            f"- **Composition:** [{screen['desktop']}]({screen['desktop']}) desktop; [{screen['mobile']}]({screen['mobile']}) mobile; board [{screen['board']}]({screen['board']}).",
            f"- **Direction:** {screen.get('camera_brief') or 'not specified'} Visual approval: `{screen.get('visual_approval', 'unspecified')}`.",
            f"- **Linked study art:** {art_summary}. Study status: `{study.get('status', 'NO_STUDY_RECORD')}`.",
            f"- **Declared transitions:** {edge_ids}.", ''
        ]
    lines += ['### Declared transitions', '']
    for edge in transitions:
        phases = edge.get('phases', [])
        phase_text = '; '.join(
            f"{p.get('phase')}: {p.get('instruction') or p.get('view')}" for p in phases
        ) or 'no phase direction recorded'
        strip = edge.get('strips', {})
        lines += [
            f"#### {edge['id']} · {edge['source']} → {edge['destination']} · {edge.get('action')}", '',
            f"- **Mode / duration:** `{edge.get('mode')}` / {edge.get('duration_ms')} ms; status `{edge.get('status')}`.",
            f"- **Progression:** {phase_text}",
            f"- **Reduced motion:** {edge.get('reduced_motion') or 'not specified'}",
            f"- **Reference strips:** [desktop]({strip.get('desktop')}) · [mobile]({strip.get('mobile')}).", ''
        ]
    (OUT / 'MASTER_STORYBOARD.md').write_text('\n'.join(lines))
    print(json.dumps(data['audit'], indent=2))


if __name__ == '__main__':
    main()
