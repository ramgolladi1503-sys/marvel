#!/usr/bin/env python3
"""Build proposed, silent-by-default cues from the cinematic source index."""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/preproduction/CINEMATIC_INDEX.json"
OUTPUT = ROOT / "docs/preproduction/cinematic-sfx/scene-cues.json"
CUES = {
    "ambience-room", "ambience-city", "ambience-open",
    "transition-soft", "detail-paper", "detail-mechanism",
}
# Exact source labels only: a proposed ambience is not a verified recording.
ROOMS = {"room", "apartment", "school", "hospital", "house", "bedroom",
         "home", "kitchen", "office", "museum", "restaurant", "diner"}
CITIES = {"street", "city", "alley", "square", "village"}
OPEN = {"forest", "farm", "beach", "island"}
PAPER = re.compile(r"\b(?:reads?|reading|opens?|opening|unfolds?|unfolding)\s+(?:a |an |the |his |her )?(?:letter|note|diary|document|book)\b", re.I)
MECHANISM = re.compile(r"\b(?:opens?|opening|closes?|closing)\s+(?:a |the )?door\b|\bdoor\s+(?:opens|closes)\b", re.I)


def choose(event):
    detail = event["detail"]
    location = event["location"].strip().casefold()
    # Restrict close detail suggestions to exact short descriptions; otherwise
    # use only the source's explicit, unambiguous setting label.
    if PAPER.fullmatch(detail.strip().rstrip(".")):
        return "detail-paper", "SOURCE_KEYWORD"
    if MECHANISM.fullmatch(detail.strip().rstrip(".")):
        return "detail-mechanism", "SOURCE_KEYWORD"
    for labels, cue in ((ROOMS, "ambience-room"), (CITIES, "ambience-city"),
                        (OPEN, "ambience-open")):
        if location in labels:
            return cue, "SOURCE_KEYWORD"
    return "transition-soft", "NEUTRAL_FALLBACK"


def build():
    events = json.loads(SOURCE.read_text())["events"]
    mapped = {}
    for source_id, event in events.items():
        if source_id != event["id"]:
            raise ValueError(f"Source ID mismatch: {source_id}")
        cue, basis = choose(event)
        if cue not in CUES:
            raise ValueError(f"Unknown cue: {cue}")
        mapped[source_id] = {"cue": cue, "file": f"cinematic-sfx/{cue}.wav",
                             "trigger": "reveal", "basis": basis}
    return {"version": 1, "default": "OFF", "events": mapped}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Check generated map without writing")
    args = parser.parse_args()
    result = build()
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text() != rendered:
            raise SystemExit("Cue map missing or stale")
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(rendered)
    counts = Counter(e["cue"] for e in result["events"].values())
    print(f"{len(result['events'])} events; {dict(sorted(counts.items()))}")


if __name__ == "__main__":
    main()
