// Verify the private checkpoint viewer against a running local HTTP server.
const base = process.env.LOREVERSE_REVIEW_URL || 'http://127.0.0.1:8765';
if (!/^http:\/\/(127\.0\.0\.1|localhost)(:\d+)?$/.test(base)) throw Error('Local URL required');
const port = process.env.CHROME_DEBUG_PORT;
if (!/^\d+$/.test(port || '')) throw Error('Run check_checkpoint_browser.py to launch Chrome');
const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
let socket;
try {
  const targets = await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();
  socket = new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
  await new Promise((resolve,reject)=>{socket.onopen=resolve;socket.onerror=reject;});
  let id=0; const pending=new Map();
  socket.onmessage = e=>{const m=JSON.parse(e.data);if(pending.has(m.id)){
    const {resolve,reject,timer}=pending.get(m.id);clearTimeout(timer);pending.delete(m.id);
    if(m.error)reject(Error(m.error.message));else resolve(m.result);
  }};
  const send=(method,params={})=>new Promise((resolve,reject)=>{
    const key=++id,timer=setTimeout(()=>{pending.delete(key);reject(Error('Browser command timeout'));},10000);
    pending.set(key,{resolve,reject,timer});socket.send(JSON.stringify({id:key,method,params}));
  });
  const evaluate=async expression=>{
    const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
    if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value;
  };
  await send('Page.enable'); await send('Page.navigate',{url:base+'/cinematic/checkpoint-review.html'});
  let ready=false;
  for(let i=0;i<100&&!ready;i++){
    try{ready=await evaluate("!!document.querySelector('#still') && !document.querySelector('#play').disabled && document.querySelector('#still').naturalWidth > 0");}catch{}
    if(!ready)await delay(100);
  }
  if(!ready)throw Error('Viewer did not load a verified image');
  const first=await evaluate("document.querySelector('#status').textContent");
  const reveal=await evaluate("document.querySelector('#reveal').click(); !document.querySelector('#beat').hidden");
  const motion=await evaluate("document.querySelector('#play').click(); document.querySelector('#still').getAnimations().length");
  await evaluate("document.querySelector('#stop').click(); document.querySelector('#next').click()");
  let next=false;
  for(let i=0;i<100&&!next;i++){next=await evaluate("!document.querySelector('#play').disabled && document.querySelector('#status').textContent !== "+JSON.stringify(first));if(!next)await delay(100);}
  if(!reveal||!motion||!next)throw Error('Interaction check failed');
  const slate=await evaluate("document.querySelector('#mode').value='slates'; document.querySelector('#mode').dispatchEvent(new Event('change')); !document.querySelector('#slate').hidden && document.querySelector('#still').hidden");
  const slateReveal=await evaluate("document.querySelector('#reveal').click(); !document.querySelector('#beat').hidden");
  if(!slate||!slateReveal)throw Error('Neutral slate check failed');
  console.log(JSON.stringify({first,reveal,motionAnimations:motion,nextSceneLoaded:next,slate,slateReveal}));
} finally {
  socket?.close();
}
