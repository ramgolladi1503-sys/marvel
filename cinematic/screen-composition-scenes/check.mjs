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
const out='docs/preproduction/screen-composition-scenes', rows=[];
try{
 await send('Page.enable');await send('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});
 for(const screen of ['16','17','18','28','29','32'])for(const [device,width,height] of [['desktop',1440,900],['mobile',390,844]]){
  if(screen==='16')await ev("try{sessionStorage.removeItem('loreverse-study-titles')}catch{}");
  await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:base+'/cinematic/screen-composition-scenes/?screen='+screen});
  let ready=false;
  for(let i=0;i<100&&!ready;i++){try{ready=await ev("document.querySelector('#kicker')?.textContent === 'SCREEN "+screen+"'")}catch{} if(!ready)await new Promise(r=>setTimeout(r,100))}
  if(!ready)throw Error('Screen unavailable '+screen);
  let evidence=null;
  if(screen==='16'){
   let gate=false;for(let i=0;i<100&&!gate;i++){try{gate=await ev("!!document.querySelector('.preview-gate button')")}catch{}if(!gate)await new Promise(r=>setTimeout(r,100))}
   if(!gate||await ev("!!document.querySelector('.preview-frame')"))throw Error('Scene permission gate');
   await ev("document.querySelector('.preview-gate button').click()");
   let loaded=false;for(let i=0;i<300&&!loaded;i++){try{loaded=await ev("!Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='Play / pause')?.disabled")}catch{}if(!loaded)await new Promise(r=>setTimeout(r,100))}
   if(!loaded)throw Error('Scene geometry unavailable');
   evidence=await ev("document.querySelector('.preview-frame').contentWindow.studyEvidence()");
   if(evidence.glError!==0||evidence.drawCalls<=0||evidence.visiblePixels<=100)throw Error('Scene WebGL');
  }
  if(!await ev('document.documentElement.scrollWidth <= innerWidth'))throw Error('Overflow '+screen);
  const shot=await send('Page.captureScreenshot',{format:'png'}), bytes=Buffer.from(shot.data,'base64');
  const file=screen+'-'+device+'.png';fs.writeFileSync(out+'/'+file,bytes);
  if(screen==='16'&&!await ev("Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='Play / pause').click(); Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='Play / pause').click(); document.querySelector('.preview-frame').contentWindow.studyEvidence().glError===0"))throw Error('Playback');
  if(screen==='17'&&!await ev("document.querySelector('.slate').textContent.includes('UNAVAILABLE')"))throw Error('Object');
  if(screen==='18'&&!await ev("document.querySelector('.preview-status').textContent.includes('State comparison unavailable') && Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='State B').disabled"))throw Error('State hold');
  if(screen==='28'&&!await ev("document.querySelector('.panel').textContent.includes('w39.1-1')"))throw Error('Evidence');
  if(screen==='29'&&!await ev("document.querySelector('.panel').textContent.includes('No completed chapter')"))throw Error('Chapter');
  if(screen==='32'&&!await ev("document.querySelector('.slate').textContent.includes('UNBUILT')"))throw Error('Slate');
  rows.push({screen,device,viewport:[width,height],file,evidence,sha256:crypto.createHash('sha256').update(bytes).digest('hex')});
 }
 fs.writeFileSync(out+'/manifest.json',JSON.stringify({status:'PRIVATE_HELD_COMPOSITIONS',source:'docs/preproduction/SCREEN_CONTRACTS.json',limitations:['Provisional geometry on screen 16','Session-only state','Other screens require visual review','No founder approval'],captures:rows,checks:['overflow','playback controls','object unavailable','state toggle','evidence','chapter empty state','unbuilt slate']},null,2)+'\n');
}finally{ws.close()}
