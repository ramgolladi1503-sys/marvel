'use strict';
(async()=>{
const root=new URL('../../../',location.href), manifest=await (await fetch('manifest.json')).json();
if(!manifest.eventId||manifest.transition!=='cut'||manifest.shots.length!==2)throw Error('Invalid sequence');
document.querySelector('#sequence-title').textContent=manifest.title+' · '+manifest.eventId;
const canvas=document.querySelector('canvas'), renderer=new Renderer(canvas);
const cache=new Map(), status=document.querySelector('#status'), seek=document.querySelector('#seek');
const play=document.querySelector('#play'), reduce=matchMedia('(prefers-reduced-motion: reduce)');
const duration=manifest.shots.reduce((n,s)=>n+s.duration,0), cut=manifest.shots[0].duration;
seek.max=duration;
let time=0, active=-1, playing=false, frame=0, previous=0, request=0, eye=[0,0,0], current;
let soundEnabled=false, audio=null;
const soundButton=document.querySelector('#sound');
function syncAudio(){
 if(!audio)return;
 if(!playing||!soundEnabled){audio.pause();return}
 if(Math.abs(audio.currentTime-time)>.12)audio.currentTime=time;
 if(audio.paused)audio.play().catch(()=>{
  soundEnabled=false;soundButton.textContent='Sound off';soundButton.setAttribute('aria-pressed','false');
  status.textContent='Score playback unavailable';
 });
}
soundButton.hidden=!manifest.audio;
soundButton.onclick=async()=>{
 if(soundEnabled){soundEnabled=false;syncAudio();soundButton.textContent='Sound off';soundButton.setAttribute('aria-pressed','false');return}
 soundButton.disabled=true;
 try{
  if(!audio){const data=await bytes(manifest.audio);audio=new Audio(URL.createObjectURL(new Blob([data],{type:'audio/wav'})));audio.preload='auto'}
  soundEnabled=true;soundButton.textContent='Sound on';soundButton.setAttribute('aria-pressed','true');syncAudio();
 }catch(e){status.textContent=e.message}
 finally{soundButton.disabled=false}
};
async function bytes(entry){
 const response=await fetch(new URL(entry.path,root));
 if(!response.ok)throw Error('Asset unavailable');
 const data=await response.arrayBuffer();
 const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',data))].map(n=>n.toString(16).padStart(2,'0')).join('');
 if(hash!==entry.sha256)throw Error('Asset integrity mismatch');
 return data;
}
window.loadAssetBytes=asset=>bytes(manifest.shots[asset.index].files['webgl.glb']);
async function load(index){
 if(cache.has(index))return cache.get(index);
 const shot=manifest.shots[index];
 const parse=async name=>JSON.parse(new TextDecoder().decode(await bytes(shot.files[name])));
 const [meta,rail,source]=await Promise.all([parse('webgl.json'),parse('camera.json'),parse('source.json')]);
 if(rail.eventId!==shot.eventId||source.eventId!==shot.eventId||meta.sourceId!==shot.eventId)throw Error('Source mismatch');
 const asset={id:shot.study,index}, mesh=await renderer.load(asset);
 const b=meta.bounds,center=b.min.map((v,i)=>(v+b.max[i])/2);
 const radius=Math.hypot(...b.max.map((v,i)=>(v-b.min[i])/2));
 const data={asset,mesh,center,radius,rail};cache.set(index,data);return data;
}
function draw(){
 if(!current)return;
 const {rail,center,radius}=current;
 const shot=manifest.shots[active];
 const elapsed=Math.max(0,Math.min(shot.duration,time-(active?cut:0)));
 const local=(shot.railStart||0)+elapsed/shot.duration*shot.railDuration;
 let i=rail.keys.findIndex(k=>k.time>=local);i=Math.max(1,i);
 const a=rail.keys[i-1],b=rail.keys[i];
 let u=Math.max(0,Math.min(1,(local-a.time)/(b.time-a.time)));u=u*u*(3-2*u);
 const mix=(x,y)=>x+(y-x)*u, az=mix(a.az,b.az),el=mix(a.el,b.el),dist=radius*mix(a.radius,b.radius);
 const target=M.sub(a.target.map((v,j)=>mix(v,b.target[j])),center);
 eye=M.add(target,[Math.cos(el)*Math.sin(az)*dist,Math.sin(el)*dist,Math.cos(el)*Math.cos(az)*dist]);
 renderer.draw(eye,target);
 seek.value=time;
 status.textContent=manifest.shots[active].label+' · '+time.toFixed(1)+' s · '+renderer.triangles+' triangles';
}
async function position(t){
 time=Math.max(0,Math.min(duration,t));
 const index=time>=cut?1:0, token=++request;
 if(index!==active){
  const data=await load(index);
  if(token!==request)return false;
  active=index;current=data;
  renderer.set([{asset:data.asset,mesh:data.mesh,matrix:M.model(data.center.map(v=>-v))}],data.radius);
  renderer.fov=.78;
 }
 draw();if(playing)syncAudio();return true;
}
function stop(){playing=false;syncAudio();cancelAnimationFrame(frame);play.textContent='Play sequence';previous=0}
function fail(error){stop();status.textContent=error.message;play.disabled=true}
async function tick(now){
 if(!playing)return;
 if(!previous)previous=now;
 const next=Math.min(duration,time+(now-previous)/1000);previous=now;
 try{
  if(!await position(next)||!playing)return;
  previous=performance.now();
  if(time>=duration){stop();return}
  frame=requestAnimationFrame(tick);
 }catch(e){fail(e)}
}
play.onclick=()=>{
 if(playing){stop();return}
 if(reduce.matches){position(time<cut?cut:duration).catch(fail);return}
 const begin=time>=duration?0:time;
 position(begin).then(ok=>{if(!ok)return;playing=true;syncAudio();play.textContent='Pause';frame=requestAnimationFrame(tick)}).catch(fail);
};
document.querySelector('#reset').onclick=()=>{stop();position(0).catch(fail)};
document.querySelector('#shot0').onclick=()=>{stop();position(0).catch(fail)};
document.querySelector('#shot1').onclick=()=>{stop();position(cut).catch(fail)};
seek.oninput=()=>{stop();position(Number(seek.value)).catch(fail)};
window.sequenceState=()=>({active,time,eye:eye.slice(),triangles:renderer.triangles,glError:renderer.g.getError(),soundEnabled,audioPlaying:!!audio&&!audio.paused});
window.sequenceEvidence=()=>{
 draw();const g=renderer.g,p=new Uint8Array(canvas.width*canvas.height*4);
 g.readPixels(0,0,canvas.width,canvas.height,g.RGBA,g.UNSIGNED_BYTE,p);
 let visiblePixels=0;for(let i=3;i<p.length;i+=4)if(p[i])visiblePixels++;
 return {...window.sequenceState(),visiblePixels};
};
new ResizeObserver(draw).observe(canvas);
await position(0);window.sequenceReady=true;
})().catch(e=>document.querySelector('#status').textContent=e.message);
