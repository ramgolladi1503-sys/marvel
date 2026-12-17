const $=s=>document.querySelector(s);
const data=await (await fetch('./source.json')).json();
const metadata=await (await fetch('./title_metadata.json')).json();
const ids=Object.keys(data.screens);
let screen=ids.includes(new URLSearchParams(location.search).get('screen'))?new URLSearchParams(location.search).get('screen'):'04';
let savedState={};try{savedState=JSON.parse(sessionStorage.getItem('loreverse-study-titles'))||{}}catch{}
let allowed=new Set(savedState.allowed||[]), draft=new Set(allowed), journal=savedState.journal||[], selected=null;
function persist(){sessionStorage.setItem('loreverse-study-titles',JSON.stringify({allowed:[...allowed],journal}))}
function visit(path){location.href=path}
const el=(tag,txt,cls)=>{const n=document.createElement(tag);if(txt!==undefined)n.textContent=txt;if(cls)n.className=cls;return n};
const button=(text,fn,cls)=>{const b=el('button',text,cls);b.onclick=fn;return b};
const title=id=>data.titles.find(t=>t.id===id)?.title||id;
const panel=$('#panel');
function go(id){screen=id;if(id==='04')draft=new Set(allowed);history.replaceState(null,'','?screen='+id);render()}
function action(label,fn,primary=false){return button(label,fn,primary?'primary':'')}
function render(){
 $('#tabs').replaceChildren(...ids.map(id=>{const b=button(id,()=>go(id));b.setAttribute('aria-current',String(id===screen));return b}));
 const s=data.screens[screen];$('#kicker').textContent='SCREEN '+screen;$('#title').textContent=s.title;$('#description').textContent=s.visual;
 panel.replaceChildren();panel.className='panel';
 if(screen==='04')permissions();
 if(screen==='12')library();
 if(screen==='30')journalView();
 if(screen==='31')recovery();
}
function listControls(heading,mode,container=panel){
 container.append(el('h2',heading));
 const filters=el('div',undefined,'filters'), search=el('input');search.type='search';
 search.placeholder='Find a source title';search.setAttribute('aria-label','Find a source title');filters.append(search);
 let format=null,access=null;
 if(mode==='library'){
  function select(label,values){let node=el('select');node.setAttribute('aria-label',label);
   for(let v of values){let opt=el('option',v);opt.value=v;node.append(opt)}filters.append(node);return node}
  format=select('Format',['All formats','Film','Episode','Other']);
  access=select('Permission',['All permissions','Allowed','Locked']);
 }
 container.append(filters);
 const rows=el('div',undefined,'rows');container.append(rows);
 const refresh=()=>{rows.replaceChildren();
  for(const t of data.titles.filter(t=>t.title.toLowerCase().includes(search.value.toLowerCase())
   &&(!format||format.value==='All formats'||metadata.titles[t.id]?.format===format.value)
   &&(!access||access.value==='All permissions'||(access.value==='Allowed')===allowed.has(t.id)))){
   const row=el('div',undefined,'row');
   if(mode==='permission'){
    const label=el('label'),box=el('input');box.type='checkbox';box.checked=draft.has(t.id);
    box.onchange=()=>{box.checked?draft.add(t.id):draft.delete(t.id);count.textContent=draft.size+' titles selected'};
    label.append(box,el('span',t.title));row.append(label);
   }else{
    const name=el('div');name.append(el('span',t.title),el('small',metadata.titles[t.id]?.date||'','title-date'));
    row.append(name,button(allowed.has(t.id)?'Select':'Locked',()=>{selected=t.id;
     if(allowed.has(t.id))visit('../screen-composition-routes/?screen=13&route='+encodeURIComponent(t.id));
     else status.textContent='Permission required before opening scene details.'}));
   }
   rows.append(row);
  }
  if(!rows.children.length)rows.append(el('p','No matching titles.','muted'));
 };
 const count=el('output',draft.size+' titles selected'),status=el('output','Select a title to review access.');
 if(mode==='permission')container.append(count);else container.append(status);
 search.oninput=refresh;if(format)format.onchange=refresh;if(access)access.onchange=refresh;refresh();
 return {count,status};
}
function permissions(){
 panel.append(el('p','Choose which titles may reveal story details. Changes apply to this study session.','muted'));
 const dialog=el('dialog',undefined,'permission-dialog');dialog.setAttribute('aria-label','Title permissions');
 panel.append(dialog);listControls('Choose titles to unlock','permission',dialog);
 const close=()=>{draft=new Set(allowed);visit('../screen-composition-routes/?screen=03')};
 dialog.addEventListener('cancel',e=>{e.preventDefault();close()});
 const actions=el('div',undefined,'actions');
 actions.append(action('Apply',()=>{allowed=new Set(draft);if(!allowed.has(selected))selected=null;persist();
  visit('../screen-composition-atlas/?screen=06')},true),action('Cancel',close));
 dialog.append(actions);dialog.showModal();
}
function library(){
 const {status}=listControls('205 source titles','library');
 const actions=el('div',undefined,'actions');actions.append(action('Save permitted visit',()=>{if(selected&&allowed.has(selected)){if(!journal.includes(selected))journal.push(selected);persist();status.textContent='Visit saved for this study session.'}else status.textContent='Select an unlocked title first.'},true),action('Permissions',()=>go('04')),action('Journal',()=>go('30')));panel.append(actions);
}
function journalView(){
 panel.append(el('h2','Saved visits'),el('p','Study-session visits only. Saved titles are checked against current permissions.','muted'));
 const rows=el('div',undefined,'rows');panel.append(rows);
 function draw(){rows.replaceChildren();if(!journal.length)rows.append(el('p','No saved visits yet.'));
 for(const id of journal){const row=el('div',undefined,'row');row.append(el('span',title(id)),button('Resume',()=>{if(allowed.has(id)){selected=id;visit('../screen-composition-routes/?screen=13&route='+encodeURIComponent(id))}}),button('Remove',()=>{journal=journal.filter(x=>x!==id);persist();draw()}));rows.append(row)}}
 draw();panel.append(button('Open library',()=>go('12'),'primary'));
}
function recovery(){
 panel.append(el('h2','Scene request paused'),el('p','The previous view remains safe while the request is pending.'));
 const meter=el('div',undefined,'meter'),fill=el('span');fill.style.width='35%';meter.append(fill);panel.append(meter);
 const status=el('output','Waiting for a new request.');panel.append(status);
 let request=0;
 const actions=el('div',undefined,'actions');actions.append(action('Retry',()=>{request++;visit('../../../docs/preproduction/screens/10/study.html')},true),action('Cancel',()=>{request++;visit('../../../docs/preproduction/screens/33/study.html')}),action('Low detail',()=>{request++;visit('../screen-composition-routes/?screen=34')}));panel.append(actions);
}
render();
