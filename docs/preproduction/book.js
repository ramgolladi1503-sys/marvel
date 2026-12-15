'use strict';
const $=id=>document.getElementById(id), B=window.BOOK;
const D=window.DIORAMAS||{};
let mode='screens',selected='',eventId='';
const el=(tag,txt,cls)=>{let e=document.createElement(tag);if(txt!==undefined)e.textContent=txt;if(cls)e.className=cls;return e};
function button(label,fn){let b=el('button',label);b.onclick=fn;return b}
function link(label,href){let a=el('a',label);a.href=href;return a}
function img(src,alt){let a=el('a');a.href=src;let i=el('img');i.src=src;i.alt=alt;a.append(i);return a}
function card(title,body){let d=el('div',undefined,'card');d.append(el('h3',title),el('p',body||'—'));return d}
function pick(id,e=''){selected=id;eventId=e;location.hash=[mode,id,e].filter(Boolean).join('/');render()}
function items(){return mode==='screens'?B.screens:mode==='stories'?B.chapters:B.assets}
function label(x){return x.id+' · '+(x.title||x.id)}
function render(){
 const idx=$('index'),d=$('detail');idx.replaceChildren();d.replaceChildren();
 for(const x of items().filter(x=>label(x).toLowerCase().includes($('search').value.toLowerCase()))){
  let b=button(label(x),()=>pick(x.id));b.setAttribute('aria-current',String(x.id===selected));idx.append(b)
 }
 const x=items().find(x=>x.id===selected);if(!x){d.append(el('h2','Select an item'));return}
 d.append(el('div',mode.toUpperCase(),'tag'),el('h2',label(x)));
 if(mode==='screens'){
  let imgs=el('div',undefined,'images');imgs.append(img(x.desktop,'Desktop proposal'),img(x.mobile,'Mobile proposal'));d.append(imgs,link('Open editable board',x.board),el('p',x.camera_brief));
  d.append(el('h3','Declared transitions'));
  for(const edge of x.edges){
   let c=card(edge.id+' · '+edge.action,edge.mode+' · '+edge.duration_ms+' ms. '+edge.phases[1].instruction);let strip=el('div',undefined,'strip');for(let v of ['Start '+x.id,'Change · cut','Hold '+edge.destination])strip.append(el('span',v));c.append(strip);
   if(edge.strips)c.append(link('Desktop strip',edge.strips.desktop),el('br'),link('Mobile strip',edge.strips.mobile),el('br'));
   c.append(button('View destination '+edge.destination,()=>pick(edge.destination)));d.append(c)
  }
  if(['02','06','07','08','09','10','11'].includes(x.id)){
   d.append(el('h3','Opening reference art · creative targets'));
   for(const name of ['asgard','wakanda','manhattan-2012'])d.append(link(name,'reference-art/'+name+'.png'),el('br'));
  }
  d.append(el('small','Board images are editable design proposals. Embedded geometry images are captured studies.'))
 }else if(mode==='stories'){
  d.append(el('p','Bible page '+x.bible_page+' · '+x.continuity_scope),link('Plot source',x.plot),el('h3','Ordered recap'));
  const open=id=>{eventId=id;location.hash=['stories',x.id,id].join('/');showEvent(d,id)};
  for(const id of x.story)d.append(button(id+' · '+B.scenes[id].source_detail,()=>open(id)));
  d.append(el('h3','Companion observations · separate from recap'));
  for(const id of x.observations)d.append(button(id+' · '+B.scenes[id].source_detail,()=>open(id)));
  if(eventId)showEvent(d,eventId);
 }else{
  d.append(el('p','Inherited model study · '+x.status),el('p',x.meshes+' meshes · '+x.materials+' materials · '+x.images+' images'),el('pre',x.sha256),link('Open playable geometry study','../../previs/stage.html?id='+encodeURIComponent(x.id)+'&ui=1'));
  if(D[x.id])showDiorama(d,D[x.id]);
  if(B.captures[x.id])d.append(img(B.captures[x.id],'Actual WebGL geometry study'));
  d.append(el('h3','Source associations · unverified'));
  for(const id of x.event_ids||[])d.append(button(id,()=>goEvent(id)));
 }
}
function goEvent(id){let s=B.scenes[id];if(!s)return;mode='stories';pick(s.unit,id)}
function showDiorama(d,v){
 d.append(el('h3','Cycles diorama · review required'),img('../../'+v.preview,'Cycles geometry render'),
  link('Explore spatial diorama',v.viewer),el('br'),link('Editable Blender scene','../../'+v.blend));
 if(v.full)d.append(el('br'),link('8K Cycles render','../../'+v.full));
 if(v.shots?.length){d.append(el('h3','Diorama camera studies'));
  let strip=el('div',undefined,'images');
  for(const s of v.shots)strip.append(img('../../'+s.preview,'Cycles overview '+s.slot));
  d.append(strip,el('small','Overview directions derived from source keys. Immersive framing remains separate.'));
 }
 if(v.webglEvidence){d.append(el('h3','WebGL framebuffer evidence'));
  for(const f of v.webglEvidence.frames)d.append(link('View '+f.slot,'../../'+f.frame),el('br'));
 }
}
function showEvent(d,id){
 let s=B.scenes[id];if(!s)return;
 let old=document.getElementById('event-detail');if(old)old.remove();
 let c=el('div',undefined,'card');c.id='event-detail';c.append(el('div',s.kind+' · '+s.id,'tag'),el('h2',s.source_detail),link('Source · Bible page '+s.source_page,s.plot_source),el('p','Location proposal: '+s.location),el('p','Direction status: '+s.direction_status));
 let strip=el('div',undefined,'strip');for(let phase of ['Establish','Approach','Hold'])strip.append(el('span',phase+(['w1-s2','w1-1','w1-2','w1-4','w1-s7','w4-9','w1-7','w1-11'].includes(id)?' · PROPOSED':' · UNBUILT')));c.append(strip);
 for(const [k,v] of [['Opening',s.opening_frame],['Movement',s.camera_movement],['Hold',s.hold_frame],['Action',s.visitor_action],['Exit',s.exit_transition],['Requirements',s.build_requirements]])c.append(card(k,v));
 c.append(el('p','Candidate geometry is not verified for this event.'));
 if(s.primary_asset){c.append(button('Inspect candidate '+s.primary_asset,()=>{mode='assets';pick(s.primary_asset)}));if(B.captures[s.primary_asset])c.append(img(B.captures[s.primary_asset],'Candidate geometry study'))}
 if(id==='w4-9'){c.append(link('Proposed severed bridge study · unverified','../../previs/stage.html?id=severed_causeway_v1&ui=1'))}
 if(['w1-1','w1-2','w1-4','w1-s7','w4-9','w1-7','w1-11','w1-s2','w1-s1','w1-8','w1-9','w2-s2','w2-s1','w2-s3','w2-s4','w2-s7','w3-s5','w3-s7','w5-s7'].includes(id)){
  c.append(el('h3','Proposed browser frames · review required'));
  let frames=el('div',undefined,'images');
  for(let n=1;n<=3;n++)frames.append(img('events/'+id+'/'+n+'.png','Proposed frame '+n));
  const studyIds={'w39.1-4':'westview_dinner_v1','w68-8':'restored_school_v1','w3-s5':'expo_kitchen_v1','w3-s7':'diner_encounter_v1','w5-s7':'radio_bedroom_v1','w2-s7':'bar_observation_v1','w2-s4':'storm_shelter_v1','w2-s3':'campus_recognition_v1','w2-s1':'bruce_factory_v1','w2-s2':'bruce_apartment_v1','w1-9':'stark_sealed_prop_v1','w1-8':'stark_evidence_table_v1','w1-s1':'stark_awards_hall_v1','w1-s2':'workshop_replacement_v1','w1-1':'stark_roadside_v1','w1-2':'stark_cave_device_v1','w1-4':'stark_cave_armor_v1','w1-s7':'framed_reactor_v1','w4-9':'asgard_severed_v1','w1-7':'stark_press_room_v1','w1-11':'stark_press_room_v1'};
  if(D[studyIds[id]])showDiorama(c,D[studyIds[id]]);
  const ref=['w3-s5','w3-s7','w5-s7'].includes(id)?studyIds[id]:id==='w2-s7'?'bar-observation':id==='w2-s4'?'storm-shelter':id==='w2-s3'?'campus-recognition':id==='w2-s1'?'factory-observation':id==='w2-s2'?'breathing-apartment':id==='w1-9'?'sealed-prop':id==='w1-8'?'evidence-table':id==='w1-s1'?'awards-hall':id==='w1-1'?'roadside':id==='w4-9'?'asgard-break':['w1-7','w1-11'].includes(id)?'press-room':id;
  let archive=el('details');archive.append(el('summary','Source reference and original camera frames'));if(!['w39.1-4','w68-8'].includes(id))archive.append(img('reference-art/'+ref+'.png','Creative reference'));archive.append(frames,link('Frame manifest','events/'+id+'/manifest.json'));c.append(archive);
  c.append(el('br'),link('Play camera study','../../previs/stage.html?id='+studyIds[id]+'&ui=1'+(id==='w1-11'?'&scene=press-public':'')));
 }
 if(id==='w2-s2'){
  c.append(el('h3','Breathing morph · browser evidence'),img('studies/breathing-motion/neutral.png','Neutral pose'),img('studies/breathing-motion/inhaled.png','Inhaled pose'),link('Motion evidence','studies/breathing-motion/manifest.json'));
 }
 if(id==='w1-s2'){
  c.append(el('h3','Workshop sculpt revision · review required'));
  const comparison=el('div',undefined,'images');
  for(let n=1;n<=3;n++)comparison.append(img('studies/workshop-sculpt/'+n+'.png','Sculpt revision frame '+n));
  c.append(comparison,link('Revision evidence','studies/workshop-sculpt/manifest.json'),el('br'),link('Play sculpt revision','../../previs/stage.html?id=workshop_sculpt_v1&ui=1'));
 }
 c.append(el('h3','Source relationships'));
 for(let l of s.source_links||[])c.append(button(l.relationship+' · '+l.target,()=>goEvent(l.target)));
 d.append(c);c.scrollIntoView({block:'nearest'});
}
function restore(){let [m,id,e]=location.hash.slice(1).split('/');mode=['screens','stories','assets'].includes(m)?m:'screens';selected=id||'01';eventId=e||'';render()}
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{mode=b.dataset.mode;$('search').value='';pick(items()[0].id)});
$('search').oninput=render;window.onhashchange=restore;restore();
