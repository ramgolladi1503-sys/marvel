// Capture three actual WebGL camera positions per provisional spatial study.
import {readFile, writeFile, mkdir} from 'node:fs/promises';
import {createHash} from 'node:crypto';
const root=new URL('../../',import.meta.url);
const base=process.env.REVIEW_URL,port=process.env.CHROME_DEBUG_PORT;
if(!/^http:\/\/127\.0\.0\.1:\d+$/.test(base||'')||!/^\d+$/.test(port||''))throw Error('Local Chrome required');
const read=p=>readFile(new URL(p,root));
const hash=b=>createHash('sha256').update(b).digest('hex');
const write=(p,b)=>writeFile(new URL(p,root),b);
const contracts=JSON.parse(await read('studies/wakanda-w18-1-r4/camera.json'));
const studies=['wakanda-w18-1-r4'];
const out='studies/wakanda-w18-1-r4/captures/';
const delay=ms=>new Promise(r=>setTimeout(r,ms));let socket;
try{
 const targets=await(await fetch('http://127.0.0.1:'+port+'/json/list')).json();
 socket=new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
 await new Promise((r,j)=>{socket.onopen=r;socket.onerror=j;});
 let id=0;const pending=new Map();
 socket.onmessage=e=>{const m=JSON.parse(e.data);if(!pending.has(m.id))return;
  const p=pending.get(m.id);pending.delete(m.id);clearTimeout(p.timer);
  if(m.error)p.reject(Error(m.error.message));else p.resolve(m.result);};
 const send=(method,params={})=>new Promise((resolve,reject)=>{
  const key=++id,timer=setTimeout(()=>{pending.delete(key);reject(Error('CDP timeout'));},20000);
  pending.set(key,{resolve,reject,timer});socket.send(JSON.stringify({id:key,method,params}));});
 const evaluate=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
  if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value;};
 const wait=async expression=>{for(let i=0;i<250;i++){try{if(await evaluate(expression))return;}catch{}await delay(100);}throw Error('Timeout: '+expression+' '+await evaluate('document.body.innerText'));};
 await send('Page.enable');
 await send('Emulation.setDeviceMetricsOverride',{width:1440,height:900,deviceScaleFactor:1,mobile:false});
 await send('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});
 const browser=(await send('Browser.getVersion')).product;
 const results=[];
 await mkdir(new URL(out,root),{recursive:true});
 for(const study of studies){
  const rail=contracts,dir=out+study+'/';
  if(!rail||rail.keys.length<3)throw Error('Missing rail '+study);
  await mkdir(new URL(dir,root),{recursive:true});
  await send('Page.navigate',{url:base+'/studies/'+study+'/view.html'});
  await wait('location.pathname.includes('+JSON.stringify('/studies/'+study+'/')+') && window.studyReady && typeof studySeek === "function"');
  await evaluate('studySeek(0)');
  const initial=await evaluate('studyEvidence()');
  await send('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'no-preference'}]});
  await evaluate('document.querySelector("#play").click()');
  await delay(700);
  const duringPlayback=await evaluate('studyEvidence()');
  await evaluate('document.querySelector("#play").click()');
  if(JSON.stringify(initial.eye)===JSON.stringify(duringPlayback.eye))throw Error('Playback did not move');
  await send('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});
  await write('studies/'+study+'/webgl-evidence.json',JSON.stringify({initial,duringPlayback,cameraMoved:true,browser},null,2)+'\n');
  const frames=[];
  for(let slot=0;slot<3;slot++){
   const time=rail.keys[slot].time;
   const pose=await evaluate('studySeek('+time+')');
   const evidence=await evaluate('studyEvidence()');
   if(evidence.glError!==0||evidence.drawCalls<=0||evidence.triangles<=0||evidence.visiblePixels<=100)
    throw Error('Invalid draw evidence '+study);
   const shot=await send('Page.captureScreenshot',{format:'png',fromSurface:true,captureBeyondViewport:false});
   const bytes=Buffer.from(shot.data,'base64'),file='0'+(slot+1)+'.png';
   await write(dir+file,bytes);
   if(slot===0)await write('studies/'+study+'/webgl-screenshot.png',bytes);
   frames.push({slot:slot+1,phase:['establish','approach','detail hold'][slot],time,pose,evidence,file,sha256:hash(bytes)});
  }
  if(new Set(frames.map(f=>JSON.stringify(f.pose))).size!==3)throw Error('Repeated camera pose');
  const record={study,eventId:rail.eventId,status:'CAPTURED_REVIEW_REQUIRED',approval:'NONE',browser,
   viewport:[1440,900],dpr:1,motion:'reduced',backend:'Chrome WebGL2 SwiftShader requested',
   sourceSha256:hash(await read('studies/'+study+'/source.json')),
   glbSha256:hash(await read('studies/'+study+'/webgl.glb')),
   viewerSha256:hash(await read('studies/'+study+'/view.js')),
   cameraContractSha256:hash(await read('studies/wakanda-w18-1-r4/camera.json')),frames};
  const manifest=JSON.stringify(record,null,2)+'\n';await write(dir+'manifest.json',manifest);
  results.push({study,eventId:rail.eventId,manifest:dir+'manifest.json',sha256:hash(manifest)});
 }
 await write(out+'index.json',JSON.stringify({status:'HOLD',approved:0,studies:results},null,2)+'\n');
 console.log(JSON.stringify({status:'PASS',studies:results.length,frames:results.length*3,browser:browser}));
}finally{socket?.close();}
