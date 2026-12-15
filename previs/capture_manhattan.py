from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction'
a=json.loads((R/'assets/preproduction/manhattan/manifest.json').read_text());rows=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':1440,'height':900},device_scale_factor=1)
 for angle in [0,1.35]:
  page.goto(f'http://127.0.0.1:8767/previs/stage.html?id={a["id"]}&angle={angle}')
  page.wait_for_function('window.studyReady || window.studyError',timeout=30000)
  e=page.evaluate('window.study.evidence()');assert e['glError']==0 and e['nonclearPixels']>100,e
  path=O/'captures'/f'manhattan-v2-{angle}.png';page.screenshot(path=str(path));e.update(angle=angle,browser=b.version,asset_sha256=a['sha256'],capture=str(path.relative_to(O)),sha256=hashlib.sha256(path.read_bytes()).hexdigest());rows.append(e)
 b.close()
(O/'qa/MANHATTAN_V2_BROWSER.json').write_text(json.dumps(rows,indent=2))
