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
const out='docs/preproduction/screen-composition-types', rows=[];
try{
 await send('Page.enable');
 for(const screen of ['04','12','30','31'])for(const [device,width,height] of [['desktop',1440,900],['mobile',390,844]]){
  await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:base+'/cinematic/screen-composition-types/?screen='+screen});
  let ready=false;
  for(let i=0;i<100&&!ready;i++){try{ready=await ev("document.querySelector('#kicker')?.textContent === 'SCREEN "+screen+"'")}catch{} if(!ready)await new Promise(r=>setTimeout(r,100))}
  if(!ready)throw Error('Screen unavailable '+screen);
  if(!await ev('document.documentElement.scrollWidth <= innerWidth'))throw Error('Overflow '+screen);
  const shot=await send('Page.captureScreenshot',{format:'png'}), bytes=Buffer.from(shot.data,'base64');
  const file=screen+'-'+device+'.png';fs.writeFileSync(out+'/'+file,bytes);
  if(screen==='04'){
   if(!await ev("document.querySelector('.row input').click(); document.querySelector('output').textContent.startsWith('1 ')"))throw Error('Consent');
   await ev("Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='Apply').click()");
   let ok=false;for(let i=0;i<100&&!ok;i++){try{ok=await ev("location.pathname.includes('screen-composition-atlas') && document.querySelector('#kicker')?.textContent==='SCREEN 06' && JSON.parse(sessionStorage.getItem('loreverse-study-titles')).allowed.length===1")}catch{}if(!ok)await new Promise(r=>setTimeout(r,100))}if(!ok)throw Error('Permission destination');
   await ev("sessionStorage.removeItem('loreverse-study-titles')");
  }
  if(screen==='12'){
   if(!await ev("document.querySelector('select[aria-label=Format]').value='Episode'; document.querySelector('select[aria-label=Format]').dispatchEvent(new Event('change')); document.querySelectorAll('.row').length>0 && document.querySelectorAll('.row').length<205"))throw Error('Format filter');
   if(!await ev("document.querySelector('select[aria-label=Permission]').value='Allowed'; document.querySelector('select[aria-label=Permission]').dispatchEvent(new Event('change')); document.querySelector('.rows').textContent.includes('No matching titles')"))throw Error('Permission filter');
   await ev("document.querySelector('select[aria-label=Format]').value='All formats'; document.querySelector('select[aria-label=Permission]').value='All permissions'; document.querySelector('select[aria-label=Permission]').dispatchEvent(new Event('change'))");
  }
  if(screen==='12'&&!await ev("document.querySelector('input[type=search]').value='Iron Man'; document.querySelector('input[type=search]').dispatchEvent(new Event('input')); document.querySelectorAll('.row').length > 0 && document.querySelectorAll('.row').length < 205"))throw Error('Filter');
  if(screen==='30'&&!await ev("document.querySelector('#panel').textContent.includes('No saved visits')"))throw Error('Journal');
  if(screen==='31'){
   await ev("Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='Low detail').click()");
   let ok=false;for(let i=0;i<100&&!ok;i++){try{ok=await ev("location.pathname.includes('screen-composition-routes') && document.querySelector('#kicker')?.textContent==='SCREEN 34'")}catch{}if(!ok)await new Promise(r=>setTimeout(r,100))}if(!ok)throw Error('Low detail destination');
  }
  rows.push({screen,device,viewport:[width,height],file,sha256:crypto.createHash('sha256').update(bytes).digest('hex')});
 }
 fs.writeFileSync(out+'/manifest.json',JSON.stringify({status:'PRIVATE_HELD_COMPOSITIONS',source:'docs/preproduction/SCREEN_CONTRACTS.json',limitations:['UI studies only','No live scene requests','No founder approval'],captures:rows,checks:['overflow','consent','filter','empty journal','cancel']},null,2)+'\n');
}finally{ws.close()}
