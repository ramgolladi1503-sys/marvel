'use strict';
const $=id=>document.getElementById(id), el=(tag,t,cls)=>{const e=document.createElement(tag);if(t!=null)e.textContent=t;if(cls)e.className=cls;return e;};
const btn=(t,fn)=>{const b=el('button',t);b.onclick=fn;return b;};
let showHeld=false;
let plan, map, chosen, scene, player, reelPlayer, runToken=0, frameMove, fadeTimer, revealTimer;
let visualBriefs={}, motionStudies={}, motionVideo=null, motionUrl=null, motionStill=null;
let playbackConfig=null, dissolve=null, dissolveLayer=null, playing=false;
let checkpointIds=new Set();
function linkCheckpoint(){
 const link=document.getElementById('checkpoint-link');
 if(!link||!scene)return;
 link.hidden=!checkpointIds.has(scene.id);
 link.href='checkpoint-review.html?scene='+encodeURIComponent(scene.id);
}
function cameraKeyframes(proposal){
 if(!proposal||proposal.method!=='2D_STILL_CROP'||proposal.status!=='PROPOSED'||
    !Array.isArray(proposal.frames)||proposal.frames.length<2||!proposal.limits)return null;
 let prior=-1;
 const frames=[];
 for(const f of proposal.frames){
  if(![f.at,f.scale,f.xPercent,f.yPercent].every(Number.isFinite)||
     f.at<0||f.at>1||f.at<=prior||f.scale<1||f.scale>proposal.limits.maxScale||
     Math.abs(f.xPercent)>proposal.limits.maxOffsetPercent||
     Math.abs(f.yPercent)>proposal.limits.maxOffsetPercent)return null;
  prior=f.at;
  frames.push({offset:f.at,transform:`translate(${f.xPercent}%,${f.yPercent}%) scale(${f.scale})`});
 }
 if(frames[0].offset!==0||frames[frames.length-1].offset!==1)return null;
 return frames;
}
function stopDissolve(){
 if(dissolve){dissolve.cancel();dissolve=null;}
 if(dissolveLayer){dissolveLayer.remove();dissolveLayer=null;}
}
function preloadNext(shot,token){
 if(!playbackConfig?.dissolveEnabled||matchMedia('(prefers-reduced-motion: reduce)').matches||
    !showHeld||!shot.art||!map.images.some(a=>a.eventId===shot.id&&a.file===shot.art&&
      a.status==='HOLD_SOURCE_FIDELITY_REVIEW'))return Promise.resolve(null);
 return new Promise(resolve=>{
  const image=new Image();let done=false;
  const finish=value=>{if(done)return;done=true;clearTimeout(timer);image.onload=null;image.onerror=null;resolve(value);};
  const timer=setTimeout(()=>finish(null),playbackConfig.loadTimeoutMs);
  image.onload=()=>finish(token===runToken&&image.naturalWidth?image:null);
  image.onerror=()=>finish(null);
  image.src='../'+shot.art;
  if(image.complete&&image.naturalWidth)finish(image);
 });
}
function dissolveFrom(prior,incoming,shot,token){
 const stage=document.querySelector('.director-stage'), next=stage?.querySelector('img.preview');
 if(!prior||!incoming||!stage||!next||token!==runToken||scene!==shot||prior.src===incoming.src)return;
 incoming.className='preview';incoming.alt=next.alt;next.replaceWith(incoming);
 stopDissolve();prior.className='director-dissolve';prior.alt='';prior.setAttribute('aria-hidden','true');
 stage.append(prior);dissolveLayer=prior;
 dissolve=prior.animate([{opacity:1},{opacity:0}],{duration:playbackConfig.dissolveMs,easing:'ease-in-out',fill:'forwards'});
 dissolve.finished.then(()=>{if(dissolveLayer===prior)stopDissolve();}).catch(()=>{});
}
async function startScore(a,shot,token,status){
 let timer;
 const timeout=new Promise(resolve=>{timer=setTimeout(()=>resolve(false),playbackConfig?.audioTimeoutMs||2500);});
 const started=await Promise.race([a.play().then(()=>true).catch(()=>false),timeout]);
 clearTimeout(timer);
 if(token!==runToken||scene!==shot||player!==a){a.pause();return false;}
 if(!started){a.pause();if(status)status.textContent='Score unavailable · Silent preview';return false;}
 rampVolume(a,.16,600);return true;
}
let sfxMap=null, sfxEnabled=false, sfxPlayer=null, sfxTimer;
const sfxNames=new Set(['transition-soft','ambience-room','ambience-city','ambience-open','detail-paper','detail-mechanism']);
function stopSfx(){
 clearTimeout(sfxTimer);
 if(sfxPlayer){sfxPlayer.pause();sfxPlayer.removeAttribute('src');sfxPlayer.load();sfxPlayer=null;}
}
function playSfx(id){
 if(!sfxEnabled)return;
 const cue=sfxMap?.events?.[id];
 if(!cue||!sfxNames.has(cue.cue)||cue.file!=='cinematic-sfx/'+cue.cue+'.wav')return;
 stopSfx();
 const a=new Audio('../docs/preproduction/'+cue.file);sfxPlayer=a;a.volume=.10;
 a.addEventListener('ended',()=>{if(sfxPlayer===a)stopSfx();},{once:true});
 a.addEventListener('error',()=>{if(sfxPlayer===a){stopSfx();$('sfx-status').textContent='Sound unavailable for this scene.';}},{once:true});
 a.play().then(()=>{if(sfxPlayer===a)sfxTimer=setTimeout(stopSfx,4000);})
  .catch(()=>{if(sfxPlayer===a){stopSfx();$('sfx-status').textContent='Sound could not play; select the scene sound button to retry.';}});
}
function stopMotion(){
 if(motionVideo){if(motionVideo.isConnected&&motionStill)motionVideo.replaceWith(motionStill);
  motionStill=null;motionVideo.pause();motionVideo.removeAttribute('src');motionVideo.load();motionVideo=null;}
 if(motionUrl){URL.revokeObjectURL(motionUrl);motionUrl=null;}
}
async function playHeldMotion(shot,token){
 const row=motionStudies[shot.id], img=document.querySelector('img.preview');
 if(!showHeld||!row||!img||matchMedia('(prefers-reduced-motion: reduce)').matches||
    row.status!=='HOLD_SOURCE_FIDELITY_REVIEW'||row.image!==shot.art||
    !map.images.some(a=>a.eventId===shot.id&&a.file===row.image&&a.sha256===row.sha256)||
    row.clip!=='cinematic-motion/'+shot.id+'.mp4'||!/^[a-f0-9]{64}$/.test(row.clipSha256))return;
 try{
  const response=await fetch('../docs/preproduction/'+row.clip,{signal:AbortSignal.timeout(15000)});
  if(!response.ok)throw Error('Unavailable');
  const bytes=await response.arrayBuffer();
  const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))]
   .map(x=>x.toString(16).padStart(2,'0')).join('');
  if(hash!==row.clipSha256||token!==runToken||scene!==shot||!img.isConnected)return;
  motionUrl=URL.createObjectURL(new Blob([bytes],{type:'video/mp4'}));
  motionVideo=el('video',null,'preview');motionVideo.muted=true;motionVideo.playsInline=true;
  motionVideo.setAttribute('aria-label','Held 2D motion study');motionVideo.src=motionUrl;
  if(frameMove){frameMove.cancel();frameMove=null;}
  motionStill=img;img.replaceWith(motionVideo);
  await motionVideo.play();
 }catch(_){if(token===runToken&&scene===shot)stopMotion();const status=$('preview-status');if(status&&token===runToken&&scene===shot)
   status.textContent='Motion unavailable · Showing the still.';}
}
function stop(){stopDissolve();stopMotion();stopSfx();clearTimeout(revealTimer);if(reelPlayer){reelPlayer.pause();reelPlayer.removeAttribute('src');reelPlayer.load();reelPlayer=null;}clearInterval(fadeTimer);if(frameMove){frameMove.cancel();frameMove=null;}if(player){player.pause();player.removeAttribute('src');player.load();player=null;}}
function links(){
 const list=$('paths');list.replaceChildren();
 plan.paths.filter(p=>p.title.toLowerCase().includes($('search').value.toLowerCase())).forEach(p=>list.append(btn(p.title,()=>{chosen=p;scene=p.recap[0]||p.observations[0];render();})));
}
function section(title,text){const d=el('section',null,'sheet');d.append(el('div',title,'eyebrow'),el('p',text));return d;}
function rail(title,scenes){
 const c=$('detail');c.append(el('h3',title));const r=el('div',null,'sequence');
 scenes.forEach(s=>{const b=btn(s.id,()=>{scene=s;render();});b.setAttribute('aria-current',String(s===scene));r.append(b);});c.append(r);
}
function render(keepRun=false){
 if(!keepRun){runToken++;playing=false;}stop();const c=$('detail');c.replaceChildren();if(!chosen||!scene)return;
 c.append(el('div','Proposed direction · '+chosen.id,'eyebrow'),el('h1',chosen.title),
  el('p','Opening '+(chosen.opening||'—')+' · Final recap beat '+(chosen.ending||'—')+' · '+chosen.durationSeconds+' s proposed'));
 c.append(section('Story progression',chosen.progression.map(x=>x.id+' · '+x.beat).join(' → ')));
 const arc=el('div',null,'sheet');arc.append(el('div','Score progression','eyebrow'));
 chosen.soundArc.forEach(cue=>arc.append(btn(cue.atSeconds+'s · '+cue.track,()=>{scene=chosen.recap.find(s=>s.id===cue.eventId);render();})));
 c.append(arc);
 const reel=el('div',null,'sheet');reel.append(el('div','Timed recap score','eyebrow'));
 reelPlayer=el('audio');reelPlayer.controls=true;reelPlayer.preload='none';
 reelPlayer.src='../docs/preproduction/cinematic-reels/'+encodeURIComponent(chosen.id)+'.m4a';
 reelPlayer.addEventListener('play',()=>{if(player)player.pause();});
 reel.append(btn('Play recap score',()=>{if(reelPlayer)reelPlayer.play().catch(()=>reel.append(el('p','Score playback unavailable.')));}),
  reelPlayer,el('p','Original score studies arranged to the proposed recap timing.','muted'));c.append(reel);
 rail('Ordered recap',chosen.recap);rail('Separate observations',chosen.observations);
 const s=scene,approach=plan.grammar.approaches[s.approach];
 const brief=visualBriefs[s.id];
 if(brief){
  if(brief.status==='DIRECTION_PROPOSAL'){
   c.append(section('Private visual proposal',brief.composition+' Camera · '+brief.camera+' Interaction · '+brief.interaction+' Sound · '+brief.soundOrReviewReason));
  }else if(brief.status==='MANUAL_REVIEW'){
   c.append(section('Visual direction · manual review',brief.soundOrReviewReason));
  }
 }
 const controls=el('div',null,'actions');
 controls.append(btn('Preview shot + score',()=>playRail(false)),
  btn('Preview recap + score',()=>playRail(true)),
  btn('Stop preview',()=>{runToken++;playing=false;stop();const status=$('preview-status');if(status)status.textContent='Stopped';}));
 const status=el('small','Preview is silent until selected.');status.id='preview-status';controls.append(status);c.append(controls);
 const reveal=btn('Reveal story beat',()=>{beat.hidden=false;reveal.hidden=true;playSfx(s.id);});
 if(sfxEnabled){const sound=btn('Play scene sound',()=>playSfx(s.id));c.append(sound);}
 const beat=el('h2',s.sourceBeat);beat.hidden=true;beat.id='revealed-beat';
 reveal.setAttribute('aria-controls','revealed-beat');
 c.append(reveal,beat,el('p',s.id+' · '+s.kind+' · source page '+s.sourcePage,'muted'));
 const image=map.images.find(x=>x.eventId===s.id&&x.file===s.art&&
  (x.status==='INDEXED'||showHeld&&x.status==='HOLD_SOURCE_FIDELITY_REVIEW'));
 if(image && (showHeld || s.artStatus!=='HOLD_SOURCE_FIDELITY_REVIEW')){
  if(s.artStatus==='HOLD_SOURCE_FIDELITY_REVIEW')c.append(el('p','SOURCE HOLD · Private candidate review only','eyebrow'));
  const img=el('img',null,'preview');img.src='../'+image.file;img.alt='Reviewed interpretive artwork for '+s.id;
  const stage=el('div',null,'director-stage');
  img.addEventListener('error',()=>{if(stage.isConnected)stage.replaceChildren(el('p','Artwork unavailable for this study.'));},{once:true});
  stage.append(img);c.append(stage);
  const frames=el('div',null,'sequence framing');c.append(el('p','Framing proposal · same artwork','eyebrow'),frames);
  ['Establish','Approach','Hold'].forEach((phase,i)=>{
   const fig=el('figure'),still=el('img');still.src='../'+image.file;still.alt='';
   still.style.transform='scale('+[.94,.98,1][i]+')';fig.append(still,el('figcaption',phase));frames.append(fig);
  });
 }else c.append(el('p',s.artStatus==='HOLD_SOURCE_FIDELITY_REVIEW'?'Artwork held for source-fidelity review.':s.blockReason||'Artwork awaiting review or indexing.','muted'));
 c.append(section('Start · 0–'+s.opening.time[1]+' s',s.opening.direction+' '+(s.location||'Location unspecified.')));
 c.append(section('Progression · '+s.progression.time.join('–')+' s',s.progression.direction+' Select Reveal story beat to see the recorded event.'+'.'));
 c.append(section('End · '+s.ending.time.join('–')+' s',s.ending.direction+' '+s.ending.transition));
 if(s.cameraProposal)c.append(section('Camera proposal · 2D still crop',s.cameraProposal.focus+' · '+s.cameraProposal.fallback));
 if(s.soundProposal)c.append(section('Sound proposal',s.soundProposal.direction+' · Existing cue remains '+s.sound.track+'.'));
 if(s.visualGap)c.append(section('Visual gap',s.visualGap));
 c.append(section('Camera reference · '+approach.reference,approach.principle));
 if(s.sourceInteraction?.discover)c.append(section('Source interaction proposal',s.sourceInteraction.discover));
 const audio=el('div',null,'sheet');audio.append(el('div','Original score · '+s.sound.track,'eyebrow'));
 player=el('audio');player.addEventListener('play',()=>{if(reelPlayer)reelPlayer.pause();});player.controls=true;player.preload='none';player.src='../docs/preproduction/'+s.sound.file;player.loop=true;
 audio.append(btn('Play cue',()=>{if(player)player.play().catch(()=>audio.append(el('p','Audio playback unavailable.')));}),player,el('p','Preview the proposed cue. Playback is opt-in. Stems are available in the score manifest.','muted'));c.append(audio);
 const source=el('a','Source outline');source.href=s.sourceUrl;source.target='_blank';source.rel='noopener noreferrer';c.append(source);
 const open=el('a','Open scene in atlas');open.href='index.html?event='+encodeURIComponent(s.id);c.append(' · ',open);
 const checkpoint=el('a','Open held checkpoint');checkpoint.id='checkpoint-link';checkpoint.hidden=true;
 c.append(' · ',checkpoint);linkCheckpoint();
}
function rampVolume(a,target,ms){
 clearInterval(fadeTimer);const start=a.volume,at=performance.now();
 fadeTimer=setInterval(()=>{const t=Math.min(1,(performance.now()-at)/ms);
  a.volume=Math.max(0,Math.min(1,start+(target-start)*t));if(t===1)clearInterval(fadeTimer);
 },40);
}
async function playRail(full){
 playing=true;
 const token=++runToken,rail=full&&chosen.recap.includes(scene)?chosen.recap.slice(chosen.recap.indexOf(scene)):[scene];
 let previousShot=null;
 for(const shot of rail){
  if(token!==runToken)return;
  const previousImage=motionStill||document.querySelector('img.preview');
  const prior=previousShot&&previousImage?.complete&&previousImage.naturalWidth?previousImage:null;
  const incoming=prior?await preloadNext(shot,token):null;
  if(token!==runToken)return;
  scene=shot;render(true);
  dissolveFrom(prior,incoming,shot,token);
  const status=$('preview-status');if(status)status.textContent='Playing '+shot.id;
  const a=player;a.volume=0;
  const scoreReady=await startScore(a,shot,token,status);
  if(token!==runToken||scene!==shot||player!==a)return;
  playHeldMotion(shot,token);
  revealTimer=setTimeout(()=>{const b=document.getElementById('revealed-beat');
   if(b){b.hidden=false;const trigger=document.querySelector('[aria-controls="revealed-beat"]');if(trigger)trigger.hidden=true;playSfx(shot.id);}
  },shot.progression.time[0]*1000);
  const img=document.querySelector('img.preview');
  if(img&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
   // Keep this a labeled 2D crop. It does not claim spatial exploration.
   const camera=cameraKeyframes(shot.cameraProposal);
   frameMove=img.animate(camera||[{transform:'scale(.96)'},{transform:'scale(1)',offset:.7},{transform:'scale(1)'}],
    {duration:shot.durationSeconds*1000,easing:'ease-in-out',fill:'forwards'});
   if(status&&scoreReady)status.textContent='Playing '+shot.id+' · '+(camera?'2D still-crop proposal':'Full-frame 2D framing proposal');
  }
  await new Promise(r=>setTimeout(r,(shot.durationSeconds-shot.sound.fadeOutSeconds)*1000));
  if(token!==runToken)return;
  if(scoreReady)rampVolume(a,0,shot.sound.fadeOutSeconds*1000);
  await new Promise(r=>setTimeout(r,shot.sound.fadeOutSeconds*1000));
  previousShot=shot;
 }
 if(token===runToken){playing=false;stop();const status=$('preview-status');if(status)status.textContent='Preview complete';}
}
$('review-held').onclick=()=>{showHeld=!showHeld;
 $('review-held').textContent=showHeld?'Held studies on':'Held studies off';
 $('review-held').setAttribute('aria-pressed',String(showHeld));if(scene)render();};
$('search').oninput=links;
fetch('../docs/preproduction/CHECKPOINT_REVIEW_INDEX.json',{signal:AbortSignal.timeout(20000)})
 .then(r=>{if(!r.ok)throw Error('Unavailable');return r.json();})
 .then(m=>{checkpointIds=new Set(m.records.map(r=>r.id));linkCheckpoint();})
 .catch(()=>{/* Checkpoint links remain hidden when unavailable. */});
fetch('director_playback.json',{signal:AbortSignal.timeout(10000)})
 .then(r=>{if(!r.ok)throw Error('Unavailable');return r.json();})
 .then(c=>{
  if(c.version!==1||typeof c.dissolveEnabled!=='boolean'||!Number.isInteger(c.dissolveMs)||
     c.dissolveMs<100||c.dissolveMs>1500||!Number.isInteger(c.loadTimeoutMs)||
     c.loadTimeoutMs<100||c.loadTimeoutMs>5000||!Number.isInteger(c.audioTimeoutMs)||c.audioTimeoutMs<100||c.audioTimeoutMs>5000)throw Error('Invalid playback configuration');
  playbackConfig=c;
 }).catch(()=>{/* Missing or invalid configuration disables dissolves. */});
fetch('../docs/preproduction/cinematic-motion/manifest.json',{signal:AbortSignal.timeout(20000)})
 .then(r=>{if(!r.ok)throw Error(r.status);return r.json();})
 .then(m=>{if(m.version!==1||m.mode!=='PRIVATE_2D_MOTION_STUDY'||!Array.isArray(m.rows))throw Error('Invalid motion manifest');
  motionStudies=Object.fromEntries(m.rows.map(r=>[r.eventId,r]));})
 .catch(()=>{/* Optional motion studies remain unavailable. */});
fetch('../docs/preproduction/CINEMATIC_VISUAL_BRIEFS.json',{signal:AbortSignal.timeout(20000)})
 .then(r=>{if(!r.ok)throw Error(r.status);return r.json();})
 .then(m=>{if(m.version!==1||m.approval!=='PRIVATE_PROPOSALS_ONLY'||!m.events)throw Error('Invalid briefs');
  visualBriefs=m.events;if(scene&&!playing)render();})
 .catch(()=>{/* Optional private proposals are unavailable. */});
fetch('../docs/preproduction/cinematic-sfx/scene-cues.json',{signal:AbortSignal.timeout(20000)})
 .then(r=>{if(!r.ok)throw Error(r.status);return r.json();})
 .then(m=>{
  if(m.version!==1||m.default!=='OFF'||!m.events||typeof m.events!=='object')throw Error('Invalid cue map');
  sfxMap=m;$('review-sfx').disabled=false;$('sfx-status').textContent='Optional effects are off.';
 }).catch(()=>{$('sfx-status').textContent='Optional sound map unavailable.';});
$('review-sfx').onclick=()=>{
 if(!sfxMap)return;
 sfxEnabled=!sfxEnabled;stopSfx();
 $('review-sfx').textContent=sfxEnabled?'Scene sound on':'Scene sound off';
 $('review-sfx').setAttribute('aria-pressed',String(sfxEnabled));
 $('sfx-status').textContent=sfxEnabled?'Effects play on reveal; use Play scene sound to preview.':'Optional effects are off.';
 if(scene)render();
};
Promise.all(['../docs/preproduction/CINEMATIC_DIRECTOR.json','../docs/preproduction/CINEMATIC_ART_MAP.json'].map(x=>fetch(x,{signal:AbortSignal.timeout(20000)}).then(r=>{if(!r.ok)throw Error(r.status);return r.json();})))
.then(([p,m])=>{plan=p;map=m;chosen=plan.paths[0];scene=chosen.recap[0];
 const id=new URLSearchParams(location.search).get('scene');
 if(id){for(const path of plan.paths){const hit=[...path.recap,...path.observations].find(s=>s.id===id);if(hit){chosen=path;scene=hit;break;}}}
 links();render();})
.catch(()=>{$('detail').textContent='The local direction package could not be loaded.';});
