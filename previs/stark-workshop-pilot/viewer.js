'use strict';
(() => {
 window.pilotReady=false;
 const $=id=>document.getElementById(id);
 const canvas=$('canvas'), marker=$('marker');
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 let renderer, asset, contract, origin, current='w1-s2', pose, token=0;
 let revealed=false, inspected=false, saved=null, drag=null, calls=0, ready=false, pickMeshes=[];
 const copy=p=>({eye:p.eye.slice(),target:p.target.slice()});
 const lerp=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
 const relative=p=>M.sub(p,origin);
 const config={
  'w1-s2':{start:{eye:[4.1,2.8,7.6],target:[-.45,1.3,4.12]},
            end:{eye:[1.3,1.9,5.9],target:[-.45,1.32,4.12]}},
  'w1-s3':{start:{eye:[4.5,2.35,6.4],target:[0,1.1,0]},
            end:{eye:[2.5,1.9,4.7],target:[0,1.1,0]}}
 };
 const nativeDraw=WebGL2RenderingContext.prototype.drawElements;
 WebGL2RenderingContext.prototype.drawElements=function(...args){calls++;return nativeDraw.apply(this,args)};
 async function json(url){
  const response=await fetch(url,{cache:'no-store',signal:AbortSignal.timeout(30000)});
  if(!response.ok)throw Error('Study data unavailable');
  return response.json();
 }
 function fail(e){
  ready=false;token++;$('viewer').hidden=true;$('error').hidden=false;
  $('error').textContent='Study unavailable. '+e.message;
 }
 function project(point){
  if(!renderer?.vp)return null;
  const p=M.point(renderer.vp,relative(point));
  if(p[3]<=0)return null;
  const x=p[0]/p[3],y=p[1]/p[3],z=p[2]/p[3];
  if(Math.abs(x)>1||Math.abs(y)>1||z < -1||z>1)return null;
  return [(x+1)*50,(1-y)*50];
 }
 function draw(){
  if(!renderer||!pose)return;
  renderer.draw(relative(pose.eye),relative(pose.target));
  const p=project(current==='w1-s2'?asset.device:asset.nextLocator);
  marker.hidden=!p;
  if(p){marker.style.left=p[0]+'%';marker.style.top=p[1]+'%'}
 }
 function controls(){
  $('inspect').disabled=!(current==='w1-s2'&&revealed);
  $('next').disabled=!(current==='w1-s2'&&inspected);
  $('back').hidden=current!=='w1-s3';
  $('inspect').hidden=current!=='w1-s2';
  $('next').hidden=current!=='w1-s2';
  marker.textContent=current==='w1-s2'?'1':'2';
  marker.setAttribute('aria-label',current==='w1-s2'?'Reveal intervention':'Reveal observation');
  $('status').textContent=current==='w1-s2'
   ?(inspected?'Device inspected. Next observation is available.':revealed?'Intervention revealed. Inspect the device to continue.':'Workshop geometry loaded. Select marker 1 to reveal the observation.')
   :'Companion observation w1-s3 · workshop blocking only. The test action is not modeled.';
 }
 function setPose(p){pose=copy(p);draw()}
 function cutTo(id){
  token++;current=id;$('reveal').hidden=true;
  setPose(config[id].start);controls();
 }
 $('allow').onclick=async()=>{
  $('allow').disabled=true;
  try{
   contract=await json('contract.json');
   asset=await json('asset.json');
   if(!contract.events['w1-s2']||!contract.events['w1-s3']||!Array.isArray(asset.device))throw Error('Invalid study contract');
   const response=await fetch('../../'+asset.file,{signal:AbortSignal.timeout(60000)});
   if(!response.ok)throw Error('Geometry unavailable');
   const bytes=await response.arrayBuffer();
   const sha=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(x=>x.toString(16).padStart(2,'0')).join('');
   if(sha!==asset.sha256)throw Error('Geometry hash mismatch');
   window.loadAssetBytes=async()=>bytes;
   // The source GLB is identity-transformed and uses indexed triangles.
   // Keep its actual vertex data for depth-aware pointer picking.
   const parsed=parseGLB(bytes);
   pickMeshes=parsed.j.meshes.flatMap(m=>m.primitives.map(p=>({
    positions:accessor(parsed.j,parsed.bin,p.attributes.POSITION),
    indices:accessor(parsed.j,parsed.bin,p.indices)
   })));
   origin=asset.bounds[0].map((v,i)=>(v+asset.bounds[1][i])/2);
   const radius=Math.hypot(...asset.bounds[1].map((v,i)=>(v-asset.bounds[0][i])/2));
   $('viewer').hidden=false;
   renderer=new Renderer(canvas);
   const mesh=await renderer.load(asset);
   renderer.set([{asset:{id:'stark_workshop'},mesh,matrix:M.model(origin.map(v=>-v))}],radius);
   renderer.fov=47*Math.PI/180;
   renderer.lampPos=relative([0,3.4,4.1]);renderer.lampPower=4;
   $('consent').hidden=true;ready=true;
   setPose(config[current].start);controls();window.pilotReady=true;
   new ResizeObserver(()=>{if(ready)draw()}).observe(canvas);
  }catch(e){fail(e)}
 };
 $('play').onclick=()=>{
  if(!ready)return;
  const my=++token,from=copy(pose),end=config[current].end;
  if(reduced.matches){setPose(end);return}
  const start=performance.now();
  function frame(now){
   if(my!==token)return;
   const t=Math.min(1,(now-start)/2600),s=t*t*(3-2*t);
   setPose({eye:lerp(from.eye,end.eye,s),target:lerp(from.target,end.target,s)});
   if(t<1)requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
 };
 $('reset').onclick=()=>{token++;setPose(config[current].start)};
 marker.onclick=()=>{
  if(!ready)return;
  if(current==='w1-s2')revealed=true;
  $('reveal').textContent=contract.events[current].source.source_detail+' · Source observation. Staging remains under review.';
  $('reveal').hidden=false;controls();
 };
 $('inspect').onclick=()=>{
  if(!revealed||current!=='w1-s2')return;
  token++;inspected=true;
  const p=config[current].end;setPose(p);
  $('reveal').textContent='Device locator selected for independent visual inspection. The study does not depict the intervention itself.';
  $('reveal').hidden=false;controls();
 };
 $('next').onclick=()=>{
  if(!inspected||current!=='w1-s2')return;
  saved=copy(pose);cutTo('w1-s3');
 };
 $('back').onclick=()=>{
  if(current!=='w1-s3'||!saved)return;
  token++;current='w1-s2';setPose(saved);$('reveal').hidden=true;controls();
 };
 function orbit(dx,dy){
  token++;
  const d=M.sub(pose.eye,pose.target),r=Math.hypot(...d);
  const az=Math.atan2(d[0],d[2])-dx*.008;
  const el=Math.max(-1.35,Math.min(1.35,Math.asin(d[1]/r)+dy*.007));
  setPose({eye:M.add(pose.target,[r*Math.cos(el)*Math.sin(az),r*Math.sin(el),r*Math.cos(el)*Math.cos(az)]),target:pose.target});
 }
 function zoom(delta){
  token++;
  const d=M.sub(pose.eye,pose.target),r=Math.hypot(...d);
  const n=Math.max(1,Math.min(22,r*Math.exp(delta*.001)));
  setPose({eye:M.add(pose.target,M.scale(d,n/r)),target:pose.target});
 }
 function pickAt(clientX,clientY){
  if(!ready||current!=='w1-s2')return null;
  const rect=canvas.getBoundingClientRect(),x=(clientX-rect.left)/rect.width*2-1,y=1-(clientY-rect.top)/rect.height*2;
  const forward=M.norm(M.sub(pose.target,pose.eye)),right=M.norm(M.cross(forward,[0,1,0])),up=M.cross(right,forward);
  const scale=Math.tan(renderer.fov/2);
  const dir=M.norm(M.add(forward,M.add(M.scale(right,x*rect.width/rect.height*scale),M.scale(up,y*scale))));
  // Reject rays that cannot pass near the authored locator before testing triangles.
  const to=M.sub(asset.device,pose.eye),along=M.dot(to,dir);
  if(along<0||Math.hypot(...M.sub(to,M.scale(dir,along)))>.55)return null;
  let nearest=Infinity;
  for(const mesh of pickMeshes){
   const v=mesh.positions,ix=mesh.indices;
   for(let i=0;i<ix.length;i+=3){
    const a=ix[i]*3,b=ix[i+1]*3,c=ix[i+2]*3;
    const e1x=v[b]-v[a],e1y=v[b+1]-v[a+1],e1z=v[b+2]-v[a+2];
    const e2x=v[c]-v[a],e2y=v[c+1]-v[a+1],e2z=v[c+2]-v[a+2];
    const hx=dir[1]*e2z-dir[2]*e2y,hy=dir[2]*e2x-dir[0]*e2z,hz=dir[0]*e2y-dir[1]*e2x;
    const det=e1x*hx+e1y*hy+e1z*hz;if(Math.abs(det)<1e-8)continue;
    const inv=1/det,tx=pose.eye[0]-v[a],ty=pose.eye[1]-v[a+1],tz=pose.eye[2]-v[a+2];
    const u=(tx*hx+ty*hy+tz*hz)*inv;if(u<0||u>1)continue;
    const qx=ty*e1z-tz*e1y,qy=tz*e1x-tx*e1z,qz=tx*e1y-ty*e1x;
    const w=(dir[0]*qx+dir[1]*qy+dir[2]*qz)*inv;if(w<0||u+w>1)continue;
    const t=(e2x*qx+e2y*qy+e2z*qz)*inv;if(t>0&&t<nearest)nearest=t;
   }
  }
  if(!Number.isFinite(nearest))return null;
  const point=M.add(pose.eye,M.scale(dir,nearest)),distance=Math.hypot(...M.sub(point,asset.device));
  return {point,distance,device:distance<=.42};
 }
 window.pilotPickAt=pickAt;
 let down=null;
 canvas.onpointerdown=e=>{if(!ready)return;token++;down=[e.clientX,e.clientY];drag=down.slice();canvas.setPointerCapture(e.pointerId)};
 canvas.onpointermove=e=>{if(!drag)return;orbit(e.clientX-drag[0],e.clientY-drag[1]);drag=[e.clientX,e.clientY]};
 canvas.onpointerup=e=>{
  if(drag&&down&&Math.hypot(e.clientX-down[0],e.clientY-down[1])<5){
   const hit=pickAt(e.clientX,e.clientY);
   if(hit?.device){revealed=true;$('reveal').textContent=contract.events[current].source.source_detail+' · Source observation. Staging remains under review.';$('reveal').hidden=false;controls()}
  }
  drag=null;down=null;
 };
 canvas.onpointercancel=()=>{drag=null;down=null};
 canvas.onwheel=e=>{if(!ready)return;e.preventDefault();zoom(e.deltaY)};
 canvas.onkeydown=e=>{
  if(!ready)return;
  const moves={ArrowLeft:[-15,0],ArrowRight:[15,0],ArrowUp:[0,-15],ArrowDown:[0,15]};
  if(moves[e.key]){e.preventDefault();orbit(...moves[e.key])}
  if(e.key==='+'||e.key==='-'){e.preventDefault();zoom(e.key==='+'?-150:150)}
 };
 canvas.addEventListener('webglcontextlost',()=>fail(Error('WebGL context lost. Reload to retry.')));
 // Evidence is sampled immediately after a real draw, before the buffer is discarded.
 window.pilotEvidence=()=>{
  if(!ready)throw Error('Study not ready');
  calls=0;draw();
  const g=renderer.g,w=canvas.width,h=canvas.height,p=new Uint8Array(w*h*4);
  g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,p);
  let nonclear=0,checksum=0;
  for(let i=0;i<p.length;i+=4){if(p[i+3])nonclear++;checksum=(checksum+p[i]*3+p[i+1]*5+p[i+2]*7+p[i+3])%2147483647}
  const ext=g.getExtension('WEBGL_debug_renderer_info');
  return {event:current,drawCalls:calls,nonclearPixels:nonclear,checksum,glError:g.getError(),
   triangles:renderer.triangles,width:w,height:h,pose:copy(pose),marker:project(current==='w1-s2'?asset.device:asset.nextLocator),
   renderer:ext?g.getParameter(ext.UNMASKED_RENDERER_WEBGL):g.getParameter(g.RENDERER),assetSha256:asset.sha256};
 };
})();
