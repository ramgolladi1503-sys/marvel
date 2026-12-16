'use strict';
(async()=>{
 const $=id=>document.getElementById(id),canvas=document.querySelector('canvas');
 const motion=matchMedia('(prefers-reduced-motion: reduce)');
 $('reduced').checked=motion.matches;
 const updateMotion=()=>$('stage').classList.toggle('no-motion',motion.matches||$('reduced').checked);
 $('reduced').onchange=updateMotion;motion.addEventListener('change',updateMotion);updateMotion();
 const read=async path=>{const r=await fetch(path,{signal:AbortSignal.timeout(60000)});if(!r.ok)throw Error('Asset unavailable');return r};
 let drawCalls=0;
 const drawElements=WebGL2RenderingContext.prototype.drawElements;
 WebGL2RenderingContext.prototype.drawElements=function(...args){drawCalls++;return drawElements.apply(this,args)};
 const config=await (await read('worlds.json')).json();
 const worlds=config.worlds,meshes=new Map(),bytes=new Map(),renderer=new Renderer(canvas);
 let selected=null,pose=null,animation=0,ready=false,leaving=false,instances=[],markers=[],arrival=false,loadToken=0;
 let soundEnabled=false,soundToken=0,activeAudio=null;
 function stopAudio(){
  soundToken++;if(activeAudio){activeAudio.pause();URL.revokeObjectURL(activeAudio.src);activeAudio=null}
 }
 async function playAmbience(w){
  if(!soundEnabled||!w)return;
  const token=++soundToken;
  try{
   const response=await read('../../'+w.ambience.file),data=await response.arrayBuffer();
   const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',data))].map(x=>x.toString(16).padStart(2,'0')).join('');
   if(hash!==w.ambience.sha256)throw Error('Ambience hash mismatch');
   if(token!==soundToken||!soundEnabled)return;
   const next=new Audio(URL.createObjectURL(new Blob([data],{type:'audio/wav'})));
   next.loop=true;next.volume=0;await next.play();
   if(token!==soundToken){next.pause();URL.revokeObjectURL(next.src);return}
   const old=activeAudio;activeAudio=next;const start=performance.now();
   function fade(t){
    const u=Math.min(1,(t-start)/350);next.volume=.35*u;if(old)old.volume=.35*(1-u);
    if(u<1)requestAnimationFrame(fade);else if(old){old.pause();URL.revokeObjectURL(old.src)}
   }
   requestAnimationFrame(fade);
  }catch(e){
   if(token===soundToken){soundEnabled=false;stopAudio();$('sound').textContent='Enable ambience';
    $('sound').setAttribute('aria-pressed','false');$('status').textContent='Ambience unavailable. '+e.message}
  }
 }
 $('sound').onclick=()=>{
  soundEnabled=!soundEnabled;$('sound').textContent=soundEnabled?'Mute ambience':'Enable ambience';
  $('sound').setAttribute('aria-pressed',String(soundEnabled));
  if(soundEnabled)playAmbience(selected);else stopAudio();
 };
 window.addEventListener('pagehide',stopAudio);
 const mobile=matchMedia('(max-width: 700px)');
 window.loadAssetBytes=async asset=>bytes.get(asset.id);
 const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
 function layout(){
  const aspect=canvas.clientWidth/Math.max(1,canvas.clientHeight),fov=.78;
  const eye=[0,16,32],target=[0,0,0],forward=M.norm(M.sub(target,eye));
  const right=M.norm(M.cross(forward,[0,1,0])),up=M.cross(right,forward);
  return worlds.map((w,i)=>{
   const anchor=mobile.matches?[.5,.45]:w.anchor;
   const depth=35+i*3,half=depth*Math.tan(fov/2);
   const center=M.add(eye,M.add(M.scale(forward,depth),
    M.add(M.scale(right,(anchor[0]*2-1)*half*aspect),M.scale(up,(1-anchor[1]*2)*half))));
   const vp=M.mul(M.persp(fov,aspect,.005,1200),M.view(eye,target));
   const corners=[];
   for(const x of [w.bounds[0][0],w.bounds[1][0]])
    for(const y of [w.bounds[0][1],w.bounds[1][1]])
     for(const z of [w.bounds[0][2],w.bounds[1][2]])corners.push([x,y,z]);
   const fits=scale=>{
    const pts=corners.map(c=>M.point(vp,M.add(center,M.scale(M.sub(c,w.center),scale))));
    if(pts.some(p=>p[3]<=0))return false;
    const xs=pts.map(p=>(p[0]/p[3]+1)/2),ys=pts.map(p=>(1-p[1]/p[3])/2);
    return Math.min(...xs)>=.015&&Math.max(...xs)<=.985&&Math.min(...ys)>=.025&&Math.max(...ys)<=.975
      &&Math.max(...xs)-Math.min(...xs)<=(mobile.matches?.88:w.size);
   };
   let lo=0,hi=half*2*aspect/w.radius;
   for(let j=0;j<25;j++){const mid=(lo+hi)/2;if(fits(mid))lo=mid;else hi=mid}
   const scale=lo;
   return {asset:{id:w.id},mesh:meshes.get(w.id),center,scale,
    matrix:M.model(M.sub(center,M.scale(w.center,scale)),scale)};
  });
 }
 function home(){return {eye:[0,16,32],target:[0,0,0]}}
 function focusPose(w){
  const r=instances[worlds.indexOf(w)],dist=Math.max(r.scale*w.radius*3.1,4);
  return {target:r.center.slice(),eye:M.add(r.center,M.scale(M.norm([.10,.5,1]),dist))};
 }
 function draw(){
  if(!ready||!pose)return;
  renderer.draw(pose.eye,pose.target);
  for(let i=0;i<markers.length;i++){
   const p=M.point(renderer.vp,instances[i].center),b=markers[i],x=p[0]/p[3],y=p[1]/p[3];
   b.hidden=!!selected||p[3]<=0||Math.abs(x)>1||Math.abs(y)>1;
   b.style.left=(x+1)*50+'%';b.style.top=(1-y)*50+5+'%';
  }
 }
 function rebuild(){
  if(!ready)return;
  cancelAnimationFrame(animation);
  if(leaving){loadToken++;leaving=false;clearArrival();$('enter').disabled=false;
   $('status').textContent='Arrival cancelled after viewport change. Retry to enter.'}
  instances=layout();
  if(mobile.matches){
   const w=selected||worlds[0],inst=instances[worlds.indexOf(w)];
   renderer.set([inst],inst.scale*w.radius*1.4);
   const center=inst.center;pose={target:center.slice(),eye:M.add(center,M.scale(M.norm([.1,.55,1]),inst.scale*w.radius*3.5))};
  }else{
   renderer.set(instances,60);
   pose=selected?focusPose(selected):home();
  }
  draw();
 }
 function travel(dest,done){
  cancelAnimationFrame(animation);
  const start={eye:pose.eye.slice(),target:pose.target.slice()};
  if(motion.matches||$('reduced').checked){pose=dest;draw();done?.();return}
  const t0=performance.now();
  function tick(t){const u=Math.min(1,(t-t0)/700),s=u*u*(3-2*u);
   pose={eye:mix(start.eye,dest.eye,s),target:mix(start.target,dest.target,s)};draw();
   if(u<1)animation=requestAnimationFrame(tick);else done?.();
  }
  animation=requestAnimationFrame(tick);
 }
 function choose(w){
  if(!ready||leaving||arrival||!w)return;selected=w;
  $('sound').disabled=false;if(soundEnabled)playAmbience(w);
  $('prompt').textContent=w.title+' · Ready to approach';
  $('status').textContent='Enter to open the separate arrival study. Story details require its permission gate.';
  $('back').disabled=false;$('enter').disabled=false;
  $('enter').focus({preventScroll:true});
  if(mobile.matches){rebuild();return}
  travel(focusPose(w));
 }
 function reset(){
  if(arrival){history.back();return}
  const previous=selected;loadToken++;clearArrival();
  leaving=false;selected=null;soundEnabled=false;stopAudio();$('sound').disabled=true;
  $('sound').textContent='Enable ambience';$('sound').setAttribute('aria-pressed','false');$('back').disabled=true;$('enter').disabled=true;
  $('prompt').textContent='Choose a place to explore.';
  $('status').textContent='Overview restored.';
  const restoreFocus=()=>{
   if(previous){const i=worlds.indexOf(previous);(mobile.matches?$('mobile-choices').children[i]:markers[i])?.focus({preventScroll:true})}
  };
  if(mobile.matches){rebuild();restoreFocus();return}
  travel(home(),restoreFocus);
 }
 function clearArrival(){
  arrival=false;$('stage').classList.remove('arrival-ready');
  const frame=$('arrival-frame');frame.hidden=true;frame.removeAttribute('src');
  $('reference').hidden=true;
 }
 function askArrival(){
  if(!selected||leaving||arrival)return;
  $('permission-text').textContent='Open the private study for '+selected.permissionTitle+'? This may reveal story details.';
  $('permission-dialog').showModal();
 }
 $('enter').onclick=askArrival;
 $('cancel-arrival').onclick=()=>$('permission-dialog').close();
 $('allow-arrival').onclick=async()=>{
  if(!selected||leaving)return;
  const w=selected,token=++loadToken,frame=$('arrival-frame');
  $('permission-dialog').close();leaving=true;$('enter').disabled=true;
  $('status').textContent='Preparing the permitted arrival geometry.';
  frame.hidden=false;frame.src='../../studies/'+w.study+'/view.html';
  try{
   const deadline=performance.now()+60000;
   while(token===loadToken&&performance.now()<deadline){
    if(frame.contentWindow?.studyReady)break;
    await new Promise(r=>setTimeout(r,100));
   }
   if(token!==loadToken)return;
   if(!frame.contentWindow?.studyReady)throw Error('Arrival geometry unavailable');
   const dest=focusPose(w),end={target:dest.target,eye:mix(dest.eye,dest.target,.55)};
   travel(end,()=>{
    if(token!==loadToken)return;
    arrival=true;leaving=false;$('stage').classList.add('arrival-ready');
    $('reference').hidden=false;$('enter').disabled=true;$('back').textContent='Return to overview';
    $('status').textContent='Arrival study open. Inspect the landmark or return to the overview.';
    history.pushState({loreverseArrival:w.id},'','?arrival='+encodeURIComponent(w.id));
   });
  }catch(e){
   if(token!==loadToken)return;
   leaving=false;clearArrival();$('enter').disabled=false;$('status').textContent=e.message+' · Overview retained.';
  }
 };
 window.addEventListener('popstate',()=>{
  loadToken++;leaving=false;clearArrival();
  if(selected){$('enter').disabled=false;travel(focusPose(selected));
   $('enter').focus({preventScroll:true});$('status').textContent='Selected place restored.'}
 });
 $('back').onclick=reset;
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&selected&&!leaving)reset()});
 for(const w of worlds){
  const b=document.createElement('button');b.textContent=w.title;b.onclick=()=>choose(w);
  $('markers').append(b);markers.push(b);
  const m=document.createElement('button');m.textContent=w.title;m.onclick=()=>choose(w);$('mobile-choices').append(m);
 }
 try{
  for(const w of worlds){
   const b=await (await read('../../'+w.file)).arrayBuffer();
   const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('');
   if(hash!==w.sha256)throw Error('Geometry hash mismatch');
   bytes.set(w.id,b);meshes.set(w.id,await renderer.load({id:w.id}));
  }
  ready=true;rebuild();
  const prior=new URLSearchParams(location.search).get('arrival');
  if(prior){history.replaceState(null,'',location.pathname);const w=worlds.find(x=>x.id===prior);if(w){choose(w);askArrival()}}
  $('status').textContent='Geometry loaded. Select a destination.';
  new ResizeObserver(rebuild).observe(canvas);
  window.openingOverview={select:id=>choose(worlds.find(w=>w.id===id)),reset,
   evidence:()=>{drawCalls=0;draw();const g=renderer.g,p=new Uint8Array(canvas.width*canvas.height*4);
    g.readPixels(0,0,canvas.width,canvas.height,g.RGBA,g.UNSIGNED_BYTE,p);let visible=0;
    for(let i=3;i<p.length;i+=4)if(p[i])visible++;
    return {instances:renderer.instances.length,drawCalls,triangles:renderer.triangles,visiblePixels:visible,
     glError:g.getError(),pose,selected:selected?.id||null};}};
 }catch(e){$('failure').hidden=false;$('failure').textContent=e.message+' · Geometry unavailable. Retry by reloading.';
  $('status').textContent='Overview held. No substitute image displayed.'}
 document.addEventListener('loreverse-context-lost',()=>{ready=false;cancelAnimationFrame(animation);
  $('failure').hidden=false;$('failure').textContent='WebGL context lost. Reload to retry.';$('enter').disabled=true});
})().catch(e=>{document.getElementById('failure').hidden=false;document.getElementById('failure').textContent=e.message});
