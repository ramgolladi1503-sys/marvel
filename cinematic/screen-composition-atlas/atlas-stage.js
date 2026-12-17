// Held atlas preview using the same source-locked GLBs as the opening overview.
const root=new URL('../../',import.meta.url);
let config;
const getConfig=()=>config??=(fetch(new URL('previs/opening-overview/worlds.json',root))
 .then(r=>{if(!r.ok)throw Error('Atlas manifest unavailable');return r.json()}));
export function atlasStage(names,onSelect,options={}){
 const stage=document.createElement('section');stage.className='atlas-stage';
 const canvas=document.createElement('canvas');canvas.setAttribute('aria-label','Held spatial atlas');
 const markers=document.createElement('div');markers.className='atlas-markers';
 if(options.hideMarkers)markers.hidden=true;
 const status=document.createElement('p');status.className='atlas-stage-status';status.setAttribute('role','status');
 status.textContent='Loading held geometry';stage.append(canvas,markers,status);
 let renderer,observer,disposed=false,items=[],selected=-1,frame=0,pose=null,draws=0;
 const reduced=matchMedia('(prefers-reduced-motion: reduce)'),mobile=matchMedia('(max-width:600px)');
 let layoutMode=null,requestedStep=options.step??null;
 const rootBytes=new Map();
 function home(){
  if(mobile.matches)return {eye:[0,7.5,17],target:[0,0,0]};
  const aspect=Math.max(.3,canvas.clientWidth/Math.max(1,canvas.clientHeight));
  const distance=Math.max(20,([0,24,43,60][items.length]||60)/aspect);
  return {eye:[0,distance*.44,distance],target:[0,0,0]};
 }
 function focus(i){if(mobile.matches)return home();const c=items[i].center;return {target:c,eye:M.add(c,[0,10,22])}}
 function draw(){
  if(disposed||!renderer||!pose)return;
  draws=0;renderer.draw(pose.eye,pose.target);
  for(let i=0;i<items.length;i++){
   if(mobile.matches){markers.children[i]?.setAttribute('aria-pressed',String(i===selected));continue}
   const p=M.point(renderer.vp,items[i].center),button=markers.children[i];
   if(!button)continue;
   button.hidden=p[3]<=0||Math.abs(p[0]/p[3])>1||Math.abs(p[1]/p[3])>1;
   button.style.left=(p[0]/p[3]+1)*50+'%';button.style.top=(1-p[1]/p[3])*50+12+'%';
   button.setAttribute('aria-pressed',String(i===selected));
  }
 }
 function travel(dest){
  cancelAnimationFrame(frame);
  if(!pose||reduced.matches){pose=dest;draw();return}
  const from=pose,t0=performance.now(),mix=(a,b,u)=>a.map((v,i)=>v+(b[i]-v)*u);
  function tick(t){const u=Math.min(1,(t-t0)/650),v=u*u*(3-2*u);
   pose={eye:mix(from.eye,dest.eye,v),target:mix(from.target,dest.target,v)};draw();
   if(u<1)frame=requestAnimationFrame(tick)}
  frame=requestAnimationFrame(tick);
 }
 function applyLayout(){
  if(!renderer||!items.length)return;
  layoutMode=mobile.matches?'mobile':'desktop';
  if(mobile.matches){
   if(selected<0)selected=0;
   const item=items[selected],w=item.world,scale=6.2/w.radius;
   renderer.set([{...item,matrix:M.model(M.scale(w.center,-scale),scale)}],12);
  }else renderer.set(items,35);
 }
 function stepPose(n){
  if(!items.length)return home();
  const c=mobile.matches?[0,0,0]:items[0].center;
  const distances=[24,21,18,16],angles=[.48,.34,.20,.10],d=distances[n];
  return {target:[c[0],.35*n,c[2]],eye:M.add(c,[Math.sin(angles[n])*d,d*.43,Math.cos(angles[n])*d])};
 }
 function setStep(n){
  requestedStep=Math.max(0,Math.min(3,n));
  if(renderer&&items.length&&pose)travel(stepPose(requestedStep));
 }
 function choose(i){
  selected=i;onSelect?.(items[i].world.title);
  if(mobile.matches){applyLayout();pose=home();draw()}else travel(focus(i));
 }
 stage.stageEvidence=()=>{
  if(!renderer)return null;draw();
  const g=renderer.g,p=new Uint8Array(canvas.width*canvas.height*4);
  g.readPixels(0,0,canvas.width,canvas.height,g.RGBA,g.UNSIGNED_BYTE,p);
  let visible=0;for(let i=3;i<p.length;i+=4)if(p[i])visible++;
  return {drawCalls:draws,triangles:renderer.triangles,visiblePixels:visible,glError:g.getError(),items:items.length,selected,pose};
 };
 (async()=>{
  const cfg=await getConfig();if(disposed)return;
  const worlds=names.map(n=>cfg.worlds.find(w=>w.title===n)).filter(Boolean);
  if(!worlds.length)throw Error('No reviewed geometry available');
  renderer=new Renderer(canvas);renderer.fov=.82;
  const drawElements=renderer.g.drawElements.bind(renderer.g);
  renderer.g.drawElements=(...args)=>{draws++;return drawElements(...args)};
  window.loadAssetBytes=async asset=>{
   const world=worlds.find(w=>w.id===asset.id);if(!world)throw Error('Unknown world');
   if(rootBytes.has(world.id))return rootBytes.get(world.id);
   const res=await fetch(new URL(world.file,root),{signal:AbortSignal.timeout(60000)});
   if(!res.ok)throw Error('Geometry unavailable');
   const bytes=await res.arrayBuffer(),hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))]
    .map(x=>x.toString(16).padStart(2,'0')).join('');
   if(hash!==world.sha256)throw Error('Geometry hash mismatch');
   rootBytes.set(world.id,bytes);return bytes;
  };
  for(let i=0;i<worlds.length;i++){
   const w=worlds[i],mesh=await renderer.load({id:w.id});if(disposed)return;
   const scale=6.2/w.radius,center=[(i-(worlds.length-1)/2)*14,0,0];
   items.push({world:w,center,asset:{id:w.id},mesh,
    matrix:M.model(M.sub(center,M.scale(w.center,scale)),scale)});
  }
  applyLayout();
  for(let i=0;i<items.length;i++){
   const b=document.createElement('button');b.textContent=items[i].world.title;
   b.onclick=()=>choose(i);markers.append(b);
  }
  pose=requestedStep===null?home():stepPose(requestedStep);draw();observer=new ResizeObserver(()=>{
   if(layoutMode!==(mobile.matches?'mobile':'desktop')){applyLayout();pose=requestedStep===null?home():stepPose(requestedStep)}
   else if(selected<0)pose=requestedStep===null?home():stepPose(requestedStep);
   draw()
  });observer.observe(canvas);
  status.textContent='Held geometry · select a world to focus';
  stage.dataset.ready='true';
 })().catch(e=>{if(!disposed){status.textContent='Stage unavailable · '+e.message;stage.dataset.ready='error'}});
 return {stage,setStep,dispose(){disposed=true;cancelAnimationFrame(frame);observer?.disconnect();
  renderer?.g.getExtension('WEBGL_lose_context')?.loseContext()}};
}
