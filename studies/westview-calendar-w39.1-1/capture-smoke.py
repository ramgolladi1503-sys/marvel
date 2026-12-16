"""Capture loopback WebGL evidence using Chrome DevTools."""
import base64, functools, http.server, json, subprocess, tempfile, threading, time, urllib.request
from pathlib import Path
import websocket
root=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parent
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root))
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
with tempfile.TemporaryDirectory() as profile:
 chrome=subprocess.Popen(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless','--use-angle=swiftshader','--enable-unsafe-swiftshader','--remote-debugging-port=0','--user-data-dir='+profile,'--no-first-run','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  portfile=Path(profile)/'DevToolsActivePort'
  for _ in range(200):
   if portfile.exists():break
   time.sleep(.1)
  port=portfile.read_text().splitlines()[0]
  pages=json.load(urllib.request.urlopen('http://127.0.0.1:'+port+'/json/list'))
  ws=websocket.create_connection(pages[0]['webSocketDebuggerUrl'],suppress_origin=True)
  seq=0
  def send(method,params={}):
   global seq
   seq+=1;ident=seq;ws.send(json.dumps({'id':ident,'method':method,'params':params}))
   while True:
    msg=json.loads(ws.recv())
    if msg.get('id')==ident:
     if 'error' in msg:raise RuntimeError(msg['error'])
     return msg.get('result',{})
  def evaluate(expr):
   return send('Runtime.evaluate',{'expression':expr,'returnByValue':True})['result'].get('value')
  send('Emulation.setDeviceMetricsOverride',{'width':1280,'height':800,'deviceScaleFactor':1,'mobile':False})
  send('Page.navigate',{'url':f'http://127.0.0.1:{server.server_port}/studies/westview-calendar-w39.1-1/view.html'})
  for _ in range(200):
   if evaluate('window.studyReady === true'):break
   time.sleep(.1)
  else:raise RuntimeError('Viewer did not initialize: '+str(evaluate("document.body.innerText")))
  first=evaluate('studyEvidence()')
  evaluate("document.querySelector('#play').click()")
  time.sleep(1)
  second=evaluate('studyEvidence()')
  evaluate("document.querySelector('#reset').click()")
  image=send('Page.captureScreenshot',{'format':'png'})['data']
  (out/'webgl-screenshot.png').write_bytes(base64.b64decode(image))
  result={'initial':first,'duringPlayback':second,'cameraMoved':first['eye']!=second['eye'],'browser':send('Browser.getVersion')['product']}
  assert first['drawCalls']>0 and first['visiblePixels']>100 and first['glError']==0 and result['cameraMoved'],result
  (out/'webgl-evidence.json').write_text(json.dumps(result,indent=2))
  print(json.dumps(result))
 finally:
  chrome.terminate();chrome.wait(timeout=10);server.shutdown()
