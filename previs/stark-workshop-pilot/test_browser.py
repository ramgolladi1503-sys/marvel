"""Run a local real-WebGL browser test and capture evidence. Requires Playwright and Chrome."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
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
    OUT.mkdir(exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{server.server_port}/previs/stark-workshop-pilot/"
    result = {"scope": "Private w1-s2 geometry study and cut to w1-s3 blocking only",
              "approval": "NONE", "checks": {}, "captures": {}}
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
            assert not any(x.endswith((".glb", "contract.json", "asset.json")) for x in requests), requests
            result["checks"]["noGeometryBeforeConsent"] = True
            page.locator("#allow").click()
            page.wait_for_function("window.pilotReady === true || !document.querySelector('#error').hidden")
            assert page.locator("#error").is_hidden(), page.locator("#error").inner_text()
            page.locator("#marker").wait_for(state="visible", timeout=60000)
            first = page.evaluate("pilotEvidence()")
            assert first["glError"] == 0 and first["drawCalls"] > 0 and first["nonclearPixels"] > 1000, first
            result["initial"] = first
            result["checks"]["realDrawAndFramebuffer"] = True

            def capture(name):
                path = OUT / (name + ".png")
                page.screenshot(path=str(path), full_page=True, animations="disabled")
                result["captures"][name] = hashlib.sha256(path.read_bytes()).hexdigest()

            capture("01-establish")
            assert page.locator("#inspect").is_disabled()
            assert page.locator("#next").is_disabled()
            point = page.evaluate("""() => {
                const box=document.querySelector('canvas').getBoundingClientRect();
                const marker=document.querySelector('#marker').getBoundingClientRect();
                const cx=marker.x+marker.width/2, cy=marker.y+marker.height/2;
                for(const radius of [22,27,33,40,48,58]) for(let a=0;a<16;a++){
                  const x=cx+Math.cos(a*Math.PI/8)*radius, y=cy+Math.sin(a*Math.PI/8)*radius;
                  if(x>box.left&&x<box.right&&y>box.top&&y<box.bottom&&pilotPickAt(x,y)?.device)return [x,y];
                }return null;
            }""")
            assert point, "No visible device triangle outside marker"
            page.mouse.click(*point)
            assert "Pepper replaces" in page.locator("#reveal").inner_text()
            result["checks"]["visibleTrianglePointerPicking"] = True
            page.locator("#marker").click()
            assert "Pepper replaces" in page.locator("#reveal").inner_text()
            assert page.locator("#next").is_disabled()
            page.locator("#inspect").click()
            assert page.locator("#next").is_enabled()
            result["checks"]["markerThenInspectGate"] = True
            inspected = page.evaluate("pilotEvidence()")
            assert inspected["pose"] != first["pose"] and inspected["checksum"] != first["checksum"]
            capture("02-inspected")
            page.locator("#reset").click()
            reset = page.evaluate("pilotEvidence()")
            page.locator("#play").click()
            page.wait_for_timeout(900)
            moved = page.evaluate("pilotEvidence()")
            assert moved["pose"] != reset["pose"] and moved["checksum"] != reset["checksum"], (reset, moved)
            result["checks"]["cameraPlaybackChangesFramebuffer"] = True
            page.locator("#reset").click()
            canvas = page.locator("canvas")
            box = canvas.bounding_box()
            page.mouse.move(box["x"] + box["width"]*.25, box["y"] + box["height"]*.5)
            page.mouse.down()
            page.mouse.move(box["x"] + box["width"]*.25 + 80, box["y"] + box["height"]*.5 + 15, steps=4)
            page.mouse.up()
            orbit = page.evaluate("pilotEvidence()")
            assert orbit["pose"] != reset["pose"] and orbit["checksum"] != reset["checksum"]
            result["checks"]["pointerOrbit"] = True
            page.locator("#next").click()
            second = page.evaluate("pilotEvidence()")
            assert second["event"] == "w1-s3" and second["glError"] == 0 and second["drawCalls"] > 0
            assert "not modeled" in page.locator("#status").inner_text()
            result["next"] = second
            capture("03-next-cut")
            page.locator("#back").click()
            returned = page.evaluate("pilotEvidence()")
            assert returned["event"] == "w1-s2" and returned["pose"] == orbit["pose"]
            result["checks"]["explicitCutAndReturn"] = True
            assert not errors, errors
            result["checks"]["noPageErrors"] = True
            page.close()
            reduced = browser.new_page(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
            reduced.goto(url, wait_until="domcontentloaded")
            reduced.locator("#allow").click()
            reduced.locator("#marker").wait_for(state="visible", timeout=60000)
            reduced.locator("#play").click()
            reduced_pose = reduced.evaluate("pilotEvidence()")["pose"]
            time.sleep(.15)
            assert reduced_pose == reduced.evaluate("pilotEvidence()")["pose"]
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
        (OUT / "browser-results.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
