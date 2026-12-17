import {scenePreview} from '../scene-preview.js';
const $=s=>document.querySelector(s);
const screens=await (await fetch('./source.json')).json();
const ids=Object.keys(screens).sort();
let screen=ids.includes(new URLSearchParams(location.search).get('screen'))?new URLSearchParams(location.search).get('screen'):'16';
let playing=false, progress=0, state='Before', timer=null, preview=null;
const eventId=new URLSearchParams(location.search).get('event')||'w39.1-1';
const el=(tag,text,cls)=>{let n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
const btn=(text,fn,primary=false)=>{let n=el('button',text,primary?'primary':'');n.onclick=fn;return n};
const panel=$('#panel');
function stop(){playing=false;clearInterval(timer);preview?.pause()}
function go(id){
 if(id==='33'&&preview){
  const snapshot=preview.snapshot();
  if(snapshot)try{sessionStorage.setItem('loreverse-study-camera',JSON.stringify(snapshot))}catch{}
 }
 stop();
 if(screens[id]){screen=id;history.replaceState(null,'','?screen='+id+'&event='+encodeURIComponent(eventId));render();return}
 const modules={'19':'discovery','20':'discovery','21':'discovery','25':'discovery','27':'discovery',
  '24':'entry','33':'entry','06':'atlas','13':'routes','31':'types'};
 if(modules[id]){
  const route=eventId.replace(/-s?\d+$/,'');
  location.href='../screen-composition-'+modules[id]+'/?screen='+id+'&route='+encodeURIComponent(route)+'&event='+encodeURIComponent(eventId);return
 }
 location.href='../../../docs/preproduction/screens/'+id+'/study.html';
}
function heading(t,sub){panel.append(el('h2',t),el('p',sub,'muted'))}
function actions(items){let row=el('div',undefined,'actions');for(let [label,fn,primary] of items)row.append(btn(label,fn,primary));panel.append(row)}
function slate(label){let frame=el('div',label,'slate');panel.append(frame);return frame}
function render(){
 document.body.dataset.screen=screen;
 if(preview){preview.dispose();preview=null}
 $('#tabs').replaceChildren(...ids.map(id=>{let b=btn(id,()=>go(id));b.setAttribute('aria-current',String(id===screen));return b}));
 $('#kicker').textContent='SCREEN '+screen;$('#title').textContent=screens[screen].title;$('#description').textContent=screens[screen].visual;panel.replaceChildren();panel.className='panel';
 if(screen==='16'){
  heading('Directed movement','Proposed camera motion over held geometry.');
  preview=scenePreview(eventId);panel.append(preview.host);
  let meter=el('input');meter.type='range';meter.min=0;meter.max=100;meter.value=0;meter.setAttribute('aria-label','Shot progress');meter.disabled=true;panel.append(meter);
  let out=el('output','Progress 0%');panel.append(out);
  const play=btn('Play / pause',()=>{if(playing){stop();return}playing=preview.play()},true);play.disabled=true;
  preview.host.addEventListener('preview-ready',()=>{play.disabled=false;meter.disabled=false;
   if(new URLSearchParams(location.search).get('resume')==='1'){
    try{const saved=JSON.parse(sessionStorage.getItem('loreverse-study-camera'));
     if(preview.restore(saved)){out.textContent='Restored camera frame'}
    }catch{}
   }
   if(new URLSearchParams(location.search).get('play')==='1'&&!matchMedia('(prefers-reduced-motion: reduce)').matches)playing=preview.play()});
  preview.host.addEventListener('preview-progress',e=>{meter.value=Math.round(100*e.detail.time/e.detail.duration);out.textContent='Progress '+meter.value+'%'});
  preview.host.addEventListener('preview-ended',()=>{playing=false;meter.value=100;out.textContent='Progress 100%'});
  meter.oninput=()=>{stop();let fraction=Number(meter.value)/100;
   // The preview supplies a normalized seek for the authored rail.
   preview.seekFraction(fraction);out.textContent='Progress '+meter.value+'%'};
  let row=el('div',undefined,'actions');row.append(play,btn('Discover',()=>{preview.focus();go('17')}),btn('Next story beat',()=>go('19')),btn('Back',()=>go('33')));panel.append(row);
 }
 if(screen==='17'){
  heading('Object inspection','Context remains visible where available. Object-specific geometry requires review.');
  preview=scenePreview(eventId);panel.append(preview.host);
  slate('OBJECT STUDY UNAVAILABLE');
  panel.append(el('p','Significance and history require source review.','muted'));
  actions([['Reveal significance',()=>go('18'),true],['Artifact history',()=>go('24')],['Evidence',()=>go('28')],['Close',()=>go('16')]]);
 }
 if(screen==='18'){
  heading('Historical consequence','Compare aligned states where a source-matched pair exists.');
  preview=scenePreview(eventId,()=>{},{requireStates:true});panel.append(preview.host);
  const tabs=el('div',undefined,'actions'),out=el('output','State pair pending');panel.append(tabs,out);
  let buttons=[];
  for(let i=0;i<2;i++){let b=btn('State '+(i===0?'A':'B'),async()=>{
   if(await preview.compare(i)){out.textContent=preview.stateLabels()[i];buttons.forEach((x,j)=>x.setAttribute('aria-pressed',String(i===j)))}
   else out.textContent='Comparison unavailable';
  });b.disabled=true;buttons.push(b);tabs.append(b)}
  preview.host.addEventListener('preview-ready',()=>{
   const labels=preview.stateLabels();buttons.forEach((b,i)=>{b.disabled=false;b.textContent=labels[i]});
   out.textContent=labels[0];
  });
  actions([['Next',()=>go('19'),true],['Related timeline',()=>go('25')],['Back',()=>go('17')]]);
 }
 if(screen==='28'){
  heading('Source and evidence','Evidence for the held composition study.');
  for(let [label,value] of [['Event ID','w39.1-1'],['Source contract','R15 scene contracts'],['Visual status','Held illustrative study'],['Geometry','Unverified']]){
   let row=el('div',undefined,'row');row.append(el('span',label),el('span',value,'muted'));panel.append(row)
  }
  let a=el('a','Open source contract');a.href='../../../data/R15_scene_contracts.json';panel.append(a);
  actions([['Close',()=>go('17'),true],['Back to scene',()=>go('16')]]);
 }
 if(screen==='29'){
  heading('Chapter summary','Progress is available only for the current study session.');
  slate('FINAL FRAME · NOT PRODUCED');
  panel.append(el('p','No completed chapter recorded.','muted'));
  actions([['Related route',()=>go('27'),true],['Atlas',()=>go('06')],['Replay',()=>go('13')]]);
 }
 if(screen==='32'){
  heading('Scene unavailable','This scene has no verified production asset.');
  slate('UNBUILT / UNVERIFIED');
  panel.append(el('p','Source details remain hidden until permission is granted.','muted'));
  actions([['Evidence',()=>go('28'),true],['Next',()=>go('19')],['Back',()=>go('33')]]);
 }
}
render();
