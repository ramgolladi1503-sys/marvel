import fs from 'node:fs';
import crypto from 'node:crypto';
const port=process.env.CHROME_DEBUG_PORT, base=process.env.PILOT_URL;
if(!/^http:\/\/127\.0\.0\.1:\d+$/.test(base))throw Error('Local URL required');
const targets=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();
const ws=new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
let id=0;const pending=new Map();
ws.onmessage=e=>{const m=JSON.parse(e.data);if(pending.has(m.id)){const [r,j]=pending.get(m.id);pending.delete(m.id);m.error?j(Error(m.error.message)):r(m.result)}};
const send=(method,params={})=>new Promise((r,j)=>{const n=++id;pending.set(n,[r,j]);ws.send(JSON.stringify({id:n,method,params}))});
const ev=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value};
const out='docs/preproduction/screen-composition-pilot', rows=[];
try{
 await send('Page.enable');
 for(const [device,width,height] of [['desktop',1440,900],['mobile',390,844]]){
  await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:base+'/cinematic/screen-composition-pilot/'});
  let ready=false;
  for(let i=0;i<100&&!ready;i++){try{ready=await ev("!!document.querySelector('#study') && document.querySelector('#study').naturalWidth > 0")}catch{} if(!ready)await new Promise(r=>setTimeout(r,100))}
  if(!ready)throw Error('Image not loaded');
  if(!await ev('document.documentElement.scrollWidth <= innerWidth'))throw Error('Overflow');
  const shot=await send('Page.captureScreenshot',{format:'png'});
  const bytes=Buffer.from(shot.data,'base64');fs.writeFileSync(out+'/'+device+'.png',bytes);
  for(const [action,cls] of [['play','play'],['inspect','inspect']]){
   if(!await ev("document.querySelector('[data-action="+action+"]').click(); document.querySelector('.frame').classList.contains('"+cls+"')"))throw Error(action);
  }
  if(!await ev("document.querySelector('[data-action=geometry]').click(); document.querySelector('output').textContent.includes('genuine scene model required')"))throw Error('geometry');
  rows.push({device,viewport:[width,height],file:device+'.png',sha256:crypto.createHash('sha256').update(bytes).digest('hex')});
 }
 const image=fs.readFileSync('docs/preproduction/cinematic-art/series/diorama/w39.1-1.png');
 fs.writeFileSync(out+'/manifest.json',JSON.stringify({screen:'15',event:'w39.1-1',imageSha256:crypto.createHash('sha256').update(image).digest('hex'),source:'docs/preproduction/SCREEN_STUDIES.json',status:'PRIVATE_HELD_COMPOSITION',limitations:['2D crop only','No genuine scene geometry','Founder approval pending'],captures:rows,checks:['image loaded','no horizontal overflow','play','inspect','unavailable geometry']},null,2)+'\n');
}finally{ws.close()}
