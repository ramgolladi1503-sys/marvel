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
 await send('Page.navigate',{url:base+'/cinematic/composition-review.html'});
 await wait("document.querySelector('#coverage')?.textContent.includes('held studies')");
 await evaluate("document.querySelector('#allow').click()");
 await wait("!document.querySelector('#review').hidden && document.querySelector('#capture').naturalWidth > 0");
 const count=await evaluate("document.querySelector('#screen').options.length");
 await evaluate("document.querySelector('#mobile').click()");
 await wait("document.querySelector('#capture').naturalWidth === 390");
 const mobile=await evaluate("document.querySelector('#mobile').getAttribute('aria-pressed')");
 if(mobile!=='true'||count<1)throw Error('Device selection failed');
 const all=await evaluate(`Array.from(document.querySelector('#screen').options).map(o=>o.value)`);
 for(const screen of all){
  await evaluate(`document.querySelector('#screen').value=${JSON.stringify(screen)};document.querySelector('#screen').dispatchEvent(new Event('change'))`);
  await wait("document.querySelector('#capture').complete && document.querySelector('#capture').naturalWidth === 390");
  const href=await evaluate("document.querySelector('#interactive').href");
  if(!(await fetch(href)).ok)throw Error('Broken study: '+screen);
 }
 const links=await evaluate("({interactive:document.querySelector('#interactive').href,board:document.querySelector('#board').href})");
 const responses=await Promise.all(Object.values(links).map(url=>fetch(url)));
 if(responses.some(r=>!r.ok))throw Error('Broken review link');
 await evaluate("document.querySelector('#desktop').click()");
 await wait("document.querySelector('#capture').naturalWidth === 1440");
 console.log(JSON.stringify({status:'PASS',heldScreens:count,allStudyLinks:all.length,mobile:true,desktop:true,links:true,browser:(await send('Browser.getVersion')).product}));
} finally {socket?.close();}
