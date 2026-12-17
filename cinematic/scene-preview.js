// Local, permission-gated preview of an indexed spatial study.
const root=new URL('../',import.meta.url);
const element=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
const button=(text,fn)=>{const n=element('button',text);n.type='button';n.onclick=fn;return n};
function permissions(){
 try{const x=JSON.parse(sessionStorage.getItem('loreverse-study-titles'))||{};return {...x,allowed:Array.isArray(x.allowed)?x.allowed:[]}}
 catch{return {allowed:[]}}
}
export function scenePreview(eventId,onStatus=()=>{},options={}){
 const host=element('section',undefined,'spatial-preview'),status=element('p','Loading preview index','preview-status');
 status.setAttribute('role','status');host.append(status);
 let frame=null,disposed=false,animation=0,playing=false,time=0,duration=0,ready=false,labels=null;
 const notify=text=>{status.textContent=text;onStatus(text)};
 const stop=()=>{playing=false;cancelAnimationFrame(animation)};
 function seek(t){
  if(!ready)return;
  time=Math.max(0,Math.min(duration,t));
  const win=frame.contentWindow,pose=win.studySeek(time);
  const aspect=win.innerWidth/Math.max(1,win.innerHeight);
  if(aspect<1&&pose&&win.studyRestore)win.studyRestore({...pose,dist:pose.dist/Math.max(.45,aspect)});
 }
 function play(){
  if(!ready)return false;
  if(playing){stop();return false}
  if(matchMedia('(prefers-reduced-motion: reduce)').matches){seek(duration);
   host.dispatchEvent(new CustomEvent('preview-progress',{detail:{time:duration,duration}}));
   host.dispatchEvent(new Event('preview-ended'));return false}
  if(time>=duration)seek(0);
  playing=true;let last=performance.now();
  const tick=now=>{if(!playing||disposed)return;time=Math.min(duration,time+(now-last)/1000);last=now;
   seek(time);host.dispatchEvent(new CustomEvent('preview-progress',{detail:{time,duration}}));
   if(time<duration)animation=requestAnimationFrame(tick);else{playing=false;host.dispatchEvent(new Event('preview-ended'))}};
  animation=requestAnimationFrame(tick);return true;
 }
 function focus(){if(ready){stop();frame.contentDocument.querySelector('button[aria-label]')?.click()}}
 function reset(){stop();if(ready)seek(0)}
 async function open(item){
  if(disposed)return;
  host.querySelector('.preview-gate')?.remove();notify('Loading held geometry');
  frame=element('iframe');frame.title='Held spatial study';frame.className='preview-frame';
  frame.onload=async()=>{
   for(let i=0;i<300&&!disposed;i++){
    if(frame.contentWindow?.studyReady)break;
    await new Promise(r=>setTimeout(r,100));
   }
   if(disposed)return;
   if(!frame.contentWindow?.studyReady){notify('Geometry unavailable · study held');frame.remove();ready=false;return}
   try{
    const response=await fetch(new URL(item.camera,root));
    if(!response.ok)throw Error('Camera unavailable');
    const data=await response.json(),rail=data.keys?data:data[item.study];
    if(rail.eventId!==eventId)throw Error('Camera source mismatch');
    duration=rail.keys.at(-1).time;ready=true;seek(0);
    const style=frame.contentDocument.createElement('style');style.textContent='aside{display:none!important}';
    frame.contentDocument.head.append(style);
    notify('Held spatial study · '+eventId+' · visual review required');
    labels=item.states;
    host.dispatchEvent(new Event('preview-ready'));
   }catch(e){notify('Preview unavailable · '+e.message);frame.remove()}
  };
  frame.src=new URL('studies/'+item.study+'/view.html',root);host.prepend(frame);
 }
 (async()=>{
  const response=await fetch(new URL('cinematic/scene-preview-map.json',root));
  if(!response.ok)throw Error('Preview index unavailable');
  const map=await response.json(),item=map.events[eventId];
  if(disposed)return;
  if(!item){notify('Geometry unavailable · event remains held');return}
  if(options.requireStates&&!item.states){notify('State comparison unavailable · independently verified states required');return}
  if(permissions().allowed.includes(item.unit)){await open(item);return}
  notify('Title permission required before loading geometry');
  const gate=element('div',undefined,'preview-gate');
  gate.append(button('Allow '+item.title,()=>{
   const p=permissions();p.allowed=[...new Set([...p.allowed,item.unit])];
   try{sessionStorage.setItem('loreverse-study-titles',JSON.stringify(p))}catch{}
   open(item);
  }));host.append(gate);
 })().catch(e=>notify('Preview unavailable · '+e.message));
 async function compare(index){
  if(!ready||!labels||index<0||index>1)return false;
  const win=frame.contentWindow,button=frame.contentDocument.querySelector('#state');
  if(!button||!win.studyState)return false;
  const first=win.studyState();
  const initial=frame.dataset.initialState||first;frame.dataset.initialState=initial;
  if((index===0&&first!==initial)||(index===1&&first===initial)){
   button.click();
   for(let i=0;i<600&&win.studyState()===first;i++)await new Promise(r=>setTimeout(r,100));
  }
  return win.studyState()!==first||(index===0&&win.studyState()===initial)||(index===1&&win.studyState()!==initial);
 }
 function snapshot(){
  if(!ready)return null;
  const win=frame.contentWindow;
  return {version:1,eventId,time,pose:win.studyPose(),aspect:win.innerWidth/Math.max(1,win.innerHeight)};
 }
 function restore(saved){
  if(!ready||saved?.version!==1||saved.eventId!==eventId)return false;
  const p=saved.pose;
  if(!p||![p.az,p.el,p.dist,saved.time,saved.aspect,...(p.target||[])].every(Number.isFinite)
   ||p.target?.length!==3||p.dist<=0||saved.aspect<=0)return false;
  stop();time=Math.max(0,Math.min(duration,saved.time));
  const win=frame.contentWindow,aspect=win.innerWidth/Math.max(1,win.innerHeight);
  const factor=Math.max(1,1/Math.max(.45,aspect))/Math.max(1,1/Math.max(.45,saved.aspect));
  win.studyRestore({...p,dist:p.dist*factor});
  host.dispatchEvent(new CustomEvent('preview-progress',{detail:{time,duration}}));return true;
 }
 return {host,play,pause:stop,focus,reset,seek,compare,snapshot,restore,stateLabels:()=>labels,seekFraction:f=>seek(duration*Math.max(0,Math.min(1,f))),isReady:()=>ready,
  evidence:()=>ready?frame.contentWindow.studyEvidence():null,
  dispose(){disposed=true;stop();frame?.remove()}};
}
