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
const out='docs/preproduction/screen-composition-atlas', rows=[];
try{
 await send('Page.enable');
 for(const screen of ['06','07','08','09','10','11'])for(const [device,width,height] of [['desktop',1440,900],['mobile',390,844]]){
  await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:base+'/cinematic/screen-composition-atlas/?screen='+screen});
  let ready=false;
  for(let i=0;i<100&&!ready;i++){try{ready=await ev("document.querySelector('#kicker')?.textContent === 'SCREEN "+screen+"'")}catch{} if(!ready)await new Promise(r=>setTimeout(r,100))}
  if(!ready)throw Error('Screen unavailable '+screen);
  if(!await ev('document.documentElement.scrollWidth <= innerWidth'))throw Error('Overflow '+screen);
  const shot=await send('Page.captureScreenshot',{format:'png'}), bytes=Buffer.from(shot.data,'base64');
  const file=screen+'-'+device+'.png';fs.writeFileSync(out+'/'+file,bytes);
  if(!await ev("Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)"))throw Error('Image load '+screen);
  if(screen==='06'&&!await ev("Array.from(document.querySelectorAll('button')).some(b=>b.textContent==='Other realms') && Array.from(document.querySelectorAll('button')).some(b=>b.textContent==='Earth')"))throw Error('Atlas');
  if(screen==='07'&&!await ev("Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='Asgard').click(); document.querySelector('output').textContent.includes('Asgard')"))throw Error('Realm');
  if(screen==='08'&&!await ev("document.querySelectorAll('.atlas-card').length===2"))throw Error('Regions');
  if(screen==='09'&&!await ev("document.querySelector('img').naturalWidth>0"))throw Error('World');
  if(screen==='10'&&!await ev("Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='Advance approach').click(); document.querySelector('output').textContent.includes('2 / 4')"))throw Error('Approach');
  if(screen==='11'&&!await ev("document.querySelectorAll('.hotspots button').length===3"))throw Error('Hotspots');
  rows.push({screen,device,viewport:[width,height],file,sha256:crypto.createHash('sha256').update(bytes).digest('hex')});
 }
 fs.writeFileSync(out+'/manifest.json',JSON.stringify({status:'PRIVATE_HELD_COMPOSITIONS',source:'docs/preproduction/SCREEN_CONTRACTS.json',limitations:['UI studies only','Session-only state','No live scene requests','No founder approval'],captures:rows,checks:['overflow','image load','atlas','realm focus','regions','approach','hotspots']},null,2)+'\n');
}finally{ws.close()}
