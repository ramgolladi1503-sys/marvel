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
  d.append(el('small','Board images are editable design proposals. Cinematic artwork remains subject to review.'))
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
 let c=el('div',undefined,'card');c.id='event-detail';
 c.append(el('div',s.kind+' · '+s.id,'tag'),el('h2',s.source_detail),
  link('Open cinematic scene','../../cinematic/index.html?event='+encodeURIComponent(id)),
  el('p','Source page '+s.source_page),link('Source outline',s.plot_source),
  el('p','Artwork and camera review are available in the cinematic atlas.'));
 d.append(c);
}
function restore(){let [m,id,e]=location.hash.slice(1).split('/');mode=['screens','stories','assets'].includes(m)?m:'screens';selected=id||'01';eventId=e||'';render()}
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{mode=b.dataset.mode;$('search').value='';pick(items()[0].id)});
$('search').oninput=render;window.onhashchange=restore;restore();
