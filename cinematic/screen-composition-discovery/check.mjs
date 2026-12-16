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
const out='docs/preproduction/screen-composition-discovery', rows=[];
try{
 await send('Page.enable');
 for(const screen of ['19','20','21','25','26','27'])for(const [device,width,height] of [['desktop',1440,900],['mobile',390,844]]){
  await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:base+'/cinematic/screen-composition-discovery/?screen='+screen});
  let ready=false;
  for(let i=0;i<100&&!ready;i++){try{ready=await ev("document.querySelector('#kicker')?.textContent === 'SCREEN "+screen+"'")}catch{} if(!ready)await new Promise(r=>setTimeout(r,100))}
  if(!ready)throw Error('Screen unavailable '+screen);
  if(!await ev('document.documentElement.scrollWidth <= innerWidth'))throw Error('Overflow '+screen);
  const shot=await send('Page.captureScreenshot',{format:'png'}), bytes=Buffer.from(shot.data,'base64');
  const file=screen+'-'+device+'.png';fs.writeFileSync(out+'/'+file,bytes);
  if(screen==='19'){
   if(!await ev("document.querySelector('.rail').children.length > 0"))throw Error('Sequence');
   await ev("sessionStorage.removeItem('loreverse-study-permitted'); Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='Next scene').click()");
   let gate=false;for(let i=0;i<100&&!gate;i++){try{gate=await ev("location.pathname.includes('screen-composition-routes') && document.querySelector('#kicker')?.textContent==='SCREEN 14'")}catch{}if(!gate)await new Promise(r=>setTimeout(r,100))}if(!gate)throw Error('Next scene consent gate');
  }
  if(screen==='20'&&!await ev("document.querySelector('.panel').textContent.includes('No verified connection')"))throw Error('Connections');
  if(screen==='21'&&!await ev("document.querySelector('.panel').textContent.includes('separate from the ordered recap')"))throw Error('Observations');
  if(screen==='25'&&!await ev("document.querySelectorAll('.continuity').length===2"))throw Error('Rails');
  if(screen==='26'&&!await ev("Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='People').click(); document.querySelector('.rows').textContent.includes('No reviewed labels')"))throw Error('Search category');
  if(screen==='27'){
   await ev("Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='Start route').click()");
   let ok=false;for(let i=0;i<100&&!ok;i++){try{ok=await ev("location.pathname.includes('screen-composition-routes') && document.querySelector('#kicker')?.textContent==='SCREEN 13'")}catch{}if(!ok)await new Promise(r=>setTimeout(r,100))}if(!ok)throw Error('Route preview destination');
  }
  rows.push({screen,device,viewport:[width,height],file,sha256:crypto.createHash('sha256').update(bytes).digest('hex')});
 }
 fs.writeFileSync(out+'/manifest.json',JSON.stringify({status:'PRIVATE_HELD_COMPOSITIONS',source:'docs/preproduction/SCREEN_CONTRACTS.json',limitations:['UI studies only','Session-only state','No live scene requests','No founder approval'],captures:rows,checks:['overflow','sequence','connections','observations','continuity rails','search categories','route start']},null,2)+'\n');
}finally{ws.close()}
