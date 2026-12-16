"""Render an original quiet end-of-recap musical cue. Requires numpy."""
import argparse
import hashlib
import json
from pathlib import Path
import wave

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/preproduction/cinematic-cadence"
RATE = 44100
NOTES = [(0.0, 220.0), (0.38, 261.626), (0.78, 329.628), (1.25, 220.0)]


def render():
    t = np.arange(RATE * 3) / RATE
    stereo = np.zeros((len(t), 2))
    for onset, frequency in NOTES:
        u = np.maximum(t - onset, 0)
        envelope = (1 - np.exp(-u * 35)) * np.exp(-u * 3.1)
        tone = envelope * (np.sin(2 * np.pi * frequency * u)
                            + .23 * np.sin(2 * np.pi * frequency * 2 * u))
        stereo[:, 0] += tone * .8
        stereo[:, 1] += tone * .8 + .06 * np.roll(tone, 410)
    stereo *= np.minimum(1, np.maximum(0, (3 - t) * 8))[:, None]
    stereo *= .18 / np.max(np.abs(stereo))
    return np.rint(stereo * 32767).astype("<i2")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    samples = render()
    path = OUT / "recap-cadence.wav"
    manifest = OUT / "manifest.json"
    if not args.check:
        OUT.mkdir(parents=True, exist_ok=True)
        with wave.open(str(path), "wb") as f:
            f.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
            f.writeframes(samples.tobytes())
    with wave.open(str(path), "rb") as f:
        assert (f.getnchannels(), f.getsampwidth(), f.getframerate()) == (2, 2, RATE)
        assert f.readframes(f.getnframes()) == samples.tobytes()
    data = {"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "sampleRate": RATE, "channels": 2, "seconds": 3,
            "peak": round(float(np.max(np.abs(samples.astype(float))) / 32768), 4),
            "intent": "Optional recap ending cadence; manual preview only",
            "status": "HOLD_LISTENING_REVIEW"}
    content = json.dumps(data, indent=2) + "\n"
    if args.check:
        assert manifest.read_text() == content
    else:
        manifest.write_text(content)
    print("Verified recap cadence" if args.check else "Rendered recap cadence")


if __name__ == "__main__":
    main()
