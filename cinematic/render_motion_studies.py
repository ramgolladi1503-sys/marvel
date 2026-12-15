"""Render private 2D motion studies from hash-bound, held source artwork.

Requires ffmpeg and ffprobe on PATH. Nothing is approved or promoted.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PRE = ROOT / "docs/preproduction"
OUT = PRE / "cinematic-motion"
IDS = ("w39.1-1", "w39.2-1", "w42.4-s1", "w15-s5", "w44.3-s1", "w45.6-s1", "w53.5-7", "w79.2-2", "w51.4-3", "w53.1-s1", "w39.3-2", "w42.6-8", "w79.1-3", "w79.1-5", "w45.7-s1")
DURATION = 6
WIDTH, HEIGHT = 1280, 720
# Bias is bounded inside the padded canvas. Each move settles for the final 2 s.
CAMERAS = {
    "w39.1-1": (1.00, 1.04, 0.24, -0.24, "Push toward the marked calendar, then hold"),
    "w39.2-1": (1.00, 1.04, 0.20, 0.24, "Push toward the toy on the lawn, then hold"),
    "w42.4-s1": (1.00, 1.04, -0.05, -0.10, "Push toward the coin between the figures, then hold"),
    "w15-s5": (1.04, 1.00, 0.00, 0.00, "Pull back to the two figures, then hold"),
    "w44.3-s1": (1.00, 1.04, 0.00, -0.05, "Push toward the central dancers, then hold"),
    "w45.6-s1": (1.04, 1.00, 0.00, -0.04, "Pull back to the dance floor, then hold"),
    "w53.5-7": (1.00, 1.04, 0.00, 0.06, "Push toward the offered plate, then hold"),
    "w79.2-2": (1.00, 1.04, 0.03, 0.04, "Push toward the pages and coaching gesture, then hold"),
    "w51.4-3": (1.00, 1.04, -0.03, 0.06, "Push toward the family photographs, then hold"),
    "w53.1-s1": (1.00, 1.04, 0.00, -0.02, "Push toward the raised glasses, then hold"),
    "w39.3-2": (1.00, 1.04, 0.22, -0.18, "Push toward the floating utensils, then hold"),
    "w42.6-8": (1.00, 1.04, 0.05, -0.05, "Push toward the welcoming doorway, then hold"),
    "w79.1-3": (1.00, 1.04, 0.00, -0.10, "Push toward the greeting, then hold"),
    "w79.1-5": (1.00, 1.04, -0.05, -0.12, "Push toward the phone conversation, then hold"),
    "w45.7-s1": (1.00, 1.04, 0.03, -0.15, "Push toward the phone, then hold"),
}


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def local_path(base, relative):
    p = (base / relative).resolve()
    if not p.is_relative_to(base.resolve()) or not p.is_file():
        raise ValueError("Missing or unsafe input: " + relative)
    return p


def probe(path):
    return json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format",
         "-of", "json", str(path)], text=True))


def render(image, score, output, event):
    # Ease a 2D crop over four seconds, then hold the complete composition.
    start, end, bx, by, _ = CAMERAS[event]
    ease = "(min(on/96,1)*min(on/96,1)*(3-2*min(on/96,1)))"
    zoom = f"{start}+({end-start})*{ease}"
    x = f"(iw-iw/zoom)*(0.5+({bx}))"
    y = f"(ih-ih/zoom)*(0.5+({by}))"
    vf = ("scale=1320:880:force_original_aspect_ratio=decrease:flags=lanczos,"
          "pad=1706:960:(ow-iw)/2:(oh-ih)/2:color=0x050811,"
          f"zoompan=z='{zoom}':x='{x}':y='{y}':d=144:s=1280x720:fps=24,format=yuv420p")
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(image), "-i", str(score), "-filter_threads", "2",
        "-vf", vf, "-af", "volume=0.65,afade=t=in:st=0:d=0.6,afade=t=out:st=5.2:d=0.8",
        "-map", "0:v:0", "-map", "1:a:0", "-t", str(DURATION),
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-threads", "2",
        "-c:a", "aac", "-b:a", "160k", "-map_metadata", "-1",
        "-movflags", "+faststart", str(output)], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render", action="store_true",
                        help="Write or replace the private study clips and manifest")
    parser.add_argument("--events", nargs="+", choices=IDS,
                        help="Render only these events and retain verified existing clips")
    args = parser.parse_args()
    if not args.render:
        parser.error("Use --render to explicitly write the study outputs")
    spots = {r["eventId"]: r for r in read(PRE / "cinematic-qa/visual-spot-review.json")["rows"]}
    art = {r["file"]: r for r in read(PRE / "CINEMATIC_ART_MAP.json")["images"]}
    policy = read(ROOT / "cinematic/art_policy.json")
    director = read(PRE / "CINEMATIC_DIRECTOR.json")
    scenes = {s["id"]: s for p in director["paths"] for s in p["recap"] + p["observations"]}
    inputs = []
    for event in IDS:
        spot = spots[event]
        image = local_path(ROOT, spot["image"])
        sha = digest(image)
        if (spot["image"] in policy["blockedPaths"] or sha in policy["blockedSha256"]
                or sha != spot["sha256"] or spot["assessment"] != "PROMISING"
                or art[spot["image"]]["eventId"] != event):
            raise ValueError("Image not eligible for private study: " + event)
        score_rel = scenes[event]["sound"]["file"]
        score = local_path(PRE, score_rel)
        inputs.append((event, spot, image, score_rel, score))
    OUT.mkdir(parents=True, exist_ok=True)
    previous = {}
    if args.events:
        manifest_path = OUT / "manifest.json"
        if manifest_path.exists():
            previous = {r["eventId"]: r for r in read(manifest_path)["rows"]}
    rows = []
    for event, spot, image, score_rel, score in inputs:
        if args.events and event not in args.events and event in previous:
            row = previous[event]
            clip = local_path(PRE, row["clip"])
            if (digest(clip) != row["clipSha256"] or row["sha256"] != spot["sha256"]
                    or row["sourceScore"] != score_rel or digest(score) != row["sourceScoreSha256"]):
                raise ValueError("Existing study is stale: " + event)
            rows.append(row)
            continue
        if args.events and event not in args.events and event not in previous:
            raise ValueError("Missing existing study, include in --events: " + event)
        target = OUT / (event + ".mp4")
        temporary = OUT / (event + ".tmp.mp4")
        try:
            render(image, score, temporary, event)
            info = probe(temporary)
            video = next(s for s in info["streams"] if s["codec_type"] == "video")
            audio = next(s for s in info["streams"] if s["codec_type"] == "audio")
            duration = float(info["format"]["duration"])
            if (video["codec_name"] != "h264" or audio["codec_name"] != "aac"
                    or (video["width"], video["height"]) != (WIDTH, HEIGHT)
                    or abs(duration - DURATION) > 0.1):
                raise ValueError("Unexpected output format: " + event)
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)
        rows.append({
            "eventId": event, "image": spot["image"], "sha256": spot["sha256"],
            "sourceScore": score_rel, "sourceScoreSha256": digest(score),
            "clip": "cinematic-motion/" + target.name, "clipSha256": digest(target),
            "durationSeconds": DURATION, "width": WIDTH, "height": HEIGHT,
            "status": "HOLD_SOURCE_FIDELITY_REVIEW",
            "motion": "2D 4% crop/zoom · " + CAMERAS[event][4],
            "audio": "Proposed source score, 65% gain with fades",
        })
        print(event, video["codec_name"], audio["codec_name"], duration, flush=True)
    manifest = {"version": 1, "mode": "PRIVATE_2D_MOTION_STUDY", "rows": rows}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
