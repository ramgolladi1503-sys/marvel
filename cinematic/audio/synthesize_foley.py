#!/usr/bin/env python3
"""Generate original gentle stereo cues and verify their PCM manifest."""
import argparse
import hashlib
import json
from pathlib import Path
import wave

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ROOT / "docs/preproduction/cinematic-sfx"
RATE = 44100
DURATIONS = {
    "ambience-room": 8, "ambience-city": 8, "ambience-open": 8,
    "transition-soft": 1.2, "detail-paper": 1.4, "detail-mechanism": 1.2,
}


def colored(rng, n, low, high):
    freq = np.fft.rfftfreq(n, 1 / RATE)
    shape = (1 - np.exp(-(freq / low) ** 2)) * np.exp(-(freq / high) ** 2)
    x = np.fft.irfft(np.fft.rfft(rng.normal(size=n)) * shape, n=n)
    return x / max(float(np.std(x)), 1e-12)


def synth(name, seed, gain):
    n = round(DURATIONS[name] * RATE)
    t = np.arange(n) / RATE
    rng = np.random.default_rng(seed)
    shared = colored(rng, n, 40, 650)
    side = np.stack([colored(rng, n, 100, 1800) for _ in range(2)], axis=1)
    if name == "ambience-room":
        tone = np.sin(2 * np.pi * 55 * t) + .3 * np.sin(2 * np.pi * 110 * t)
        x = .48 * shared[:, None] + .12 * side + .14 * tone[:, None]
    elif name == "ambience-city":
        motion = .8 + .2 * np.cos(2 * np.pi * .375 * t)
        x = (shared[:, None] * .6 + side * .19) * motion[:, None]
    elif name == "ambience-open":
        air = colored(rng, n, 180, 2600)
        motion = .72 + .28 * np.cos(2 * np.pi * .25 * t)
        x = (air[:, None] * .45 + side * .3) * motion[:, None]
    else:
        u = t / (n / RATE)
        fade = np.sin(np.pi * u) ** 2
        if name == "transition-soft":
            glide = np.sin(2 * np.pi * (180 * t + 60 * t ** 2))
            x = (side * .19 + glide[:, None] * .35) * fade[:, None]
        elif name == "detail-paper":
            bursts = sum(np.exp(-((u - p) / .085) ** 2) for p in (.20, .43, .67, .81))
            x = side * (fade * bursts)[:, None]
        else:
            pulses = sum(np.exp(-((t - p) / .035) ** 2) for p in (.22, .55, .79))
            tone = np.sin(2 * np.pi * 420 * t) + .3 * np.sin(2 * np.pi * 670 * t)
            x = (tone[:, None] * .4 + side * .06) * (pulses * fade)[:, None]
    peak = float(np.max(np.abs(x)))
    target = {"ambience-room": .12, "ambience-city": .15, "ambience-open": .14,
              "transition-soft": .22, "detail-paper": .19, "detail-mechanism": .20}[name]
    return np.rint(np.clip(x / peak * target * gain, -.999, .999) * 32767).astype("<i2")


def levels(path):
    with wave.open(str(path), "rb") as f:
        if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (2, 2, RATE):
            raise ValueError(f"Unexpected PCM format: {path}")
        frames = f.getnframes()
        x = np.frombuffer(f.readframes(frames), dtype="<i2").astype(float) / 32768
    peak = float(np.max(np.abs(x)))
    rms = float(np.sqrt(np.mean(x * x)))
    if not 0 < peak < .95 or rms < .0001:
        raise ValueError(f"Silent or excessive level: {path}")
    return {"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "durationSeconds": round(frames / RATE, 4),
            "peakDbFS": round(20 * np.log10(peak), 2),
            "rmsDbFS": round(20 * np.log10(rms), 2)}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, default=DEFAULT)
    ap.add_argument("--seed", type=int, default=731)
    ap.add_argument("--gain", type=float, default=1.0, help="Amplitude multiplier, >0 and <=1")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    if not 0 < args.gain <= 1 or args.seed < 0:
        ap.error("gain must be in (0, 1] and seed must be nonnegative")
    out = args.output
    manifest = out / "manifest.json"
    if args.verify:
        data = json.loads(manifest.read_text())
        actual = {name: levels(out / (name + ".wav")) for name in DURATIONS}
        if data["sampleRate"] != RATE or data["channels"] != 2 or data["cues"] != actual:
            raise SystemExit("Manifest mismatch")
        print(f"Verified {len(actual)} stereo cues")
        return
    out.mkdir(parents=True, exist_ok=True)
    cues = {}
    for i, name in enumerate(DURATIONS):
        path = out / (name + ".wav")
        samples = synth(name, args.seed + i, args.gain)
        with wave.open(str(path), "wb") as f:
            f.setnchannels(2)
            f.setsampwidth(2)
            f.setframerate(RATE)
            f.writeframes(samples.tobytes())
        cues[name] = levels(path)
    manifest.write_text(json.dumps({"version": 1, "sampleRate": RATE, "channels": 2,
                                    "seed": args.seed, "gain": args.gain, "cues": cues}, indent=2) + "\n")
    print(f"Generated {len(cues)} stereo cues in {out}")


if __name__ == "__main__":
    main()
