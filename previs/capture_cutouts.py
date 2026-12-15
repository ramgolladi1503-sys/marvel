"""Export transparent WebGL study frames for private screen compositions."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import base64,io,json,hashlib
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction';out=O/'cutouts';out.mkdir(exist_ok=True)
ids=['universe_stage','asgard','wakanda','new_york_2012','earth_828','bifrost_observatory','afghanistan_cave','stark_workshop','arc_reactor','new_york_portal_off','timeline_tree']
rows=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':1600,'height':1100},device_scale_factor=1)
 for id in ids:
  page.goto('http://127.0.0.1:8767/previs/stage.html?id='+id);page.wait_for_function('window.studyReady || window.studyError')
  assert not page.evaluate('window.studyError')
  data=page.evaluate("""()=>{window.study.draw();return document.querySelector('canvas').toDataURL('image/png').split(',')[1]}""")
  im=Image.open(io.BytesIO(base64.b64decode(data))).convert('RGBA');bbox=im.getchannel('A').getbbox();assert bbox
  im=im.crop(bbox);path=out/(id+'.png');im.save(path)
  rows.append({'asset':id,'capture':'cutouts/'+id+'.png','crop':bbox,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'type':'ACTUAL_WEBGL_CUTOUT','browser':b.version,'approval':'PENDING'})
 b.close()
(O/'qa/CUTOUTS.json').write_text(json.dumps(rows,indent=2))
