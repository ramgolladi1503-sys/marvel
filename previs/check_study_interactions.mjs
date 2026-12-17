import {readFile} from 'node:fs/promises';
const contracts=JSON.parse(await readFile(new URL('../studies/interaction_contracts.json',import.meta.url),'utf8'));
const base=process.env.REVIEW_URL, port=process.env.CHROME_DEBUG_PORT;
if(!/^http:\/\/127\.0\.0\.1:\d+$/.test(base||'')||!/^\d+$/.test(port||''))throw Error('Local Chrome required');
const delay=ms=>new Promise(r=>setTimeout(r,ms));let socket;
try {
 const targets=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();
 socket=new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
 await new Promise((r,j)=>{socket.onopen=r;socket.onerror=j;});
 let id=0;const pending=new Map();
 socket.onmessage=e=>{const m=JSON.parse(e.data);if(!pending.has(m.id))return;
  const p=pending.get(m.id);pending.delete(m.id);clearTimeout(p.timer);
  if(m.error)p.reject(Error(m.error.message));else p.resolve(m.result);};
 const send=(method,params={})=>new Promise((resolve,reject)=>{
  const key=++id,timer=setTimeout(()=>{pending.delete(key);reject(Error('CDP timeout'));},15000);
  pending.set(key,{resolve,reject,timer});socket.send(JSON.stringify({id:key,method,params}));});
 const evaluate=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
  if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value;};
 const wait=async expression=>{for(let i=0;i<200;i++){try{if(await evaluate(expression))return;}catch{}await delay(100);}throw Error('Timeout: '+expression+' state='+JSON.stringify(await evaluate(`({ready:window.studyReady,project:typeof window.studyProject,html:document.body.innerHTML.slice(-1800),status:document.querySelector('#status')?.textContent})`)));};
 await send('Page.enable');
 const results=[];
 for(const [study,{label}] of Object.entries(contracts)){
  await send('Page.navigate',{url:base+'/studies/'+study+'/view.html'});
  await wait("location.pathname.includes("+JSON.stringify('/studies/'+study+'/')+") && window.studyReady && typeof window.studyFocus === 'function' && !!document.querySelector('button[aria-label]')");
  const selector = 'button[aria-label=' + JSON.stringify(label) + ']';
  if (!await evaluate('!!document.querySelector(' + JSON.stringify(selector) + ')')) throw Error('Marker missing: '+selector);
  const before=await evaluate('studyPose()');
  const point=await evaluate('(()=>{const e=document.querySelector('+JSON.stringify(selector)+');const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()');
  if(!await evaluate('document.elementFromPoint('+point.join(',')+').getAttribute("aria-label")==='+JSON.stringify(label)))throw Error('Marker obstructed');
  await send('Input.dispatchMouseEvent',{type:'mousePressed',x:point[0],y:point[1],button:'left',clickCount:1});
  await send('Input.dispatchMouseEvent',{type:'mouseReleased',x:point[0],y:point[1],button:'left',clickCount:1});
  await wait("!document.querySelector('section').hidden");
  const focused=await evaluate('studyPose()');
  if(JSON.stringify(before.target)===JSON.stringify(focused.target))throw Error('Focus did not move');
  await evaluate("document.querySelector('section button').click()");
  const confirmation=await evaluate("!document.querySelector('section section') && [...document.querySelectorAll('section button')].some(b=>b.textContent==='Continue to scene'&&!b.parentElement.hidden)");
  if(confirmation){
   await evaluate("[...document.querySelectorAll('section button')].find(b=>b.textContent==='Cancel').click()");
   await evaluate("[...document.querySelectorAll('section button')].find(b=>b.textContent==='Return to study').click()");
  }else{
   await wait("document.querySelector('section [role=status]').textContent.includes('requires a separate')");
   await evaluate("[...document.querySelectorAll('section button')].find(b=>b.textContent==='Return to study').click()");
  }
  const restored=await evaluate('studyPose()');
  if(JSON.stringify(before)!==JSON.stringify(restored))throw Error('Camera was not restored');
  const evidence=await evaluate('studyEvidence()');
  if(evidence.glError!==0||evidence.drawCalls<=0||evidence.visiblePixels<=100)throw Error('Draw failed');
  results.push({study,focus:true,nextReviewed:true,restored:true,drawCalls:evidence.drawCalls,glError:evidence.glError});
 }
 console.log(JSON.stringify({status:'PASS',results,browser:(await send('Browser.getVersion')).product}));
} finally {socket?.close();}
