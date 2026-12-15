#!/usr/bin/env python3
"""Private local prototype only; title gating is UI/data minimization, not authentication."""
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse,unquote,parse_qs
import json,sys,webbrowser,mimetypes
R=Path(__file__).resolve().parent;D=R/'data'; read=lambda n:json.loads((D/n).read_text())
r=read('r6_shooting_registry.json');m=read('R7_asset_manifest.json');pilot=read('R11_pilot_shots.json');pairs=read('R10_state_pairs.json');assets={a['id']:a for a in m['assets']};units={x['id']:x for x in r['chapters']};scenes=r['scenes']; index=[{k:u[k] for k in ['id','title','date']} for u in r['chapters']]
class Handler(BaseHTTPRequestHandler):
 def send(self,status,data,kind):
  self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(data)
 def j(self,x,status=200):self.send(status,json.dumps(x,ensure_ascii=False).encode(),'application/json; charset=utf-8')
 def do_GET(self):
  p=urlparse(self.path);path=unquote(p.path);qs=parse_qs(p.query);allowed=set(qs.get('allow',[''])[0].split(','))
  if path=='/api/index':return self.j({'neutral_stage':{k:assets['universe_stage'][k] for k in ['id','file','bounds','triangle_count']},'titles':index,'pilot':[{'id':s['id'],'title_gate':s['title_gate']} for s in pilot['shots']],'count':len(scenes)})
  if path=='/api/title':
   id=qs.get('id',[''])[0]
   if id not in units:return self.j({'error':'unknown title'},404)
   if id not in allowed:return self.j({'error':'title permission required'},403)
   u=units[id];return self.j({'chapter':u,'scenes':[{'id':s,'unit':id,'kind':scenes[s]['kind'],'source_detail':scenes[s]['source_detail']} for s in u['story']+u['observations']]})
  if path=='/api/scene' or path=='/api/pilot':
   id=qs.get('id',[''])[0];p0=next((s for s in pilot['shots'] if s['id']==id),None) if path.endswith('pilot') else None
   s=scenes.get(id) if path.endswith('scene') else scenes.get(p0['event_id']) if p0 and p0['event_id'] else None
   if not s and not p0:return self.j({'error':'unknown scene'},404)
   gate=p0['title_gate'] if p0 else s['unit']
   if gate not in allowed:return self.j({'error':'title permission required'},403)
   ids=set([p0['asset']] if p0 else [s['primary_asset']]);
   if p0 and p0['prop']:ids.add(p0['prop']['id'])
   pair=pairs.get(p0['event_id'] if p0 else id)
   if pair and pair['before'] and pair['after']:ids.update([pair['before'],pair['after']])
   # Redact locked cross-title descriptions, including relationship reasons.
   if s:
    s=dict(s);s['source_links']=[l if l['target_unit'] in allowed else {'target':l['target'],'target_unit':l['target_unit'],'locked':True} for l in s['source_links']]
   return self.j({'shot':p0,'scene':s,'state_pair':pair,'assets':{id:assets[id] for id in ids if id in assets}})
  if path.startswith('/models/'):
   filename=path.split('/')[-1];id=filename.removesuffix('.glb');a=assets.get(id)
   if not a or filename!=id+'.glb':return self.j({'error':'not found'},404)
   # Private local file route; permit only models associated with a selected title or pilot shot.
   gate={scenes[e]['unit'] for e in a.get('production_events',[]) if e in scenes}|{s['title_gate'] for s in pilot['shots'] if s['asset']==id or (s['prop'] and s['prop']['id']==id)}
   if id!='universe_stage' and not gate&allowed:return self.j({'error':'permission required'},403)
   return self.send(200,(R/a['file']).read_bytes(),'model/gltf-binary')
  if path in ['/', '/index.html','/renderer.js','/app.js','/style.css']:
   f=R/('index.html' if path=='/' else path[1:]);return self.send(200,f.read_bytes(),mimetypes.guess_type(f)[0] or 'application/octet-stream')
  return self.j({'error':'not found'},404)
if __name__=='__main__':
 port=int(sys.argv[1]) if len(sys.argv)>1 else 0;s=ThreadingHTTPServer(('127.0.0.1',port),Handler);url=f'http://127.0.0.1:{s.server_port}/';print(url,flush=True)
 if '--no-open' not in sys.argv:webbrowser.open(url)
 s.serve_forever()
