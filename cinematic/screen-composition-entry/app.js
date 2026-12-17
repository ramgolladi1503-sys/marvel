import {scenePreview} from '../scene-preview.js';
import {openingStage} from './stage.js';
const $=s=>document.querySelector(s);
const screens=await (await fetch('./source.json')).json(), entities=await (await fetch('./entities.json')).json();
const ids=Object.keys(screens).sort();
let screen=ids.includes(new URLSearchParams(location.search).get('screen'))?new URLSearchParams(location.search).get('screen'):'01';
let person=entities.characters[0], artifact=entities.artifacts[0], query='', sheet=true, angle=0, savedFrame=null;
const el=(tag,text,cls)=>{let n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
const btn=(text,fn,primary=false)=>{let n=el('button',text,primary?'primary':'');n.onclick=fn;return n};
const panel=$('#panel');
let stageView=null, mobilePreview=null, reduced=false, sound=false, ambience=null;
function stopSound(){if(ambience){ambience.pause();ambience=null}}
function startSound(){
 if(!sound)return;
 ambience=new Audio('../../docs/preproduction/cinematic-sfx/ambience-open.wav');
 ambience.loop=true;ambience.volume=.25;
 ambience.play().catch(()=>{sound=false;stopSound();let b=document.querySelector('#stage-sound');if(b){b.textContent='Enable sound';b.setAttribute('aria-pressed','false')}});
}
function go(id){if(id==='03'){location.href='../screen-composition-routes/?screen=03';return}if(screens[id]){screen=id;history.replaceState(null,'','?screen='+id);render()}else location.href='../../../docs/preproduction/screens/'+id+'/study.html'}
function heading(t,sub){panel.append(el('h2',t),el('p',sub,'muted'))}
function actions(items){let row=el('div',undefined,'actions');for(let [label,fn,primary] of items)row.append(btn(label,fn,primary));panel.append(row)}
function render(){
 if(stageView){stageView.dispose();stageView=null}
 if(mobilePreview){mobilePreview.dispose();mobilePreview=null}
 if(screen!=='01'&&screen!=='02'){sound=false;stopSound()}
 $('#tabs').replaceChildren(...ids.map(id=>{let b=btn(id,()=>go(id));b.setAttribute('aria-current',String(id===screen));return b}));
 $('#kicker').textContent='SCREEN '+screen;$('#title').textContent=screens[screen].title;$('#description').textContent=screens[screen].visual;panel.replaceChildren();panel.className='panel';
 if(screen==='01'||screen==='02'){
  stageView=openingStage(screen,()=>reduced);panel.append(stageView.stage);
  let controls=el('div',undefined,'stage-controls');
  let audio=btn(sound?'Mute sound':'Enable sound',()=>{sound=!sound;stopSound();if(sound)startSound();
   audio.textContent=sound?'Mute sound':'Enable sound';audio.setAttribute('aria-pressed',String(sound))});
  audio.id='stage-sound';audio.setAttribute('aria-pressed',String(sound));
  let label=el('label','Reduce motion '),toggle=el('input');toggle.type='checkbox';toggle.checked=reduced;
  toggle.onchange=()=>{reduced=toggle.checked};label.append(toggle);controls.append(audio,label);panel.append(controls);
  if(screen==='01')actions([['Enter',()=>stageView.enter(()=>go('02')),true],['Skip intro',()=>go('03')]]);
  else actions([['Continue',()=>go('03'),true],['Skip',()=>go('03')]]);
 }
 if(screen==='22'){
  heading('Character index','Source character labels · likenesses require clearance.');
  let input=el('input');input.type='search';input.placeholder='Find a character';input.value=query;input.setAttribute('aria-label','Find a character');panel.append(input);
  let rows=el('div',undefined,'rows');panel.append(rows);
  function draw(){rows.replaceChildren();for(let p of entities.characters.filter(p=>p.name.toLowerCase().includes(query.toLowerCase()))){
   let row=el('div',undefined,'row');row.append(el('span',p.name),btn('Choose',()=>{person=p;go('23')}));rows.append(row)
  }}input.oninput=()=>{query=input.value;draw()};draw();actions([['Back',()=>go('06')]]);
 }
 if(screen==='23'){
  heading(person.name,'Character study · credited units do not establish scene presence.');
  for(let [label,values] of [['Variant references',person.variants],['Credited source units',person.credited_units]]){
   let rail=el('section',undefined,'entity-rail');rail.append(el('small',label));for(let v of values)rail.append(el('span',v,'chip'));panel.append(rail)
  }
  panel.append(el('p','Event-level permissions and presence require review.','muted'));
  actions([['Visit event',()=>go('14')],['Related person',()=>go('22')],['Back',()=>go('06')]]);
 }
 if(screen==='24'){
  heading('Artifact catalogue','Source asset references · orbit unavailable until geometry review.');
  let sel=el('select');sel.setAttribute('aria-label','Artifact');for(let a of entities.artifacts){let o=el('option',a.name);o.value=a.id;sel.append(o)}sel.value=artifact.id;sel.onchange=()=>{artifact=entities.artifacts.find(a=>a.id===sel.value);render()};panel.append(sel);
  panel.append(el('div','GEOMETRY REVIEW REQUIRED','slate'));
  let rail=el('section',undefined,'entity-rail');rail.append(el('small','Source event references'));for(let id of artifact.event_ids)rail.append(el('span',id,'chip'));panel.append(rail);
  actions([['Follow history',()=>go('14')],['Compare timelines',()=>go('25')],['Back',()=>go('06')]]);
 }
 if(screen==='33'){
  let saved=null;try{saved=JSON.parse(sessionStorage.getItem('loreverse-study-camera'))}catch{}
  const valid=saved?.version===1&&typeof saved.eventId==='string';
  heading('Previous location',valid?'A camera frame is saved for this session.':'No saved camera in this study session.');
  if(!valid)panel.append(el('div','RESTORE FRAME UNAVAILABLE','slate'));
  actions([['Restored scene',()=>{if(valid)location.href='../screen-composition-scenes/?screen=16&resume=1&event='+encodeURIComponent(saved.eventId);
   else panel.append(el('output','No valid saved frame to restore.'))},true],
   ['Atlas',()=>{location.href='../screen-composition-atlas/?screen=06'}],
   ['Journal',()=>{location.href='../screen-composition-types/?screen=30'}]]);
 }
 if(screen==='35'){
  heading('Focused mobile view','One held scene with an action sheet.');
  const event=new URLSearchParams(location.search).get('event')||'w4-9';
  mobilePreview=scenePreview(event);panel.append(mobilePreview.host);
  const sheetNode=el('div',undefined,'mobile-actions'),toggle=btn(sheet?'Hide controls':'Show controls',()=>{
   sheet=!sheet;sheetNode.hidden=!sheet;toggle.textContent=sheet?'Hide controls':'Show controls';
   toggle.setAttribute('aria-expanded',String(sheet));
  });
  toggle.setAttribute('aria-expanded',String(sheet));panel.append(toggle,sheetNode);sheetNode.hidden=!sheet;
  function visit(module,screen){location.href='../screen-composition-'+module+'/?screen='+screen+'&route='+encodeURIComponent(event.replace(/-s?\d+$/,''))+'&event='+encodeURIComponent(event)}
  let row=el('div',undefined,'actions');row.append(btn('Inspect',()=>visit('scenes','17'),true),
   btn('Next',()=>visit('discovery','19')),btn('Map',()=>visit('atlas','06')));sheetNode.append(row);
 }
}
render();
