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
  let webglEvidence=null;
  if(['06','07','08','09','10','11'].includes(screen)){
   let stageReady=false;
   for(let i=0;i<600&&!stageReady;i++){try{stageReady=await ev("document.querySelector('.atlas-stage')?.dataset.ready === 'true'")}catch{}
    if(!stageReady)await new Promise(r=>setTimeout(r,100))}
   if(!stageReady)throw Error('Atlas geometry unavailable '+screen);
   await send('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});
   const e=await ev("document.querySelector('.atlas-stage').stageEvidence()");
   webglEvidence=e;
   if(!e||e.drawCalls<=0||e.triangles<=0||e.visiblePixels<=100||e.glError!==0)throw Error('Atlas WebGL '+JSON.stringify(e));
  }
  if(!await ev('document.documentElement.scrollWidth <= innerWidth'))throw Error('Overflow '+screen);
  const shot=await send('Page.captureScreenshot',{format:'png'}), bytes=Buffer.from(shot.data,'base64');
  const file=screen+'-'+device+'.png';fs.writeFileSync(out+'/'+file,bytes);
  if(!await ev("Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)"))throw Error('Image load '+screen);
  if(screen==='06'&&!await ev("Array.from(document.querySelectorAll('button')).some(b=>b.textContent==='Other realms') && Array.from(document.querySelectorAll('button')).some(b=>b.textContent==='Earth')"))throw Error('Atlas');
  if(screen==='07'&&!await ev("document.querySelector('.atlas-markers button').click(); document.querySelector('output').textContent.includes('Asgard')"))throw Error('Realm');
  if(screen==='08'&&!await ev("document.querySelectorAll('.atlas-markers button').length===2"))throw Error('Regions');
  if(screen==='09'&&!await ev("!!document.querySelector('.atlas-stage canvas')"))throw Error('World');
  if(screen==='10'){
   const before=await ev("JSON.stringify(document.querySelector('.atlas-stage').stageEvidence().pose)");
   if(!await ev("Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='Advance approach').click(); document.querySelector('output').textContent.includes('2 / 4')"))throw Error('Approach');
   const after=await ev("JSON.stringify(document.querySelector('.atlas-stage').stageEvidence().pose)");
   if(before===after)throw Error('Approach camera did not move');
  }
  if(screen==='11'&&!await ev("document.querySelectorAll('.hotspots button').length===3"))throw Error('Hotspots');
  rows.push({screen,device,viewport:[width,height],file,webglEvidence,sha256:crypto.createHash('sha256').update(bytes).digest('hex')});
 }
 fs.writeFileSync(out+'/manifest.json',JSON.stringify({status:'PRIVATE_HELD_COMPOSITIONS',source:'docs/preproduction/SCREEN_CONTRACTS.json',limitations:['Provisional spatial studies and UI','Session-only state','Only held geometry is loaded; no story details','No founder approval'],captures:rows,checks:['overflow','image load','atlas','realm focus','regions','approach','hotspots']},null,2)+'\n');
}finally{ws.close()}
