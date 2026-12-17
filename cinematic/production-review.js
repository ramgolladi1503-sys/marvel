'use strict';
(() => {
 const $=id=>document.getElementById(id), base='../docs/preproduction/production-review/';
 let catalog,path,scene,permitted=false,request=0,wantedEvent=null,mediaToken=0,audioRequest=0,mediaUrls=[],cutRun=0,cutFrame=0,cutState=null,cutAudio=null,symbolicIndex=null;
 const element=(tag,text)=>{const n=document.createElement(tag);n.textContent=text;return n};
 const link=(text,url)=>{const a=element('a',text);a.href=url;return a};
 const local=p=>'../'+p.split('/').map(encodeURIComponent).join('/');
 const get=async url=>{const r=await fetch(url,{signal:AbortSignal.timeout(30000)});if(!r.ok)throw Error('Review data unavailable');return r.json()};
 async function verified(url,expected){
  if(!/^[a-f0-9]{64}$/.test(expected))throw Error('Invalid evidence hash');
  const r=await fetch(url,{signal:AbortSignal.timeout(60000)});if(!r.ok)throw Error('Evidence unavailable');
  const bytes=await r.arrayBuffer(),hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))]
    .map(n=>n.toString(16).padStart(2,'0')).join('');
  if(hash!==expected)throw Error('Evidence hash mismatch');return bytes;
 }
 async function media(file,hash,type){
  const token=mediaToken,bytes=await verified(local(file),hash);
  if(token!==mediaToken)return null;
  const url=URL.createObjectURL(new Blob([bytes],{type}));mediaUrls.push(url);return url;
 }
 async function showImage(file,hash,label){
  try{const url=await media(file,hash,file.endsWith('.webp')?'image/webp':'image/png');
   if(url){$('image').alt=label;$('image').src=url;$('image').hidden=false;}
  }catch(e){$('visual-status').textContent=e.message;}
 }
 function stopCuts(){
  cutRun++;cancelAnimationFrame(cutFrame);cutState=null;
  $('cut-audio-status').textContent='';
  if(cutAudio){cutAudio.pause();cutAudio.removeAttribute("src");cutAudio.load();cutAudio=null;}
  $('play-cuts').textContent='Play framing cuts';$('play-cuts').disabled=!scene?.panels.some(p=>p.file);$('stop-cuts').disabled=true;
  $('cut-status').textContent='Framing cuts use 2D crops. Motion is limited to cuts.';
 }
 function clearMedia(){
  stopCuts();mediaToken++;audioRequest++;for(const url of mediaUrls)URL.revokeObjectURL(url);mediaUrls=[];
  $('image').hidden=true;$('image').removeAttribute('src');$('image').alt='';
  const a=$('audio');a.pause();a.removeAttribute('src');a.load();a.hidden=true;
  $('sound').disabled=false;$('reel').disabled=false;
 }
 function lock(){
  request++;path=null;scene=null;permitted=false;clearMedia();
  $('scene').hidden=true;$('scene-controls').hidden=true;$('gate').hidden=false;
  const p=catalog?.paths.find(p=>p.id===$('path').value);
  $('gate-text').textContent=p?'Allow '+p.title+' to reveal source beats and held studies.':'No story selected.';
  $('allow').disabled=!p;
 }
 function options(select,rows,label){
  select.replaceChildren(...rows.map(r=>{const o=element('option',label(r));o.value=r.id;return o}));
 }
 function paths(){
  const q=$('search').value.toLowerCase();
  const rows=catalog.paths.filter(p=>(p.id+' '+p.title).toLowerCase().includes(q));
  options($('path'),rows,p=>p.id+' · '+p.title);lock();
 }
 function showScene(){
  clearMedia();
  scene=path.events.find(e=>e.id===$('event').value);
  if(!scene){$('scene').hidden=true;return}
  const s=scene;
  $('scene').hidden=false;$('heading').textContent=s.id+' · '+s.kind;
  $('status').textContent=s.blocked?'Source policy hold · imagery withheld':'Private proposal · approval pending';
  $('source').textContent='Source page '+s.source.page+' · '+s.source.location+' · '+s.source.beat;
  const sourceUrl=new URL(s.source.url);
  $('source-link').hidden=sourceUrl.protocol!=='https:';
  if(sourceUrl.protocol==='https:')$('source-link').href=sourceUrl.href;
  const proposal=s.editorialProposal;
  $('reel').title=path.reelEditorialEvents?.length?'Includes editorial score studies for listed recap events.':'Uses the original proposed score library.';
  $('direction-status').textContent=proposal?'Editorial camera proposal · source and visual review pending.':
   'Source direction · '+(s.direction.opening.sourceStoryboardStatus||'Review required');
  $('sound-note').textContent=s.sound.editorialScore?proposal.sound+' Original timed score study. Listening and rights review remain pending.':proposal?proposal.sound+' This cue is proposed. The available score may differ.':
   'Available score is a private study. Listening and rights review remain pending.';
  $('beats').replaceChildren(...['opening','progression','ending'].map(k=>{
   const v=s.direction[k];return element('li',k+' '+v.time.join('–')+' s · '+(proposal?.[k]||v.direction));
  }));
  $('action').textContent=proposal?.interaction||s.interaction?.discover||s.direction.progression.visitorAction||'Visitor action requires review.';
  $('frames').replaceChildren();$('art-links').replaceChildren();
  for(const p of s.panels){
   if(!p.file)continue;
   const b=element('button','Show '+p.phase+' crop');
   b.onclick=()=>{stopCuts();showImage(p.file,p.sha256,s.id+' '+p.phase+' proposed crop')};
   $('frames').append(b);
  }
  $('play-cuts').disabled=!s.panels.some(p=>p.file);
  $('visual-status').textContent=s.blocked?'Image withheld by source policy.':s.panels.some(p=>p.file)?
   'Proposed framing crops · independent shots and source fidelity remain unapproved.':'No eligible framing crop is available.';
  for(const a of s.art){
   const b=element('button','Show source still · '+a.status+' · '+a.sha256.slice(0,10));
   b.onclick=()=>{stopCuts();showImage(a.file,a.sha256,s.id+' held source still')};$('art-links').append(b);
  }
  symbolicIndex ||= get('../docs/preproduction/SYMBOLIC_STUDIES.json').catch(()=>null);
  symbolicIndex.then(index=>{
   if(!permitted||scene!==s)return;
   const study=index?.studies[s.id];if(!study||study.unit!==path.id)return;
   const b=element('button','Show symbolic concept');
   b.onclick=()=>{stopCuts();showImage(study.file,study.sha256,s.id+' symbolic concept')};
   $('art-links').append(element('p','Symbolic concept · '+study.note+' Source fidelity and approval remain open.'),b);
  });
  $('assets').replaceChildren();
  for(const a of s.assets){
   const row=element('p',a.id+' · '+(a.declaredEventLink?'Declared event link':'Association requires review')+' · '+a.sha256.slice(0,10)+' ');
   row.append(link('Open legacy GLB',local(a.file)));$('assets').append(row);
  }
  if(!s.assets.length)$('assets').append(element('p','No declared asset association.'));
  $('spatial').replaceChildren();
  for(const st of s.spatial){
   const row=element('section', '');
   row.append(element('p',st.id+' · '+st.role+' · '+st.limitations.join(' ')),
    link('Open geometric viewer',local(st.viewer)), ' · ', link('Browser evidence',local(st.evidence)));
   if(st.asset)row.append(' · ',link('GLB',local(st.asset)),' · ',link('Camera contract',local(st.camera)));
   if(st.id==='restaurant-w6-s7-r2')row.append(' · ',link('Skinned blocking GLB',local('studies/restaurant-w6-s7-r2/rigged.glb')));
   if(st.id==='asgard-w4-9-r3')row.append(' · ',link('Compare Asgard states',local('cinematic/sequences/w4-9/index.html')));
   if(st.id==='newyork-w6-s8-r2')row.append(' · ',link('Play New York continuation',local('cinematic/sequences/w6-8/index.html')));
   if(st.id==='throne-w18-1')row.append(' · ',link('Play valley to throne sequence',local('cinematic/sequences/w18-1/index.html')));
   if(st.states)row.append(' · ',link('State asset contract',local(st.states)));
   for(const frame of st.frames||[]){
    const button=element('button','Show WebGL '+frame.phase+' · '+frame.time+' s');
    button.onclick=()=>{stopCuts();showImage(frame.file,frame.sha256,s.id+' WebGL '+frame.phase)};
    row.append(' ',button);
   }
   $('spatial').append(row);
  }
  if(!s.spatial.length)$('spatial').append(element('p','No linked geometric study or event-specific WebGL evidence.'));
  $('tools').replaceChildren(
    link('Atlas','index.html?event='+encodeURIComponent(s.id)));
  $('data').textContent=JSON.stringify({interaction:s.interaction,sourceCamera:s.sourceCamera,
   cameraProposal:s.cameraProposal,proposedLegacyAsset:s.proposedLegacyAsset,
   legacyDeclared:s.legacyDeclared,blockReason:s.blockReason},null,2);
 }
 async function allow(wanted){
  const p=$('path').value;if(!p||!catalog.paths.some(x=>x.id===p))return;
  const id=++request;$('allow').disabled=true;
  try{
   const pin=catalog.paths.find(x=>x.id===p);
   const bytes=await verified(base+'paths/'+encodeURIComponent(p)+'.json',pin.sha256);
   const data=JSON.parse(new TextDecoder().decode(bytes));
   if(id!==request)return;
   if(data.id!==p||data.events.some(e=>e.permission!==p))throw Error('Permission mismatch');
   path=data;permitted=true;$('gate').hidden=true;$('scene-controls').hidden=false;
   options($('event'),data.events,e=>e.id+' · '+e.kind);
   if(wanted&&data.events.some(e=>e.id===wanted))$('event').value=wanted;
   showScene();
  }catch(e){if(id===request){$('error').hidden=false;$('error').textContent=e.message;}}
  finally{if(id===request)$('allow').disabled=false;}
 }
 function screen(){
  const s=catalog.screens[$('screen').value];if(!s)return;
  $('screen-status').textContent=s.id+' · '+s.title+' · private study';
  $('screen-captures').replaceChildren();
  const revealCaptures=()=>{
   $('screen-captures').replaceChildren();
   for(const [device,capture] of Object.entries(s.captures||{})){
    const a=link('Open '+device+' capture',local(capture.file));a.target='_blank';a.rel='noopener';$('screen-captures').append(a);
   }
  };
  if(s.capturePermissions?.length){
   const checks=[];
   for(const permission of s.capturePermissions){
    const label=element('label',' ' + permission.title),check=document.createElement('input');
    check.type='checkbox';label.prepend(check);$('screen-captures').append(label);checks.push(check);
   }
   const button=element('button','Allow listed titles for captures');button.disabled=true;
   for(const check of checks)check.onchange=()=>button.disabled=!checks.every(c=>c.checked);
   button.onclick=revealCaptures;$('screen-captures').append(button);
  }else revealCaptures();
  $('screen-link').href='../previs/navigation-review.html?screen='+encodeURIComponent(s.id);
  $('edges').replaceChildren();$('transition-detail').replaceChildren();
  $('navigation-link').href='../previs/navigation-review.html?screen='+encodeURIComponent(s.id);
  for(const e of s.edges){
   const t=catalog.transitions[e.id];if(!t)continue;
   const b=element('button',e.id+' · '+e.action+' → '+e.target+' · '+t.mode);
   b.onclick=()=>{
    const detail=$('transition-detail'), list=element('ol','');
    for(const phase of t.phases)list.append(element('li',phase.phase+' · '+(phase.instruction||phase.view||'')));
    const next=element('button','Inspect destination '+e.target);
    next.onclick=()=>{$('screen').value=e.target;screen()};
    detail.replaceChildren(element('h3',t.id+' · '+t.mode+' · '+t.duration_ms+' ms'),
      list,element('p','Reduced motion · '+t.reduced_motion),next);
   };$('edges').append(b,' ');
  }
 }
 function tab(screens){
  $('stories').hidden=screens;$('screens').hidden=!screens;
  $('stories-tab').setAttribute('aria-pressed',String(!screens));
  $('screens-tab').setAttribute('aria-pressed',String(screens));
  if(screens)clearMedia();
 }
 $('stories-tab').onclick=()=>tab(false);$('screens-tab').onclick=()=>tab(true);
 $('search').oninput=()=>{if(catalog)paths()};$('path').onchange=()=>{wantedEvent=null;lock()};
 $('allow').onclick=()=>{const wanted=wantedEvent;wantedEvent=null;allow(wanted)};$('lock').onclick=lock;$('event').onchange=showScene;$('screen').onchange=screen;
 // Timed cuts use only the explicitly selected title's verified 2D crops.
 function paintCut(state,index){
  if(index===state.index)return;
  state.index=index;
  const p=state.frames[index],image=$('image');
  image.alt=scene.id+' '+p.phase+' proposed crop';image.src=p.url;image.hidden=false;
 }
 function resumeCutAudio(offset){
  if(!cutAudio)return;
  cutAudio.currentTime=Math.min(offset,Number.isFinite(cutAudio.duration)?cutAudio.duration:offset);
  const audio=cutAudio;audio.play().catch(()=>{if(cutAudio===audio)$('cut-audio-status').textContent='Score playback unavailable. Use the Sound controls.'});
 }
 function tickCuts(now){
  const state=cutState;if(!state||!state.playing)return;
  const elapsed=Math.min(state.duration,state.offset+(now-state.started)/1000);
  let i=0;for(let n=0;n<state.frames.length;n++)if(state.frames[n].start<=elapsed)i=n;
  paintCut(state,i);
  $('cut-status').textContent='2D framing cuts · '+elapsed.toFixed(1)+' / '+state.duration.toFixed(1)+' s · '+state.frames[i].phase;
  if(elapsed>=state.duration){
   state.playing=false;state.offset=0;if(cutAudio)cutAudio.pause();$('play-cuts').textContent='Replay framing cuts';return;
  }
  cutFrame=requestAnimationFrame(tickCuts);
 }
 $('play-cuts').onclick=async()=>{
  if(!permitted||!scene)return;
  audioRequest++;$('audio').pause();$('sound').disabled=false;$('reel').disabled=false;
  if(cutState){
   if(cutState.playing){
    cutState.offset=Math.min(cutState.duration,cutState.offset+(performance.now()-cutState.started)/1000);
    cutState.playing=false;if(cutAudio)cutAudio.pause();cancelAnimationFrame(cutFrame);$('play-cuts').textContent='Resume framing cuts';return;
   }
   cutState.playing=true;cutState.started=performance.now();resumeCutAudio(cutState.offset);
   $('play-cuts').textContent='Pause framing cuts';cutFrame=requestAnimationFrame(tickCuts);return;
  }
  const run=++cutRun,s=scene,panels=s.panels.filter(p=>p.file);
  if(!panels.length)return;
  $('play-cuts').disabled=true;$('stop-cuts').disabled=false;
  $('cut-status').textContent='Verifying framing crops…';
  try{
   const frames=[];
   for(const p of panels){
    const url=await media(p.file,p.sha256,'image/webp');
    if(!url||run!==cutRun)return;
    const beat=({establish:'opening',approach:'progression',hold:'ending'})[p.phase];
    const start=beat?s.direction[beat].time[0]:0;
    frames.push({...p,url,start});
   }
   if(run!==cutRun)return;
   if($('cut-sound').checked){
    const url=await media('docs/preproduction/'+s.sound.file,s.sound.sha256,'audio/wav');
    if(!url||run!==cutRun)return;
    cutAudio=new Audio(url);
   }
   frames.sort((a,b)=>a.start-b.start);
   cutState={frames,duration:s.direction.ending.time[1],offset:0,index:-1,playing:true,started:performance.now()};
   $('play-cuts').disabled=false;$('play-cuts').textContent='Pause framing cuts';
   resumeCutAudio(0);cutFrame=requestAnimationFrame(tickCuts);
  }catch(e){
   if(run===cutRun){stopCuts();$('play-cuts').disabled=false;$('cut-status').textContent=e.message;}
  }
 };
 $('cut-sound').onchange=()=>stopCuts();
 $('stop-cuts').onclick=()=>{stopCuts();$('play-cuts').disabled=!scene?.panels.some(p=>p.file);};
 async function selectAudio(file,hash,type,selected,other){
  const id=++audioRequest;
  stopCuts();
  const a=$('audio');a.pause();
  $(selected).disabled=true;$(other).disabled=false;
  try{
   const url=await media(file,hash,type);
   if(url&&id===audioRequest){a.src=url;a.hidden=false;}
  }catch(e){
   if(id===audioRequest){$('status').textContent=e.message;$(selected).disabled=false;}
  }
 }
 $('reel').onclick=()=>{
  if(permitted&&path)selectAudio(path.reel,path.reelSha256,'audio/mp4','reel','sound');
 };
 $('sound').onclick=()=>{
  if(permitted&&scene)selectAudio('docs/preproduction/'+scene.sound.file,scene.sound.sha256,'audio/wav','sound','reel');
 };
 get(base+'catalog.json').then(data=>{
  catalog=data;
  const c=data.coverage;
  if(c)$('coverage-summary').textContent=data.counts.events+' source events · '+c.indexedArtworkEvents+
   ' with indexed artwork · '+c.displayableArtworkEvents+' displayable in review · '+c.spatialStudies+
   ' scoped spatial studies · '+c.approvedEvents+' approved events.';
  if(c)$('direction-summary').textContent=c.sourceAuthoredDirections+' source-authored directions · '+
   c.editorialAddenda+' additional editorial proposals · '+
   (data.counts.events-c.sourceAuthoredDirections-c.editorialAddenda)+' rule-based drafts.';
  paths();options($('screen'),Object.values(data.screens),s=>s.id+' · '+s.title);screen();
  const q=new URLSearchParams(location.search),event=q.get('event'),pid=q.get('path')||event?.split('-')[0];
  if(pid&&data.paths.some(p=>p.id===pid)){wantedEvent=event;$('path').value=pid;lock();}
 }).catch(e=>{$('error').hidden=false;$('error').textContent=e.message});
})();
