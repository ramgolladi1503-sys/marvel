import fs from 'node:fs';
import crypto from 'node:crypto';
const port=process.env.CHROME_DEBUG_PORT,base=process.env.PILOT_URL;
if(!/^http:\/\/127\.0\.0\.1:\d+$/.test(base))throw Error('Local URL required');
const targets=await(await fetch('http://127.0.0.1:'+port+'/json/list')).json();
const ws=new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
let id=0;const pending=new Map();
ws.onmessage=e=>{const m=JSON.parse(e.data);if(pending.has(m.id)){const [r,j]=pending.get(m.id);pending.delete(m.id);m.error?j(Error(m.error.message)):r(m.result)}};
const send=(method,params={})=>new Promise((r,j)=>{const n=++id;pending.set(n,[r,j]);ws.send(JSON.stringify({id:n,method,params}))});
const ev=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value};
async function wait(expr){for(let i=0;i<300;i++){try{if(await ev(expr))return}catch{}await new Promise(r=>setTimeout(r,100))}throw Error('Timeout '+expr)}
const out='docs/preproduction/screen-composition-pilot',rows=[];
try{
 await send('Page.enable');await send('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});
 for(const [device,width,height] of [['desktop',1440,900],['mobile',390,844]]){
  await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:base+'/cinematic/screen-composition-pilot/'});
  await wait("!!document.querySelector('.preview-gate button') || !document.querySelector('#play')?.disabled");
  await ev("sessionStorage.removeItem('loreverse-study-titles')");
  await send('Page.reload');await wait("!!document.querySelector('.preview-gate button')");
  if(!await ev("!document.querySelector('.preview-frame')"))throw Error('Premature geometry');
  await ev("document.querySelector('.preview-gate button').click()");
  await wait("document.querySelector('#play')?.disabled === false");
  const evidence=await ev("document.querySelector('.preview-frame').contentWindow.studyEvidence()");
  if(evidence.glError!==0||evidence.drawCalls<=0||evidence.visiblePixels<=100)throw Error('Invalid WebGL');
  if(!await ev('document.documentElement.scrollWidth <= innerWidth'))throw Error('Overflow');
  const shot=await send('Page.captureScreenshot',{format:'png'}),bytes=Buffer.from(shot.data,'base64');
  fs.writeFileSync(out+'/'+device+'.png',bytes);
  await ev("document.querySelector('#play').click()");
  await wait("location.pathname.includes('screen-composition-scenes') && location.search.includes('16')");
  rows.push({device,viewport:[width,height],file:device+'.png',evidence,sha256:crypto.createHash('sha256').update(bytes).digest('hex')});
 }
 fs.writeFileSync(out+'/manifest.json',JSON.stringify({screen:'15',event:'w39.1-1',status:'PRIVATE_HELD_COMPOSITION',limitations:['Provisional spatial study','Founder approval pending'],captures:rows},null,2)+'\n');
}finally{ws.close()}
