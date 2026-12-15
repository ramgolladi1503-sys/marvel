from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
R=Path(__file__).resolve().parents[1]; O=R/'docs/preproduction'; rows=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True)
 page=b.new_page(device_scale_factor=1)
 for s in json.loads((O/'SCREEN_MANIFEST.json').read_text()):
  for name,w,h in [('desktop',1440,900),('mobile',390,844)]:
   page.set_viewport_size({'width':w,'height':h})
   page.goto(f"http://127.0.0.1:8767/docs/preproduction/{s['board']}")
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
   path=O/s[name];page.screenshot(path=str(path))
   rows.append({'screen':s['id'],'device':name,'viewport':[w,h],'browser':b.version,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'status':'BOARD_CAPTURED_REVIEW_REQUIRED'})
 b.close()
(O/'qa/BOARD_CAPTURES.json').write_text(json.dumps(rows,indent=2))
