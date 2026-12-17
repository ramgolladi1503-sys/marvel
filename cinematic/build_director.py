"""Expand the shooting Bible into proposed scene direction and original score cues."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/preproduction'
read = lambda p: json.loads(p.read_text())
grammar = read(ROOT / 'cinematic/director_grammar.json')
registry = read(ROOT / 'data/r6_shooting_registry.json')['chapters']
contracts = read(ROOT / 'data/R15_scene_contracts.json')
interactions = read(ROOT / 'data/R10_interactions.json')
index = read(OUT / 'CINEMATIC_INDEX.json')
score = read(OUT / 'cinematic-audio/manifest.json')
tracks = {t['id']: t for t in score['tracks']}
pilot = read(ROOT / 'cinematic/pilot_direction.json')
pilot_camera = read(ROOT / 'cinematic/pilot_camera.json')
if pilot_camera.get('version') != 1 or pilot_camera.get('method') != '2D_STILL_CROP':
    raise ValueError('Unsupported pilot camera proposal')
if not isinstance(pilot_camera.get('limits'), dict) or not isinstance(pilot_camera.get('scenes'), dict):
    raise ValueError('Invalid pilot camera proposal structure')
for eid, proposal in pilot_camera['scenes'].items():
    if eid not in pilot or eid not in contracts or not proposal.get('focus') or not proposal.get('fallback'):
        raise ValueError('Camera proposal must link to a pilot source event: ' + eid)
    frames = proposal.get('frames')
    limits = pilot_camera['limits']
    if not isinstance(frames, list) or len(frames) < 2:
        raise ValueError('Camera proposal requires at least two frames: ' + eid)
    if not isinstance(limits.get('maxScale'), (int, float)) or not isinstance(limits.get('maxOffsetPercent'), (int, float)):
        raise ValueError('Camera proposal limits must be numeric')
    previous = -1
    for frame in frames:
        if (not all(isinstance(frame.get(k), (int, float)) for k in ('at', 'scale', 'xPercent', 'yPercent'))
                or frame['at'] <= previous or not 0 <= frame['at'] <= 1
                or not 1 <= frame['scale'] <= limits['maxScale']
                or abs(frame['xPercent']) > limits['maxOffsetPercent']
                or abs(frame['yPercent']) > limits['maxOffsetPercent']):
            raise ValueError('Unsafe or unordered camera keyframe: ' + eid)
        previous = frame['at']
    if frames[0]['at'] != 0 or frames[-1]['at'] != 1:
        raise ValueError('Camera proposal must start at 0 and finish at 1: ' + eid)
direction_files = sorted(OUT.glob('STARK_SCENE_DIRECTION_*.json')) + sorted(OUT.glob('WORLD_SCENE_DIRECTION_*.json')) + sorted(OUT.glob('WHAT_SCENE_DIRECTION_*.json'))
individual = {}
for file in direction_files:
    for row in read(file)['records']:
        if row['eventId'] in individual:
            raise ValueError('Duplicate direction: ' + row['eventId'])
        individual[row['eventId']] = row
for eid, row in individual.items():
    assert eid in contracts and row['sourceDetail'] == contracts[eid]['source']['source_detail']
    assert row['permission'] == contracts[eid]['source']['unit']
    assert row['sound']['track'] in tracks
overrides = read(ROOT / 'cinematic/westview_direction.json')['scenes']
for file in sorted((ROOT / 'cinematic').glob('scene_direction_*.json')):
    additions = read(file)['scenes']
    for eid, proposal in additions.items():
        if (eid in overrides or eid not in contracts or proposal.get('track') not in tracks
                or not all(proposal.get(key) for key in ('opening', 'movement', 'action', 'hold', 'gap'))):
            raise ValueError('Invalid or duplicate scene direction: ' + eid)
        overrides[eid] = proposal
boards = {x['event_id']: x for x in read(ROOT / 'data/R8_storyboards.json')}
assert set(grammar['soundRules']) <= set(tracks)

def choose(detail):
    text = detail.lower()
    # Consequence and discovery cues take priority over arrival or spectacle.
    for name in ('reflection','tension','mystery','resolve','arrival','wonder','discovery'):
        if any(term in text for term in grammar['soundRules'][name]):
            return name
    return 'transition'

def attention(detail):
    # A proposed attention anchor derived from the source wording.
    match = re.match(r'^(.{1,65}?)\s+(?:arrives|builds|discovers|finds|meets|reveals|returns|'
                     r'escapes|learns|goes|takes|wounds|replaces|accepts|stops|seeks|'
                     r'unecovers|uncovers|helps|confronts|loses|wakes|travels|fits)\b', detail, re.I)
    return match.group(1) if match else None

def camera_direction(mode, detail, location):
    anchor = attention(detail)
    place = 'the source setting' if not location or 'not supplied' in location.lower() else location
    focus = ('Keep ' + anchor + ' as the attention anchor. ') if anchor else 'Keep the source subject in view. '
    if mode == 'temporal':
        return 'Establish ' + place + ' in a wide frame. ' + focus + 'Reveal the beat on the cut, then hold.'
    if mode == 'emotional':
        return 'Frame the relationship in ' + place + '. ' + focus + 'Use a gentle push and extend the reaction hold.'
    return 'Frame ' + place + ' with a stable horizon. ' + focus + 'Use a restrained push and a clean cut.'

def framing(eid):
    board = boards[eid]
    opening = next((p['caption'] for p in board['panels'] if p['phase'] == 'establish'), '').lower()
    if any(x in opening for x in ('high angle', 'high over', 'overhead', 'aerial')):
        return 'elevated wide'
    if any(x in opening for x in ('close-up', 'close up', 'isolated prop', 'insert')):
        return 'detail'
    if any(x in opening for x in ('eye-level', 'eye level')):
        return 'eye-level'
    return 'wide'

def direct(eid, prev, nxt, offset):
    c = contracts[eid]; s = c['source']; detail = s['source_detail']
    override = overrides.get(eid, {})
    fallback = grammar.get('sceneScoreOverrides', {}).get(eid, choose(detail))
    cue = (override['track'] if override else fallback if eid in pilot
           else individual[eid]['sound']['track'] if eid in individual else fallback)
    mode = ('emotional' if cue in ('reflection','resolve','arrival') else
            'temporal' if cue in ('wonder','tension') else 'observational')
    timing = grammar['timing']
    hold = timing['emotionalHold'] if mode == 'emotional' else timing['hold']
    duration = timing['establish'] + timing['approach'] + hold
    art = index['events'][eid]['art']
    scene = {
        'id': eid, 'unit': s['unit'], 'kind': s['kind'], 'sourceBeat': detail,
        'location': s.get('location'), 'sourcePage': s.get('source_page'),
        'sourceUrl': s.get('plot_source'), 'permission': s['unit'],
        'previousInRail': prev, 'nextInRail': nxt, 'offsetSeconds': round(offset, 2),
        'durationSeconds': duration, 'approach': mode,
        'opening': {'time': [0, timing['establish']],
                    'direction': 'Establish the source setting in a ' + framing(eid) + ' frame.',
                    'sourceStoryboardStatus': boards[eid]['direction_status'],
                    'setting': s.get('location')},
        'progression': {'time': [timing['establish'], timing['establish']+timing['approach']],
                        'direction': pilot.get(eid, camera_direction(mode, detail, s.get('location'))),
                        'reveal': detail, 'attentionAnchor': attention(detail),
                        'visitorAction': 'Select the scene to reveal the beat.'},
        'ending': {'time': [timing['establish']+timing['approach'], duration],
                   'direction': 'Hold the consequence, then wait for the visitor.',
                   'transition': 'Dissolve after the next image is ready.' if nxt else 'Fade score; return to the story index.'},
        'sound': {'track': cue, 'file': 'cinematic-audio/'+tracks[cue]['mix'],
                  'entrySeconds': 0, 'fadeInSeconds': .6, 'fadeOutSeconds': .8,
                  'stems': tracks[cue]['stems'], 'default': 'OFF'},
        'art': art[0]['image'] if art else None,
        'artStatus': ('HOLD_SOURCE_FIDELITY_REVIEW' if art[0].get('status') == 'HOLD_SOURCE_FIDELITY_REVIEW' else 'REVIEW_REQUIRED') if art else 'UNBUILT_RESTRICTED' if index['events'][eid].get('blockReason') else 'UNBUILT',
        'blockReason': index['events'][eid].get('blockReason'),
        'sourceCamera': c.get('camera'), 'sourceStoryboardId': eid,
        'sourceStoryboardStatus': boards[eid]['direction_status'], 'sourceInteraction': interactions.get(eid, {}),
        'status': 'DIRECTOR_PROPOSAL_REVIEW_REQUIRED'
    }

    if eid in individual and eid not in pilot:
        proposal = individual[eid]
        scene['opening']['direction'] = 'Establish the source setting. Frame ' + proposal['camera']['focus'] + ' when supported by the image.'
        scene['progression']['direction'] = proposal['camera']['direction']
        scene['progression']['attentionAnchor'] = proposal.get(
            'attentionAnchor', scene['progression']['attentionAnchor'])
        scene['cameraProposal'] = proposal['camera']
        scene['soundProposal'] = proposal['sound']
        scene['directionBasis'] = 'INDIVIDUAL_PROPOSAL_REVIEW_REQUIRED'
    if eid in pilot_camera['scenes']:
        scene['cameraProposal'] = {
            **pilot_camera['scenes'][eid],
            'method': pilot_camera['method'],
            'limits': pilot_camera['limits'],
            'status': pilot_camera['status']
        }
        scene['directionBasis'] = 'PILOT_2D_CROP_PROPOSAL_REVIEW_REQUIRED'
    if override:
        scene['opening']['direction'] = override['opening']
        scene['progression']['direction'] = override['movement']
        scene['progression']['visitorAction'] = override['action']
        scene['ending']['direction'] = override['hold']
        scene['visualGap'] = override['gap']
        scene['directionBasis'] = 'INDIVIDUAL_PROPOSAL_REVIEW_REQUIRED'
    return scene

paths = []
for ch in registry:
    scenes, offset = [], 0
    for i, eid in enumerate(ch['story']):
        scene = direct(eid, ch['story'][i-1] if i else None,
                       ch['story'][i+1] if i+1 < len(ch['story']) else None, offset)
        scenes.append(scene); offset += scene['durationSeconds']
    observations = [direct(eid, None, None, 0) for eid in ch['observations']]
    sound_arc = []
    for scene in scenes:
        if not sound_arc or sound_arc[-1]['track'] != scene['sound']['track']:
            sound_arc.append({'atSeconds':scene['offsetSeconds'], 'eventId':scene['id'],
                              'track':scene['sound']['track']})
    paths.append({'id':ch['id'], 'title':ch['title'], 'opening':ch['story'][0] if ch['story'] else None,
                  'ending':ch['story'][-1] if ch['story'] else None,
                  'durationSeconds':round(offset,2), 'soundArc':sound_arc,
                  'scoreReel':'cinematic-reels/'+ch['id']+'.m4a',
                  'progression': [{'id': scenes[i]['id'], 'beat': scenes[i]['sourceBeat']}
                                  for i in sorted(set([0, len(scenes)//2, len(scenes)-1]))] if scenes else [],
                  'recap':scenes, 'observations':observations,
                  'observationPolicy':'Separate observations. No chronology is inferred.'})
result = {'version':1,'status':'PROPOSED','grammar':grammar,'paths':paths,
          'note':'Times are proposed review pacing, not film timecodes. Artwork and founder approval remain separate.'}
(ROOT / 'cinematic/scene-cues.json').write_text(json.dumps(
    {s['id']: s['sound']['track'] for p in paths for s in p['recap'] + p['observations']},
    separators=(',', ':')))
(OUT / 'CINEMATIC_DIRECTOR.json').write_text(json.dumps(result,separators=(',',':')))
print('Directed',len(paths),'paths and',sum(len(p['recap'])+len(p['observations']) for p in paths),'source scenes')
