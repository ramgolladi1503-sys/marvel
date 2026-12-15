'use strict';
const $=id=>document.getElementById(id);let last='';
async function refresh(){
 try{
  const r=await fetch('../docs/preproduction/CINEMATIC_ART_MAP.json?now='+Date.now(),{signal:AbortSignal.timeout(15000)});
  if(!r.ok)throw Error(r.status);const raw=await r.text();if(raw===last)return;last=raw;
  const map=JSON.parse(raw);function render(){
   const q=$('q').value.toLowerCase(),filter=$('filter').value,box=$('rows');box.replaceChildren();
   const rows=map.images.filter(x=>(!filter||x.status===filter)&&[x.file,x.eventId,x.title,x.detail].join(' ').toLowerCase().includes(q));
   $('count').textContent=rows.length+' / '+map.images.length+' candidates · '+JSON.stringify(map.counts);
   rows.forEach(x=>{const row=document.createElement('div');row.className='row';
    const id=document.createElement('div');id.textContent=(x.eventId||x.world||'Unassigned')+' · '+(x.title||'World study');
    const file=document.createElement('div');file.textContent=x.file+' · '+(x.detail||'');file.title=x.sha256;
    const status=document.createElement('div');status.textContent=x.status;
    if(x.eventId&&x.association!=='FILENAME_CANDIDATE'){
     const plan=document.createElement('a');plan.href='director.html?scene='+encodeURIComponent(x.eventId);plan.textContent='Directing plan';
     status.append(document.createElement('br'),plan);
    }
    if(x.reviewUrl){const a=document.createElement('a');a.href=x.reviewUrl;a.textContent='Open scene';status.append(document.createElement('br'),a);}
    row.append(id,file,status);box.append(row);
   });
  }
  $('q').oninput=render;$('filter').onchange=render;render();
 }catch(e){$('count').textContent='Live map unavailable. Retaining the last loaded view.';}
}
refresh();setInterval(refresh,120000);
