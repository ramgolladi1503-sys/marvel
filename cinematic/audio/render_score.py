"""Render original procedural score studies to stereo PCM WAV. No sampled music."""
from pathlib import Path
import json
import math
import wave
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/preproduction/cinematic-audio'
OUT.mkdir(parents=True, exist_ok=True)
SR = 44100
# MIDI pitches, original four-bar harmonic and melodic studies.
SCORES = {
 'wonder': (80, [[48,55,60,64],[45,52,57,60],[41,48,55,60],[43,50,55,59]], [0,7,12,16,12,7,14,12]),
 'discovery': (92, [[50,57,62,65],[46,53,58,62],[53,60,65,69],[48,55,60,64]], [0,3,7,10,7,3,5,7]),
 'reflection': (68, [[45,52,57,60],[41,48,53,57],[48,55,60,64],[43,50,55,59]], [12,7,3,0,3,7,5,3]),
 'tension': (104, [[40,47,52,55],[41,48,53,56],[40,47,52,55],[38,45,50,53]], [0,0,7,3,0,7,3,2]),
 'mystery': (76, [[46,53,58,61],[42,49,54,58],[44,51,56,59],[41,48,53,56]], [0,6,10,7,3,6,2,0]),
 'arrival': (88, [[53,60,65,69],[48,55,60,64],[50,57,62,65],[46,53,58,62]], [0,7,12,7,10,12,14,12]),
 'resolve': (72, [[48,55,60,64],[41,48,53,57],[43,50,55,59],[48,55,60,64]], [7,12,16,12,7,5,3,0]),
 'stark-awakening': (88, [[38,45,50,53],[46,53,58,62],[41,48,53,57],[43,50,55,58]], [0,7,3,12,7,3,5,7]),
 'cave-resolve': (72, [[45,52,57,60],[41,48,53,57],[38,45,50,53],[43,50,55,59]], [0,3,7,12,7,5,3,0]),
 'public-reveal': (84, [[48,55,60,64],[43,50,55,59],[45,52,57,60],[48,55,60,64]], [0,7,12,16,14,12,7,0]),
 'karachi-arrival': (80, [[53,60,65,69],[50,57,62,65],[46,53,58,62],[48,55,60,64]], [0,5,7,12,10,7,5,0]),
 'transition': (96, [[45,52,57,60],[43,50,55,59],[41,48,53,57],[43,50,55,59]], [0,7,3,10,7,12,7,3])
}
def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)
def pan(signal, position):
    return np.column_stack((signal * math.sqrt((1-position)/2), signal * math.sqrt((1+position)/2)))
def put(bus, signal, start, pos):
    a = int(start * SR)
    n = min(len(signal), len(bus)-a)
    if n > 0:
        bus[a:a+n] += pan(signal[:n], pos)
def write(path, samples):
    pcm = (np.clip(samples, -1, 1) * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
def render(name, bpm, chords, melody):
    beat = 60 / bpm
    duration = beat * 16
    length = int(duration * SR)
    pad = np.zeros((length,2)); keys = np.zeros_like(pad); pulse = np.zeros_like(pad)
    for bar, chord in enumerate(chords):
        start = bar * beat * 4
        t = np.arange(int(beat * 4 * SR)) / SR
        env = np.minimum(1, t / .38) * np.minimum(1, (beat*4-t) / .48)
        for j, note in enumerate(chord):
            f = hz(note)
            tone = (np.sin(2*np.pi*f*t) + .24*np.sin(2*np.pi*f*1.002*t)
                    + .12*np.sin(2*np.pi*f*2*t)) * env * .10
            put(pad, tone, start, [-.65,-.2,.25,.65][j])
        for k in range(4):
            t = np.arange(int(beat * SR)) / SR
            f = hz(chord[0] - 12)
            env = np.minimum(1,t/.025) * np.exp(-t*5) * np.minimum(1,(beat-t)/.07)
            put(pulse, np.sin(2*np.pi*f*t) * env * .21, start+k*beat, -.15)
        for k in range(2):
            note = chord[0] + 12 + melody[bar*2+k]
            t = np.arange(int(beat * 2 * SR)) / SR
            f = hz(note)
            env = np.minimum(1,t/.012) * np.exp(-t*2.7) * np.minimum(1,(beat*2-t)/.10)
            tone = (np.sin(2*np.pi*f*t) + .32*np.sin(2*np.pi*f*2*t)
                    + .13*np.sin(2*np.pi*f*3.01*t)) * env * .23
            put(keys, tone, start+k*beat*2, -.35 if k == 0 else .35)
    mix = pad + keys + pulse
    gain = .68 / max(float(np.max(np.abs(mix))), .001)
    # Shared gain preserves the stem balance when recombined.
    stems = {'pad':pad*gain, 'keys':keys*gain, 'pulse':pulse*gain}
    for stem, audio in stems.items():
        write(OUT / f'{name}-{stem}.wav', audio)
    write(OUT / f'{name}.wav', mix*gain)
    return {'id':name,'bpm':bpm,'durationSeconds':round(duration,3),
            'mix':f'{name}.wav','stems':{s:f'{name}-{s}.wav' for s in stems},
            'peak':round(float(np.max(np.abs(mix*gain))),4)}
manifest = [render(name, *score) for name, score in SCORES.items()]
(OUT / 'manifest.json').write_text(json.dumps({
    'origin':'Original procedural composition, synthesized locally from authored notes',
    'sampleRate':SR,'format':'stereo PCM 16-bit WAV','rights':'Original generated study. Review before release.',
    'tracks':manifest},indent=2)+'\n')
print('Rendered',len(manifest),'original mixes and',len(manifest)*3,'stems')
