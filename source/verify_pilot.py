from pathlib import Path
from playwright.sync_api import sync_playwright
import json,base64,urllib.request,urllib.error,os,sys,time
R=Path(__file__).resolve().parents[1];Q=R/'qa';BASE=os.environ.get('LOREVERSE_TEST_URL','http://127.0.0.1:8766'); errors=[]; shots=[];checks={};
def request(path):
 try:
  with urllib.request.urlopen(BASE+path,timeout=20) as r:return r.status,r.read(),r.headers.get_content_type()
 except urllib.error.HTTPError as e:return e.code,e.read(),e.headers.get_content_type()
# Backend checks independent of browser navigation.
for key,path,expected in [('index','/api/index',200),('locked_scene','/api/scene?id=w1-2',403),('allowed_scene','/api/scene?id=w1-2&allow=w1',200),('wrong_title','/api/pilot?id=w19-7&allow=w1',403),('locked_model','/models/titan.glb?allow=w1',403),('allowed_model','/models/early_electromagnet.glb?allow=w1',200),('private_registry','/data/r6_shooting_registry.json',404)]:
 st,body,_=request(path);checks[key]={'status':st,'pass':st==expected};assert st==expected,(key,st)
# Browser policy blocks localhost document navigation. Use in-memory document and a deterministic fetch fixture.
# Fixture responses come from the actual local Python server, not alternate scene data.
idx=json.loads(request('/api/index')[1]); pilot=json.loads((R/'data/R11_pilot_shots.json').read_text())['shots']; all_gates=','.join(dict.fromkeys(x['title_gate'] for x in pilot));manifest=json.loads((R/'data/R7_asset_manifest.json').read_text()); assets={a['id']:a for a in manifest['assets']}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=False,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);page=b.new_page(viewport={'width':960,'height':640},device_scale_factor=1);page.on('pageerror',lambda e:errors.append(str(e)))
 html=(R/'index.html').read_text().replace('<link rel="stylesheet" href="style.css">','<style>'+(R/'style.css').read_text()+'</style>').replace('<script src="renderer.js"></script>','<script>'+(R/'renderer.js').read_text()+'</script>')
 # Playwright binding relays the actual response bytes from server via Python urllib. No browser navigation bypass.
 def fetch_fixture(source,path):
  status,body,ctype=request(path);return {'status':status,'body':base64.b64encode(body).decode(),'type':ctype}
 page.expose_binding('fixtureFetch',fetch_fixture)
 html=html.replace('<script src="app.js"></script>', '''<script>window.fetch=async path=>{const r=await window.fixtureFetch(path);const bytes=Uint8Array.from(atob(r.body),c=>c.charCodeAt(0));return new Response(bytes,{status:r.status,headers:{'Content-Type':r.type}})};</script><script>'''+(R/'app.js').read_text()+'</script>')
 page.set_content(html);page.wait_for_function('window.previsDebug');page.locator('#reduce').check();page.screenshot(path=str(Q/'entry.png'));page.locator('#start').click();assert page.locator('#permission').is_visible();assert not page.evaluate('window.previsFrame');page.locator('#allow').click()
 for i,s in enumerate(pilot):
  id=s['id'];
  if i:
   page.locator('#next').click()
   if page.locator('#permission').is_visible():page.locator('#allow').click()
  try:
   page.wait_for_function('(id)=>window.previsFrame?.id===id',arg=id,timeout=12000)
   result=page.evaluate('''()=>{let d=previsDebug,r=d.renderer,g=r.g,p=d.pose;r.draw(p.eye,p.target);let w=r.canvas.width,h=r.canvas.height,a=new Uint8Array(w*h*4);g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,a);let n=0;for(let i=3;i<a.length;i+=4)if(a[i])n++;let ext=g.getExtension('WEBGL_debug_renderer_info');return {pixels:n,coverage:n/(w*h),error:g.getError(),triangles:r.triangles,instances:r.instances.length,renderer:ext?g.getParameter(ext.UNMASKED_RENDERER_WEBGL):null}}''')
   result.update(id=id,expected_instances=2 if s['prop'] else 1);result['pass']=result['pixels']>100 and result['error']==0 and result['instances']==result['expected_instances'];shots.append(result);(Q/'pilot_partial.json').write_text(json.dumps({'shots':shots,'checks':checks,'page_errors':errors},indent=2));page.screenshot(path=str(Q/f'pilot_{i+1:02}_{id}.png'),timeout=8000);print(id,result['pass'],result['pixels'],flush=True)
  except Exception as e:shots.append({'id':id,'pass':False,'error':str(e),'status':page.locator('#status').inner_text()});print(id,'FAIL',str(e)[:200],flush=True);break
 if len(shots)==len(pilot) and all(x['pass'] for x in shots):
  page.locator('#discover').click();assert page.locator('#story').is_visible();checks['inspect_story']={'pass':True};page.locator('#closeStory').click();page.locator('#back').click();page.wait_for_function("window.previsFrame?.id==='w22-13'");checks['back']={'pass':True};page.locator('#reset').click();assert page.locator('#entry').is_visible();assert page.evaluate('previsDebug.permitted')==[];checks['reset']={'pass':True};page.locator('#catalog').click();assert page.locator('#titles button').count()==205;checks['title_catalogue']={'pass':True};page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(Q/'mobile_catalogue.png'));checks['mobile_width']={'pass':page.evaluate('document.documentElement.scrollWidth<=innerWidth')};page.locator('#libraryBack').click();page.locator('#start').click();page.locator('#deny').click();assert page.locator('#entry').is_visible();checks['cancel_permission']={'pass':True}
 b.close()
 report={'mode':'Chromium real WebGL2 via in-memory DOM and HTTP-response bridge; direct loopback browser navigation blocked by administrator policy','server_endpoint_checks':checks,'shots':shots,'page_errors':errors,'pass':len(shots)==len(pilot) and all(x['pass'] for x in shots) and all(v['pass'] for v in checks.values()) and not errors};(Q/'pilot_browser_results.json').write_text(json.dumps(report,indent=2));print(json.dumps({'pass':report['pass'],'shots':len(shots),'errors':errors},indent=2));sys.exit(0 if report['pass'] else 1)
