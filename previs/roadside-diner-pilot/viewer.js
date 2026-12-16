'use strict';
(() => {
 const $=id=>document.getElementById(id),canvas=$('canvas'),marker=$('marker');
 const motion=matchMedia('(prefers-reduced-motion: reduce)');
 const draws=new WeakMap(),native=WebGL2RenderingContext.prototype.drawElements;
 WebGL2RenderingContext.prototype.drawElements=function(...a){draws.set(this,(draws.get(this)||0)+1);return native.apply(this,a)};
 let renderer,rail,pose,study,token=0,drag=null,ready=false,revealed=false,inspected=false,next=false,saved;
 const xyz=p=>[p[0],p[2],-p[1]],mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
 const clone=p=>({eye:p.eye.slice(),target:p.target.slice()});
 function set(p){
  pose=clone(p);renderer.draw(pose.eye,pose.target);
  const v=M.point(renderer.vp,study.locator);
  const x=v[0]/v[3],y=v[1]/v[3],z=v[2]/v[3];
  marker.hidden=next||v[3]<=0||Math.abs(x)>1||Math.abs(y)>1||Math.abs(z)>1;
  marker.style.left=((x+1)*50)+'%';marker.style.top=((1-y)*50)+'%';
 }
 async function get(url){const r=await fetch(url,{signal:AbortSignal.timeout(60000)});if(!r.ok)throw Error('Local study unavailable');return r}
 function stop(){token++}
 function move(points){
  stop();if(motion.matches){set(points.at(-1));return}
  const id=token,start=performance.now();
  const duration=points===rail?4500:1200;
  function tick(now){
   if(id!==token)return;
   const t=Math.max(0,Math.min(1,(now-start)/duration));
   const times=points===rail?rail.map(p=>p.at):[0,1];
   let i=0;while(i<times.length-2&&t>times[i+1])i++;
   const u=Math.max(0,Math.min(1,(t-times[i])/(times[i+1]-times[i]))),s=u*u*(3-2*u);
   set({eye:mix(points[i].eye,points[i+1].eye,s),target:mix(points[i].target,points[i+1].target,s)});
   if(t<1)requestAnimationFrame(tick);
  }requestAnimationFrame(tick);
 }
 $('allow').onclick=async()=>{
  $('allow').disabled=true;
  try{
   study=await (await get('study.json')).json();
   if(study.sourceEvent!=='w4-s3'||study.file!=='spatial/roadside-diner/roadside-diner.glb')throw Error('Unexpected study');
   const bytes=await (await get('../../'+study.file)).arrayBuffer();
   const sha=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(x=>x.toString(16).padStart(2,'0')).join('');
   if(sha!==study.sha256)throw Error('Geometry hash mismatch');
   const r=await (await get('../../spatial/roadside-diner/camera-rail.json')).json();
   rail=r.frames.map(k=>{
    const target=xyz(k.target),raw=xyz(k.position);
    // Blender camera uses a 37 mm lens and 36 mm horizontal sensor.
    return {target,eye:raw,at:(k.frame-1)/(r.durationFrames-1)};
   });
   window.loadAssetBytes=async()=>bytes;$('viewer').hidden=false;
   renderer=new Renderer(canvas);const mesh=await renderer.load({id:'roadside-diner',file:study.file});
   renderer.set([{asset:{id:'roadside-diner'},mesh,matrix:M.model([0,0,0])}],25);
   function fit(){
    const aspect=Math.max(1,canvas.clientWidth)/Math.max(1,canvas.clientHeight);
    renderer.fov=2*Math.atan(Math.max(18/aspect,18/(1100/700))/37);
   }
   fit();
   ready=true;set(rail[0]);$('consent').hidden=true;$('status').textContent='Establishing view · select the ceramic marker.';
   window.roadsideDinerReady=true;new ResizeObserver(()=>{if(ready){fit();set(pose)}}).observe(canvas);
  }catch(e){ready=false;$('viewer').hidden=true;$('error').hidden=false;$('error').textContent=e.message}
 };
 $('play').onclick=()=>{if(next)return;move(rail);$('status').textContent='Camera rail · no automatic story advance.'};
 $('reset').onclick=()=>{if(next)return;stop();set(rail[0]);$('status').textContent='Establishing view.'};
 marker.onclick=()=>{
  if(next)return;stop();revealed=true;$('reveal').hidden=false;
  $('reveal').textContent=study.source.source_detail+' · Bible page '+study.source.source_page+'. Roadside diner context only.';
  $('inspect').disabled=false;
 };
 $('inspect').onclick=()=>{
  if(!revealed||next)return;inspected=true;move([pose,rail.at(-1)]);
  $('next').disabled=false;$('status').textContent='Ceramic locator inspected. The character and cup action remain unmodeled.';
 };
 $('next').onclick=()=>{
  if(!inspected||next)return;stop();saved=clone(pose);next=true;marker.hidden=true;
  $('reveal').textContent='Production slate · '+study.next+' requires separate scene staging and review.';

  $('status').textContent='Next scene unavailable in this study.';
  $('back').hidden=false;$('next').disabled=true;$('play').disabled=true;$('reset').disabled=true;$('inspect').disabled=true;
 };
 $('back').onclick=()=>{
  if(!next)return;next=false;set(saved);$('back').hidden=true;$('next').disabled=false;
  $('play').disabled=false;$('reset').disabled=false;$('inspect').disabled=false;
  $('status').textContent='Returned to the previous camera position.';
 };
 function orbit(dx,dy){
  if(!ready||next)return;stop();const d=M.sub(pose.eye,pose.target),r=Math.hypot(...d);
  const a=Math.atan2(d[0],d[2])+dx*.008,b=Math.max(.05,Math.min(1.45,Math.asin(d[1]/r)+dy*.008));
  set({target:pose.target,eye:pose.target.map((v,i)=>v+[r*Math.cos(b)*Math.sin(a),r*Math.sin(b),r*Math.cos(b)*Math.cos(a)][i])});
 }
 canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)};
 canvas.onpointermove=e=>{if(!drag)return;orbit(e.clientX-drag[0],e.clientY-drag[1]);drag=[e.clientX,e.clientY]};
 canvas.onpointerup=canvas.onpointercancel=()=>drag=null;
 canvas.onkeydown=e=>{const d={ArrowLeft:[-12,0],ArrowRight:[12,0],ArrowUp:[0,12],ArrowDown:[0,-12]}[e.key];if(d){e.preventDefault();orbit(...d)}};
 canvas.addEventListener('webglcontextlost',()=>{ready=false;$('viewer').hidden=true;$('error').hidden=false;$('error').textContent='WebGL context lost. Reload to retry.'});
 window.roadsideDinerPose=()=>clone(pose);
 window.roadsideDinerEvidence=()=>{
  const g=renderer.g,p=new Uint8Array(canvas.width*canvas.height*4);
  renderer.draw(pose.eye,pose.target);g.readPixels(0,0,canvas.width,canvas.height,g.RGBA,g.UNSIGNED_BYTE,p);
  let nonclearPixels=0,checksum=0;
  for(let i=0;i<p.length;i+=4){if(p[i+3])nonclearPixels++;checksum=(checksum+p[i]*3+p[i+1]*5+p[i+2]*7+p[i+3])>>>0}
  return {drawCalls:draws.get(g)||0,triangles:renderer.triangles,glError:g.getError(),nonclearPixels,checksum,pose:clone(pose),assetSha256:study.sha256};
 };
})();
