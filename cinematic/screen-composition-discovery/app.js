const $=s=>document.querySelector(s);
const screens=await (await fetch('./source.json')).json();
const routes=await (await fetch('./routes.json')).json();
const ids=Object.keys(screens);
let screen=ids.includes(new URLSearchParams(location.search).get('screen'))?new URLSearchParams(location.search).get('screen'):'19';
let route=routes.find(r=>r.id===new URLSearchParams(location.search).get('route'))||routes[0], position=0, query='', category='Stories', permitted=new Set();
const el=(tag,text,cls)=>{let n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
const btn=(text,fn,primary=false)=>{let n=el('button',text,primary?'primary':'');n.onclick=fn;return n};
const panel=$('#panel');
function go(id){screen=id;history.replaceState(null,'','?screen='+id);render()}
function actions(items){let row=el('div',undefined,'actions');for(const [label,fn,primary] of items)row.append(btn(label,fn,primary));panel.append(row)}
function heading(t,sub){panel.append(el('h2',t),el('p',sub,'muted'))}
function chooseRoute(){
 let select=el('select');select.setAttribute('aria-label','Source route');
 for(let r of routes){let o=el('option',r.title);o.value=r.id;select.append(o)}select.value=route.id;
 select.onchange=()=>{route=routes.find(r=>r.id===select.value);position=0;render()};panel.append(select);
}
function render(){
 $('#tabs').replaceChildren(...ids.map(id=>{let b=btn(id,()=>go(id));b.setAttribute('aria-current',String(id===screen));return b}));
 $('#kicker').textContent='SCREEN '+screen;$('#title').textContent=screens[screen].title;$('#description').textContent=screens[screen].visual;
 panel.replaceChildren();panel.className='panel';
 if(screen==='19'){
  heading('Sequence rail','Only source-ordered stops appear in this rail.');chooseRoute();
  let rail=el('div',undefined,'rail');for(let i=0;i<route.recap.length;i++){let b=btn(String(i+1).padStart(2,'0'),()=>{position=i;render()},i===position);b.setAttribute('aria-label','Stop '+(i+1));rail.append(b)}panel.append(rail);
  panel.append(el('output','Current stop · '+(route.recap[position]||'Unavailable')));
  actions([['Previous',()=>{location.href='../../../docs/preproduction/screens/33/study.html'}],
   ['Next scene',()=>{
    if(position>=route.recap.length-1){location.href='../../../docs/preproduction/screens/29/study.html';return}
    let permission=null;try{permission=JSON.parse(sessionStorage.getItem('loreverse-study-permitted'))}catch{}
    if(!permission||permission.route!==route.id){location.href='../screen-composition-routes/?screen=14&route='+encodeURIComponent(route.id);return}
    location.href='../../../docs/preproduction/screens/15/study.html?route='+encodeURIComponent(route.id)+'&event='+encodeURIComponent(route.recap[position+1]);
   },true],['Related story',()=>go('20')],
   ['Finish chapter',()=>{location.href='../../../docs/preproduction/screens/29/study.html'}]]);
 }
 if(screen==='20'){
  heading('Connection review','Only explicit source connections may be followed.');chooseRoute();
  panel.append(el('div','Current route · '+route.title,'row'));
  panel.append(el('div','No verified connection selected','row muted'));
  actions([['Follow connection',()=>panel.append(el('output','Choose a verified relationship first.'))],['Stay',()=>go('19'),true]]);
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
