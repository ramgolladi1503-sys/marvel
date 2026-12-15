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
