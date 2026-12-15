'use strict';
const studies = document.getElementById('studies');
const player = document.getElementById('player');
const title = document.getElementById('title');
const detail = document.getElementById('detail');
const director = document.getElementById('director');
const status = document.getElementById('status');
let rows = [], current = -1, sourceEvents = {};
const previous = document.getElementById('previous');
const next = document.getElementById('next');
const reveal = document.getElementById('reveal');
const beat = document.getElementById('beat');

function validRow(row) {
  return row && typeof row.eventId === 'string' &&
    /^[A-Za-z0-9._-]+$/.test(row.eventId) &&
    row.clip === 'cinematic-motion/' + row.eventId + '.mp4' &&
    row.status === 'HOLD_SOURCE_FIDELITY_REVIEW' &&
    Number.isFinite(row.durationSeconds) && row.durationSeconds > 0 &&
    Number.isFinite(row.width) && row.width > 0 &&
    Number.isFinite(row.height) && row.height > 0 &&
    typeof row.motion === 'string' && typeof row.audio === 'string';
}

function selectStudy(index) {
  const row = rows[index];
  if (!row || !sourceEvents[row.eventId]) return;
  current = index;
  beat.hidden = true;
  beat.textContent = '';
  reveal.disabled = false;
  reveal.setAttribute('aria-expanded', 'false');
  previous.disabled = index === 0;
  next.disabled = index === rows.length - 1;
  player.pause();
  player.removeAttribute('src');
  player.load();
  title.textContent = row.eventId + ' · Held study';
  detail.textContent = row.durationSeconds + ' s · ' + row.width + ' × ' +
    row.height + ' · ' + row.motion + ' · Audio: ' + row.audio;
  director.href = 'director.html?scene=' + encodeURIComponent(row.eventId);
  director.hidden = false;
  player.src = '../docs/preproduction/' + row.clip;
  status.textContent = 'Playback is opt-in. This study remains unapproved.';
}

player.addEventListener('error', () => {
  if (player.getAttribute('src')) status.textContent = 'Video unavailable. Select the scene again to retry.';
});
player.addEventListener('playing', () => {
  status.textContent = 'Playing held study. Founder approval remains pending.';
});
studies.addEventListener('change', () => selectStudy(studies.selectedIndex));
previous.addEventListener('click', () => {
  if (current > 0) { studies.selectedIndex = current - 1; selectStudy(current - 1); }
});
next.addEventListener('click', () => {
  if (current + 1 < rows.length) { studies.selectedIndex = current + 1; selectStudy(current + 1); }
});
reveal.addEventListener('click', () => {
  const source = sourceEvents[rows[current]?.eventId];
  if (!source) return;
  beat.textContent = source.detail + ' · Source page ' + source.sourcePage;
  beat.hidden = false;
  reveal.setAttribute('aria-expanded', 'true');
});

Promise.all([
  fetch('../docs/preproduction/cinematic-motion/manifest.json', {signal: AbortSignal.timeout(20000)}),
  fetch('../docs/preproduction/CINEMATIC_INDEX.json', {signal: AbortSignal.timeout(20000)})
].map(async response => {
  const r = await response;
  if (!r.ok) throw Error('Study data unavailable');
  return r.json();
})).then(([manifest, index]) => {
  sourceEvents = index.events || {};
    if (manifest.version !== 1 || manifest.mode !== 'PRIVATE_2D_MOTION_STUDY' ||
        !Array.isArray(manifest.rows) || !manifest.rows.length ||
        !manifest.rows.every(row => validRow(row) && sourceEvents[row.eventId]?.id === row.eventId &&
          typeof sourceEvents[row.eventId].detail === 'string' && Number.isInteger(sourceEvents[row.eventId].sourcePage)) ||
        new Set(manifest.rows.map(row => row.eventId)).size !== manifest.rows.length) {
      throw Error('Invalid manifest');
    }
    rows = manifest.rows;
    rows.forEach(row => {
      const option = document.createElement('option');
      option.textContent = row.eventId + ' · Held';
      studies.append(option);
    });
    studies.disabled = false;
    studies.selectedIndex = 0;
    selectStudy(0);
  })
  .catch(() => {
    title.textContent = 'Studies unavailable';
    status.textContent = 'The private motion manifest could not be validated.';
    studies.disabled = true;
    previous.disabled = next.disabled = reveal.disabled = true;
    director.hidden = true;
  });
