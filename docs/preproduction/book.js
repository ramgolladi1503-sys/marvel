'use strict';
const $=id=>document.getElementById(id), B=window.BOOK;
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
   let c=card(edge.id+' · '+edge.action,edge.mode+' · '+edge.duration_ms+' ms. '+edge.phases[1].instruction);let strip=el('div',undefined,'strip');for(let v of ['Start '+x.id,'Change · cut','Hold '+edge.destination])strip.append(el('span',v));c.append(strip,button('View destination '+edge.destination,()=>pick(edge.destination)));d.append(c)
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
  if(B.captures[x.id])d.append(img(B.captures[x.id],'Actual WebGL geometry study'));
  d.append(el('h3','Source associations · unverified'));
  for(const id of x.event_ids||[])d.append(button(id,()=>goEvent(id)));
 }
}
function goEvent(id){let s=B.scenes[id];if(!s)return;mode='stories';pick(s.unit,id)}
function showEvent(d,id){
 let s=B.scenes[id];if(!s)return;
 let old=document.getElementById('event-detail');if(old)old.remove();
 let c=el('div',undefined,'card');c.id='event-detail';c.append(el('div',s.kind+' · '+s.id,'tag'),el('h2',s.source_detail),link('Source · Bible page '+s.source_page,s.plot_source),el('p','Location proposal: '+s.location),el('p','Direction status: '+s.direction_status));
 let strip=el('div',undefined,'strip');for(let phase of ['Establish','Approach','Hold'])strip.append(el('span',phase+' · UNBUILT'));c.append(strip);
 for(const [k,v] of [['Opening',s.opening_frame],['Movement',s.camera_movement],['Hold',s.hold_frame],['Action',s.visitor_action],['Exit',s.exit_transition],['Requirements',s.build_requirements]])c.append(card(k,v));
 c.append(el('p','Candidate geometry is not verified for this event.'));
 if(s.primary_asset){c.append(button('Inspect candidate '+s.primary_asset,()=>{mode='assets';pick(s.primary_asset)}));if(B.captures[s.primary_asset])c.append(img(B.captures[s.primary_asset],'Candidate geometry study'))}
 if(id==='w4-9'){c.append(link('Proposed severed bridge study · unverified','../../previs/stage.html?id=severed_causeway_v1&ui=1'))}
 c.append(el('h3','Source relationships'));
 for(let l of s.source_links||[])c.append(button(l.relationship+' · '+l.target,()=>goEvent(l.target)));
 d.append(c);c.scrollIntoView({block:'nearest'});
}
function restore(){let [m,id,e]=location.hash.slice(1).split('/');mode=['screens','stories','assets'].includes(m)?m:'screens';selected=id||'01';eventId=e||'';render()}
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{mode=b.dataset.mode;$('search').value='';pick(items()[0].id)});
$('search').oninput=render;window.onhashchange=restore;restore();
