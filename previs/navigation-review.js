'use strict';
(async()=>{
 const $=id=>document.getElementById(id),stage=$('stage');
 const get=async p=>{const r=await fetch(p,{signal:AbortSignal.timeout(20000)});if(!r.ok)throw Error('Contract unavailable');return r.json()};
 const [screens,edges,registry]=await Promise.all([
  get('../docs/preproduction/SCREEN_STUDIES.json'),get('../docs/preproduction/TRANSITIONS.json'),
  get('../data/r6_shooting_registry.json')]);
 const titles=new Map(registry.chapters.map(t=>[t.id,t])), grants=new Set(),history=[];
 const byId=new Map(screens.screens.map(s=>[s.screen,s]));
 const storyScreens=new Set(['15','16','17','18','19','20','21']);
 let state='01',selected='',busy=false,frame=$('current'),pending=null;
 const motion=matchMedia('(prefers-reduced-motion: reduce)');
 $('reduced').checked=motion.matches;
 const status=t=>$('status').textContent=t;
 const url=id=>'../docs/preproduction/screens/'+id+'/study.html';
 const titleName=id=>titles.get(id)?.title||id;
 function required(id){
  const units=new Set((byId.get(id)?.displayedArt||[]).map(a=>a.eventId?.split('-')[0]).filter(Boolean));
  if(storyScreens.has(id)&&selected)units.add(selected);
  return [...units].filter(id=>!grants.has(id));
 }
 function permission(id,mode,duration){
  if(storyScreens.has(id)&&!selected){status('Choose a source title before opening story studies.');return false}
  const missing=required(id);
  if(!missing.length){$('permissions').hidden=true;pending=null;return true}
  pending=id;const box=$('permissions');box.replaceChildren();box.hidden=false;
  const heading=document.createElement('p');heading.textContent='Grant permission for the displayed source titles to continue.';box.append(heading);
  const checks=[];
  for(const unit of missing){
   if(!titles.has(unit)){status('Unknown source title. Study remains locked.');return false}
   const l=document.createElement('label'),c=document.createElement('input');c.type='checkbox';checks.push(c);
   l.append(c,' '+titleName(unit));box.append(l);
  }
  const allow=document.createElement('button'),cancel=document.createElement('button');
  allow.textContent='Allow checked titles';allow.disabled=true;
  for(const c of checks)c.onchange=()=>allow.disabled=!checks.every(x=>x.checked);
  allow.onclick=()=>{if(!checks.every(c=>c.checked))return;missing.forEach(x=>grants.add(x));box.hidden=true;pending=null;go(id,mode,duration)};
  cancel.textContent='Cancel';cancel.onclick=()=>{box.hidden=true;pending=null;status('Permission request cancelled. Current screen retained.')};
  box.append(allow,' ',cancel);status('Source permission required.');return false;
 }
 for(const t of titles.values()){const o=document.createElement('option');o.value=t.id;o.textContent=t.title;$('title').append(o)}
 for(const s of byId.values()){const o=document.createElement('option');o.value=s.screen;o.textContent=s.screen;$('screen').append(o)}
 $('title').onchange=()=>{selected=$('title').value;status('Source title selected. Grant permission explicitly.')};
 $('grant').onclick=()=>{if(!titles.has(selected)){status('Choose a source title first.');return}grants.add(selected);status('Permission granted for '+titleName(selected))};
 function update(){
  $('screen').value=state;$('choices').replaceChildren();$('spatial-links').replaceChildren();
  for(const e of edges.filter(e=>e.source===state)){
   const b=document.createElement('button');b.textContent=e.action+' → '+e.destination;
   b.onclick=()=>navigate(e.id);$('choices').append(b);
  }
 }
 function snapshot(){
  try{return {id:state,scroll:frame.contentWindow.scrollY,focus:frame.contentDocument.activeElement?.dataset?.edge||null}}
  catch{return {id:state,scroll:0,focus:null}}
 }
 function load(id){
  return new Promise((resolve,reject)=>{
   const f=document.createElement('iframe');f.title='Proposed destination';f.className='next';
   const timer=setTimeout(()=>{f.remove();reject(Error('Destination timed out'))},15000);
   f.onload=()=>{clearTimeout(timer);
    try{if(!f.contentDocument?.querySelector('[data-edge]'))throw Error('Destination unavailable');resolve(f)}
    catch(e){f.remove();reject(e)}
   };
   f.onerror=()=>{clearTimeout(timer);f.remove();reject(Error('Destination unavailable'))};
   f.src=url(id);stage.append(f);
  });
 }
 const wait=ms=>new Promise(r=>setTimeout(r,ms));
 async function go(id,mode='cut',duration=0){
  if(!byId.has(id)||busy)return false;
  if(!permission(id,mode,duration)){ $('screen').value=state;return false }
  busy=true;const outgoing=snapshot();status('Preparing '+id);
  try{
   const next=await load(id);
   let restore=null;
   if(mode==='restore'){
    const index=history.findLastIndex(h=>h.id===id);
    if(index>=0){restore=history[index];history.splice(index)}
   }
   // These are interface transitions between 2D study boards.
   const ms=$('reduced').checked||motion.matches?0:Math.min(Math.max(duration,0),3000);
   if(ms>0&&['panel','rail','consent','recovery'].includes(mode)){
    next.classList.add(mode==='panel'?'panel':mode==='rail'?'rail':'fade','animate');
    next.style.setProperty('--duration',ms+'ms');
    await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
    next.classList.add('ready');await wait(ms);
   }
   if(!restore)history.push(outgoing);
   frame.remove();frame=next;frame.className='';frame.title='Current study screen';state=id;
   if(restore){try{frame.contentWindow.scrollTo(0,restore.scroll);
    if(restore.focus)frame.contentDocument.querySelector('[data-edge="'+CSS.escape(restore.focus)+'"]')?.focus()}catch{}}
   update();status(id+' · '+(mode==='rail'?'board zoom preview':mode==='restore'?(restore?'restored prior board position':'cut to requested board; no saved position'):mode==='panel'?'panel slide preview':mode+' · board routing'));
   return true
  }catch(e){status(e.message+' · Current board retained. Retry the action.');return false}
  finally{busy=false}
 }
 async function navigate(id){
  const e=edges.find(x=>x.id===id&&x.source===state);
  if(!e||busy)return false;
  if(state==='04'&&e.action==='Apply'){
   if(!titles.has(selected)){status('Choose a source title before applying permission.');return false}
   grants.add(selected);
  }
  return go(e.destination,e.mode,e.duration_ms)
 }
 async function jump(id){return go(id,'cut',0)}
 addEventListener('message',event=>{
  if(event.origin===location.origin&&event.source===frame.contentWindow&&event.data?.type==='loreverse-edge'&&typeof event.data.id==='string')navigate(event.data.id);
 });
 $('screen').onchange=()=>jump($('screen').value);
 $('board').onclick=()=>jump(state);
 $('spatial').onclick=async()=>{
  const links=$('spatial-links');links.replaceChildren();
  const hub=document.createElement('a');hub.href='../spatial/index.html';hub.target='_blank';hub.rel='noopener';hub.textContent='Open general spatial review hub';links.append(hub);
  if(!selected||!grants.has(selected)){status('General hub available. Grant a source title to see matching studies.');return}
  try{
   const manifest=await get('../spatial/manifest.json');
   const matches=manifest.studies.filter(s=>s.sourceLocators.some(l=>l.unit===selected));
   for(const s of matches){const a=document.createElement('a');a.href='../'+s.viewer.path;a.target='_blank';a.rel='noopener';
    a.textContent='Study · '+s.eventIds.join(', ');links.append(a)}
   status(matches.length?'Matching source studies listed.':'No spatial study linked to this title.');
  }catch{status('Spatial index unavailable.')}
 };
 window.navReview={navigate,jump,state:()=>state,isBusy:()=>busy,hasGrant:id=>grants.has(id)};
 const initial=new URLSearchParams(location.search).get('screen');
 if(initial&&initial!=='01'&&byId.has(initial)){await go(initial);if(state==='01')await go('01')}
 else await go('01');
})().catch(e=>document.getElementById('status').textContent=e.message);
