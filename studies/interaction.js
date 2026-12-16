'use strict';
(async () => {
 const id = location.pathname.split('/').at(-2);
 const [contracts, source] = await Promise.all([
  fetch('../interaction_contracts.json').then(r => {if (!r.ok) throw Error('Interaction contract unavailable'); return r.json();}),
  fetch('source.json').then(r => {if (!r.ok) throw Error('Source unavailable'); return r.json();})
 ]);
 const spec = contracts[id];
 if (!spec) return;
 const canvas = document.querySelector('canvas');
 const marker = document.createElement('button');
 marker.textContent = '+'; marker.setAttribute('aria-label', spec.label);
 marker.style.cssText = 'position:absolute;transform:translate(-50%,-50%);border-radius:50%;width:38px;height:38px;background:#183a47;color:white;border:2px solid #e2b867;cursor:pointer';
 const panel = document.createElement('section');
 panel.style.cssText = 'position:absolute;bottom:16px;left:16px;max-width:360px;background:#050811ed;color:#f1e4c7;border:1px solid #b39459;padding:14px;font:15px/1.5 system-ui';
 panel.hidden = true;
 const message = document.createElement('p'); message.setAttribute('role', 'status');
 const next = document.createElement('button'); next.textContent = 'Next';
 const back = document.createElement('button'); back.textContent = 'Return to study'; back.hidden = true;
 panel.append(message, next, back); document.body.append(marker, panel);
 let slate = false;
 const update = () => {
  const p = window.studyProject?.(spec.point);
  marker.hidden = slate || !p || p.some(v => v < 0 || v > 1);
  if (p) {marker.style.left = p[0] * canvas.clientWidth + 'px'; marker.style.top = p[1] * canvas.clientHeight + 'px';}
 };
 let prior;
 marker.onclick = () => {
  prior = window.studyPose();
  window.studyFocus(spec.point);
  message.textContent = source.source.source.source_detail + ' · source page ' + source.source.source.source_page +
   '. ' + (spec.note || 'The action and character staging remain unmodeled.');
  panel.hidden = false; next.hidden = false; back.hidden = true;
 };
 next.onclick = () => {
  slate = true; marker.hidden = true;
  message.textContent = 'Next source event ' + (source.source.interaction.next || 'unavailable') +
   ' requires a separate reviewed scene.';
  next.hidden = true; back.hidden = false;
 };
 back.onclick = () => {
  slate = false; window.studyRestore(prior); panel.hidden = true; marker.hidden = false; update();
 };
 window.addEventListener('study-render', update);
 canvas.addEventListener('keydown', e => {
  const d = {ArrowLeft:[-12,0], ArrowRight:[12,0], ArrowUp:[0,12], ArrowDown:[0,-12]}[e.key];
  if (d && window.studyOrbit) {e.preventDefault(); window.studyOrbit(...d);}
 });
 update();
})().catch(e => console.error('Study interaction unavailable', e));
