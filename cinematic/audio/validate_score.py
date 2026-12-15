"""Validate PCM score studies and stem reconstruction without listening claims."""
from pathlib import Path
import hashlib
import json
import math
import wave
import numpy as np

root = Path(__file__).resolve().parents[2]
folder = root / 'docs/preproduction/cinematic-audio'
manifest = json.loads((folder / 'manifest.json').read_text())
def read(file):
    with wave.open(str(folder / file)) as f:
        assert f.getsampwidth() == 2 and f.getnchannels() == 2 and f.getframerate() == 44100
        return np.frombuffer(f.readframes(f.getnframes()), dtype='<i2').astype(np.int32).reshape(-1,2)
rows = []
for track in manifest['tracks']:
    mix = read(track['mix'])
    stems = [read(f) for f in track['stems'].values()]
    assert all(s.shape == mix.shape for s in stems)
    error = int(np.max(np.abs(mix - sum(stems))))
    peak = float(np.max(np.abs(mix))) / 32768
    rms = float(np.sqrt(np.mean((mix / 32768.0) ** 2)))
    assert error <= 4 and 0 < rms < peak < 1
    rows.append({'track': track['id'], 'seconds': round(len(mix)/44100,3),
                 'peakDbfs': round(20*math.log10(peak),2),
                 'rmsDbfs': round(20*math.log10(rms),2), 'stemErrorLsb':error,
                 'sha256':hashlib.sha256((folder / track['mix']).read_bytes()).hexdigest()})
out = root / 'docs/preproduction/cinematic-qa/score-audit.json'
out.write_text(json.dumps({'status':'PASS','scope':'PCM format, levels and stem sum',
                           'listeningReview':'PENDING','tracks':rows},indent=2)+'\n')
print('Validated',len(rows),'score mixes and stems')
