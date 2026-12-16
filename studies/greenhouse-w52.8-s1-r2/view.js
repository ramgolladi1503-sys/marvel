'use strict';
(async()=>{
const meta=await (await fetch('webgl.json')).json();
window.loadAssetBytes=async()=>{let r=await fetch('webgl.glb');if(!r.ok)throw Error('GLB unavailable');return r.arrayBuffer()};
let calls=0,draw=WebGL2RenderingContext.prototype.drawElements;
WebGL2RenderingContext.prototype.drawElements=function(...a){calls++;return draw.apply(this,a)};
const canvas=document.querySelector('canvas'),r=new Renderer(canvas),asset={id:'greenhouse-w52.8-s1-r2'},mesh=await r.load(asset);
const b=meta.bounds,center=b.min.map((v,i)=>(v+b.max[i])/2),radius=Math.hypot(...b.max.map((v,i)=>(v-b.min[i])/2));
r.set([{asset,mesh,matrix:M.model(center.map(v=>-v))}],radius);r.fov=.78;
let az=.65,el=.52,dist=radius*2.35,playing=false,frame=0,start=0,eye,target=[0,0,0];
function render(){calls=0;eye=M.add(target,[Math.cos(el)*Math.sin(az)*dist,Math.sin(el)*dist,Math.cos(el)*Math.cos(az)*dist]);r.draw(eye,target);window.dispatchEvent(new Event("study-render"));document.querySelector('#status').textContent=calls+' draw calls · '+r.triangles+' triangles'}
window.studyEvidence=()=>{render();let p=new Uint8Array(canvas.width*canvas.height*4);r.g.readPixels(0,0,canvas.width,canvas.height,r.g.RGBA,r.g.UNSIGNED_BYTE,p);let visible=0;for(let i=3;i<p.length;i+=4)if(p[i])visible++;return {eye,drawCalls:calls,triangles:r.triangles,visiblePixels:visible,glError:r.g.getError()}};
const play=document.querySelector('#play');
function stop(){playing=false;play.textContent='Play camera'}
window.studyProject=world=>{if(!r.vp)return null;const v=M.point(r.vp,M.sub(world,center));if(v[3]<=0)return null;return [(v[0]/v[3]+1)/2,(1-v[1]/v[3])/2]};
window.studyPose=()=>({az,el,dist,target:target.slice()});
window.studyRestore=p=>{stop();az=p.az;el=p.el;dist=p.dist;target=p.target.slice();render()};
window.studyFocus=world=>{stop();target=M.sub(world,center);dist=radius*1.55;render()};
window.studyOrbit=(dx,dy)=>{stop();az-=dx*.008;el=Math.max(.1,Math.min(1.4,el+dy*.008));render()};
function tick(t){if(!playing)return;if(!start)start=t;let u=Math.min(1,(t-start)/6000);u=u*u*(3-2*u);az=.65-.55*u;el=.52+.13*u;dist=radius*(2.35-.35*u);render();if(u<1)frame=requestAnimationFrame(tick);else stop()}
play.onclick=()=>{if(playing){stop();return}target=[0,0,0];
if(matchMedia('(prefers-reduced-motion: reduce)').matches){az=.1;el=.65;dist=radius*2;render();return}
playing=true;start=0;play.textContent='Pause';frame=requestAnimationFrame(tick)};
document.querySelector('#reset').onclick=()=>{stop();target=[0,0,0];az=.65;el=.52;dist=radius*2.35;render()};
let drag=null;canvas.onpointerdown=e=>{stop();drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)};
canvas.onpointermove=e=>{if(!drag)return;az-=(e.clientX-drag[0])*.008;el=Math.max(.1,Math.min(1.4,el+(e.clientY-drag[1])*.008));drag=[e.clientX,e.clientY];render()};
canvas.onpointerup=canvas.onpointercancel=()=>drag=null;
canvas.onwheel=e=>{e.preventDefault();stop();dist=Math.max(radius*1.3,Math.min(radius*5,dist*Math.exp(e.deltaY*.001)));render()};
new ResizeObserver(render).observe(canvas);render();window.studyReady=true;
})().catch(e=>document.querySelector('#status').textContent=e.message);
