import {scenePreview} from '../scene-preview.js';
const $=s=>document.querySelector(s);
const screens=await (await fetch('./source.json')).json();
const routes=await (await fetch('./routes.json')).json();
const ids=Object.keys(screens);
let screen=ids.includes(new URLSearchParams(location.search).get('screen'))?new URLSearchParams(location.search).get('screen'):'19';
let route=routes.find(r=>r.id===new URLSearchParams(location.search).get('route'))||routes[0], position=0, query='', category='Stories', permitted=new Set();
const el=(tag,text,cls)=>{let n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
const btn=(text,fn,primary=false)=>{let n=el('button',text,primary?'primary':'');n.onclick=fn;return n};
const panel=$('#panel');
let preview=null,renderToken=0;
const requestedEvent=new URLSearchParams(location.search).get('event');
if(requestedEvent&&route.recap.includes(requestedEvent))position=route.recap.indexOf(requestedEvent);
function allowed(id){try{return (JSON.parse(sessionStorage.getItem('loreverse-study-titles'))?.allowed||[]).includes(id)}catch{return false}}
function gate(unit,event,returnScreen,from=null){
 let url='../screen-composition-routes/?screen=14&route='+encodeURIComponent(unit)+'&event='+encodeURIComponent(event);
 if(returnScreen)url+='&return='+returnScreen;
 if(from)url+='&fromRoute='+encodeURIComponent(from.route)+'&fromEvent='+encodeURIComponent(from.event);
 location.href=url;
}
function go(id){screen=id;history.replaceState(null,'','?screen='+id+'&route='+encodeURIComponent(route.id)+'&event='+encodeURIComponent(route.recap[position]||''));render()}
function actions(items){let row=el('div',undefined,'actions');for(const [label,fn,primary] of items)row.append(btn(label,fn,primary));panel.append(row)}
function heading(t,sub){panel.append(el('h2',t),el('p',sub,'muted'))}
function chooseRoute(){
 let select=el('select');select.setAttribute('aria-label','Source route');
 for(let r of routes){let o=el('option',r.title);o.value=r.id;select.append(o)}select.value=route.id;
 select.onchange=()=>{route=routes.find(r=>r.id===select.value);position=0;render()};panel.append(select);
}
function render(){
 renderToken++;if(preview){preview.dispose();preview=null}
 document.body.dataset.screen=screen;
 $('#tabs').replaceChildren(...ids.map(id=>{let b=btn(id,()=>go(id));b.setAttribute('aria-current',String(id===screen));return b}));
 $('#kicker').textContent='SCREEN '+screen;$('#title').textContent=screens[screen].title;$('#description').textContent=screens[screen].visual;
 panel.replaceChildren();panel.className='panel';
 if(screen==='19'){
  heading('Sequence rail','Only source-ordered stops appear in this rail.');chooseRoute();
  let rail=el('div',undefined,'rail');for(let i=0;i<route.recap.length;i++){
   let b=btn(String(i+1).padStart(2,'0'),()=>{position=i;render()},i===position);
   b.setAttribute('aria-label','Stop '+(i+1));rail.append(b)
  }panel.append(rail);
  const event=route.recap[position];
  panel.append(el('output','Current stop · '+(event||'Unavailable')));
  if(event&&allowed(route.id)){preview=scenePreview(event);panel.append(preview.host)}
  else if(event)panel.append(btn('Allow '+route.title,()=>gate(route.id,event,'19')));
  actions([['Previous stop',()=>{if(position>0){position--;render()}}],
   ['Next scene',()=>{
    const next=route.recap[position+1];if(!next){location.href='../screen-composition-scenes/?screen=29&event='+encodeURIComponent(event||'');return}
    if(!allowed(route.id)){gate(route.id,next,'19');return}
    location.href='../screen-composition-pilot/?event='+encodeURIComponent(next);
   },true],['Related story',()=>go('20')],
   ['Finish chapter',()=>{location.href='../screen-composition-scenes/?screen=29&event='+encodeURIComponent(event||'')} ]]);
 }
 if(screen==='20'){
  heading('Connection review','Only explicit source connections may be followed.');chooseRoute();
  const event=route.recap[position];panel.append(el('div','Current stop · '+(event||'Unavailable'),'row'));
  const list=el('div',undefined,'connection-list');panel.append(list);
  if(!allowed(route.id))list.append(btn('Allow '+route.title,()=>gate(route.id,event,'20')));
  else if(event){
   const token=renderToken;list.append(el('p','Loading source connections','muted'));
   fetch('../scene-links/'+encodeURIComponent(route.id)+'.json').then(r=>{if(!r.ok)throw Error('Source links unavailable');return r.json()})
    .then(data=>{
     if(token!==renderToken)return;list.replaceChildren();const links=data.events[event]||[];
     if(!links.length)list.append(el('p','No declared connections for this stop.','muted'));
     for(const link of links){
      let row=el('div',undefined,'row');row.append(el('span',link.title+' · '+link.relationship.replaceAll('_',' ')));
      let follow=btn('Follow connection',()=>{
       if(link.status!=='AVAILABLE')return;
       if(!allowed(link.unit)){gate(link.unit,link.target,null,{route:route.id,event});return}
       location.href='../screen-composition-pilot/?event='+encodeURIComponent(link.target);
      });follow.disabled=link.status!=='AVAILABLE';row.append(follow);list.append(row)
     }
    }).catch(e=>{if(token===renderToken)list.textContent=e.message});
  }
  actions([['Stay',()=>go('19'),true]]);
 }
 if(screen==='21'){
  heading('Supplementary observations','Observations are separate from the ordered recap.');chooseRoute();
  let rows=el('div',undefined,'rows');for(let id of route.observations){let r=el('div',undefined,'row');r.append(el('span',id),btn('Open observation',()=>{location.href='../screen-composition-routes/?screen=14&route='+encodeURIComponent(route.id)+'&event='+encodeURIComponent(id)}));rows.append(r)}
  panel.append(rows);actions([['Back to story',()=>go('19')]]);
 }
 if(screen==='25'){
  heading('Continuity rails','Select independent source routes. No merged chronology.');
  let a=el('select'),b=el('select');a.setAttribute('aria-label','First continuity');b.setAttribute('aria-label','Second continuity');
  for(let r of routes){for(let sel of [a,b]){let o=el('option',r.title);o.value=r.id;sel.append(o)}}b.value=routes[1].id;
  panel.append(a,b);
  let rails=el('div',undefined,'rails');function draw(){rails.replaceChildren();for(let [label,sel] of [['Rail A',a],['Rail B',b]]){
   let r=routes.find(r=>r.id===sel.value),col=el('section',undefined,'continuity');col.append(el('small',label),el('h3',r.title),el('p',r.recap.length+' source stops','muted'),btn('Review branch',()=>{location.href='../screen-composition-routes/?screen=14&route='+encodeURIComponent(r.id)}));rails.append(col)
  }}a.onchange=b.onchange=draw;draw();panel.append(rails);
 }
 if(screen==='26'){
  heading('Search safe labels','Results remain locked until their destination is reviewed.');
  let tabs=el('div',undefined,'actions');for(let c of ['Stories','Places','People','Objects'])tabs.append(btn(c,()=>{category=c;render()},c===category));panel.append(tabs);
  let input=el('input');input.type='search';input.placeholder='Search titles';input.value=query;input.setAttribute('aria-label','Search safe labels');panel.append(input);
  let rows=el('div',undefined,'rows');panel.append(rows);
  function draw(){rows.replaceChildren();if(category!=='Stories'){rows.append(el('p','No reviewed labels available for this category.','muted'));return}
   for(let r of routes.filter(r=>r.title.toLowerCase().includes(query.toLowerCase()))){let row=el('div',undefined,'row');row.append(el('span',r.title),btn('Review',()=>{location.href='../screen-composition-routes/?screen=13&route='+encodeURIComponent(r.id)}));rows.append(row)}}
  input.oninput=()=>{query=input.value;draw()};draw();actions([['Close',()=>panel.append(el('output','Search closed.'))]]);
 }
 if(screen==='27'){
  heading('Route catalogue','Source routes shown in source order.');chooseRoute();
  panel.append(el('p',route.recap.length+' ordered stops · '+route.observations.length+' separate observations','muted'));
  actions([['Start route',()=>{location.href='../screen-composition-routes/?screen=13&route='+encodeURIComponent(route.id)},true],['Back',()=>{location.href='../screen-composition-atlas/?screen=06'}]]);
 }
}
render();
