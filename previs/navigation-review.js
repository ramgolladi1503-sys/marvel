'use strict';
(async()=>{
 const $=id=>document.getElementById(id),stage=$('stage');
 const get=async p=>{let r=await fetch(p);if(!r.ok)throw Error('Contract unavailable');return r.json()};
 const [screens,edges,registry,diros]=await Promise.all([
  get('../docs/preproduction/SCREEN_MANIFEST.json'),get('../docs/preproduction/TRANSITIONS.json'),
  get('../data/r6_shooting_registry.json'),get('../docs/preproduction/DIORAMA_INDEX.json')]);
 const titles=registry.chapters,grants=new Set(),history=[];
 let state='01',busy=false,selected='',frame=$('current'),study=false,draft=new Set();
 const motion=matchMedia('(prefers-reduced-motion: reduce)');$('reduced').checked=motion.matches;
 const status=t=>$('status').textContent=t;
 const screen=id=>screens.find(s=>s.id===id);
 const boardUrl=id=>'../docs/preproduction/'+screen(id).board;
 function titleChoices(){
  $('permissions').replaceChildren();
  for(const t of titles){let l=document.createElement('label'),c=document.createElement('input');c.type='checkbox';c.checked=draft.has(t.id);
   c.onchange=()=>c.checked?draft.add(t.id):draft.delete(t.id);l.append(c,' '+t.title);$('permissions').append(l)}
 }
 titles.forEach(t=>{let o=document.createElement('option');o.value=t.id;o.textContent=t.title;$('title').append(o)});
 $('title').onchange=()=>selected=$('title').value;
 screens.forEach(s=>{let o=document.createElement('option');o.value=s.id;o.textContent=s.id+' · '+s.title;$('screen').append(o)});
 function update(){
  $('screen').value=state;$('permissions').hidden=state!=='04';
  if(state==='04'){draft=new Set(grants);titleChoices()}
  $('choices').replaceChildren();
  for(const e of edges.filter(e=>e.source===state)){
   let b=document.createElement('button');b.textContent=e.action+' → '+e.destination;
   b.onclick=()=>navigate(e.id);$('choices').append(b)
  }
 }
 function load(url){
  return new Promise((resolve,reject)=>{
   const f=document.createElement('iframe');f.title='Proposed destination';f.className='next';
   const timer=setTimeout(()=>{f.remove();reject(Error('Destination timed out'))},15000);
   f.onload=()=>{clearTimeout(timer);resolve(f)};f.onerror=()=>{clearTimeout(timer);f.remove();reject(Error('Destination failed'))};
   stage.append(f);f.src=url
  })
 }
 async function navigate(id){
  const e=edges.find(x=>x.id===id&&x.source===state);
  if(!e||busy)return false;
  if(e.mode==='consent'&&['15','18'].includes(e.destination)&&!grants.has(selected)){
   status('Select and grant the source title in Title permissions first.');return false
  }
  busy=true;status('Preparing '+e.destination);
  try{
   let duration=$('reduced').checked?0:Math.min(e.duration_ms,5000);
   // Play an actual spatial overview for the available realm transitions.
   if(duration&&e.mode==='rail'&&['07','09','10'].includes(state)){
    const folder=$('realm').value;
    const spatial=await load('../diorama/view.html?id='+folder+'&capture=1&auto=1&duration='+duration);
    try{
     const deadline=Date.now()+15000;
     while(!spatial.contentWindow.dioramaReady&&Date.now()<deadline)await new Promise(r=>setTimeout(r,50));
     if(!spatial.contentWindow.dioramaReady)throw Error('Spatial study unavailable');
     spatial.className='next ready';await new Promise(r=>setTimeout(r,duration));
    }finally{spatial.remove()}
    duration=0
   }
   const next=await load(boardUrl(e.destination));
   duration=$('reduced').checked?0:Math.min(e.duration_ms,5000);
   if(duration>0){next.classList.add('transition');next.style.setProperty('--duration',duration+'ms');
    await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));next.classList.add('ready');
    await new Promise(r=>setTimeout(r,duration))}
   if(state==='04'&&e.action==='Apply'){grants.clear();for(const id of draft)grants.add(id)}
   history.push(state);frame.remove();frame=next;frame.className='';frame.title='Current screen';state=e.destination;study=false;
   update();status(e.id+' · '+e.mode+' · '+duration+' ms');return true
  }catch(err){status(err.message);return false}finally{busy=false}
 }
 async function jump(id){
  if(!screen(id)||busy)return false;busy=true;
  try{const next=await load(boardUrl(id));frame.remove();frame=next;frame.className='';state=id;study=false;update();status('Reviewing '+id);return true}
  catch(e){status(e.message);return false}finally{busy=false}
 }
 $('screen').onchange=()=>jump($('screen').value);
 $('spatial').onclick=async()=>{
  // Select a title before exposing a story-linked scene.
  let candidates=Object.values(diros);
  if(['13','14','15','16','17','18','19','20','21','23','24','25','28'].includes(state)){
   if(!grants.has(selected)){status('Title permission required for story studies.');return}
   const chapter=titles.find(t=>t.id===selected),events=new Set([...(chapter?.story||[]),...(chapter?.observations||[])]);
   const sceneMap=await get('scenes.json');
   candidates=candidates.filter(v=>events.has(sceneMap[v.sourceId]?.eventId))
  }else{
   const map={'02':['asgard_arrival_v2','wakanda_valley_v2','manhattan_2012_v2'],'06':['asgard_arrival_v2','wakanda_valley_v2','manhattan_2012_v2'],'07':['asgard_arrival_v2'],'08':['manhattan_2012_v2','wakanda_valley_v2'],'09':['asgard_arrival_v2'],'10':['asgard_arrival_v2'],'11':['asgard_arrival_v2'],'35':['wakanda_valley_v2']};
   candidates=candidates.filter(v=>(map[state]||[]).includes(v.sourceId))
  }
  if(!candidates.length){status('No linked spatial study available.');return}
  let chooser=document.createElement('select');
  candidates.forEach(v=>{let o=document.createElement('option');o.value=v.folder;o.textContent=v.sourceId;chooser.append(o)});
  chooser.onchange=async()=>openStudy(chooser.value);$('choices').append(chooser);await openStudy(chooser.value)
 };
 async function openStudy(folder){
  if(busy)return;busy=true;
  try{let next=await load('../diorama/view.html?id='+encodeURIComponent(folder));frame.remove();frame=next;frame.className='';study=true;status('Spatial overview · '+folder)}
  catch(e){status(e.message)}finally{busy=false}
 }
 $('board').onclick=()=>jump(state);
 // Explicit permission actions used by the review controls.
 window.navReview={navigate,jump,state:()=>state,grant:id=>{if(titles.some(t=>t.id===id))grants.add(id)},select:id=>{selected=id;$('title').value=id},isBusy:()=>busy};
 frame.src=boardUrl(state);update();status('Review ready');
})().catch(e=>document.getElementById('status').textContent=e.message);
