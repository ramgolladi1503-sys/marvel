'use strict';
(async()=>{
 const query=new URLSearchParams(location.search),folder=query.get('id')||'asgard';
 if(!/^[a-zA-Z0-9_-]+$/.test(folder))throw Error('Invalid study ID');
 const base='../assets/dioramas/'+folder+'/';
 const meta=await (await fetch(base+'diorama.json')).json();
 const response=await fetch(base+'shot-manifest.json');
 const shots=response.ok?(await response.json()).shots:[];
 window.loadAssetBytes=async()=>{const r=await fetch(base+'diorama.glb');if(!r.ok)throw Error('GLB unavailable');return r.arrayBuffer()};
 let calls=0;const draw=WebGL2RenderingContext.prototype.drawElements;
 WebGL2RenderingContext.prototype.drawElements=function(...a){calls++;return draw.apply(this,a)};
 const r=new Renderer(document.querySelector('canvas')),asset={id:meta.sourceId};
 const mesh=await r.load(asset),b=meta.bounds,center=b.min.map((v,i)=>(v+b.max[i])/2);
 const radius=Math.hypot(...b.max.map((v,i)=>(v-b.min[i])/2));
 const model=M.model(center.map(v=>-v));
 r.set([{asset,mesh,matrix:model}],radius);r.fov=.78;
 let az=.66,el=.55,distance=radius*2.35,playing=false,last=0,frame=0;
 const status=document.getElementById('status'),canvas=r.canvas;
 const play=document.getElementById('play'),reset=document.getElementById('reset');
 const direction=()=>[Math.cos(el)*Math.sin(az),Math.sin(el),Math.cos(el)*Math.cos(az)];
 function render(){calls=0;const eye=direction().map(v=>v*distance);r.draw(eye,[0,0,0]);status.textContent=meta.sourceId+' · '+calls+' draw calls · GL '+r.g.getError();return eye}
 function setShot(n){if(!shots[n])return;const d=shots[n].directionYUp;az=Math.atan2(d[0],d[2]);el=Math.asin(d[1]);frame=n;render()}
 function stop(){playing=false;last=0;play.textContent='Play sequence'}
 function tick(t){
  if(!playing)return;if(!last)last=t;
  const span=Math.max(.001,shots.at(-1).sourceKey.time-shots[0].sourceKey.time);
  const duration=Math.max(1,Number(query.get('duration'))||span*1000);
  const seconds=Math.min(1,(t-last)/duration)*span+shots[0].sourceKey.time;
  let j=shots.findIndex(s=>s.sourceKey.time>seconds);
  if(j<1){setShot(shots.length-1);stop();return}
  let a=shots[j-1],b=shots[j],v=(seconds-a.sourceKey.time)/(b.sourceKey.time-a.sourceKey.time);
  v=v*v*(3-2*v);
  let d=a.directionYUp.map((x,i)=>x+(b.directionYUp[i]-x)*v),len=Math.hypot(...d);
  d=d.map(x=>x/len);az=Math.atan2(d[0],d[2]);el=Math.asin(d[1]);render();requestAnimationFrame(tick);
 }
 if(!shots.length)play.disabled=true;
 play.onclick=()=>{if(playing){stop();return}if(!shots.length)return;
  if(matchMedia('(prefers-reduced-motion: reduce)').matches){setShot(shots.length-1);return}
  setShot(0);playing=true;last=0;play.textContent='Pause sequence';requestAnimationFrame(tick)};
 reset.onclick=()=>{stop();az=.66;el=.55;distance=radius*2.35;render()};
 const controls=document.getElementById('shots');
 shots.forEach((s,i)=>{let b=document.createElement('button');b.textContent='View '+(i+1);b.onclick=()=>{stop();setShot(i)};controls.append(b)});
 // Render a one-pixel object ID pass against the same geometry and depth.
 const g=r.g,program=r.program(
  '#version 300 es\nlayout(location=0) in vec3 pos; uniform mat4 vp; uniform mat4 model; void main(){gl_Position=vp*model*vec4(pos,1.0);}',
  '#version 300 es\nprecision highp float; uniform vec3 color; out vec4 frag; void main(){frag=vec4(color,1.0);}'
 );
 function pick(x,y){
  if(!r.vp)return null;
  const fb=g.createFramebuffer(),tex=g.createTexture(),depth=g.createRenderbuffer(),w=canvas.width,h=canvas.height;
  g.bindFramebuffer(g.FRAMEBUFFER,fb);g.bindTexture(g.TEXTURE_2D,tex);
  g.texImage2D(g.TEXTURE_2D,0,g.RGBA8,w,h,0,g.RGBA,g.UNSIGNED_BYTE,null);
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.NEAREST);
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.NEAREST);
  g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,tex,0);
  g.bindRenderbuffer(g.RENDERBUFFER,depth);g.renderbufferStorage(g.RENDERBUFFER,g.DEPTH_COMPONENT24,w,h);
  g.framebufferRenderbuffer(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.RENDERBUFFER,depth);
  let found=null;
  if(g.checkFramebufferStatus(g.FRAMEBUFFER)===g.FRAMEBUFFER_COMPLETE){
   g.viewport(0,0,w,h);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
   g.disable(g.DITHER);g.useProgram(program);
   g.uniformMatrix4fv(r.loc(program,'vp'),false,r.vp);g.uniformMatrix4fv(r.loc(program,'model'),false,model);
   mesh.prim.forEach((p,i)=>{let id=i+1;g.uniform3f(r.loc(program,'color'),(id&255)/255,((id>>8)&255)/255,((id>>16)&255)/255);
    g.bindVertexArray(p.vao);g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,p.ib);g.drawElements(g.TRIANGLES,p.count,p.type,0)});
   const pixel=new Uint8Array(4);g.readPixels(Math.max(0,Math.min(w-1,Math.floor(x*w))),Math.max(0,Math.min(h-1,Math.floor((1-y)*h))),1,1,g.RGBA,g.UNSIGNED_BYTE,pixel);
   const id=pixel[0]+(pixel[1]<<8)+(pixel[2]<<16);found=id?mesh.prim[id-1]?.name:null;
  }
  g.enable(g.DITHER);g.bindFramebuffer(g.FRAMEBUFFER,null);g.deleteFramebuffer(fb);g.deleteTexture(tex);g.deleteRenderbuffer(depth);render();return found;
 }
 window.dioramaPick=pick;window.dioramaSetShot=n=>{stop();setShot(n)};
 window.dioramaEvidence=()=>{const eye=render(),p=new Uint8Array(canvas.width*canvas.height*4);g.readPixels(0,0,canvas.width,canvas.height,g.RGBA,g.UNSIGNED_BYTE,p);let visible=0;for(let i=3;i<p.length;i+=4)if(p[i])visible++;return {eye,drawCalls:calls,visiblePixels:visible,triangles:r.triangles,glError:g.getError()}};
 let drag=null;
 canvas.onpointerdown=e=>{stop();drag={x:e.clientX,y:e.clientY,startX:e.clientX,startY:e.clientY};canvas.setPointerCapture(e.pointerId)};
 canvas.onpointermove=e=>{if(!drag)return;az-=(e.clientX-drag.x)*.008;el=Math.max(-1.3,Math.min(1.3,el+(e.clientY-drag.y)*.007));drag.x=e.clientX;drag.y=e.clientY;render()};
 canvas.onpointerup=e=>{if(drag&&Math.hypot(e.clientX-drag.startX,e.clientY-drag.startY)<4){let rect=canvas.getBoundingClientRect();document.getElementById('selection').textContent=pick((e.clientX-rect.left)/rect.width,(e.clientY-rect.top)/rect.height)||'No geometry selected'}drag=null};
 canvas.onpointercancel=()=>drag=null;
 canvas.onwheel=e=>{e.preventDefault();stop();distance=Math.max(radius*1.2,Math.min(radius*8,distance*Math.exp(e.deltaY*.001)));render()};
 if(query.has('capture'))document.querySelector('aside').hidden=true;
 if(query.has('shot'))setShot(Number(query.get('shot'))-1);
 new ResizeObserver(render).observe(canvas);render();window.dioramaReady=true;if(query.has('auto'))play.click();
})().catch(e=>document.getElementById('status').textContent='Unavailable · '+e.message);
