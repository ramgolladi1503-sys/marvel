'use strict';
const root=document.getElementById('tracks');
fetch('../docs/preproduction/cinematic-audio/manifest.json').then(r=>{if(!r.ok)throw Error(r.status);return r.json();}).then(m=>{
 m.tracks.forEach(t=>{
  const card=document.createElement('section');card.className='sheet';
  card.style.cssText='border:1px solid var(--line);padding:16px;margin:12px 0';
  const title=document.createElement('h2');title.textContent=t.id+' · '+t.bpm+' BPM';card.append(title);
  const audio=document.createElement('audio');audio.controls=true;audio.preload='none';audio.src='../docs/preproduction/cinematic-audio/'+t.mix;
  audio.addEventListener('play',()=>document.querySelectorAll('audio').forEach(a=>{if(a!==audio)a.pause();}));card.append(audio);
  const stems=document.createElement('p');Object.entries(t.stems).forEach(([name,file])=>{
   const a=document.createElement('a');a.href='../docs/preproduction/cinematic-audio/'+file;a.textContent=name+' stem';stems.append(a,' · ');
  });card.append(stems);root.append(card);
 });
}).catch(()=>root.textContent='Score manifest unavailable.');
fetch('../docs/preproduction/cinematic-cadence/manifest.json')
 .then(r=>{if(!r.ok)throw Error(r.status);return r.json();})
 .then(m=>{
  if(m.file!=='recap-cadence.wav'||m.status!=='HOLD_LISTENING_REVIEW')throw Error('Invalid cadence manifest');
  const card=document.createElement('section');card.className='sheet';
  card.style.cssText='border:1px solid var(--line);padding:16px;margin:12px 0';
  const title=document.createElement('h2');title.textContent='Recap ending · optional cadence';card.append(title);
  const note=document.createElement('p');note.textContent='Held for listening review. Manual playback only.';card.append(note);
  const audio=document.createElement('audio');audio.controls=true;audio.preload='none';
  audio.src='../docs/preproduction/cinematic-cadence/'+m.file;
  audio.addEventListener('play',()=>document.querySelectorAll('audio').forEach(a=>{if(a!==audio)a.pause();}));
  card.append(audio);root.append(card);
 }).catch(()=>{const p=document.createElement('p');p.textContent='Recap cadence manifest unavailable.';root.append(p);});
// This cue is a proposed ending accent for one source recap, never automatic.
Promise.all([
 fetch('../docs/preproduction/CINEMATIC_DIRECTOR.json').then(r=>{if(!r.ok)throw Error(r.status);return r.json();}),
 fetch('../docs/preproduction/cinematic-cadence/manifest.json').then(r=>{if(!r.ok)throw Error(r.status);return r.json();})
]).then(([director,m])=>{
 const path=director.paths.find(p=>p.recap.at(-1)?.id==='w1-11');
 const event=path?.recap.at(-1);
 if(!event||event.sourceBeat!=='Tony goes public'||m.file!=='recap-cadence.wav')throw Error('Source mismatch');
 const card=document.createElement('section');card.className='sheet';
 const title=document.createElement('h2');title.textContent='Source cue · '+event.id+' · '+event.sourceBeat;
 const note=document.createElement('p');note.textContent='Proposed recap ending accent for '+path.title+'. Select to audition. No automatic playback.';
 const button=document.createElement('button');button.textContent='Audition source cue';
 const audio=document.createElement('audio');audio.preload='none';audio.src='../docs/preproduction/cinematic-cadence/'+m.file;
 const status=document.createElement('p');status.setAttribute('role','status');
 button.addEventListener('click',()=>{
  document.querySelectorAll('audio').forEach(a=>{if(a!==audio)a.pause();});
  audio.currentTime=0;audio.play().then(()=>status.textContent='Playing proposed cue.').catch(()=>status.textContent='Cue could not play.');
 });
 audio.addEventListener('ended',()=>status.textContent='Audition finished.');
 audio.addEventListener('error',()=>status.textContent='Cue unavailable.');
 audio.addEventListener('play',()=>document.querySelectorAll('audio').forEach(a=>{if(a!==audio)a.pause();}));
 card.append(title,note,button,audio,status);root.append(card);
}).catch(()=>{const p=document.createElement('p');p.textContent='Source cue unavailable.';root.append(p);});
Promise.all([
 fetch('../docs/preproduction/cinematic-environment-audio/manifest.json').then(r=>{if(!r.ok)throw Error(r.status);return r.json();}),
 fetch('../docs/preproduction/CINEMATIC_DIRECTOR.json').then(r=>{if(!r.ok)throw Error(r.status);return r.json();})
]).then(([manifest,director])=>{
 const scenes=new Map(director.paths.flatMap(p=>[...p.recap,...p.observations]).map(s=>[s.id,s]));
 const allowed=new Set(['tidal-balance.wav','projection-hum.wav','cave-vision.wav','expo-model.wav','museum-reading.wav','garden-bells.wav','breath-study.wav','coin-trick.wav','chess-tremor.wav','service-counter.wav','team-pitch.wav','office-rhythm.wav','outreach-courtyard.wav']);
 for(const row of manifest.records){
  const scene=scenes.get(row.eventId);
  if(!scene||scene.sourceBeat!==row.sourceDetail||!allowed.has(row.file)||row.status!=='HOLD_LISTENING_REVIEW')continue;
  const card=document.createElement('section');card.className='sheet';
  const title=document.createElement('h2');title.textContent=row.eventId+' · '+scene.sourceBeat;
  const note=document.createElement('p');note.textContent=row.location+' · Proposed sound study, held for listening review.';
  const button=document.createElement('button');button.textContent='Audition environment cue';
  const audio=document.createElement('audio');audio.preload='none';audio.src='../docs/preproduction/cinematic-environment-audio/'+row.file;
  const status=document.createElement('p');status.setAttribute('role','status');
  button.addEventListener('click',()=>{
   document.querySelectorAll('audio').forEach(a=>{if(a!==audio)a.pause();});
   audio.currentTime=0;audio.play().then(()=>status.textContent='Playing proposed cue.').catch(()=>status.textContent='Cue could not play.');
  });
  audio.addEventListener('ended',()=>status.textContent='Audition finished.');
  audio.addEventListener('error',()=>status.textContent='Cue unavailable.');
  audio.addEventListener('play',()=>document.querySelectorAll('audio').forEach(a=>{if(a!==audio)a.pause();}));
  card.append(title,note,button,audio,status);root.append(card);
 }
}).catch(()=>{const p=document.createElement('p');p.textContent='Environment studies unavailable.';root.append(p);});
