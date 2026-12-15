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
IDS = ("w39.1-1", "w39.2-1", "w42.4-s1", "w15-s5")
DURATION = 6
WIDTH, HEIGHT = 1280, 720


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


def render(image, score, output):
    # Preserve the complete source composition on a dark 16:9 canvas.
    # The slight center move is a 2D crop, with no simulated 3D geometry.
    vf = ("scale=1320:880:force_original_aspect_ratio=decrease:flags=lanczos,"
          "pad=1706:960:(ow-iw)/2:(oh-ih)/2:color=0x050811,"
          "zoompan=z='1+0.025*on/143':x='iw/2-iw/zoom/2':"
          "y='ih/2-ih/zoom/2':d=144:s=1280x720:fps=24,format=yuv420p")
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
                        help="Write or replace the four private study clips and manifest")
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
    rows = []
    for event, spot, image, score_rel, score in inputs:
        target = OUT / (event + ".mp4")
        temporary = OUT / (event + ".tmp.mp4")
        try:
            render(image, score, temporary)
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
            "motion": "2D centered 2.5% crop/zoom over six seconds",
            "audio": "Proposed source score, 65% gain with fades",
        })
        print(event, video["codec_name"], audio["codec_name"], duration, flush=True)
    manifest = {"version": 1, "mode": "PRIVATE_2D_MOTION_STUDY", "rows": rows}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
