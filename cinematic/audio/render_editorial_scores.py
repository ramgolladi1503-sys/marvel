"""Render original, scene-timed editorial score studies. No sampled music."""
import argparse
import hashlib
import json
import math
import shutil
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/preproduction/cinematic-editorial-audio'
DIRECTOR = ROOT / 'docs/preproduction/CINEMATIC_DIRECTOR.json'
SR = 44100

# Three harmonic phrases and a scale for each recurring musical theme.
THEMES = {
    'quiet': ([[48,55,60,64],[45,52,57,60],[48,55,60,64]], [0,2,4,7,9,12]),
    'memory': ([[45,52,57,60],[41,48,53,57],[48,55,60,64]], [0,2,3,7,10,12]),
    'wonder': ([[50,57,62,65],[46,53,58,62],[53,60,65,69]], [0,2,3,7,10,12]),
    'arrival': ([[53,60,65,69],[48,55,60,64],[50,57,62,65]], [0,2,4,7,9,12]),
    'family': ([[48,55,60,64],[41,48,53,57],[43,50,55,59]], [0,2,4,7,11,12]),
    'dream': ([[46,53,58,61],[42,49,54,58],[44,51,56,59]], [0,2,3,6,10,12]),
}
# Theme, semitone shift, notes in scale order, pulse rate, intensity.
SPECS = {
 'w14-s5':('wonder',-3,[0,2,3,2,1,0],68,.35),
 'w18-s3':('quiet',-1,[0,1,2,1,0,0],72,.32),
 'w18-s6':('dream',-2,[0,2,3,4,3,0],62,.29),
 'w18-s7':('arrival',-1,[0,1,2,3,2,0],76,.34),
 'w18-s5':('quiet',-3,[0,1,2,1,0,0],60,.28),
 'w6-s7':('quiet',-2,[2,1,0,1,0,0],64,.30),
 'w18-1':('wonder',-2,[0,2,3,4,3,0],70,.38),
 'w18-11':('arrival',-2,[0,1,3,2,1,0],76,.36),
 'w7-1':('quiet',-2,[2,1,0,1,0,0],62,.34),
 'w8-2':('arrival',-2,[0,2,3,2,1,0],78,.42),
 'w11-s4':('family',0,[0,1,2,3,2,1],82,.45),
 'w13-s1':('memory',-1,[4,3,2,1,2,0],66,.36),
 'w28-s4':('memory',2,[2,3,4,3,2,0],70,.39),
 'w30-s3':('arrival',0,[0,2,1,3,2,1],84,.43),
 'w30-s5':('dream',-2,[0,3,2,4,2,0],64,.34),
 'w31-s4':('quiet',2,[1,2,3,1,2,0],74,.37),
 'w36-s7':('family',2,[0,3,2,4,2,0],96,.46),
 'w37-1':('wonder',0,[0,1,3,4,3,1],72,.40),
 'w37-s3':('arrival',-1,[1,2,3,2,0,1],80,.41),
 'w39.3-4':('memory',-3,[3,2,1,0,2,0],62,.32),
 'w39.5-7':('dream',1,[0,2,3,4,1,0],68,.37),
 'w41.5-s1':('quiet',-1,[0,2,1,0,1,0],76,.35),
 'w14-s6':('quiet',-3,[2,1,2,0,1,0],60,.32),
 'w20-1':('dream',0,[4,3,2,3,1,0],70,.37),
 'w20-s7':('family',-1,[0,2,3,2,1,0],88,.44),
 'w24-1':('memory',-2,[2,1,0,2,1,0],66,.34),
 'w26-s3':('arrival',2,[0,3,4,2,3,0],104,.51),
 'w26-s4':('family',1,[0,1,3,2,1,0],80,.43),
 'w27-1':('quiet',-2,[3,2,1,2,0,0],68,.35),
 'w28-s3':('dream',2,[0,2,4,3,2,0],72,.38),
 'w30-s4':('wonder',-1,[0,3,4,5,3,1],74,.42),
 'w32-s1':('family',-2,[0,2,1,3,2,0],94,.47),
 'w32-s4':('arrival',1,[0,1,3,2,1,0],86,.43),
 'w34-s7':('quiet',1,[1,3,2,1,2,0],78,.38),
 'w37-s1':('family',-1,[0,2,3,4,2,0],76,.40),
 'w38-6':('memory',0,[4,3,2,1,0,0],64,.33),
 'w38-s1':('quiet',0,[0,1,2,1,0,1],72,.36),
}

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def scenes():
    data = json.loads(DIRECTOR.read_text())
    return {e['id']: e for p in data['paths'] for e in p['recap'] + p['observations']}

def write_wave(path, audio):
    pcm = np.rint(np.clip(audio, -1, 1) * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as out:
        out.setnchannels(2); out.setsampwidth(2); out.setframerate(SR)
        out.writeframes(pcm.tobytes())

def render(eid, event, directory):
    theme, shift, motif, bpm, energy = SPECS[eid]
    chords, scale = THEMES[theme]
    bounds = [0, event['opening']['time'][1], event['progression']['time'][1],
              event['ending']['time'][1]]
    if not all(b > a for a, b in zip(bounds, bounds[1:])):
        raise ValueError('Invalid source timing: ' + eid)
    duration = bounds[-1]
    t = np.arange(round(duration * SR)) / SR
    pad = np.zeros((len(t), 2)); keys = np.zeros_like(pad); pulse = np.zeros_like(pad)
    def frequency(note):
        return 440 * 2 ** ((note + shift - 69) / 12)
    def stereo(signal, pan):
        return np.column_stack((signal * math.sqrt((1-pan)/2),
                                signal * math.sqrt((1+pan)/2)))
    for i, chord in enumerate(chords):
        start, end = bounds[i:i+2]
        local = t - start
        # Overlap each phrase slightly to avoid abrupt harmonic cuts.
        env = np.clip(local / .32, 0, 1) * np.clip((end + .18 - t) / .38, 0, 1)
        for j, note in enumerate(chord):
            f = frequency(note)
            tone = (np.sin(2*np.pi*f*local) + .20*np.sin(2*np.pi*f*1.0015*local)
                    + .08*np.sin(4*np.pi*f*local)) * env * .048
            pad += stereo(tone, [-.65,-.2,.2,.65][j])
        span = end - start
        for j in range(2):
            onset = start + span * (.12 if j == 0 else .62)
            dt = np.maximum(t-onset, 0)
            active = (t >= onset) * np.clip((end + .10 - t)/.16, 0, 1)
            f = frequency(chord[0] + 12 + scale[motif[i*2+j]])
            envelope = np.minimum(1, dt/.014) * np.exp(-dt * (2.7 + bpm/100))
            tone = (np.sin(2*np.pi*f*dt) + .27*np.sin(4*np.pi*f*dt)
                    + .09*np.sin(6*np.pi*f*dt)) * envelope * active * .11
            keys += stereo(tone, -.28 if j == 0 else .28)
        for onset in np.arange(start + .08, end, 60/bpm * 2):
            dt = np.maximum(t-onset, 0)
            envp = (t >= onset) * np.minimum(1, dt/.035) * np.exp(-dt*5)
            pulse += stereo(np.sin(2*np.pi*frequency(chord[0]-12)*dt) * envp * energy * .09, 0)
    fade = np.minimum(1, t/.12) * np.minimum(1, np.maximum(0, duration-t)/.65)
    pad *= fade[:,None]; keys *= fade[:,None]; pulse *= fade[:,None]
    mix = pad + keys + pulse
    gain = .58 / max(float(np.max(np.abs(mix))), .001)
    files = {}
    for name, audio in [('mix', mix), ('pad', pad), ('keys', keys), ('pulse', pulse)]:
        filename = eid + ('' if name == 'mix' else '-' + name) + '.wav'
        path = directory / filename
        write_wave(path, audio * gain)
        files[name] = {'file': filename, 'sha256': sha(path)}
    return {'eventId': eid, 'sourceBeat': event['sourceBeat'], 'boundariesSeconds': bounds,
            'durationSeconds': duration, 'theme': theme, 'bpm': bpm, 'files': files,
            'peak': round(float(np.max(np.abs(mix * gain))), 5), 'approval': 'NONE'}

def check(events):
    manifest = json.loads((OUT / 'manifest.json').read_text())
    if manifest['rendererSha256'] != sha(Path(__file__)) or set(manifest['scores']) != set(SPECS):
        raise ValueError('Score renderer or inventory changed')
    for eid, row in manifest['scores'].items():
        event = events[eid]
        bounds = [0, event['opening']['time'][1], event['progression']['time'][1],
                  event['ending']['time'][1]]
        if row['sourceBeat'] != event['sourceBeat'] or row['boundariesSeconds'] != bounds:
            raise ValueError('Source timing changed: ' + eid)
        arrays = []
        for name in ('mix', 'pad', 'keys', 'pulse'):
            entry = row['files'][name]; path = OUT / entry['file']
            if path.parent != OUT or sha(path) != entry['sha256']:
                raise ValueError('Score hash mismatch: ' + eid)
            with wave.open(str(path), 'rb') as wav:
                if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (2,2,SR):
                    raise ValueError('Score format mismatch: ' + eid)
                arrays.append(np.frombuffer(wav.readframes(wav.getnframes()), '<i2').astype('int32'))
        if not all(a.shape == arrays[0].shape for a in arrays):
            raise ValueError('Stem length mismatch: ' + eid)
        if np.max(np.abs(arrays[0] - sum(arrays[1:]))) > 3 or np.max(np.abs(arrays[0])) >= 32767:
            raise ValueError('Stem sum or clipping mismatch: ' + eid)
    print('PASS:', len(manifest['scores']), 'source-timed mixes and', 3*len(manifest['scores']), 'editable stems')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    events = scenes()
    if args.check:
        check(events); return
    if OUT.exists():
        raise ValueError('Output already exists; preserve the existing score study')
    partial = OUT.with_name(OUT.name + '.partial')
    partial.mkdir(parents=True, exist_ok=False)
    try:
        scores = {eid: render(eid, events[eid], partial) for eid in SPECS}
        manifest = {'origin': 'Original locally synthesized score studies',
                    'rendererSha256': sha(Path(__file__)), 'sampleRate': SR,
                    'format': 'Stereo PCM 16-bit WAV', 'approval': 'NONE', 'scores': scores}
        (partial / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        partial.rename(OUT)
    except BaseException:
        shutil.rmtree(partial, ignore_errors=True)
        raise
    print('Rendered', len(scores), 'original editorial score studies')

if __name__ == '__main__':
    main()
