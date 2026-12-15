'use strict';
const $ = id => document.getElementById(id);
let manifest, index, direction, westview, selected, phase = 0, request = 0;
const phases = ['Establish','Approach','Hold'];
function draw() {
  const row = manifest.events[selected];
  if (!row?.frames) return;
  const token = ++request, frame = row.frames[phase];
  const image = $('frame');
  image.hidden = true;
  image.onload = () => { if (token === request) { image.hidden = false; $('status').textContent = 'Frame loaded'; } };
  image.onerror = () => { if (token === request) $('status').textContent = 'Frame unavailable'; };
  image.alt = selected + ' · ' + phases[phase] + ' proposed framing';
  image.src = '../' + frame.file;
  $('heading').textContent = selected + ' · ' + (index.events[selected]?.title || '');
  const held = index.events[selected]?.art?.[0]?.status === 'HOLD_SOURCE_FIDELITY_REVIEW';
  $('detail').textContent = (held ? 'HOLD · Source fidelity unresolved · ' : '') + 'Proposed 2D crop · ' + frame.phase + ' · Review required' + (direction?.panelReviewNotes?.[selected] || westview?.scenes?.[selected]?.gap ? ' — ' + (direction?.panelReviewNotes?.[selected] || westview.scenes[selected].gap) : '');
  $('source').href = '../' + row.source;
  $('source').hidden = false;
  $('controls').replaceChildren();
  phases.forEach((name, i) => {
    const b = document.createElement('button');
    b.textContent = name;
    b.setAttribute('aria-pressed', String(i === phase));
    b.onclick = () => { phase = i; draw(); };
    $('controls').append(b);
  });
}
function filter() {
  const q = $('search').value.trim().toLowerCase();
  const list = Object.entries(manifest.events).filter(([id, row]) =>
    row.frames && (id + ' ' + (index.events[id]?.title || '')).toLowerCase().includes(q));
  $('events').replaceChildren();
  list.forEach(([id]) => {
    const option = document.createElement('option');
    option.value = id; option.textContent = id + ' · ' + (index.events[id]?.title || '');
    $('events').append(option);
  });
  if (list.length) {
    selected = list.some(([id]) => id === selected) ? selected : list[0][0];
    $('events').value = selected; phase = 0; draw();
  } else {
    ++request; $('frame').hidden = true; $('source').hidden = true;
    $('controls').replaceChildren(); $('heading').textContent = 'No matching frames';
    $('detail').textContent = ''; $('status').textContent = '';
  }
}
Promise.all(['../docs/preproduction/cinematic-panels/manifest.json','../docs/preproduction/CINEMATIC_INDEX.json','direction.json','westview_direction.json']
  .map(url => fetch(url).then(r => { if (!r.ok) throw Error(r.status); return r.json(); })))
  .then(([m, i, d, w]) => {
    manifest = m; index = i; direction = d; westview = w;
    selected = new URLSearchParams(location.search).get('event');
    $('search').oninput = filter;
    $('events').onchange = () => { selected = $('events').value; phase = 0; draw(); };
    filter();
  }).catch(() => { $('heading').textContent = 'Panel manifest unavailable'; });
