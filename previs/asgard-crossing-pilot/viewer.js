'use strict';
(() => {
 const $=id=>document.getElementById(id), stage=$('stage');
 const motion=matchMedia('(prefers-reduced-motion: reduce)');
 const renderers={}, counts=new WeakMap();
 let study,origin,radius,pose,ready=false,revealed=false,state='intact',alpha=0,token=0,drag=null;
 const nativeDraw=WebGL2RenderingContext.prototype.drawElements;
 WebGL2RenderingContext.prototype.drawElements=function(...args){
  counts.set(this,(counts.get(this)||0)+1);return nativeDraw.apply(this,args);
 };
 const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
 const copy=p=>({eye:p.eye.slice(),target:p.target.slice()});
 const relative=p=>M.sub(p,origin);
 const toGltf=p=>[p[0],p[2],-p[1]];
 const rail=()=>study.rail.keys.map(k=>({time:(k.frame-1)/study.rail.fps,eye:toGltf(k.position),target:toGltf(k.target)}));
 async function json(url){
  const r=await fetch(url,{cache:'no-store',signal:AbortSignal.timeout(30000)});
  if(!r.ok)throw Error('Study data unavailable');return r.json();
 }
 function failure(e){
  ready=false;token++;$('viewer').hidden=true;$('error').hidden=false;$('error').textContent='Study unavailable. '+e.message;
 }
 async function load(stateName){
  if(renderers[stateName])return renderers[stateName];
  const a=study.assets[stateName], canvas=$(stateName);
  if(!a||!/^[a-f0-9]{64}$/.test(a.sha256)||!/^spatial\/asgard-crossing\/output\/asgard-(intact|severed)\.glb$/.test(a.file))throw Error('Invalid asset contract');
  const response=await fetch('../../'+a.file,{signal:AbortSignal.timeout(60000)});
  if(!response.ok)throw Error('Geometry unavailable');
  const bytes=await response.arrayBuffer();
  const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(n=>n.toString(16).padStart(2,'0')).join('');
  if(digest!==a.sha256)throw Error('Geometry hash mismatch');
  // The shared renderer resolves bytes at load time. Serialize loads to keep
  // each verified buffer bound to its own asset.
  window.loadAssetBytes=async()=>bytes;
  const r=new Renderer(canvas);
  const mesh=await r.load({id:'asgard-crossing-'+stateName,file:a.file});
  r.set([{asset:{id:stateName},mesh,matrix:M.model(origin.map(v=>-v))}],radius);
  r.fov=47*Math.PI/180;r.fogDensity=.0025;r.fogColor=[.65,.75,.8];
  renderers[stateName]=r;canvas.hidden=false;
  return r;
 }
 function draw(){
  if(!pose)return;
  for(const r of Object.values(renderers))r.draw(relative(pose.eye),relative(pose.target));
  $('severed').style.opacity=String(alpha);
  const r=renderers.intact;
  if(!r?.vp)return;
  const p=M.point(r.vp,relative([0,1.8,-1]));
  const x=p[0]/p[3],y=p[1]/p[3],z=p[2]/p[3];
  const show=p[3]>0&&Math.abs(x)<.94&&Math.abs(y)<.9&&z>=-1&&z<=1;
  $('marker').hidden=!show||revealed;
  if(show){$('marker').style.left=(x+1)*50+'%';$('marker').style.top=(1-y)*50+'%'}
 }
 function setPose(p){pose=copy(p);draw()}
 function controls(){
  $('compare').disabled=!revealed;
  $('compare').textContent=state==='intact'?'Show severed state':'Show intact state';
  $('status').textContent=state==='intact'?'Intact geometry · '+(revealed?'comparison available':'select Reveal to inspect the consequence'):'Severed geometry · camera held during comparison';
 }
 $('allow').onclick=async()=>{
  $('allow').disabled=true;
  try{
   study=await json('study.json');
   if(study.source.id!=='w4-9')throw Error('Unexpected source');
   const all=Object.values(study.assets);
   const bounds=[0,1].map(side=>[0,1,2].map(i=>Math[side?'max':'min'](...all.map(a=>a.bounds[side][i]))));
   origin=bounds[0].map((v,i)=>(v+bounds[1][i])/2);
   radius=Math.hypot(...bounds[1].map((v,i)=>(v-bounds[0][i])/2));
   $('viewer').hidden=false;$('severed').hidden=false;
   await load('intact');
   $('consent').hidden=true;ready=true;
   setPose(rail()[0]);controls();window.asgardReady=true;
   new ResizeObserver(()=>{if(ready)draw()}).observe(stage);
  }catch(e){failure(e)}
 };
 function blend(to){
  const my=++token,from=alpha;
  state=to?'severed':'intact';controls();
  // Both canvases already contain geometry at the same pose. Only composite
  // their pixels during the fade; redrawing static meshes wastes GPU time.
  draw();
  if(motion.matches){alpha=to;$('severed').style.opacity=String(alpha);return}
  const start=performance.now();
  function frame(now){
   if(my!==token)return;
   const t=Math.min(1,(now-start)/800),s=t*t*(3-2*t);
   alpha=from+(to-from)*s;$('severed').style.opacity=String(alpha);
   if(t<1)requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
 }
 $('marker').onclick=async()=>{
  if(!ready||revealed)return;
  $('marker').disabled=true;$('status').textContent='Loading the separate comparison geometry…';
  try{
   await load('severed');revealed=true;
   $('reveal').textContent=study.source.source_detail+' · Source observation. Separate state studies remain subject to review.';
   $('reveal').hidden=false;blend(1);
  }catch(e){$('status').textContent='Comparison unavailable. '+e.message;$('marker').disabled=false}
 };
 $('compare').onclick=()=>{if(ready&&revealed)blend(state==='intact'?1:0)};
 $('reset').onclick=()=>{if(!ready)return;token++;alpha=state==='severed'?1:0;setPose(rail()[0])};
 $('play').onclick=()=>{
  if(!ready)return;
  const keys=rail(),my=++token,start=performance.now();
  alpha=state==='severed'?1:0;
  if(motion.matches){setPose(keys.at(-1));return}
  function frame(now){
   if(my!==token)return;
   const t=Math.min(keys.at(-1).time,(now-start)/1000);
   let i=keys.findIndex(k=>k.time>=t);i=Math.max(1,i<0?keys.length-1:i);
   const a=keys[i-1],b=keys[i],u=Math.max(0,Math.min(1,(t-a.time)/(b.time-a.time))),s=u*u*(3-2*u);
   setPose({eye:mix(a.eye,b.eye,s),target:mix(a.target,b.target,s)});
   if(t<keys.at(-1).time)requestAnimationFrame(frame)
  }
  requestAnimationFrame(frame);
 };
 function orbit(dx,dy){
  token++;alpha=state==='severed'?1:0;
  const d=M.sub(pose.eye,pose.target),r=Math.hypot(...d);
  const az=Math.atan2(d[0],d[2])-dx*.006,el=Math.max(-1.3,Math.min(1.3,Math.asin(d[1]/r)+dy*.006));
  setPose({eye:M.add(pose.target,[r*Math.cos(el)*Math.sin(az),r*Math.sin(el),r*Math.cos(el)*Math.cos(az)]),target:pose.target});
 }
 function zoom(delta){
  token++;alpha=state==='severed'?1:0;
  const d=M.sub(pose.eye,pose.target),r=Math.hypot(...d),n=Math.max(radius*.45,Math.min(radius*5,r*Math.exp(delta*.001)));
  setPose({eye:M.add(pose.target,M.scale(d,n/r)),target:pose.target});
 }
 stage.onpointerdown=e=>{if(!ready||e.target===$('marker'))return;drag=[e.clientX,e.clientY];stage.setPointerCapture(e.pointerId)};
 stage.onpointermove=e=>{if(!drag)return;orbit(e.clientX-drag[0],e.clientY-drag[1]);drag=[e.clientX,e.clientY]};
 stage.onpointerup=stage.onpointercancel=()=>drag=null;
 stage.onwheel=e=>{if(!ready)return;e.preventDefault();zoom(e.deltaY)};
 stage.onkeydown=e=>{
  if(!ready||e.target!==stage)return;
  const moves={ArrowLeft:[-15,0],ArrowRight:[15,0],ArrowUp:[0,-15],ArrowDown:[0,15]};
  if(moves[e.key]){e.preventDefault();orbit(...moves[e.key])}
  if(e.key==='+'||e.key==='-'){e.preventDefault();zoom(e.key==='+'?-150:150)}
 };
 for(const id of ['intact','severed'])$(id).addEventListener('webglcontextlost',()=>failure(Error('WebGL context lost. Reload to retry.')));
 window.asgardEvidence=()=>{
  if(!ready)throw Error('Study not ready');
  const result={event:'w4-9',state,alpha,pose:copy(pose),states:{}};
  for(const [name,r] of Object.entries(renderers)){
   counts.set(r.g,0);r.draw(relative(pose.eye),relative(pose.target));
   const g=r.g,c=r.canvas,w=c.width,h=c.height,p=new Uint8Array(w*h*4);
   g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,p);
   let nonclear=0,checksum=0;
   for(let i=0;i<p.length;i+=4){if(p[i+3])nonclear++;checksum=(checksum+p[i]*3+p[i+1]*5+p[i+2]*7+p[i+3])%2147483647}
   result.states[name]={drawCalls:counts.get(g)||0,nonclearPixels:nonclear,checksum,glError:g.getError(),
    triangles:r.triangles,width:w,height:h,sha256:study.assets[name].sha256};
  }
  draw();return result;
 };
})();
