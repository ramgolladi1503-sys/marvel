/* Private 2D cinematic review. No spatial or production-readiness claims. */
'use strict';
const $ = id => document.getElementById(id);
const worlds = ['asgard','wakanda','manhattan-2012'];
const names = {'asgard':'Asgard','wakanda':'Wakanda','manhattan-2012':'Manhattan · 2012'};
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
let data, direction, sceneCues, view = {type:'intro', world:worlds[0]}, historyStack = [], grants = new Set();
let motion = !reduced.matches, sound = false, audio, scorePlayer, introTimer, animation, imageToken = 0;
let showHeld = false;
let currentImage = null, phase = 0, pending = null, revealed = false;
const stageImages = [$('art-a'),$('art-b')];
const el = (tag, text, cls) => {const n=document.createElement(tag); if(text!=null)n.textContent=text; if(cls)n.className=cls;return n;};
function button(label, action, cls) {const b=el('button',label,cls);b.type='button';b.onclick=action;return b;}
function actions(...items){const d=el('div',null,'actions');items.filter(Boolean).forEach(x=>d.append(x));return d;}
function cue(freq=440){
 if(!sound||!audio)return;
 try{const osc=audio.createOscillator(), gain=audio.createGain(), now=audio.currentTime;
 osc.type='sine';osc.frequency.value=freq;gain.gain.setValueAtTime(0,now);
 gain.gain.linearRampToValueAtTime(.025,now+.025);gain.gain.exponentialRampToValueAtTime(.0001,now+.24);
 osc.connect(gain);gain.connect(audio.destination);osc.start(now);osc.stop(now+.25);
 osc.onended=()=>{osc.disconnect();gain.disconnect();};}catch(e){$('status').textContent='Audio cue unavailable';}
}
const fades=new WeakMap();
function fadeScore(player,target,release=false){
 if(!player)return;
 clearInterval(fades.get(player));
 const timer=setInterval(()=>{
  const step=.025;
  player.volume=Math.max(0,Math.min(1,player.volume+(target>player.volume?step:-step)));
  if(Math.abs(player.volume-target)<step){
   player.volume=target;clearInterval(timer);fades.delete(player);
   if(release){player.pause();player.removeAttribute('src');player.load();}
  }
 },70);fades.set(player,timer);
}
function stopAmbient(){
 if(scorePlayer){fadeScore(scorePlayer,0,true);scorePlayer=null;}
}
function updateAmbient(){
 stopAmbient();if(!sound||document.hidden||!sceneCues)return;
 const track=(view.type==='scene'&&sceneCues[view.id])||
  ({asgard:'wonder',wakanda:'arrival','manhattan-2012':'discovery'}[view.world])||'transition';
 const player=new Audio('../docs/preproduction/cinematic-audio/'+track+'.wav');
 player.loop=true;player.volume=0;scorePlayer=player;
 player.play().then(()=>{if(scorePlayer===player&&sound)fadeScore(player,.16);else fadeScore(player,0,true);})
 .catch(()=>{if(scorePlayer===player)$('status').textContent='Score playback unavailable';});
}
document.addEventListener('visibilitychange',updateAmbient);
function stop(){
 clearTimeout(introTimer); cancelAnimationFrame(animation); animation=null;
}
function setPhase(v){
 phase=Math.max(0,Math.min(100,Number(v)||0));
 stageImages.forEach(im=>im.style.transform='scale('+ (motion ? direction.camera.startScale+phase*(direction.camera.endScale-direction.camera.startScale)/100 : 1) +')');
 if($('scrub'))$('scrub').value=phase;
 positionFocal();
}
function play(){
 cancelAnimationFrame(animation);
 if(!motion){setPhase(100);return;}
 const duration=(view.type==='scene'&&direction.moves?.[view.id]?.durationMs)||direction.camera.durationMs;
 const start=performance.now();setPhase(0);
 function tick(t){setPhase(Math.min(100,(t-start)/(duration/100)));if(phase<100)animation=requestAnimationFrame(tick);}
 animation=requestAnimationFrame(tick);
}
function positionFocal(){
 const b=$('focal');if(!b)return;
 const point=view.type==='scene'&&direction?.focalPoints?.[view.id];
 const im=stageImages.find(i=>i.classList.contains('active'));
 if(!point||revealed||eventArt(data.events[view.id])?.status==='HOLD_SOURCE_FIDELITY_REVIEW'||!im||!im.naturalWidth||!currentImage?.endsWith('/'+point.image)||currentImage!==eventArt(data.events[view.id])?.image){b.hidden=true;return;}
 const rect=im.getBoundingClientRect(),stage=document.querySelector('.stage').getBoundingClientRect();
 const factor=Math.min(rect.width/im.naturalWidth,rect.height/im.naturalHeight);
 const w=im.naturalWidth*factor,h=im.naturalHeight*factor;
 b.style.left=(rect.left-stage.left+(rect.width-w)/2+point.x*w)+'px';
 b.style.top=(rect.top-stage.top+(rect.height-h)/2+point.y*h)+'px';
 b.setAttribute('aria-label','Inspect '+point.label);b.title='Inspect '+point.label;b.hidden=false;
}
function eligible(row){return row && row.style==='CIRCULAR_DIORAMA' && row.flagReview==='PASS' &&
 (showHeld || row.status!=='HOLD_SOURCE_FIDELITY_REVIEW');}
function artwork(row,label){
 const token=++imageToken;
 if(!eligible(row)){
  stageImages.forEach(im=>{im.classList.remove('active');im.removeAttribute('src');});
  currentImage=null;$('no-art').hidden=false;$('image-action').hidden=true;return;
 }
 if(currentImage===row.image){$('no-art').hidden=true;return;}
 const target=stageImages.find(im=>!im.classList.contains('active'))||stageImages[0];
 const old=stageImages.find(im=>im!==target&&im.classList.contains('active'));
 target.style.transition=motion?'opacity 650ms ease':'none';
 if(old)old.style.transition=target.style.transition;
 target.alt=label+' — interpretive diorama';
 const timeout=setTimeout(()=>{if(token===imageToken){$('no-art').hidden=false;$('image-action').hidden=true;$('status').textContent='Artwork loading timed out';}},15000);
 target.onload=()=>{
  clearTimeout(timeout);if(token!==imageToken)return;
  target.classList.add('active');if(old)old.classList.remove('active');
  currentImage=row.image;positionFocal();$('no-art').hidden=true;
  if(view.type==='scene'&&motion&&!revealed)play();$('image-action').hidden=view.type!=='scene';
 };
 target.onerror=()=>{clearTimeout(timeout);if(token===imageToken){currentImage=null;$('no-art').hidden=false;$('image-action').hidden=true;$('status').textContent='Artwork could not be loaded';}};
 target.src='../'+row.image;
}
function worldArt(w){return (data.worlds[w]||[]).find(eligible);}
function eventArt(e){return (e.art||[]).find(eligible);}
function navigate(next,remember=true){
 stop(); if(remember)historyStack.push({...view,phase,revealed});
 view=next;revealed=!!next.revealed;phase=next.phase||0;updateAmbient();cue(next.type==='scene'?(direction.moves?.[next.id]?.cueHz||direction.sound.scene):(direction.sound[next.world]||direction.sound.atlas));render();
}
function gated(next){
 const event=next.type==='scene'?data.events[next.id]:null;
 const unit=event?event.unit:next.type==='path'?next.id:null;
 if(unit&&!grants.has(unit)){
  pending=next;$('gate-title').textContent=chapter(unit)?.title||unit;$('gate').showModal();return;
 }
 navigate(next);
}
function chapter(id){return data.chapters.find(c=>c.id===id);}
function openWorld(w){navigate({type:'world',world:w});}
function openEvent(id){if(data.events[id])gated({type:'scene',id});}
function title(t,kicker){const c=$('content');c.append(el('div',kicker,'eyebrow'),el('h1',t));}
function para(t,cls='muted'){if(t)$('content').append(el('p',t,cls));}
function addActions(...a){$('content').append(actions(...a));}
function worldCards(){
 const d=el('div',null,'cards');
 worlds.forEach(w=>{const b=button(names[w],()=>navigate({type:'atlas',world:w}));b.setAttribute('aria-pressed',String(view.world===w));d.append(b);});
 $('content').append(d);
}
function cameraControls(){
 const d=el('div',null,'timeline'), range=el('input');range.type='range';range.min=0;range.max=100;range.value=phase;range.id='scrub';range.setAttribute('aria-label','Camera sequence position');
 range.oninput=()=>{cancelAnimationFrame(animation);setPhase(range.value);};
 d.append(button('Play move',play),range,el('small',(view.type==='scene'&&direction.moves?.[view.id]?.label)||'Establish → approach → hold'));$('content').append(d);
}
function sceneList(ids){
 const d=el('div',null,'list');
 ids.forEach(id=>{const e=data.events[id];if(!e)return;
 d.append(button(grants.has(e.unit)?e.detail+' · '+id:'Reveal '+e.title+' · '+id,()=>openEvent(id)));});
 $('content').append(d);
}
function render(){
 const c=$('content');c.replaceChildren();$('image-action').hidden=true;$('focal').hidden=true;
 $('back').disabled=!historyStack.length;
 $('stage-label').textContent='';$('status').textContent='Private 2D review';
 let row, label='';
 if(['intro','atlas','world'].includes(view.type)){
  label=names[view.world];row=worldArt(view.world);
  if(view.type==='intro'){
   title('Loreverse','Opening sequence');para('Three worlds. One atlas.');
   addActions(button('Enter Atlas',()=>navigate({type:'atlas',world:view.world}),'primary'),button('Replay opening',()=>navigate({type:'intro',world:worlds[0]},false)));
   if(motion){introTimer=setTimeout(()=>{
    const n=worlds.indexOf(view.world);if(n<2)navigate({type:'intro',world:worlds[n+1]},false);
    else navigate({type:'atlas',world:worlds[2]},false);
   },2400);}
  }else if(view.type==='atlas'){
   title('World Atlas','Choose a world');worldCards();
   addActions(button('Enter '+label,()=>openWorld(view.world),'primary'));cameraControls();
  }else{
   title(label,'World study');para('Location-text matches may span different timelines. Select a title to review its own scenes.');
   const ids=data.worldLinks[view.world]||[],units=[...new Set(ids.map(id=>data.events[id].unit))];
   const list=el('div',null,'list');units.forEach(unit=>list.append(button(chapter(unit)?.title||unit,()=>gated({type:'path',id:unit}))));c.append(list);
   cameraControls();
  }
 }else if(view.type==='library'){
  title('Story index','205 indexed paths');para('Search the shooting Bible by title.');
  const search=el('input');search.type='search';search.placeholder='Search titles';search.setAttribute('aria-label','Search titles');c.append(search);
  const list=el('div',null,'list');c.append(list);
  const fill=()=>{list.replaceChildren();data.chapters.filter(x=>x.title.toLowerCase().includes(search.value.toLowerCase())).forEach(x=>list.append(button(x.title,()=>gated({type:'path',id:x.id}))));};
  search.oninput=fill;fill();
 }else if(view.type==='path'){
  const ch=chapter(view.id);title(ch.title,'Story path');para('Recap order and separate scene observations.');
  c.append(el('h2','Recap'));sceneList(ch.story);
  c.append(el('h2','Scene observations'));sceneList(ch.observations);
 }else if(view.type==='scene'){
  const e=data.events[view.id];if(!e||!grants.has(e.unit)){navigate({type:'library'},false);return;}
  row=eventArt(e);label=e.title;
  title(e.title,e.kind+' · '+e.id);
  para('Select the artwork or Reveal to read the moment.');
  addActions(button(revealed?'Moment revealed':'Reveal moment',()=>{revealed=true;cue(direction.sound.reveal);render();},'primary'));
  if(revealed){
   const box=el('div',null,'reveal');box.append(el('h2',direction.beats[e.id]||e.detail),el('small','Source page '+(e.sourcePage??'unknown')));c.append(box);
   if(/^https:\/\//.test(e.sourceUrl||'')){const a=el('a','Source outline');a.href=e.sourceUrl;a.target='_blank';a.rel='noopener noreferrer';c.append(a);}
   const next=e.next&&data.events[e.next];const prev=e.previous&&data.events[e.previous];
   addActions(prev&&button('Previous',()=>openEvent(prev.id)),next&&button('Next →',()=>openEvent(next.id),'primary'));
   if(e.related.length){const details=el('details');details.append(el('summary','Related moments'));
    e.related.forEach(r=>{if(data.events[r.target])details.append(button(r.relationship.replaceAll('_',' '),()=>openEvent(r.target)));});c.append(details);}
  }
  cameraControls();
 }
 $('stage-label').textContent=label+(row?.status==='HOLD_SOURCE_FIDELITY_REVIEW'?' · SOURCE HOLD · PRIVATE REVIEW':'');
 artwork(row,label);
 setPhase(phase);
 if(view.type==='intro'&&motion)play();
 if(view.type==='scene'&&eligible(row))$('image-action').hidden=false;
}
$('focal').onclick=()=>{if(view.type==='scene'){revealed=true;cue(direction.sound.reveal);render();}};
addEventListener('resize',positionFocal);
$('image-action').onclick=()=>{if(view.type==='scene'){revealed=true;cue(direction.sound.reveal);render();}};
$('brand').onclick=()=>navigate({type:'atlas',world:worlds[0]});
$('atlas').onclick=()=>navigate({type:'atlas',world:worlds[0]});
$('library').onclick=()=>navigate({type:'library'});
$('back').onclick=()=>{
 if(!historyStack.length)return;stop();const prior=historyStack.pop();view=prior;revealed=!!prior.revealed;phase=prior.phase||0;updateAmbient();render();
};
$('deny').onclick=()=>{pending=null;$('gate').close();};
$('gate').addEventListener('cancel',()=>{pending=null;});
$('allow').onclick=()=>{
 if(!pending){$('gate').close();return;}
 const n=pending;pending=null;grants.add(n.type==='scene'?data.events[n.id].unit:n.id);$('gate').close();navigate(n);
};
$('permissions').onclick=()=>{
 const d=$('permission-list');d.replaceChildren();
 if(!grants.size)d.append(el('p','No titles have been revealed.'));
 [...grants].forEach(id=>{const b=button('Lock '+(chapter(id)?.title||id),()=>{
 grants.delete(id);historyStack=[];view={type:'library'};revealed=false;phase=0;stop();updateAmbient();render();$('permissions').click();
 });d.append(b);});$('permissions-dialog').showModal();
};
$('review-held').onclick=()=>{
 showHeld=!showHeld;
 $('review-held').textContent=showHeld?'Held studies on':'Held studies off';
 $('review-held').setAttribute('aria-pressed',String(showHeld));
 render();
};
$('permissions-close').onclick=()=>$('permissions-dialog').close();
$('sound').onclick=async()=>{
 try{
  if(!sound){const AC=window.AudioContext||window.webkitAudioContext;if(!AC)throw Error('Audio unsupported');audio=audio||new AC();await audio.resume();sound=true;updateAmbient();cue();}
  else {sound=false;stopAmbient();}
  $('sound').textContent=sound?'Sound on':'Sound off';$('sound').setAttribute('aria-pressed',String(sound));
 }catch(e){sound=false;$('status').textContent='Audio unavailable';}
};
function motionLabel(){ $('motion').textContent=motion?'Motion on':'Motion off';$('motion').setAttribute('aria-pressed',String(motion)); }
$('motion').onclick=()=>{motion=!motion;stop();motionLabel();setPhase(phase);if(view.type==='intro')navigate({type:'atlas',world:view.world},false);};
reduced.addEventListener('change',()=>{motion=!reduced.matches;stop();motionLabel();setPhase(phase);});
motionLabel();
Promise.all(['../docs/preproduction/CINEMATIC_INDEX.json','direction.json','scene-cues.json'].map(url=>fetch(url,{signal:AbortSignal.timeout(15000)}).then(r=>{if(!r.ok)throw Error(r.status);return r.json();}))).then(([d,dir,cues])=>{
 data=d;direction=dir;sceneCues=cues;
 const q=new URLSearchParams(location.search),event=q.get('event'),world=q.get('world');
 if(event&&data.events[event]){view={type:'library'};render();openEvent(event);}
 else {if(worlds.includes(world))view={type:'atlas',world};render();}
}).catch(e=>{$('status').textContent='Index unavailable';$('content').append(el('p','Unable to load the local review index. Run the local HTTP server.'));});
