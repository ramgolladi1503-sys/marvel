'use strict';
(async()=>{
const meta=await (await fetch('webgl.json')).json();
const states=await (await fetch('states.json')).json();
if(states.eventId!==meta.sourceId)throw Error('State source mismatch');
window.loadAssetBytes=async asset=>{
 const state=states.states.find(s=>s.id===asset.id);if(!state)throw Error('Unknown state');
 const response=await fetch(state.file,{signal:AbortSignal.timeout(60000)});
 if(!response.ok)throw Error('GLB unavailable');
 const bytes=await response.arrayBuffer();
 const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(x=>x.toString(16).padStart(2,'0')).join('');
 if(hash!==state.sha256)throw Error('State hash mismatch');
 return bytes;
};
let calls=0,draw=WebGL2RenderingContext.prototype.drawElements;
WebGL2RenderingContext.prototype.drawElements=function(...a){calls++;return draw.apply(this,a)};
const canvas=document.querySelector('canvas'),r=new Renderer(canvas),asset={id:'rebuilt'},mesh=await r.load(asset);
const b=meta.bounds,center=b.min.map((v,i)=>(v+b.max[i])/2),radius=Math.hypot(...b.max.map((v,i)=>(v-b.min[i])/2));
const matrix=M.model(center.map(v=>-v));
let current='rebuilt',other=null,busy=false;
r.set([{asset,mesh,matrix}],radius);r.fov=.78;
const stateButton=document.querySelector('#state'),stateLabel=document.querySelector('#state-label');
stateButton.disabled=false;
stateButton.onclick=async()=>{
 if(busy)return;busy=true;stateButton.disabled=true;stop();
 try{
  if(current==='rebuilt'){
   if(!other)other=await r.load({id:'reassembling'});
   r.set([{asset:{id:'reassembling'},mesh:other,matrix}],radius);current='reassembling';
  }else{r.set([{asset,mesh,matrix}],radius);current='rebuilt'}
  stateLabel.textContent=current==='rebuilt'?'Rebuilt street':'Street reassembling';
  stateButton.textContent=current==='rebuilt'?'Compare rebuilding':'Return to rebuilt';
  render();
 }catch(e){stateLabel.textContent='Comparison unavailable · '+e.message}
 finally{busy=false;stateButton.disabled=false}
};
window.studyState=()=>current;
const rail=await (await fetch('camera.json')).json();
if(!rail||rail.eventId!==(await (await fetch('source.json')).json()).eventId)throw Error('Camera source mismatch');
let az=0,el=0,dist=0,playing=false,frame=0,start=0,eye,target=[0,0,0];
function applyKey(k){az=k.az;el=k.el;dist=radius*k.radius;target=M.sub(k.target,center)}
applyKey(rail.keys[0]);
function render(){calls=0;eye=M.add(target,[Math.cos(el)*Math.sin(az)*dist,Math.sin(el)*dist,Math.cos(el)*Math.cos(az)*dist]);r.draw(eye,target);window.dispatchEvent(new Event("study-render"));document.querySelector('#status').textContent=calls+' draw calls · '+r.triangles+' triangles'}
window.studyEvidence=()=>{render();let p=new Uint8Array(canvas.width*canvas.height*4);r.g.readPixels(0,0,canvas.width,canvas.height,r.g.RGBA,r.g.UNSIGNED_BYTE,p);let visible=0;for(let i=3;i<p.length;i+=4)if(p[i])visible++;return {eye,drawCalls:calls,triangles:r.triangles,visiblePixels:visible,glError:r.g.getError()}};
const play=document.querySelector('#play');
function stop(){playing=false;play.textContent='Play camera'}
window.studyProject=world=>{if(!r.vp)return null;const v=M.point(r.vp,M.sub(world,center));if(v[3]<=0)return null;return [(v[0]/v[3]+1)/2,(1-v[1]/v[3])/2]};
window.studyPose=()=>({az,el,dist,target:target.slice()});
window.studyRestore=p=>{stop();az=p.az;el=p.el;dist=p.dist;target=p.target.slice();render()};
window.studyFocus=world=>{stop();target=M.sub(world,center);dist=radius*1.55;render()};
window.studyOrbit=(dx,dy)=>{stop();az-=dx*.008;el=Math.max(.1,Math.min(1.4,el+dy*.008));render()};
function sample(seconds){
 const keys=rail.keys;
 seconds=Math.max(0,Math.min(keys.at(-1).time,seconds));
 let i=keys.findIndex(k=>k.time>=seconds);i=Math.max(1,i);
 const a=keys[i-1],b=keys[i];let u=Math.max(0,Math.min(1,(seconds-a.time)/(b.time-a.time)));
 u=u*u*(3-2*u);const mix=(x,y)=>x+(y-x)*u;
 applyKey({az:mix(a.az,b.az),el:mix(a.el,b.el),radius:mix(a.radius,b.radius),target:a.target.map((v,j)=>mix(v,b.target[j]))});
 render();
}
window.studySeek=seconds=>{if(!Number.isFinite(seconds))throw Error('Invalid time');stop();sample(seconds);return window.studyPose()};
function tick(t){
 if(!playing)return;if(!start)start=t;
 const seconds=Math.min(rail.keys.at(-1).time,(t-start)/1000);sample(seconds);
 if(seconds<rail.keys.at(-1).time)frame=requestAnimationFrame(tick);else stop();
}
play.onclick=()=>{if(playing){stop();return}
if(matchMedia('(prefers-reduced-motion: reduce)').matches){applyKey(rail.keys.at(-1));render();return}
applyKey(rail.keys[0]);playing=true;start=0;play.textContent='Pause';frame=requestAnimationFrame(tick)};
document.querySelector('#reset').onclick=()=>{stop();applyKey(rail.keys[0]);render()};
let drag=null;canvas.onpointerdown=e=>{stop();drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)};
canvas.onpointermove=e=>{if(!drag)return;az-=(e.clientX-drag[0])*.008;el=Math.max(.1,Math.min(1.4,el+(e.clientY-drag[1])*.008));drag=[e.clientX,e.clientY];render()};
canvas.onpointerup=canvas.onpointercancel=()=>drag=null;
canvas.onwheel=e=>{e.preventDefault();stop();dist=Math.max(radius*1.3,Math.min(radius*5,dist*Math.exp(e.deltaY*.001)));render()};
new ResizeObserver(render).observe(canvas);render();window.studyReady=true;
})().catch(e=>document.querySelector('#status').textContent=e.message);
