"""Capture real WebGL overview frames and framebuffer evidence on loopback."""
from pathlib import Path
import argparse,json,hashlib
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction/qa'
p=argparse.ArgumentParser()
p.add_argument('--url',default='http://127.0.0.1:8767')
p.add_argument('--only',nargs='*')
a=p.parse_args()
if not a.url.startswith('http://127.0.0.1:'):raise SystemExit('Loopback URL required')
index=json.loads((R/'docs/preproduction/DIORAMA_INDEX.json').read_text())
out=O/'DIORAMA_WEBGL.json'
old=json.loads(out.read_text()) if out.exists() else {}
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=browser.new_page(viewport={'width':1280,'height':800},device_scale_factor=1)
 for aid,item in index.items():
  if a.only and aid not in a.only:continue
  folder=item['folder'];d=R/'assets/dioramas'/folder
  if not (d/'shot-manifest.json').exists():continue
  shots=json.loads((d/'shot-manifest.json').read_text())['shots']
  dest=O/'diorama'/folder;dest.mkdir(parents=True,exist_ok=True)
  page.goto(f'{a.url}/diorama/view.html?id={folder}&capture=1')
  page.wait_for_function('window.dioramaReady',timeout=120000)
  rows=[]
  for i,shot in enumerate(shots):
   page.evaluate('(n)=>dioramaSetShot(n)',i)
   ev=page.evaluate('dioramaEvidence()')
   if ev['glError'] or ev['drawCalls']<1 or ev['visiblePixels']<100:raise RuntimeError(str(ev))
   f=dest/f'{i+1}.png';page.screenshot(path=str(f))
   rows.append({'slot':i+1,'frame':str(f.relative_to(R)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'evidence':ev})
  pick=page.evaluate('dioramaPick(.5,.5)')
  old[aid]={'browser':browser.version,'viewport':[1280,800],'frames':rows,'centerPick':pick,'status':'WEBGL_OVERVIEW_REVIEW_REQUIRED'}
  out.write_text(json.dumps(old,indent=2))
  print('Captured',aid,flush=True)
 browser.close()
