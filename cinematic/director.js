'use strict';
const $=id=>document.getElementById(id), el=(tag,t,cls)=>{const e=document.createElement(tag);if(t!=null)e.textContent=t;if(cls)e.className=cls;return e;};
const btn=(t,fn)=>{const b=el('button',t);b.onclick=fn;return b;};
let plan, map, chosen, scene, player;
function stop(){if(player){player.pause();player.removeAttribute('src');player.load();player=null;}}
function links(){
 const list=$('paths');list.replaceChildren();
 plan.paths.filter(p=>p.title.toLowerCase().includes($('search').value.toLowerCase())).forEach(p=>list.append(btn(p.title,()=>{chosen=p;scene=p.recap[0]||p.observations[0];render();})));
}
function section(title,text){const d=el('section',null,'sheet');d.append(el('div',title,'eyebrow'),el('p',text));return d;}
function rail(title,scenes){
 const c=$('detail');c.append(el('h3',title));const r=el('div',null,'sequence');
 scenes.forEach(s=>{const b=btn(s.id,()=>{scene=s;render();});b.setAttribute('aria-current',String(s===scene));r.append(b);});c.append(r);
}
function render(){
 stop();const c=$('detail');c.replaceChildren();if(!chosen||!scene)return;
 c.append(el('div','Proposed direction · '+chosen.id,'eyebrow'),el('h1',chosen.title),
  el('p','Opening '+(chosen.opening||'—')+' · Final recap beat '+(chosen.ending||'—')+' · '+chosen.durationSeconds+' s proposed'));
 c.append(section('Story progression',chosen.progression.map(x=>x.id+' · '+x.beat).join(' → ')));
 const arc=el('div',null,'sheet');arc.append(el('div','Score progression','eyebrow'));
 chosen.soundArc.forEach(cue=>arc.append(btn(cue.atSeconds+'s · '+cue.track,()=>{scene=chosen.recap.find(s=>s.id===cue.eventId);render();})));
 c.append(arc);
 rail('Ordered recap',chosen.recap);rail('Separate observations',chosen.observations);
 const s=scene,approach=plan.grammar.approaches[s.approach];
 c.append(el('h2',s.sourceBeat),el('p',s.id+' · '+s.kind+' · source page '+s.sourcePage,'muted'));
 const image=map.images.find(x=>x.eventId===s.id&&x.status==='INDEXED');
 if(image){const img=el('img',null,'preview');img.src='../'+image.file;img.alt='Reviewed interpretive artwork for '+s.id;c.append(img);}
 else c.append(el('p','Artwork awaiting review or indexing.','muted'));
 c.append(section('Start · 0–'+s.opening.time[1]+' s',s.opening.direction+' '+(s.location||'Location unspecified.')));
 c.append(section('Progression · '+s.progression.time.join('–')+' s',s.progression.direction+' Reveal: '+s.progression.reveal+'.'));
 c.append(section('End · '+s.ending.time.join('–')+' s',s.ending.direction+' '+s.ending.transition));
 c.append(section('Camera reference · '+approach.reference,approach.principle));
 if(s.sourceInteraction?.discover)c.append(section('Source interaction proposal',s.sourceInteraction.discover));
 const audio=el('div',null,'sheet');audio.append(el('div','Original score · '+s.sound.track,'eyebrow'));
 player=el('audio');player.controls=true;player.preload='none';player.src='../docs/preproduction/'+s.sound.file;player.loop=true;
 audio.append(btn('Play cue',()=>{if(player)player.play().catch(()=>audio.append(el('p','Audio playback unavailable.')));}),player,el('p','Preview the proposed cue. Playback is opt-in. Stems are available in the score manifest.','muted'));c.append(audio);
 const source=el('a','Source outline');source.href=s.sourceUrl;source.target='_blank';source.rel='noopener noreferrer';c.append(source);
 const open=el('a','Open scene in atlas');open.href='index.html?event='+encodeURIComponent(s.id);c.append(' · ',open);
}
$('search').oninput=links;
Promise.all(['../docs/preproduction/CINEMATIC_DIRECTOR.json','../docs/preproduction/CINEMATIC_ART_MAP.json'].map(x=>fetch(x,{signal:AbortSignal.timeout(20000)}).then(r=>{if(!r.ok)throw Error(r.status);return r.json();})))
.then(([p,m])=>{plan=p;map=m;chosen=plan.paths[0];scene=chosen.recap[0];links();render();})
.catch(()=>{$('detail').textContent='The local direction package could not be loaded.';});
