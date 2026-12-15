'use strict';
window.studyReady=false;
(async()=>{
 const id=new URLSearchParams(location.search).get('id')||'asgard';
 const angle=Number(new URLSearchParams(location.search).get('angle')||0);
 const manifest=await (await fetch('../data/R7_asset_manifest.json')).json();
 const extra=await (await fetch('../assets/preproduction/bridge/manifest.json')).json();
 const workshop=await (await fetch('../assets/preproduction/workshop/manifest.json')).json();
 const asgard=await (await fetch('../assets/preproduction/asgard/manifest.json')).json();
 const wakanda=await (await fetch('../assets/preproduction/wakanda/manifest.json')).json();
 const manhattan=await (await fetch('../assets/preproduction/manhattan/manifest.json')).json();
 const cave=await (await fetch('../assets/preproduction/cave/manifest.json')).json();
 const severed=await (await fetch('../assets/preproduction/asgard-severed/manifest.json')).json();
 const armor=await (await fetch('../assets/preproduction/cave-armor/manifest.json')).json();
 const framed=await (await fetch('../assets/preproduction/framed-reactor/manifest.json')).json();
 const press=await (await fetch('../assets/preproduction/press-room/manifest.json')).json();
 const road=await (await fetch('../assets/preproduction/roadside/manifest.json')).json();
 const replacement=await (await fetch('../assets/preproduction/workshop-replacement/manifest.json')).json();
 const sculpt=await (await fetch('../assets/preproduction/workshop-sculpt/manifest.json')).json();
 const awards=await (await fetch('../assets/preproduction/awards-hall/manifest.json')).json();
 const evidenceTable=await (await fetch('../assets/preproduction/evidence-table/manifest.json')).json();
 const sealed=await (await fetch('../assets/preproduction/sealed-prop/manifest.json')).json();
 const apartment=await (await fetch('../assets/preproduction/breathing-apartment/manifest.json')).json();
 const factory=await (await fetch('../assets/preproduction/factory-observation/manifest.json')).json();
 const campus=await (await fetch('../assets/preproduction/campus-recognition/manifest.json')).json();
 const storm=await (await fetch('../assets/preproduction/storm-shelter/manifest.json')).json();
 const bar=await (await fetch('../assets/preproduction/bar-observation/manifest.json')).json();
 const batch=await Promise.all(['expo-kitchen','diner-encounter','radio-bedroom','westview-dinner','restored-school'].map(async n=>(await fetch('../assets/preproduction/'+n+'/manifest.json')).json()));
 const a=[...manifest.assets,extra,workshop,asgard,wakanda,manhattan,cave,severed,armor,framed,press,road,replacement,sculpt,awards,evidenceTable,sealed,apartment,factory,campus,storm,bar,...batch].find(x=>x.id===id);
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
 if(['workshop_replacement_v1','workshop_sculpt_v1'].includes(id)){r.lampPos=M.sub([-1,3.4,4.1],c);r.lampPower=4}
 if(id==='stark_sealed_prop_v1'){r.lampPos=M.sub([1,1,1.5],c);r.lampPower=2.8}
 if(id==='stark_evidence_table_v1'){r.lampPos=M.sub([0,1.7,1],c);r.lampPower=1.8}
 if(id==='stark_awards_hall_v1'){r.lampPos=M.sub([0,5,-7],c);r.lampPower=5}
 if(id==='stark_press_room_v1'){r.lampPos=M.sub([0,4,-4],c);r.lampPower=2.8}
 if(id==='framed_reactor_v1'){r.lampPos=M.sub([0,3.1,-2.8],c);r.lampPower=4}
 if(['stark_cave_device_v1','stark_cave_armor_v1'].includes(id)){r.lampPos=M.sub(id==='stark_cave_armor_v1'?[-2.9,2.6,-6.5]:[-2.1,2.6,.0],c);r.lampPower=5;document.body.style.background='#1d1712'}
 if(id==='stark_roadside_v1'){r.fogDensity=.004;r.fogColor=[.76,.66,.54];document.body.style.background='linear-gradient(#607d98,#dbc5a8 68%,#b09a7d)'}
 const batchLamps={expo_kitchen_v1:[0,3,-.7],diner_encounter_v1:[0,3.2,0],radio_bedroom_v1:[0,2.8,-1.9],westview_dinner_v1:[0,2.9,-1],restored_school_v1:[0,3.5,-2]};
 if(batchLamps[id]){r.lampPos=M.sub(batchLamps[id],c);r.lampPower=5;document.body.style.background='#241a13'}
 if(id==='bar_observation_v1'){r.lampPos=M.sub([0,3.3,-3],c);r.lampPower=6;document.body.style.background='#21160f'}
 if(id==='storm_shelter_v1'){r.lampPos=M.sub([0,4,8],c);r.lampColor=[.53,.72,1];r.lampPower=16;r.fogDensity=.012;r.fogColor=[.50,.60,.68];document.body.style.background='linear-gradient(#52677b,#a4b0b5)'}
 if(id==='campus_recognition_v1'){r.fogDensity=.008;r.fogColor=[.68,.74,.76];document.body.style.background='linear-gradient(#7895aa,#d6c9ae)'}
 if(['asgard_arrival_v2','wakanda_valley_v2','manhattan_2012_v2','asgard_severed_v1'].includes(id)){
  r.fogDensity=.0025;r.fogColor=[.65,.75,.80];
  document.body.style.background='linear-gradient(180deg,#516d88 0%,#a9c2cc 48%,#e2c5a2 75%,#8296a3 100%)';
 }
 const contracts=await (await fetch('scenes.json')).json();
 const sceneKey=new URLSearchParams(location.search).get('scene')||id,contract=contracts[sceneKey];
 if(contract?.assetId&&contract.assetId!==id)throw Error('Scene and asset mismatch');
 let eye=[Math.sin(angle)*rad*2.65,rad*.75,Math.cos(angle)*rad*2.65], target=[0,0,0];
 if(contract){eye=M.sub(contract.keys[0].eye,c);target=M.sub(contract.keys[0].target,c);
 const frameParam=new URLSearchParams(location.search).get('frame');
 if(frameParam!==null){let f=Number(frameParam);if(!Number.isInteger(f)||f<0||f>=contract.keys.length)throw Error('Invalid frame');eye=M.sub(contract.keys[f].eye,c);target=M.sub(contract.keys[f].target,c)}
 if(angle&&id==='stark_cave_device_v1'){eye=M.sub([1,2,1.5],c);target=M.sub([-2.8,1.1,0],c)}
 if(angle&&id==='severed_causeway_v1'){eye=M.sub([24,13,8],c);target=M.sub([0,0,4],c)}
 if(angle&&id==='manhattan_2012_v2'){eye=M.sub([30,23,34],c);target=M.sub([5,12,-12],c)}
 if(angle&&id==='wakanda_valley_v2'){eye=M.sub([21,5,4],c);target=M.sub([7,4,-13],c)}
 if(angle&&id==='asgard_arrival_v2'){eye=M.sub([29,12,-7],c);target=M.sub([0,3,-22],c)}
 if(angle&&id==='stark_workshop_study_v1'){eye=M.sub([-4,2.4,4],c);target=M.sub([0,1.2,-2.6],c)}}
 function draw(){calls=0;r.draw(eye,target);}
 draw();
 const setMorph=v=>{if(id!=='bruce_apartment_v1'||!Number.isFinite(v)||v<0||v>1)throw Error('Invalid morph');r.morph=v;r.shadowDirty=true;draw()};
 window.study={id,eye,setMorph,pose:()=>({eye:eye.slice(),target:target.slice()}),setPose:(p)=>{if(!p||![...p.eye,...p.target].every(Number.isFinite))throw Error('Invalid pose');eye=p.eye.slice();target=p.target.slice();draw()},renderer:r,draw,evidence(){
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
 const initial=eye.slice(),initialTarget=target.slice();let drag=null,token=0,disclosure=null,breathToken=0;const initialLamp=r.lampPower;
 const canvas=r.canvas;
 const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
 panel.querySelector('#reset').onclick=()=>{breathToken++;r.rainTime=0;if(disclosure)disclosure.hidden=true;if(id==='bruce_apartment_v1')setMorph(0);r.lampPower=initialLamp;token++;eye=initial.slice();target=initialTarget.slice();draw()};
 panel.querySelector('#wire').onchange=e=>{r.wire=e.target.checked;draw()};
 panel.querySelector('#play').onclick=()=>{
  const my=++token,start=performance.now(),from=eye.slice(),at=target.slice();
  if(matchMedia('(prefers-reduced-motion: reduce)').matches){eye=initial.slice();target=initialTarget.slice();draw();return}
  const keys=contract?[{time:0,e:from,t:at},...contract.keys.slice(1).map(k=>({time:k.time,e:M.sub(k.eye,c),t:M.sub(k.target,c)}))]:[{time:0,e:from,t:at},{time:2,e:[rad*.8,rad*.35,rad*1.4],t:[0,0,0]},{time:4,e:[rad*.35,rad*.25,rad*.9],t:[0,0,0]}];
  function frame(now){
   if(my!==token)return;
   let seconds=Math.max(0,Math.min(keys.at(-1).time,(now-start)/1000));
   let j=keys.findIndex(k=>k.time>=seconds);j=Math.max(1,j<0?keys.length-1:j);
   let a=keys[j-1],b=keys[j],v=Math.max(0,Math.min(1,(seconds-a.time)/(b.time-a.time)));
   v=v*v*(3-2*v);eye=mix(a.e,b.e,v);target=mix(a.t,b.t,v);draw();
   if(seconds<keys.at(-1).time)requestAnimationFrame(frame)
  }requestAnimationFrame(frame)
 };
 if(id==='storm_shelter_v1'){
  const rain=document.createElement('button');rain.textContent='Play storm study';panel.append(rain);
  rain.onclick=()=>{
   const my=++breathToken,start=performance.now();
   if(matchMedia('(prefers-reduced-motion: reduce)').matches){r.rainTime=.7;draw();return}
   function tick(now){if(my!==breathToken)return;r.rainTime=Math.min(5,(now-start)/1000);draw();if(r.rainTime<5)requestAnimationFrame(tick)}
   requestAnimationFrame(tick)
  };
 }
 if(id==='bruce_apartment_v1'){
  const breathe=document.createElement('button');breathe.textContent='Play breathing study';panel.append(breathe);
  breathe.onclick=()=>{
   const my=++breathToken;
   if(matchMedia('(prefers-reduced-motion: reduce)').matches){setMorph(.5);return}
   const start=performance.now();
   function tick(now){if(my!==breathToken)return;const t=Math.min(1,(now-start)/4000);setMorph((1-Math.cos(t*Math.PI*2))*.5);if(t<1)requestAnimationFrame(tick)}
   requestAnimationFrame(tick);
  };
 }
 if(contract?.compareAsset){
  const cmp=document.createElement('button');cmp.textContent='Compare intact';panel.append(cmp);
  let before=null,showBefore=false;
  cmp.onclick=async()=>{
   const my=++token;cmp.disabled=true;
   try{
    if(!before){const other=await (await fetch('../assets/preproduction/asgard/manifest.json')).json();before={asset:other,mesh:await r.load(other),matrix:M.model(c.map(x=>-x)),center:[0,0,0]}}
    if(my!==token)return;
    showBefore=!showBefore;r.set([showBefore?before:{asset:a,mesh,matrix:M.model(c.map(x=>-x)),center:[0,0,0]}],rad);
    cmp.textContent=showBefore?'Compare severed':'Compare intact';draw();
   }finally{cmp.disabled=false}
  };
 }
 if(contract?.interaction){
  const inspect=document.createElement('button');inspect.textContent=contract.interaction.label;panel.append(inspect);
  inspect.onclick=()=>{token++;eye=M.sub(contract.interaction.eye,c);target=M.sub(contract.interaction.target,c);if(disclosure)disclosure.hidden=false;if(Number.isFinite(contract.interaction.lightPower))r.lampPower=contract.interaction.lightPower;draw()};
  if(contract.interaction.reveal){disclosure=document.createElement('p');disclosure.hidden=true;disclosure.setAttribute('role','status');disclosure.textContent=contract.interaction.reveal;panel.append(disclosure);inspect.setAttribute('aria-label',contract.interaction.label)}
 }
 canvas.onpointerdown=e=>{token++;drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)};
 canvas.onpointermove=e=>{if(!drag)return;let d=M.sub(eye,target),rad=Math.hypot(...d),az=Math.atan2(d[0],d[2])-(e.clientX-drag[0])*.008,el=Math.max(-1.35,Math.min(1.35,Math.asin(d[1]/rad)+(e.clientY-drag[1])*.007));eye=M.add(target,[rad*Math.cos(el)*Math.sin(az),rad*Math.sin(el),rad*Math.cos(el)*Math.cos(az)]);drag=[e.clientX,e.clientY];draw()};
 canvas.onpointerup=canvas.onpointercancel=()=>drag=null;
 canvas.onwheel=e=>{e.preventDefault();token++;let d=M.sub(eye,target),n=Math.hypot(...d),v=Math.max(.15*r.radius,Math.min(8*r.radius,n*Math.exp(e.deltaY*.001)));eye=M.add(target,M.scale(d,v/n));draw()};
 }
 window.studyReady=true;
})().catch(e=>{document.querySelector('#err').textContent=e.stack;window.studyError=e.message});
