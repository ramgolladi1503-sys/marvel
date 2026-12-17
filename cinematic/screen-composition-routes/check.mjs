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
const out='docs/preproduction/screen-composition-routes', rows=[];
try{
 await send('Page.enable');
 for(const screen of ['03','05','13','14','34','36'])for(const [device,width,height] of [['desktop',1440,900],['mobile',390,844]]){
  await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:base+'/cinematic/screen-composition-routes/?screen='+screen});
  let ready=false;
  for(let i=0;i<100&&!ready;i++){try{ready=await ev("document.querySelector('#kicker')?.textContent === 'SCREEN "+screen+"'")}catch{} if(!ready)await new Promise(r=>setTimeout(r,100))}
  if(!ready)throw Error('Screen unavailable '+screen);
  let stageEvidence=null;
  if(screen==='03'){
   let ready=false;for(let i=0;i<100&&!ready;i++){try{ready=await ev("!!document.querySelector('.entry-backdrop canvas')?.stageEvidence")}catch{}if(!ready)await new Promise(r=>setTimeout(r,100))}
   if(!ready)throw Error('Entry stage unavailable');
   stageEvidence=await ev("document.querySelector('.entry-backdrop canvas').stageEvidence()");
   if(stageEvidence.drawCalls<2||stageEvidence.litPixels<20||stageEvidence.glError!==0)throw Error('Entry WebGL');
  }
  if(!await ev('document.documentElement.scrollWidth <= innerWidth'))throw Error('Overflow '+screen);
  const shot=await send('Page.captureScreenshot',{format:'png'}), bytes=Buffer.from(shot.data,'base64');
  const file=screen+'-'+device+'.png';fs.writeFileSync(out+'/'+file,bytes);
  if(screen==='03'&&!await ev("document.querySelectorAll('.row').length===4"))throw Error('Entry');
  if(screen==='03'){
   await ev("Array.from(document.querySelectorAll('button.row')).find(b=>b.textContent==='After Endgame').click()");
   let ok=false;for(let i=0;i<100&&!ok;i++){try{ok=await ev("location.pathname.includes('screen-composition-types') && location.search.includes('04')")}catch{}if(!ok)await new Promise(r=>setTimeout(r,100))}
   if(!ok)throw Error('Entry permission route');
  }
  if(screen==='05'&&!await ev("document.querySelector('.panel').textContent.includes('No saved location')"))throw Error('Resume');
  if(screen==='13'&&!await ev("document.querySelector('select').options.length===205"))throw Error('Routes');
  if(screen==='14'){
   if(!await ev("sessionStorage.getItem('loreverse-study-permitted')===null"))throw Error('Premature consent');
   await ev("Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='Allow').click()");
   let ok=false;for(let i=0;i<100&&!ok;i++){try{ok=await ev("location.pathname.includes('screen-composition-discovery') && !!sessionStorage.getItem('loreverse-study-permitted')")}catch{}if(!ok)await new Promise(r=>setTimeout(r,100))}if(!ok)throw Error('Consent destination');
   await ev("sessionStorage.removeItem('loreverse-study-permitted')");
  }
  if(screen==='36'&&!await ev("Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='Reset progress').click(); !!Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='Confirm')"))throw Error('Reset confirmation');
  rows.push({screen,device,viewport:[width,height],file,stageEvidence,sha256:crypto.createHash('sha256').update(bytes).digest('hex')});
 }
 fs.writeFileSync(out+'/manifest.json',JSON.stringify({status:'PRIVATE_HELD_COMPOSITIONS',source:'docs/preproduction/SCREEN_CONTRACTS.json',limitations:['UI studies only','Session-only state','No live scene requests','No founder approval'],captures:rows,checks:['overflow','entry options','resume empty state','route count','consent','reset confirmation']},null,2)+'\n');
}finally{ws.close()}
