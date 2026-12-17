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
const out='docs/preproduction/screen-composition-entry', rows=[];
try{
 await send('Page.enable');
 for(const screen of ['01','02','22','23','24','33','35'])for(const [device,width,height] of [['desktop',1440,900],['mobile',390,844]]){
  await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:base+'/cinematic/screen-composition-entry/?screen='+screen});
  let ready=false;
  for(let i=0;i<100&&!ready;i++){try{ready=await ev("document.querySelector('#kicker')?.textContent === 'SCREEN "+screen+"'")}catch{} if(!ready)await new Promise(r=>setTimeout(r,100))}
  if(!ready)throw Error('Screen unavailable '+screen);
  if(screen==='35'){
   try{await ev("sessionStorage.removeItem('loreverse-study-titles')")}catch{}
   await send('Page.reload');
   let gate=false;for(let i=0;i<100&&!gate;i++){try{gate=await ev("!!document.querySelector('.preview-gate button')")}catch{}if(!gate)await new Promise(r=>setTimeout(r,100))}
   if(!gate)throw Error('Mobile view permission');
   await ev("document.querySelector('.preview-gate button').click()");
   let loaded=false;for(let i=0;i<300&&!loaded;i++){try{loaded=await ev("!!document.querySelector('.preview-frame')?.contentWindow?.studyReady")}catch{}if(!loaded)await new Promise(r=>setTimeout(r,100))}
   if(!loaded)throw Error('Mobile geometry');
  }
  if(screen==='01'||screen==='02'){await send('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});await new Promise(r=>setTimeout(r,250));}
  if(!await ev('document.documentElement.scrollWidth <= innerWidth'))throw Error('Overflow '+screen);
  const shot=await send('Page.captureScreenshot',{format:'png'}), bytes=Buffer.from(shot.data,'base64');
  const file=screen+'-'+device+'.png';fs.writeFileSync(out+'/'+file,bytes);
  if(screen==='01'||screen==='02'){
   let evidence=await ev("document.querySelector('.opening-stage canvas').stageEvidence?.()");
   if(!evidence||evidence.drawCalls<2||evidence.litPixels<20||evidence.glError!==0)throw Error('WebGL evidence '+screen+': '+JSON.stringify(evidence));
  }
  if(screen==='01'&&!await ev("!!document.querySelector('.opening-stage canvas').getContext('webgl2')"))throw Error('Intro');
  if(screen==='02'&&!await ev("document.querySelector('.wordmark').textContent==='LOREVERSE'"))throw Error('Title');
  if(screen==='22'&&!await ev("document.querySelector('input').value='Tony Stark'; document.querySelector('input').dispatchEvent(new Event('input')); document.querySelectorAll('.row').length===1"))throw Error('Character filter');
  if(screen==='23'&&!await ev("document.querySelectorAll('.entity-rail').length===2"))throw Error('Character strands');
  if(screen==='24'&&!await ev("document.querySelector('select').options.length===2"))throw Error('Artifacts');
  if(screen==='33'&&!await ev("document.querySelector('.slate').textContent.includes('UNAVAILABLE')"))throw Error('Restore');
  if(screen==='35'&&!await ev("Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='Hide controls').click(); document.querySelector('.mobile-actions').hidden"))throw Error('Sheet');
  rows.push({screen,device,viewport:[width,height],file,sha256:crypto.createHash('sha256').update(bytes).digest('hex')});
 }
 fs.writeFileSync(out+'/manifest.json',JSON.stringify({status:'PRIVATE_HELD_COMPOSITIONS',source:'docs/preproduction/SCREEN_CONTRACTS.json',limitations:['UI studies only','Session-only state','No live scene requests','No founder approval'],captures:rows,checks:['overflow','playback controls','object unavailable','state toggle','evidence','chapter empty state','unbuilt slate']},null,2)+'\n');
}finally{ws.close()}
