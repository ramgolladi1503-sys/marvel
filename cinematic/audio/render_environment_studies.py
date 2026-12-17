"""Render original optional sound studies for three source scenes."""
import argparse
import hashlib
import json
from pathlib import Path
import wave
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/preproduction/cinematic-environment-audio'
RATE = 44100
EVENTS = {'w45.1-s1': ('Beach', 'tidal-balance'),
          'w54.1-s1': ('Workshop', 'projection-hum'),
          'w11-s5': ('Cave', 'cave-vision'),
          'w3-s5': ('Kitchen', 'expo-model'),
          'w9-s7': ('Museum', 'museum-reading'),
          'w47-s3': ('Garden', 'garden-bells'),
          'w2-s2': ('Apartment', 'breath-study'),
          'w42.4-s1': ('Apartment', 'coin-trick'),
          'w60-s5': ('Park', 'chess-tremor'),
          'w49.2-s1': ('Restaurant', 'service-counter'),
          'w33-s7': ('Apartment', 'team-pitch'),
          'w39.1-s1': ('Office', 'office-rhythm'),
          'w18-11': ('Wakanda outreach context', 'outreach-courtyard')}


def render(name, seed):
    rng = np.random.default_rng(seed)
    t = np.arange(RATE * 4) / RATE
    n = len(t)
    freq = np.fft.rfftfreq(n, 1 / RATE)
    noise = np.fft.irfft(np.fft.rfft(rng.normal(size=n)) *
                         np.exp(-(freq / 1400) ** 2) *
                         (1 - np.exp(-(freq / 90) ** 2)), n=n)
    noise /= max(np.std(noise), 1e-9)
    if name == 'tidal-balance':
        signal = noise * (.55 + .45 * np.sin(2 * np.pi * .38 * t))
    elif name == 'projection-hum':
        signal = np.sin(2 * np.pi * 96 * t) + .35 * np.sin(2 * np.pi * 192 * t)
        signal *= .8 + .2 * np.sin(2 * np.pi * 3 * t)
    elif name == 'expo-model':
        signal = np.sin(2 * np.pi * (155 * t + 8 * t ** 2))
        signal *= .55 + .45 * np.cos(2 * np.pi * 2 * t) ** 2
    elif name == 'museum-reading':
        signal = .16 * noise * sum(np.exp(-((t - p) / .16) ** 2) for p in (.7, 1.8, 2.9))
        signal += .06 * np.sin(2 * np.pi * 64 * t)
    elif name == 'garden-bells':
        signal = .08 * noise
        for onset, hz in ((.3, 660), (1.2, 784), (2.1, 880)):
            u = np.maximum(t - onset, 0)
            signal += (1 - np.exp(-u * 45)) * np.exp(-u * 4) * np.sin(2 * np.pi * hz * u)
    elif name == 'breath-study':
        signal = noise * (.5 - .5 * np.cos(2 * np.pi * .5 * t))
    elif name == 'coin-trick':
        u = np.maximum(t - .45, 0)
        signal = (1 - np.exp(-u * 100)) * np.exp(-u * 7) * (
            np.sin(2 * np.pi * 1400 * u) + .4 * np.sin(2 * np.pi * 2170 * u))
    elif name == 'chess-tremor':
        signal = noise * sum(np.exp(-((t - p) / .045) ** 2) for p in (.8, 1.03, 1.18, 2.4))
    elif name == 'service-counter':
        signal = .08 * noise
        for onset in (.5, 1.6, 2.7):
            u = np.maximum(t - onset, 0)
            signal += (1 - np.exp(-u * 100)) * np.exp(-u * 18) * np.sin(2 * np.pi * 810 * u)
    elif name == 'team-pitch':
        signal = np.sin(2 * np.pi * 196 * t) * (.6 + .4 * np.sin(2 * np.pi * .7 * t))
    elif name == 'outreach-courtyard':
        # Designed ambience, not a field recording or an assertion of action.
        signal = .22 * noise * (.72 + .28 * np.sin(2 * np.pi * .28 * t))
        for onset, hz in ((.65, 1175), (2.15, 1397)):
            u = np.maximum(t - onset, 0)
            signal += .10 * (1 - np.exp(-u * 70)) * np.exp(-u * 16) * np.sin(2 * np.pi * hz * u)
    elif name == 'office-rhythm':
        signal = noise * sum(np.exp(-((t - p) / .025) ** 2) for p in np.arange(.2, 3.8, .23))
    else:
        signal = np.sin(2 * np.pi * 137 * t) + .4 * np.sin(2 * np.pi * 139 * t)
        signal += .10 * noise
    envelope = np.sin(np.pi * t / 4) ** 2
    stereo = np.stack([signal, np.roll(signal, 183)], axis=1) * envelope[:, None]
    stereo *= .14 / np.max(np.abs(stereo))
    return np.rint(stereo * 32767).astype('<i2')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()
    source = json.loads((ROOT / 'docs/preproduction/CINEMATIC_INDEX.json').read_text())['events']
    if not args.check:
        OUT.mkdir(parents=True, exist_ok=True)
    records = []
    for i, (eid, (location, name)) in enumerate(EVENTS.items()):
        event = source[eid]
        if event['location'] != location:
            raise ValueError('Source location changed: ' + eid)
        samples = render(name, 340 + i)
        path = OUT / (name + '.wav')
        if not args.check:
            with wave.open(str(path), 'wb') as f:
                f.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
                f.writeframes(samples.tobytes())
        with wave.open(str(path), 'rb') as f:
            if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (2, 2, RATE):
                raise ValueError('PCM format mismatch')
            if f.readframes(f.getnframes()) != samples.tobytes():
                raise ValueError('PCM mismatch')
        records.append({'eventId': eid, 'sourceDetail': event['detail'], 'location': location,
                        'file': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                        'status': 'HOLD_LISTENING_REVIEW'})
    content = json.dumps({'sampleRate': RATE, 'channels': 2, 'seconds': 4,
                          'playback': 'manual-only', 'records': records}, indent=2) + '\n'
    manifest = OUT / 'manifest.json'
    if args.check:
        if manifest.read_text() != content:
            raise ValueError('Manifest mismatch')
    else:
        manifest.write_text(content)
    print('Verified' if args.check else 'Rendered', len(records), 'environment studies')


if __name__ == '__main__':
    main()
