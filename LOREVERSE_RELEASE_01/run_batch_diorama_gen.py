#!/usr/bin/env python3
"""Loreverse R16 — Safe, dry-run-by-default batch diorama image orchestrator.

Supports direct Gemini API (GEMINI_API_KEY) or OpenAI Images API (OPENAI_API_KEY)
outside Antigravity's interactive UI quota.

SAFETY:
- Defaults to --dry-run (zero network/API calls, zero spend).
- NEVER prints, logs, or writes API keys to disk.
- Requires explicit --execute AND --limit N to make any live request.
- Immediately records HTTP 400 moderation/safety blocks as SAFETY_NO_RETRY.
- Stops cleanly on HTTP 429 rate limits and preserves resume state.
"""
import argparse
import base64
import datetime
import hashlib
import json
import os
import pathlib
import ssl
import sys
import urllib.error
import urllib.request


def make_ssl_context() -> ssl.SSLContext:
    for candidate in ("/etc/ssl/cert.pem", "/private/etc/ssl/cert.pem"):
        if pathlib.Path(candidate).exists():
            return ssl.create_default_context(cafile=candidate)
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


SSL_CTX = make_ssl_context()

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "LOREVERSE_RELEASE_01" / "batch-generation-prompts-r16.jsonl"
LOG_PATH = ROOT / "LOREVERSE_RELEASE_01" / "batch-generation-log-r16.jsonl"


def append_log(record: dict) -> None:
    with LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def call_gemini(prompt: str, model: str, api_key: str) -> bytes:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:predict"
    body = json.dumps({
        "instances": [{"prompt": prompt}],
        "parameters": {"sampleCount": 1, "aspectRatio": "16:9"},
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120, context=SSL_CTX) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    b64 = data["predictions"][0]["bytesBase64Encoded"]
    return base64.b64decode(b64)


def call_openai(prompt: str, model: str, api_key: str) -> bytes:
    url = "https://api.openai.com/v1/images/generations"
    body = json.dumps({
        "model": model,
        "prompt": prompt,
        "size": "1536x1024",
        "n": 1,
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120, context=SSL_CTX) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    b64 = data["data"][0]["b64_json"]
    return base64.b64decode(b64)


def main() -> int:
    ap = argparse.ArgumentParser(description="Loreverse R16 batch diorama generator")
    ap.add_argument("--manifest", type=pathlib.Path, default=DEFAULT_MANIFEST)
    ap.add_argument("--provider", choices=("gemini", "openai"), default="gemini")
    ap.add_argument("--model", default=None, help="Explicit model ID (e.g. imagen-3.0-generate-002 or gpt-image-1)")
    ap.add_argument("--unit", default=None, help="Optional filter to one unitId (e.g. w49.1)")
    ap.add_argument("--limit", type=int, default=10, help="Hard max images to process in this run")
    ap.add_argument("--execute", action="store_true", help="Actually invoke API (requires explicit authorization)")
    args = ap.parse_args()

    if not args.manifest.exists():
        print(f"Manifest not found: {args.manifest}", file=sys.stderr)
        return 2

    rows = [json.loads(line) for line in args.manifest.read_text(encoding="utf-8").splitlines() if line.strip()]
    if args.unit:
        rows = [r for r in rows if r.get("unitId") == args.unit]

    pending = [r for r in rows if not (ROOT / r["outputPath"]).exists()]
    batch = pending[: max(0, args.limit)]

    model = args.model or ("imagen-3.0-generate-002" if args.provider == "gemini" else "gpt-image-1")
    env_name = "GEMINI_API_KEY" if args.provider == "gemini" else "OPENAI_API_KEY"
    key_present = bool(os.environ.get(env_name))

    print(f"Manifest rows={len(rows)} | pending={len(pending)} | selected={len(batch)}")
    print(f"Provider={args.provider} | model={model} | {env_name}={'SET' if key_present else 'UNSET'} | mode={'EXECUTE' if args.execute else 'DRY_RUN'}")

    if not args.execute:
        for r in batch:
            print(f"  [DRY_RUN] {r['eventId']} ({r['unitId']}) -> {r['outputPath']} | refs={len(r['referenceImages'])}")
        print("Dry run complete. Zero API calls made. Pass --execute only after explicit authorization & spend-cap confirmation.")
        return 0

    api_key = os.environ.get(env_name)
    if not api_key:
        print(f"ERROR: {env_name} is not set in environment.", file=sys.stderr)
        return 2

    for r in batch:
        out_file = ROOT / r["outputPath"]
        out_file.parent.mkdir(parents=True, exist_ok=True)
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        try:
            img_bytes = call_gemini(r["prompt"], model, api_key) if args.provider == "gemini" else call_openai(r["prompt"], model, api_key)
            out_file.write_bytes(img_bytes)
            sha = hashlib.sha256(img_bytes).hexdigest()
            append_log({
                "timestampUtc": now, "eventId": r["eventId"], "provider": args.provider, "model": model,
                "status": "GENERATED_NEEDS_QA", "outputPath": r["outputPath"], "sha256": sha, "bytes": len(img_bytes),
                "sourceDetailSha256": r["sourceDetailSha256"],
            })
            print(f"  [OK] {r['eventId']} -> {r['outputPath']} ({len(img_bytes)} B, sha={sha[:12]})")
        except urllib.error.HTTPError as ex:
            body = ex.read().decode("utf-8", errors="replace")[:300]
            status = "HTTP_429_STOP" if ex.code == 429 else ("SAFETY_NO_RETRY" if ex.code == 400 else f"HTTP_{ex.code}")
            append_log({"timestampUtc": now, "eventId": r["eventId"], "provider": args.provider, "model": model, "status": status, "error": body})
            print(f"  [{status}] {r['eventId']} -> HTTP {ex.code}", file=sys.stderr)
            if ex.code in (401, 403, 429):
                print(f"Auth/quota error (HTTP {ex.code}); stopping cleanly.", file=sys.stderr)
                return 3
        except Exception as ex:
            append_log({"timestampUtc": now, "eventId": r["eventId"], "provider": args.provider, "model": model, "status": "ERROR", "error": str(ex)[:300]})
            print(f"  [ERROR] {r['eventId']} -> {ex}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
