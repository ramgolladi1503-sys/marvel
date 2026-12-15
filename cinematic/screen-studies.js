'use strict';
const el = id => document.getElementById(id);
let screens = [], current = 0, mobile = false;
const frame = el('board'), wrap = el('wrap');
function sizeFrame() {
  const width = mobile ? 390 : 1440, height = mobile ? 844 : 900;
  wrap.style.width = mobile ? 'min(390px, 100%)' : '100%';
  wrap.style.aspectRatio = width + ' / ' + height;
  frame.style.width = width + 'px'; frame.style.height = height + 'px';
  frame.style.transform = 'scale(' + ((wrap.clientWidth - 2) / width) + ')';
}
new ResizeObserver(sizeFrame).observe(wrap);
function select(index) {
  if (!screens[index]) return;
  current = index; const screen = screens[index];
  el('screen').selectedIndex = index;
  frame.src = '../docs/preproduction/screens/' + screen.screen + '/study.html';
  el('prev').disabled = index === 0;
  el('next').disabled = index === screens.length - 1;
  el('status').textContent = 'Screen ' + screen.screen + ' · ' +
    (screen.studies.length ? screen.studies.length + ' held visual studies' : 'Interface study') +
    ' · Review required';
}
function device(value) {
  mobile = value;
  el('desktop').setAttribute('aria-pressed', String(!mobile));
  el('mobile').setAttribute('aria-pressed', String(mobile));
  sizeFrame();
}
el('screen').onchange = () => select(el('screen').selectedIndex);
el('prev').onclick = () => select(current - 1);
el('next').onclick = () => select(current + 1);
el('desktop').onclick = () => device(false);
el('mobile').onclick = () => device(true);
window.addEventListener('message', event => {
  if (event.origin !== location.origin || event.source !== frame.contentWindow ||
      event.data?.type !== 'loreverse-edge') return;
  const edge = screens[current]?.edges.find(e => e.id === event.data.id);
  if (!edge) return;
  const target = screens.findIndex(s => s.screen === String(edge.target).padStart(2, '0'));
  if (target >= 0) select(target);
  else el('status').textContent = 'Action requires separate review.';
});
fetch('../docs/preproduction/SCREEN_STUDIES.json', {signal:AbortSignal.timeout(20000)})
.then(r => { if (!r.ok) throw Error('Unavailable'); return r.json(); })
.then(data => {
  if (data.version !== 1 || data.mode !== 'PRIVATE_SCREEN_STUDIES' ||
      !Array.isArray(data.screens) || data.screens.length !== 36 ||
      data.screens.some(s => !/^\d{2}$/.test(s.screen) || !Array.isArray(s.edges)))
    throw Error('Invalid study manifest');
  screens = data.screens;
  screens.forEach(s => {
    const option = document.createElement('option');
    option.textContent = 'State ' + s.screen;
    el('screen').append(option);
  });
  el('screen').disabled = false;
  select(0); sizeFrame();
}).catch(() => { el('status').textContent = 'Screen studies unavailable.'; });
