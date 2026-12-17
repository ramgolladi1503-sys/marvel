#!/usr/bin/env python3
"""Build source-authorized neutral production slates, never scene substitutes."""
import argparse
import hashlib
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "docs/preproduction"
SLATE_DIR = BASE / "neutral-slates"
MANIFEST = BASE / "NEUTRAL_SLATES.json"
NEUTRAL_POLICY = "Neutral production slate only"


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def safe_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", value):
        raise ValueError(f"Unsafe event ID for output path: {value!r}")
    return value


def wrap(text, width=54):
    words = text.split()
    lines, line = [], ""
    for word in words:
        if len(line) + len(word) + bool(line) > width:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    if line:
        lines.append(line)
    return lines or ["Source detail not supplied"]


def render_svg(event_id, event):
    title = html.escape(str(event.get("detail") or "Source detail not supplied"), quote=True)
    title_lines = wrap(title)
    text = "\n".join(
        f'<tspan x="800" dy="{0 if i == 0 else 64}">{line}</tspan>'
        for i, line in enumerate(title_lines)
    )
    title_y = 410 - max(0, len(title_lines) - 1) * 28
    source_label = html.escape(event_id, quote=True)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" role="img" aria-labelledby="title desc">
<title id="title">Neutral production slate {source_label}</title>
<desc id="desc">A neutral storyboard slate. The source contract does not authorize a depicted location, action, or camera path.</desc>
<defs><linearGradient id="rim" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#42e7ff"/><stop offset=".5" stop-color="#26384d"/><stop offset="1" stop-color="#ffd16b"/></linearGradient></defs>
<rect width="1600" height="900" fill="#050811"/>
<rect x="72" y="72" width="1456" height="756" rx="26" fill="#080e19" stroke="#26364c" stroke-width="2"/>
<path d="M100 174V124Q100 100 124 100H1476Q1500 100 1500 124V174" fill="none" stroke="url(#rim)" stroke-width="4"/>
<path d="M100 726V776Q100 800 124 800H1476Q1500 800 1500 776V726" fill="none" stroke="url(#rim)" stroke-width="4"/>
<text x="800" y="250" text-anchor="middle" fill="#75eaff" font-family="Arial, sans-serif" font-size="25" letter-spacing="7">NEUTRAL PRODUCTION SLATE</text>
<text x="800" y="330" text-anchor="middle" fill="#f3c86c" font-family="Arial, sans-serif" font-size="22" letter-spacing="3">{source_label}</text>
<text x="800" y="{title_y}" text-anchor="middle" fill="#edf3ff" font-family="Arial, sans-serif" font-size="46" font-weight="600">{text}</text>
<line x1="560" y1="550" x2="1040" y2="550" stroke="#283a51" stroke-width="2"/>
<text x="800" y="610" text-anchor="middle" fill="#aab9ce" font-family="Arial, sans-serif" font-size="23">No location, staging, action, or camera path depicted</text>
<text x="800" y="682" text-anchor="middle" fill="#72829b" font-family="Arial, sans-serif" font-size="18" letter-spacing="2">PRIVATE PRE-PRODUCTION · REVIEW REQUIRED</text>
</svg>\n'''


def build(root=ROOT):
    root = Path(root)
    contracts = read_json(root / "data/R15_scene_contracts.json")
    index = read_json(root / "docs/preproduction/CINEMATIC_INDEX.json")["events"]
    art = read_json(root / "docs/preproduction/CINEMATIC_ART_MAP.json")
    covered = {
        row.get("eventId")
        for row in art.get("images", [])
        if row.get("eventId") and row.get("status") not in {
            "ARCHIVED_SUPERSEDED", "EXCLUDED_FIDELITY", "BLOCKED"
        }
    }
    output = []
    for event_id, event in index.items():
        safe_id(event_id)
        if event.get("id") != event_id or event_id not in contracts:
            raise ValueError(f"Source ID mismatch: {event_id}")
        source = contracts[event_id].get("source", {})
        policy = source.get("visible_set_policy", "")
        if not policy.startswith(NEUTRAL_POLICY):
            continue
        if event_id in covered:
            continue
        rel = f"docs/preproduction/neutral-slates/{event_id}.svg"
        output.append({
            "eventId": event_id,
            "title": event.get("title"),
            "detail": event.get("detail"),
            "kind": event.get("kind"),
            "sourcePolicy": policy,
            "file": rel,
            "status": "NEUTRAL_SLATE_ONLY_REVIEW_REQUIRED",
            "countsForEventArtCoverage": False,
            "depictedLocation": None,
            "depictedAction": None,
            "cameraPath": None,
        })
        output[-1]["sha256"] = hashlib.sha256(
            render_svg(event_id, event).encode("utf-8")
        ).hexdigest()
    return {
        "version": 1,
        "sourceIndexSha256": hashlib.sha256(
            (root / "docs/preproduction/CINEMATIC_INDEX.json").read_bytes()
        ).hexdigest(),
        "count": len(output),
        "note": "These are neutral slate graphics required by R15 policy. They are not event artwork, do not fill storyboard shot slots, and are excluded from event-art coverage.",
        "slates": output,
    }


def write(root=ROOT, check=False):
    root = Path(root)
    data = build(root)
    outdir = root / "docs/preproduction/neutral-slates"
    manifest = root / "docs/preproduction/NEUTRAL_SLATES.json"
    rendered_manifest = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    mismatches = []
    for row in data["slates"]:
        target = root / row["file"]
        svg = render_svg(row["eventId"], row)
        if check:
            if not target.is_file() or target.read_text(encoding="utf-8") != svg:
                mismatches.append(row["eventId"])
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(svg, encoding="utf-8")
    if check:
        if not manifest.is_file() or manifest.read_text(encoding="utf-8") != rendered_manifest:
            mismatches.append("NEUTRAL_SLATES.json")
        if mismatches:
            raise SystemExit("Neutral slate output missing or stale: " + ", ".join(mismatches[:12]))
    else:
        outdir.mkdir(parents=True, exist_ok=True)
        manifest.write_text(rendered_manifest, encoding="utf-8")
    print(f"neutral slate assets: {data['count']} (excluded from scene art coverage)")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify generated assets without writing")
    args = parser.parse_args()
    write(check=args.check)


if __name__ == "__main__":
    main()
