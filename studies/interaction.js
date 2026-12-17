'use strict';
(async () => {
 const id = location.pathname.split('/').at(-2);
 const get = async path => {const r=await fetch(path,{signal:AbortSignal.timeout(20000)});if(!r.ok)throw Error('Study contract unavailable');return r};
 const [contracts, sourceBytes, routeBook] = await Promise.all([
  get('../interaction_contracts.json').then(r=>r.json()),get('source.json').then(r=>r.arrayBuffer()),
  get('../scene_routes.json').then(r=>r.json())
 ]);
 const spec=contracts[id];if(!spec)return;
 const source=JSON.parse(new TextDecoder().decode(sourceBytes)),route=routeBook.routes[id];
 const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',sourceBytes))].map(x=>x.toString(16).padStart(2,'0')).join('');
 if(!route||route.eventId!==source.eventId||route.sourceSha256!==hash)throw Error('Stale scene route');
 const canvas=document.querySelector('canvas');
 const marker=document.createElement('button');
 marker.textContent='+';marker.setAttribute('aria-label',spec.label);
 marker.style.cssText='position:absolute;transform:translate(-50%,-50%);border-radius:50%;width:38px;height:38px;background:#183a47;color:white;border:2px solid #e2b867;cursor:pointer';
 const panel=document.createElement('section');
 panel.style.cssText='position:absolute;bottom:16px;left:16px;max-width:360px;background:#050811ed;color:#f1e4c7;border:1px solid #b39459;padding:14px;font:15px/1.5 system-ui';
 panel.hidden=true;
 const message=document.createElement('p');message.setAttribute('role','status');
 const next=document.createElement('button');next.textContent='Next';
 const back=document.createElement('button');back.textContent='Return to study';back.hidden=true;
 const related=document.createElement('div'),confirm=document.createElement('div');confirm.hidden=true;
 const confirmText=document.createElement('p'),allow=document.createElement('button'),cancel=document.createElement('button');
 allow.textContent='Continue to scene';cancel.textContent='Cancel';
 confirm.append(confirmText,allow,' ',cancel);
 panel.append(message,next,related,confirm,back);document.body.append(marker,panel);
 let slate=false,prior,leaving=false,chosen=null;
 const update=()=>{
  const p=window.studyProject?.(spec.point);
  marker.hidden=slate||!p||p.some(v=>v<0||v>1);
  if(p){marker.style.left=p[0]*canvas.clientWidth+'px';marker.style.top=p[1]*canvas.clientHeight+'px'}
 };
 function reveal(){
  message.textContent=source.source.source.source_detail+' · source page '+source.source.source.source_page+
   '. '+(spec.note||'Character staging remains unmodeled.');
  panel.hidden=false;next.hidden=false;back.hidden=false;confirm.hidden=true;related.hidden=false;related.replaceChildren();
  for(const link of route.links){
   if(link.target===route.next||link.status!=='PROVISIONAL')continue;
   const b=document.createElement('button');b.textContent='Related study · '+link.title;
   b.onclick=()=>ask(link);related.append(b,' ');
  }
 }
 function ask(link){
  if(!link||link.status!=='PROVISIONAL'||!/^[a-zA-Z0-9.-]+$/.test(link.study||''))return;
  chosen=link;confirmText.textContent='Open '+link.title+'? This may reveal additional story details. The destination study is provisional.';
  confirm.hidden=false;next.hidden=true;related.hidden=true;allow.focus();
 }
 cancel.onclick=()=>{chosen=null;confirm.hidden=true;next.hidden=false;related.hidden=false;next.focus()};
 allow.onclick=async()=>{
  if(!chosen||leaving)return;leaving=true;allow.disabled=true;
  const target=chosen.study;
  try{
   history.replaceState({...history.state,loreverseReturn:{pose:window.studyPose(),prior}},'');
   if(!matchMedia('(prefers-reduced-motion: reduce)').matches){
    const veil=document.createElement('div');
    veil.style.cssText='position:fixed;inset:0;background:#050811;z-index:100;pointer-events:none';
    document.body.append(veil);
    await veil.animate([{opacity:0},{opacity:1}],{duration:300,fill:'forwards'}).finished;
   }
   location.assign('../'+encodeURIComponent(target)+'/view.html');
  }catch(e){leaving=false;allow.disabled=false;message.textContent='Transition unavailable. '+e.message}
 };
 marker.onclick=()=>{prior=window.studyPose();window.studyFocus(spec.point);reveal()};
 next.onclick=()=>{
  const link=route.links.find(x=>x.target===route.next);
  if(link?.status==='PROVISIONAL'){ask(link);return}
  slate=true;marker.hidden=true;
  message.textContent='Next source event '+(route.next||'unavailable')+' requires a separate reviewed scene.';
  next.hidden=true;related.hidden=true;back.hidden=false;
 };
 back.onclick=()=>{
  slate=false;confirm.hidden=true;related.hidden=false;chosen=null;
  if(prior)window.studyRestore(prior);
  panel.hidden=true;marker.hidden=false;update();marker.focus();
 };
 function restore(){
  const saved=history.state?.loreverseReturn;if(!saved)return;
  let attempts=0;
  const apply=()=>{
   if(!window.studyReady||!window.studyRestore){if(++attempts<600)requestAnimationFrame(apply);return}
   prior=saved.prior;window.studyRestore(saved.pose);reveal();
   history.replaceState({...history.state,loreverseReturn:null},'');
  };apply();
 }
 window.addEventListener('study-render',update);
 window.addEventListener('pageshow',restore);restore();
 canvas.addEventListener('keydown',e=>{
  const d={ArrowLeft:[-12,0],ArrowRight:[12,0],ArrowUp:[0,12],ArrowDown:[0,-12]}[e.key];
  if(d&&window.studyOrbit){e.preventDefault();window.studyOrbit(...d)}
 });
 update();
})().catch(e=>console.error('Study interaction unavailable',e));
