'use strict';
(async () => {
 const $ = id => document.getElementById(id);
 try {
  const response = await fetch('../docs/preproduction/SCREEN_COMPOSITION_INDEX.json');
  if (!response.ok) throw Error('Composition index unavailable');
  const index = await response.json();
  $('coverage').textContent = index.heldScreens + ' of ' + index.requiredScreens +
   ' screens have additional held studies · ' + index.approvedScreens + ' approved';
  let device = 'desktop';
  const render = () => {
   const row = index.screens.find(s => s.screen === $('screen').value);
   if (!row) throw Error('Unknown screen');
   $('capture').src = '../' + row.captures[device].file;
   $('capture').alt = 'Held ' + device + ' composition for screen ' + row.screen;
   $('interactive').href = '../' + row.review;
   $('board').href = '../docs/preproduction/screens/' + row.screen + '/study.html';
   for (const d of ['desktop','mobile']) $(d).setAttribute('aria-pressed', String(device === d));
  };
  $('allow').onclick = () => {
   for (const row of index.screens) {
    const o = document.createElement('option'); o.value = row.screen; o.textContent = row.screen; $('screen').append(o);
   }
   $('review').hidden = false; $('allow').hidden = true; render();
  };
  $('screen').onchange = render;
  for (const d of ['desktop','mobile']) $(d).onclick = () => {device = d; render();};
 } catch (e) {$('error').hidden = false; $('error').textContent = e.message;}
})();
