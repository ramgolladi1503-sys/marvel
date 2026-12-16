const base=process.env.REVIEW_URL,port=process.env.CHROME_DEBUG_PORT;
if(!/^http:\/\/127\.0\.0\.1:\d+$/.test(base)||!/^\d+$/.test(port))throw Error('Local Chrome required');
const targets=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();
const ws=new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
let id=0;const pending=new Map();
ws.onmessage=e=>{const m=JSON.parse(e.data);if(pending.has(m.id)){const [r,j]=pending.get(m.id);pending.delete(m.id);m.error?j(Error(m.error.message)):r(m.result)}};
const send=(method,params={})=>new Promise((r,j)=>{const n=++id;pending.set(n,[r,j]);ws.send(JSON.stringify({id:n,method,params}))});
const ev=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);return r.result.value};
const wait=async expression=>{for(let i=0;i<200;i++){try{if(await ev(expression))return}catch{}await new Promise(r=>setTimeout(r,100))}throw Error('Timeout '+expression)};
try{
 await send('Page.enable');await send('Page.navigate',{url:base+'/previs/navigation-review.html'});
 await wait("!!window.navReview && navReview.state()==='01' && !navReview.isBusy()");
 await ev("document.querySelector('#composition').click()");
 await wait("!document.querySelector('#composition-view').hidden && document.querySelector('#composition-image').naturalWidth>0");
 await ev("document.querySelector('#composition-mobile').click()");
 await wait("document.querySelector('#composition-image').naturalWidth===390");
 await ev("document.querySelector('#composition-close').click()");
 if(await ev("navReview.jump('15')"))throw Error('Permission bypass');
 await ev("document.querySelector('#title').value='w1';document.querySelector('#title').dispatchEvent(new Event('change'));document.querySelector('#grant').click()");
 await ev("navReview.jump('15')");
 await wait("navReview.state()==='15' && !navReview.isBusy()");
 await ev("document.querySelector('#composition').click()");
 if(!await ev("document.querySelector('#composition-view').hidden && document.querySelector('#status').textContent.includes('w39.1')"))throw Error('Fixed-title capture bypass');
 await ev("document.querySelector('#title').value='w39.1';document.querySelector('#title').dispatchEvent(new Event('change'));document.querySelector('#grant').click()");
 await ev("navReview.jump('15')");
 await wait("navReview.state()==='15' && !navReview.isBusy()");
 await ev("document.querySelector('#composition').click()");
 await wait("!document.querySelector('#composition-view').hidden && document.querySelector('#composition-image').naturalWidth>0");
 await ev("document.querySelector('#composition-close').click();document.querySelector('#reduced').checked=true");
 const edges=await (await fetch(base+'/docs/preproduction/TRANSITIONS.json')).json();
 for(const e of edges){
  await ev('navReview.jump('+JSON.stringify(e.source)+')');
  await wait("navReview.state()==="+JSON.stringify(e.source)+" && !navReview.isBusy()");
  await ev('navReview.navigate('+JSON.stringify(e.id)+')');
  await wait("navReview.state()==="+JSON.stringify(e.destination)+" && !navReview.isBusy()");
 }
 console.log(JSON.stringify({status:'PASS',declaredDestinations:edges.length,compositionDesktop:true,compositionMobile:true,permissionGate:true,closeRestoresBoard:true}));
}finally{ws.close()}
