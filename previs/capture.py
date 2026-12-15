"""Capture real browser geometry studies. Requires Playwright and installed Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, hashlib, time
R=Path(__file__).resolve().parents[1]
O=R/'docs/preproduction'; dest=O/'captures';dest.mkdir(exist_ok=True)
assets=json.loads((R/'data/R7_asset_manifest.json').read_text())['assets']
results=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True,args=['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=browser.new_page(viewport={'width':960,'height':640},device_scale_factor=1,reduced_motion='reduce')
 for a in assets:
  for angle in [0,1.35]:
   name=f"{a['id']}-{angle}"
   row={'asset':a['id'],'asset_sha256':a['sha256'],'angle':angle,'viewport':[960,640],'dpr':1,'motion':'reduce','browser':browser.version}
   try:
    page.goto(f"http://127.0.0.1:8767/previs/stage.html?id={a['id']}&angle={angle}",wait_until='domcontentloaded')
    page.wait_for_function('window.studyReady || window.studyError',timeout=30000)
    err=page.evaluate('window.studyError');assert not err,err
    ev=page.evaluate('window.study.evidence()')
    assert ev['glError']==0 and ev['drawElements']>0 and ev['nonclearPixels']>100,ev
    page.screenshot(path=str(dest/(name+'.png')))
    row.update(ev,status='GEOMETRY_RENDER_PASS',capture='captures/'+name+'.png',sha256=hashlib.sha256((dest/(name+'.png')).read_bytes()).hexdigest())
   except Exception as e: row.update(status='FAIL',error=str(e))
   results.append(row)
   (O/'qa'/'GEOMETRY_BROWSER.json').write_text(json.dumps(results,indent=2))
  print(a['id'],results[-1]['status'],flush=True)
 browser.close()
