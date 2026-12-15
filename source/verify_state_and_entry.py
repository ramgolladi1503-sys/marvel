from pathlib import Path
from playwright.sync_api import sync_playwright
import json,base64,urllib.request,urllib.error,os
R=Path(__file__).resolve().parents[1];Q=R/'qa';BASE='http://127.0.0.1:8766';out={};errors=[]
def fixture(source,path):
 try:
  with urllib.request.urlopen(BASE+path,timeout=20) as r:status,body,typ=r.status,r.read(),r.headers.get_content_type()
 except urllib.error.HTTPError as e:status,body,typ=e.code,e.read(),e.headers.get_content_type()
 return {'status':status,'body':base64.b64encode(body).decode(),'type':typ}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=False,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':960,'height':640});pg.on('pageerror',lambda e:errors.append(str(e)));pg.expose_binding('fixtureFetch',fixture)
 html=(R/'index.html').read_text().replace('<link rel="stylesheet" href="style.css">','<style>'+(R/'style.css').read_text()+'</style>').replace('<script src="renderer.js"></script>','<script>'+(R/'renderer.js').read_text()+'</script>').replace('<script src="app.js"></script>', '''<script>window.fetch=async path=>{const r=await window.fixtureFetch(path);return new Response(Uint8Array.from(atob(r.body),c=>c.charCodeAt(0)),{status:r.status,headers:{'Content-Type':r.type}})};</script><script>'''+(R/'app.js').read_text()+'</script>');pg.set_content(html);pg.wait_for_function('window.previsDebug');pg.wait_for_function("document.getElementById('universeStatus').textContent.startsWith('Neutral 3D star field')",timeout=20000);out['neutral_entry']={'pass':True,'text':pg.locator('#universeStatus').inner_text()};pg.screenshot(path=str(Q/'entry_live_webgl.png'),timeout=15000);pg.locator('#reduce').check()
 for i in [7,11]:
  pg.evaluate('(i)=>previsDebug.pilotAt(i)',i);pg.locator('#allow').click();id='w6-8' if i==7 else 'w22-12';pg.wait_for_function('(id)=>window.previsFrame?.id===id',arg=id,timeout=20000);assert pg.locator('#compare').is_visible();after=pg.evaluate('previsDebug.renderer.instances[0].asset.id');pos=pg.evaluate('previsDebug.pose');pg.locator('#compare').click();pg.wait_for_function("document.getElementById('compare').textContent==='Return to after'",timeout=20000);before=pg.evaluate('previsDebug.renderer.instances[0].asset.id');assert before!=after;assert pg.evaluate('previsDebug.pose')==pos;pg.screenshot(path=str(Q/f'compare_{id}_before.png'),timeout=15000);pg.locator('#compare').click();pg.wait_for_function("document.getElementById('compare').textContent==='Compare before'");assert pg.evaluate('previsDebug.renderer.instances[0].asset.id')==after;out[id]={'pass':True,'before':before,'after':after,'same_pose':True};print(id,out[id],flush=True)
 b.close()
out['page_errors']=errors;out['pass']=not errors and all(out[k]['pass'] for k in ['neutral_entry','w6-8','w22-12']);(Q/'state_entry_results.json').write_text(json.dumps(out,indent=2));print(out,flush=True)
