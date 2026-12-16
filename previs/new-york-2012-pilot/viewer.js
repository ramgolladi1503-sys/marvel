'use strict';
(() => {
 const $=id=>document.getElementById(id), canvas=$('canvas');
 const motion=matchMedia('(prefers-reduced-motion: reduce)');
 let renderer,rail,pose,token=0,drag,ready=false;
 const draws=new WeakMap(),native=WebGL2RenderingContext.prototype.drawElements;
 WebGL2RenderingContext.prototype.drawElements=function(...a){draws.set(this,(draws.get(this)||0)+1);return native.apply(this,a)};
 const xyz=p=>[p[0],p[2],-p[1]],mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
 const clone=p=>({eye:p.eye.slice(),target:p.target.slice()});
 const set=p=>{pose=clone(p);const aspect=canvas.clientWidth/Math.max(1,canvas.clientHeight);renderer.fov=2*Math.atan(Math.tan(Math.PI/12)*Math.max(1,1.3/aspect));renderer.draw(pose.eye,pose.target)};
 async function get(url){
  const r=await fetch(url,{signal:AbortSignal.timeout(60000)});
  if(!r.ok)throw Error('Local study unavailable');
  return r;
 }
 function stop(){token++}
 function status(s){$('status').textContent=s}
 $('allow').onclick=async()=>{
  $('allow').disabled=true;
  try{
   const study=await (await get('study.json')).json();
   if(study.sourceEvent!=='w6-8'||study.file!=='spatial/new-york-2012/output/new-york-2012.glb')throw Error('Unexpected study contract');
   const bytes=await (await get('../../'+study.file)).arrayBuffer();
   const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(n=>n.toString(16).padStart(2,'0')).join('');
   if(hash!==study.sha256)throw Error('Geometry hash mismatch');
   const r=await (await get('../../spatial/new-york-2012/output/camera-rail.json')).json();
   rail=r.frames.map(k=>({eye:xyz(k.position),target:xyz(k.target)}));
   window.loadAssetBytes=async()=>bytes;
   $('viewer').hidden=false;
   renderer=new Renderer(canvas);
   const mesh=await renderer.load({id:'new-york-2012',file:study.file});
   renderer.set([{asset:{id:'new-york-2012'},mesh,matrix:M.model([0,0,0])}],24);
   set(rail[0]);ready=true;$('consent').hidden=true;status('Establishing view · skyline study');
   window.newYorkReady=true;
   new ResizeObserver(()=>{if(ready)set(pose)}).observe(canvas);
  }catch(e){ready=false;$('viewer').hidden=true;$('error').hidden=false;$('error').textContent=e.message}
 };
 function move(points){
  stop();
  if(motion.matches){set(points.at(-1));return}
  const id=token,start=performance.now();
  function tick(now){
   if(id!==token)return;
   const t=Math.max(0,Math.min(1,(now-start)/4500))*(points.length-1),i=Math.min(Math.floor(t),points.length-2);
   const u=t-i,s=u*u*(3-2*u);
   set({eye:mix(points[i].eye,points[i+1].eye,s),target:mix(points[i].target,points[i+1].target,s)});
   if(t<points.length-1)requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
 }
 $('play').onclick=()=>{move(rail);status('Camera rail · no automatic story advance')};
 $('reset').onclick=()=>{stop();set(rail[0]);$('back').disabled=true;status('Establishing view · skyline study')};
 $('inspect').onclick=()=>{move([pose,rail.at(-1)]);$('back').disabled=false;status('Tower locator · Source w6-8 places the event in New York. Portal and people are unmodeled.')};
 $('back').onclick=() => $('reset').click();
 function orbit(dx,dy){
  stop();const d=M.sub(pose.eye,pose.target),r=Math.hypot(...d);
  const a=Math.atan2(d[0],d[2])+dx*.008,b=Math.max(.12,Math.min(1.45,Math.asin(d[1]/r)+dy*.008));
  set({target:pose.target,eye:pose.target.map((v,i)=>v+[r*Math.cos(b)*Math.sin(a),r*Math.sin(b),r*Math.cos(b)*Math.cos(a)][i])});
 }
 canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)};
 canvas.onpointermove=e=>{if(!drag)return;orbit(e.clientX-drag[0],e.clientY-drag[1]);drag=[e.clientX,e.clientY]};
 canvas.onpointerup=canvas.onpointercancel=()=>drag=null;
 canvas.onkeydown=e=>{const d={ArrowLeft:[-12,0],ArrowRight:[12,0],ArrowUp:[0,12],ArrowDown:[0,-12]}[e.key];if(d){e.preventDefault();orbit(...d)}};
 window.newYorkPose=()=>clone(pose);
 window.newYorkEvidence=()=>{
  const g=renderer.g,p=new Uint8Array(canvas.width*canvas.height*4);
  renderer.draw(pose.eye,pose.target);g.readPixels(0,0,canvas.width,canvas.height,g.RGBA,g.UNSIGNED_BYTE,p);
  let nonclearPixels=0,checksum=0;
  for(let i=0;i<p.length;i+=4){if(p[i+3])nonclearPixels++;checksum=(checksum+p[i]*3+p[i+1]*5+p[i+2]*7+p[i+3])>>>0}
  return {drawCalls:draws.get(g)||0,triangles:renderer.triangles,glError:g.getError(),nonclearPixels,checksum,pose:clone(pose)};
 };
})();
