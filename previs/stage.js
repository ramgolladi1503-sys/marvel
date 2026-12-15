'use strict';
window.studyReady=false;
(async()=>{
 const id=new URLSearchParams(location.search).get('id')||'asgard';
 const angle=Number(new URLSearchParams(location.search).get('angle')||0);
 const manifest=await (await fetch('../data/R7_asset_manifest.json')).json();
 const extra=await (await fetch('../assets/preproduction/bridge/manifest.json')).json();
 const workshop=await (await fetch('../assets/preproduction/workshop/manifest.json')).json();
 const a=[...manifest.assets,extra,workshop].find(x=>x.id===id);
 if(!a||!Number.isFinite(angle))throw Error('Unknown asset or invalid angle');
 let calls=0;
 const original=WebGL2RenderingContext.prototype.drawElements;
 WebGL2RenderingContext.prototype.drawElements=function(...args){calls++;return original.apply(this,args)};
 window.loadAssetBytes=async asset=>{let r=await fetch('../'+asset.file);if(!r.ok)throw Error('Asset fetch failed');return r.arrayBuffer()};
 const r=new Renderer(document.querySelector('canvas')),mesh=await r.load(a);
 const c=a.bounds[0].map((v,i)=>(v+a.bounds[1][i])/2);
 const rad=Math.hypot(...a.bounds[1].map((v,i)=>(v-a.bounds[0][i])/2));
 r.set([{asset:a,mesh,matrix:M.model(c.map(x=>-x)),center:[0,0,0]}],rad);
 r.fov=.82;
 const contracts=await (await fetch('scenes.json')).json(),contract=contracts[id];
 let eye=[Math.sin(angle)*rad*2.65,rad*.75,Math.cos(angle)*rad*2.65], target=[0,0,0];
 if(contract){eye=M.sub(contract.keys[0].eye,c);target=M.sub(contract.keys[0].target,c);
 if(angle&&id==='severed_causeway_v1'){eye=M.sub([24,13,8],c);target=M.sub([0,0,4],c)}
 if(angle&&id==='stark_workshop_study_v1'){eye=M.sub([-4,2.4,4],c);target=M.sub([0,1.2,-2.6],c)}}
 function draw(){calls=0;r.draw(eye,target);}
 draw();
 window.study={id,eye,pose:()=>({eye:eye.slice(),target:target.slice()}),renderer:r,draw,evidence(){
  draw();let g=r.g,w=r.canvas.width,h=r.canvas.height,p=new Uint8Array(w*h*4);
  g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,p);
  let nonclear=0;for(let i=3;i<p.length;i+=4)if(p[i]>0)nonclear++;
  const ext=g.getExtension('WEBGL_debug_renderer_info');
  return {id,eye,width:w,height:h,drawElements:calls,nonclearPixels:nonclear,glError:g.getError(),triangles:r.triangles,renderer:ext?g.getParameter(ext.UNMASKED_RENDERER_WEBGL):g.getParameter(g.RENDERER)};
 }};
 new ResizeObserver(draw).observe(r.canvas);
 if(new URLSearchParams(location.search).has('ui')){
 const panel=document.createElement('div');panel.style='position:absolute;bottom:16px;left:16px;background:#07111eea;color:#f4f0e6;padding:14px;font:14px system-ui;border:1px solid #e2b867;max-width:90%';
 panel.innerHTML='<strong>Private geometry study</strong> <button id="play">Play camera</button> <button id="reset">Reset view</button> <label><input id="wire" type="checkbox"> Wireframe</label><p>Drag to orbit · scroll to zoom · visual approval pending</p>';
 document.body.append(panel);
 const initial=eye.slice(),initialTarget=target.slice();let drag=null,token=0;
 const canvas=r.canvas;
 const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
 panel.querySelector('#reset').onclick=()=>{token++;eye=initial.slice();target=initialTarget.slice();draw()};
 panel.querySelector('#wire').onchange=e=>{r.wire=e.target.checked;draw()};
 panel.querySelector('#play').onclick=()=>{
  const my=++token,start=performance.now(),from=eye.slice(),at=target.slice();
  if(matchMedia('(prefers-reduced-motion: reduce)').matches){eye=initial.slice();target=initialTarget.slice();draw();return}
  const keys=contract?[{e:from,t:at},...contract.keys.slice(1).map(k=>({e:M.sub(k.eye,c),t:M.sub(k.target,c)}))]:[{e:from,t:at},{e:[rad*.8,rad*.35,rad*1.4],t:[0,0,0]},{e:[rad*.35,rad*.25,rad*.9],t:[0,0,0]}];
  function frame(now){if(my!==token)return;let seconds=Math.max(0,Math.min(4,(now-start)/1000)),u=contract?(seconds/2.8):seconds/2;u=Math.min(2,u);let j=Math.min(1,Math.floor(u)),v=u-j;v=v*v*(3-2*v);eye=mix(keys[j].e,keys[j+1].e,v);target=mix(keys[j].t,keys[j+1].t,v);draw();if(seconds<4)requestAnimationFrame(frame)}requestAnimationFrame(frame)
 };
 if(contract?.interaction){
  const inspect=document.createElement('button');inspect.textContent=contract.interaction.label;panel.append(inspect);
  inspect.onclick=()=>{token++;eye=M.sub(contract.interaction.eye,c);target=M.sub(contract.interaction.target,c);draw()};
 }
 canvas.onpointerdown=e=>{token++;drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)};
 canvas.onpointermove=e=>{if(!drag)return;let d=M.sub(eye,target),rad=Math.hypot(...d),az=Math.atan2(d[0],d[2])-(e.clientX-drag[0])*.008,el=Math.max(-1.35,Math.min(1.35,Math.asin(d[1]/rad)+(e.clientY-drag[1])*.007));eye=M.add(target,[rad*Math.cos(el)*Math.sin(az),rad*Math.sin(el),rad*Math.cos(el)*Math.cos(az)]);drag=[e.clientX,e.clientY];draw()};
 canvas.onpointerup=canvas.onpointercancel=()=>drag=null;
 canvas.onwheel=e=>{e.preventDefault();token++;let d=M.sub(eye,target),n=Math.hypot(...d),v=Math.max(.15*r.radius,Math.min(8*r.radius,n*Math.exp(e.deltaY*.001)));eye=M.add(target,M.scale(d,v/n));draw()};
 }
 window.studyReady=true;
})().catch(e=>{document.querySelector('#err').textContent=e.stack;window.studyError=e.message});
