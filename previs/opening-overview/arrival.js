'use strict';
(async()=>{
 const $=id=>document.getElementById(id);
 const response=await fetch('worlds.json',{signal:AbortSignal.timeout(20000)});
 if(!response.ok)throw Error('Overview contract unavailable');
 const world=(await response.json()).worlds.find(w=>w.id===new URLSearchParams(location.search).get('world'));
 if(!world||!/^[a-z0-9.-]+$/.test(world.study))throw Error('Unknown arrival study');
 $('place').textContent=world.title;
 $('permission').textContent='Open the private study for '+world.permissionTitle+'? This may reveal story details.';
 $('allow').disabled=false;
 $('allow').onclick=()=>{
  const frame=$('arrival');frame.src='../../studies/'+world.study+'/view.html';
  frame.hidden=false;$('gate').hidden=true;
  $('reference').href='../../handoff/reference/loreverse/concept/floating-worlds.png';
  $('reference').hidden=false;
 };
})().catch(e=>{$('permission').textContent=e.message});
