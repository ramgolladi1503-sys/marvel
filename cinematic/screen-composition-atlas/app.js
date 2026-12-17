import {atlasStage} from './atlas-stage.js';
const $=s=>document.querySelector(s);
const screens=await (await fetch('./source.json')).json();
const ids=Object.keys(screens).sort();
let screen=ids.includes(new URLSearchParams(location.search).get('screen'))?new URLSearchParams(location.search).get('screen'):'06';
let realm='Asgard', region='New York', step=0;
const art={
 Asgard:'asgard.png',Earth:'manhattan-2012.png','New York':'manhattan-2012.png',Wakanda:'wakanda.png'
};
const el=(tag,text,cls)=>{let n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
const btn=(text,fn,primary=false)=>{let n=el('button',text,primary?'primary':'');n.onclick=fn;return n};
const panel=$('#panel');
let atlasView=null;
function go(id){if(id==='08'&&!['New York','Wakanda','Malibu'].includes(region))region='New York';const modules={'03':'routes','04':'types','05':'routes','12':'types','19':'discovery','20':'discovery','21':'discovery','25':'discovery','26':'discovery','27':'discovery','30':'types','31':'types','34':'routes','36':'routes'};
 if(modules[id]){location.href='../screen-composition-'+modules[id]+'/?screen='+id;return}
 if(screens[id]){screen=id;history.replaceState(null,'','?screen='+id);render()}else{location.href='../../../docs/preproduction/screens/'+id+'/study.html'}}
function heading(t,sub){panel.append(el('h2',t),el('p',sub,'muted'))}
function image(name){if(!art[name]){return el('p','No held illustration for '+name+'.','muted')}let f=el('figure',undefined,'atlas-figure'),im=el('img');im.src='../../../docs/preproduction/cinematic-art/local/diorama/'+art[name];im.alt=name+' held illustration';f.append(im,el('figcaption','HELD ILLUSTRATION · '+name));return f}
function actions(items){let row=el('div',undefined,'actions');for(const [label,fn,primary] of items)row.append(btn(label,fn,primary));panel.append(row)}
function cards(names,select){let grid=el('div',undefined,'atlas-grid');for(let name of names){let card=el('section',undefined,'atlas-card');card.append(image(name),btn(name,()=>select(name)));grid.append(card)}panel.append(grid)}
function render(){
 document.body.dataset.screen=screen;
 if(atlasView){atlasView.dispose();atlasView=null}
 $('#tabs').replaceChildren(...ids.map(id=>{let b=btn(id,()=>go(id));b.setAttribute('aria-current',String(id===screen));return b}));
 $('#kicker').textContent='SCREEN '+screen;$('#title').textContent=screens[screen].title;$('#description').textContent=screens[screen].visual;panel.replaceChildren();panel.className='panel';
 if(['06','07','08'].includes(screen)){
  const names=screen==='06'?['Asgard','Wakanda','New York 2012']:screen==='07'?['Asgard']:['New York 2012','Wakanda'];
  atlasView=atlasStage(names,name=>{if(screen==='07')realm=name;
   if(screen==='08'){region=name==='New York 2012'?'New York':name;const label=$('#selected-region');if(label)label.textContent='Focused · '+region}
  });
  panel.append(atlasView.stage);
 }
 if(['09','10','11'].includes(screen)){
  const world=region==='New York'?'New York 2012':region;
  if(['New York 2012','Wakanda','Asgard'].includes(world)){
   atlasView=atlasStage([world],null,{hideMarkers:true,step:screen==='10'?step:screen==='11'?3:0});
   panel.append(atlasView.stage);
  }else panel.append(el('div','Geometry unavailable · '+region,'slate'));
 }
 if(screen==='06'){
  heading('Atlas hub','Choose an available study or open a catalogue.');
  actions([['Earth',()=>go('08'),true],['Other realms',()=>go('07')]]);
  actions([['Stories',()=>go('12')],['Characters',()=>go('22')],['Artifacts',()=>go('24')],['Search',()=>go('26')],['Resume',()=>go('05')]]);
 }
 if(screen==='07'){
  heading('Choose a realm','Available visual studies are held for review.');

  panel.append(el('output','Focused · '+realm));
  actions([['Enter realm',()=>{region=realm;go('09')},true],['TVA / timelines',()=>go('25')],['Back to map',()=>go('06')]]);
 }
 if(screen==='08'){
  heading('Earth regions','Select a region to review its world study.');
  let selected=el('output','Focused · '+region);selected.id='selected-region';panel.append(selected);
  actions([['Visit selected region',()=>go('09'),true],['New York',()=>{region='New York';go('09')}],['Wakanda',()=>{region='Wakanda';go('09')}]]);
  actions([['Malibu',()=>{region='Malibu';go('09')}]]);
  actions([['Back',()=>go('06')]]);
 }
 if(screen==='09'){
  heading(region,'World study · available histories require source review.');

  actions([['Enter',()=>{step=0;go('10')},true],['Choose history',()=>go('12')],['Back',()=>go('06')]]);
 }
 if(screen==='10'){
  heading('Threshold · '+region,'Advance the proposed camera approach or return to the overview.');
  let count=el('output','Approach '+(step+1)+' / 4');panel.append(count);
  actions([['Advance approach',()=>{step=Math.min(3,step+1);atlasView?.setStep(step);count.textContent='Approach '+(step+1)+' / 4'}],
   ['Arrive',()=>go('11'),true],['Cancel',()=>go('09')],['Loading / error',()=>go('31')]]);
 }
 if(screen==='11'){
  heading('Arrival · '+region,'Inspect the held world or open a source review board.');
  if(atlasView){
   let hotspots=el('div',undefined,'hotspots');
   for(let [label,id] of [['Inspect object','17'],['Start story','13'],['Interior / room','15']])hotspots.append(btn(label,()=>go(id)));
   atlasView.stage.append(hotspots);
  }
  actions([['Inspect object',()=>go('17'),true],['Start story',()=>go('13')],['Interior / room',()=>go('15')],['Map',()=>go('06')]]);
 }
}
render();
