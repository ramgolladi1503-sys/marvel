const $=s=>document.querySelector(s);
const screens=await (await fetch('./source.json')).json();
const ids=Object.keys(screens).sort();
let screen=ids.includes(new URLSearchParams(location.search).get('screen'))?new URLSearchParams(location.search).get('screen'):'16';
let playing=false, progress=0, state='Before', timer=null;
const el=(tag,text,cls)=>{let n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
const btn=(text,fn,primary=false)=>{let n=el('button',text,primary?'primary':'');n.onclick=fn;return n};
const panel=$('#panel');
function stop(){playing=false;clearInterval(timer)}
function go(id){stop();if(screens[id]){screen=id;history.replaceState(null,'','?screen='+id);render()}else location.href='../../../docs/preproduction/screens/'+id+'/study.html'}
function heading(t,sub){panel.append(el('h2',t),el('p',sub,'muted'))}
function actions(items){let row=el('div',undefined,'actions');for(let [label,fn,primary] of items)row.append(btn(label,fn,primary));panel.append(row)}
function slate(label){let frame=el('div',label,'slate');panel.append(frame);return frame}
function render(){
 $('#tabs').replaceChildren(...ids.map(id=>{let b=btn(id,()=>go(id));b.setAttribute('aria-current',String(id===screen));return b}));
 $('#kicker').textContent='SCREEN '+screen;$('#title').textContent=screens[screen].title;$('#description').textContent=screens[screen].visual;panel.replaceChildren();panel.className='panel';
 if(screen==='16'){
  heading('Directed movement','Held study · 2D crop preview only.');
  let frame=el('figure',undefined,'scene-frame'),im=el('img');im.src='../../../docs/preproduction/cinematic-art/series/diorama/w39.1-1.png';im.alt='Held scene illustration';frame.append(im);panel.append(frame);
  let meter=el('div',undefined,'meter'),fill=el('span');meter.append(fill);panel.append(meter);
  let out=el('output','Progress '+progress+'%');panel.append(out);
  function update(){fill.style.width=progress+'%';im.style.transform='scale('+ (1+progress*.0015)+')';out.textContent='Progress '+progress+'%'}update();
  actions([['Play / pause',()=>{if(playing){stop();return}playing=true;timer=setInterval(()=>{progress=Math.min(100,progress+2);update();if(progress===100)stop()},80)},true],['Discover',()=>go('17')],['Next story beat',()=>go('19')],['Back',()=>go('33')]]);
 }
 if(screen==='17'){
  heading('Object inspection','No verified object geometry is available in this study.');
  slate('OBJECT STUDY UNAVAILABLE');
  panel.append(el('p','Significance and history require source review.','muted'));
  actions([['Reveal significance',()=>go('18'),true],['Artifact history',()=>go('24')],['Evidence',()=>go('28')],['Close',()=>go('16')]]);
 }
 if(screen==='18'){
  heading('Historical consequence','Before and after require independently verified states.');
  let tabs=el('div',undefined,'actions');for(let s of ['Before','After'])tabs.append(btn(s,()=>{state=s;render()},s===state));panel.append(tabs);
  slate(state.toUpperCase()+' · STATE UNVERIFIED');
  actions([['Next',()=>go('19'),true],['Related timeline',()=>go('25')],['Back',()=>go('17')]]);
 }
 if(screen==='28'){
  heading('Source and evidence','Evidence for the held composition study.');
  for(let [label,value] of [['Event ID','w39.1-1'],['Source contract','R15 scene contracts'],['Visual status','Held illustrative study'],['Geometry','Unverified']]){
   let row=el('div',undefined,'row');row.append(el('span',label),el('span',value,'muted'));panel.append(row)
  }
  let a=el('a','Open source contract');a.href='../../../data/R15_scene_contracts.json';panel.append(a);
  actions([['Close',()=>go('17'),true],['Back to scene',()=>go('16')]]);
 }
 if(screen==='29'){
  heading('Chapter summary','Progress is available only for the current study session.');
  slate('FINAL FRAME · NOT PRODUCED');
  panel.append(el('p','No completed chapter recorded.','muted'));
  actions([['Related route',()=>go('27'),true],['Atlas',()=>go('06')],['Replay',()=>go('13')]]);
 }
 if(screen==='32'){
  heading('Scene unavailable','This scene has no verified production asset.');
  slate('UNBUILT / UNVERIFIED');
  panel.append(el('p','Source details remain hidden until permission is granted.','muted'));
  actions([['Evidence',()=>go('28'),true],['Next',()=>go('19')],['Back',()=>go('33')]]);
 }
}
render();
