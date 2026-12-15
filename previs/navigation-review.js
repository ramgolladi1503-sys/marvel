'use strict';
(async()=>{
 const $=id=>document.getElementById(id),stage=$('stage');
 const get=async p=>{let r=await fetch(p);if(!r.ok)throw Error('Contract unavailable');return r.json()};
 const [screens,edges,registry,cin]=await Promise.all([
  get('../docs/preproduction/SCREEN_MANIFEST.json'),get('../docs/preproduction/TRANSITIONS.json'),
  get('../data/r6_shooting_registry.json'),get('../docs/preproduction/CINEMATIC_INDEX.json')]);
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
   let duration=$('reduced').checked?0:Math.min(e.duration_ms,5000),spatialPlayed=false;
   // The review uses the captured 2D board transition.
   const next=await load(boardUrl(e.destination));
   if(spatialPlayed)duration=0;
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
 addEventListener('message',event=>{
  if(event.origin!==location.origin||event.source!==frame.contentWindow||event.data?.type!=='loreverse-edge')return;
  if(typeof event.data.id==='string')navigate(event.data.id);
 });
 $('screen').onchange=()=>jump($('screen').value);
 $('spatial').textContent='Open cinematic review';
 $('spatial').onclick=async()=>{
  const storyStates=['13','14','15','16','17','18','19','20','21','23','24','25','28'];
  let url='../cinematic/index.html';
  if(storyStates.includes(state)){
   if(!grants.has(selected)){status('Title permission required for story studies.');return}
   const candidates=Object.values(cin.events).filter(e=>e.unit===selected&&e.art.length);
   if(!candidates.length){status('No reviewed diorama for this title yet.');return}
   const chooser=document.createElement('select');
   candidates.forEach(e=>{let o=document.createElement('option');o.value=e.id;o.textContent=e.id;chooser.append(o)});
   const b=document.createElement('button');b.textContent='Open scene';
   b.onclick=()=>window.open(url+'?event='+encodeURIComponent(chooser.value),'_blank','noopener');
   $('choices').append(chooser,b);return;
  }
  const realm=state==='35'?'wakanda':state==='08'?'manhattan-2012':'asgard';
  window.open(url+'?world='+realm,'_blank','noopener');
 };
 $('board').onclick=()=>jump(state);
 // Explicit permission actions used by the review controls.
 window.navReview={navigate,jump,state:()=>state,grant:id=>{if(titles.some(t=>t.id===id))grants.add(id)},select:id=>{selected=id;$('title').value=id},isBusy:()=>busy};
 const initial=new URLSearchParams(location.search).get('screen');if(screen(initial))state=initial;
 frame.src=boardUrl(state);update();status('Review ready');
})().catch(e=>document.getElementById('status').textContent=e.message);
