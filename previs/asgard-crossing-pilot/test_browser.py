"""Verify both real WebGL states, their shared pose, input and reduced motion."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
import argparse
import hashlib
import json
import time

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "evidence"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true", help="Do not write screenshots or evidence")
    args = parser.parse_args()
    if not args.smoke:
        OUT.mkdir(exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{server.server_port}/previs/asgard-crossing-pilot/"
    result = {"scope": "w4-9 two-state geometric study", "approval": "NONE",
              "checks": {}, "captures": {}}
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=CHROME, headless=True,
                args=["--enable-webgl", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
            result["browser"] = browser.version
            page = browser.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
            requests, errors = [], []
            page.on("request", lambda r: requests.append(urlsplit(r.url).path))
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(url, wait_until="networkidle")
            assert not any(x.endswith((".glb", "study.json")) for x in requests), requests
            result["checks"]["noStudyBeforeConsent"] = True
            page.locator("#allow").click()
            page.wait_for_function("window.asgardReady === true || !document.querySelector('#error').hidden", timeout=90000)
            assert page.locator("#error").is_hidden(), page.locator("#error").inner_text()
            page.locator("#marker").wait_for(state="visible", timeout=60000)
            first = page.evaluate("asgardEvidence()")
            assert first["state"] == "intact" and set(first["states"]) == {"intact"}, first
            assert not any(x.endswith("asgard-severed.glb") for x in requests), requests
            def check_render(row):
                assert row["drawCalls"] > 0 and row["nonclearPixels"] > 1000 and row["glError"] == 0, row
            check_render(first["states"]["intact"])
            result["initial"] = first
            result["checks"]["realIntactDrawAndFramebuffer"] = True
            def capture(name):
                if args.smoke:
                    return
                path = OUT / (name + ".png")
                page.screenshot(path=str(path), full_page=True, animations="disabled")
                result["captures"][name] = hashlib.sha256(path.read_bytes()).hexdigest()
            capture("01-intact")
            assert page.locator("#compare").is_disabled()
            page.locator("#marker").click()
            page.wait_for_function("document.querySelector('#compare').disabled === false && document.querySelector('#severed').style.opacity === '1'", timeout=90000)
            after = page.evaluate("asgardEvidence()")
            assert after["state"] == "severed" and after["pose"] == first["pose"], (first, after)
            check_render(after["states"]["intact"])
            check_render(after["states"]["severed"])
            assert after["states"]["intact"]["checksum"] != after["states"]["severed"]["checksum"], after
            assert "Thor destroys" in page.locator("#reveal").inner_text()
            result["revealed"] = after
            result["checks"]["explicitRevealAndSamePoseDifferentFramebuffers"] = True
            capture("02-severed")
            page.locator("#compare").click()
            page.wait_for_function("document.querySelector('#severed').style.opacity === '0'")
            back = page.evaluate("asgardEvidence()")
            assert back["pose"] == first["pose"] and back["state"] == "intact", back
            result["checks"]["samePoseToggleBack"] = True
            page.locator("#play").click()
            page.wait_for_timeout(1000)
            moved = page.evaluate("asgardEvidence()")
            assert moved["pose"] != first["pose"] and moved["states"]["intact"]["checksum"] != first["states"]["intact"]["checksum"], moved
            result["checks"]["cameraPlaybackChangesFramebuffer"] = True
            page.locator("#reset").click()
            page.locator("#stage").focus()
            page.keyboard.press("ArrowRight")
            key = page.evaluate("asgardEvidence()")
            assert key["pose"] != first["pose"], key
            result["checks"]["keyboardOrbit"] = True
            assert not errors, errors
            result["checks"]["noPageErrors"] = True
            page.close()
            reduced = browser.new_page(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
            reduced.goto(url, wait_until="domcontentloaded")
            reduced.locator("#allow").click()
            reduced.wait_for_function("window.asgardReady === true", timeout=90000)
            reduced.locator("#marker").wait_for(state="visible", timeout=90000)
            reduced.locator("#play").click()
            pose = reduced.evaluate("asgardEvidence().pose")
            time.sleep(.15)
            assert pose == reduced.evaluate("asgardEvidence().pose")
            reduced.locator("#marker").click()
            reduced.wait_for_function("document.querySelector('#severed').style.opacity === '1'", timeout=90000)
            assert reduced.evaluate("asgardEvidence().pose") == pose
            assert reduced.evaluate("document.documentElement.scrollWidth <= innerWidth")
            result["checks"]["reducedMotionAndMobileFit"] = True
            reduced.close()
            browser.close()
        result["status"] = "PASS"
    except Exception as exc:
        result["status"] = "FAIL"
        result["error"] = str(exc)
        raise
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
        if not args.smoke:
            (OUT / "browser-results.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
