import {openingStage} from '../screen-composition-entry/stage.js';
const $=s=>document.querySelector(s);
const screens=await (await fetch('./source.json')).json();
const routes=await (await fetch('./routes.json')).json();
const ids=Object.keys(screens);
let screen=ids.includes(new URLSearchParams(location.search).get('screen'))?new URLSearchParams(location.search).get('screen'):'03';
const params=new URLSearchParams(location.search);
const detailRoutes=await (await fetch('../screen-composition-discovery/routes.json')).json();
let stored=null;try{stored=JSON.parse(sessionStorage.getItem('loreverse-study-permitted'))}catch{}
let route=routes.find(r=>r.id===params.get('route'))||routes[0], requestedEvent=params.get('event'), returnScreen=params.get('return'), fromRoute=params.get('fromRoute'), fromEvent=params.get('fromEvent'),
 consent=false, saved=routes.find(r=>r.id===stored?.route)||null, motion='Reduced', sound=false, detail='Low';
const el=(tag,text,cls)=>{let n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
const btn=(text,fn,primary=false)=>{let n=el('button',text,primary?'primary':'');n.onclick=fn;return n};
const panel=$('#panel');
let backdrop=null;
function go(id){if(!screens[id]){panel.append(el('p','Destination '+id+' requires its own review board.','muted'));return}screen=id;history.replaceState(null,'','?screen='+id);render()}
function actions(items){let row=el('div',undefined,'actions');for(const [label,fn,primary] of items)row.append(btn(label,fn,primary));panel.append(row)}
function heading(text,body){panel.append(el('h2',text),el('p',body,'muted'))}
function render(){
 document.body.dataset.screen=screen;
 if(backdrop){backdrop.dispose();backdrop.stage.remove();backdrop=null}
 if(screen==='03'){
  backdrop=openingStage('03',()=>true);backdrop.stage.classList.add('entry-backdrop');
  backdrop.stage.setAttribute('aria-hidden','true');document.body.prepend(backdrop.stage);
 }
 $('#tabs').replaceChildren(...ids.map(id=>{let b=btn(id,()=>go(id));b.setAttribute('aria-current',String(id===screen));return b}));
 $('#kicker').textContent='SCREEN '+screen;$('#title').textContent=screens[screen].title;$('#description').textContent=screens[screen].visual;
 panel.replaceChildren();panel.className='panel';
 if(screen==='03'){
  heading('Choose your entry','Set a starting point for this visit.');
  for(const [label,target] of [['Start fresh','06'],['After Endgame','04'],['Select watched titles','04'],['Explore safely','06']]){
   let row=btn(label,()=>{if(target==='04')location.href='../screen-composition-types/?screen=04';else location.href='../screen-composition-atlas/?screen=06'});
   row.className='row';panel.append(row)
  }
 }
 if(screen==='05'){
  heading('Saved location',saved?title(saved):'No saved location in this study session.');
  actions([['Resume',()=>{if(saved){route=saved;go('13')}else panel.append(el('p','No permitted saved location to resume.','muted'))},true],['Start over',()=>go('03')],['Clear progress',()=>go('36')]]);
 }
 if(screen==='13'){
  heading('Route preview','Choose a safe title label. Story details remain locked.');
  let select=el('select');select.setAttribute('aria-label','Source title');
  for(const r of routes){let o=el('option',r.title);o.value=r.id;select.append(o)}select.value=route.id;select.onchange=()=>{route=routes.find(r=>r.id===select.value);consent=false;render()};panel.append(select);
  panel.append(el('p',route.beatCount+' ordered stops · '+route.observations+' separate observations','muted'));
  for(let i=0;i<route.beatCount;i++){let r=el('div',undefined,'row');r.append(el('span','Stop '+String(i+1).padStart(2,'0')),el('span','Locked','muted'));panel.append(r)}
  actions([['Start / resume',()=>go('14'),true],['Companion observations',()=>{location.href='../screen-composition-discovery/?screen=21&route='+encodeURIComponent(route.id)}],['Back',()=>{location.href='../screen-composition-types/?screen=12'}]]);
 }
 if(screen==='14'){
  heading('Permission required',route.title);
  panel.append(el('p','Allow this title to continue to its scene study. No scene content is loaded here.','muted'));
  actions([['Allow',()=>{const detail=detailRoutes.find(r=>r.id===route.id);
 if(!detail||requestedEvent&&![...detail.observations,...detail.recap].includes(requestedEvent)){panel.append(el('output','Source event unavailable.'));return}
 consent=true;saved=route;
 sessionStorage.setItem('loreverse-study-permitted',JSON.stringify({route:route.id,event:requestedEvent}));
 let permissions={};try{permissions=JSON.parse(sessionStorage.getItem('loreverse-study-titles'))||{}}catch{}
 permissions.allowed=[...new Set([...(permissions.allowed||[]),route.id])];sessionStorage.setItem('loreverse-study-titles',JSON.stringify(permissions));
 location.href=returnScreen==='19'||returnScreen==='20'?
 '../screen-composition-discovery/?screen='+returnScreen+'&route='+encodeURIComponent(route.id)+'&event='+encodeURIComponent(requestedEvent||''):
 requestedEvent?'../screen-composition-pilot/?event='+encodeURIComponent(requestedEvent):'../screen-composition-discovery/?screen=19&route='+encodeURIComponent(route.id)},true],['Cancel / restore',()=>{
 if(fromRoute&&fromEvent){location.href='../screen-composition-discovery/?screen=20&route='+encodeURIComponent(fromRoute)+'&event='+encodeURIComponent(fromEvent);return}
 if(returnScreen==='19'||returnScreen==='20'){location.href='../screen-composition-discovery/?screen='+returnScreen+'&route='+encodeURIComponent(route.id)+'&event='+encodeURIComponent(requestedEvent||'');return}
 go('13')
 }]]);
 }
 if(screen==='34'){
  heading('Still mode','Text-only fallback · no automatic motion or live geometry.');
  panel.append(el('p','Keyboard navigation remains available.','muted'));
  actions([['Continue',()=>{location.href='../../../docs/preproduction/screens/15/study.html'},true],['Try 3D',()=>{location.href='../../../docs/preproduction/screens/31/study.html'}],['Settings',()=>go('36')]]);
 }
 if(screen==='36'){
  heading('Visit preferences','Changes apply to this study session.');
  function choice(label,options,value,change){let row=el('div',undefined,'row'),sel=el('select');sel.setAttribute('aria-label',label);for(let v of options){let o=el('option',v);sel.append(o)}sel.value=value;sel.onchange=()=>change(sel.value);row.append(el('span',label),sel);panel.append(row)}
  choice('Motion',['Reduced','Full'],motion,v=>motion=v);
  choice('Sound',['Off','On'],sound?'On':'Off',v=>sound=v==='On');
  choice('Detail',['Low','High'],detail,v=>detail=v);
  actions([['Save / close',()=>{panel.append(el('output','Preferences saved for this study session.'))},true],['Return to entry',()=>go('03')],['Map',()=>{location.href='../../../docs/preproduction/screens/06/study.html'}]]);
  panel.append(btn('Reset progress',()=>{let confirm=el('div',undefined,'row');confirm.append(el('span','Clear saved study progress?'),btn('Confirm',()=>{saved=null;consent=false;render()}),btn('Keep',()=>confirm.remove()));panel.append(confirm)}));
 }
}
function title(r){return r.title}
render();
