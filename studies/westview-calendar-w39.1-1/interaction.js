'use strict';
// Explicit local inspection of the modeled calendar.
const inspect=document.createElement('button');inspect.textContent='Inspect calendar';
inspect.style.cssText='position:absolute;bottom:20px;left:20px;background:#162337;color:#eedbb2;border:1px solid #b39459;padding:10px;cursor:pointer';
const panel=document.createElement('section');panel.hidden=true;
panel.style.cssText='position:absolute;bottom:65px;left:20px;background:#050811ed;color:#eedbb2;border:1px solid #b39459;padding:12px;max-width:300px';
document.body.append(inspect,panel);
inspect.onclick=async()=>{
 if(!window.studyReady)return;
 const source=await (await fetch('source.json')).json();
 window.studyFocus([1.22,2.4,-2.7]);
 panel.textContent=source.source.source.source_detail+' · source page '+source.source.source.source_page+'. The date and room are provisional.';
 panel.hidden=false;
};
document.querySelector('#reset').addEventListener('click',()=>panel.hidden=true);
