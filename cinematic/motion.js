'use strict';
const studies = document.getElementById('studies');
const player = document.getElementById('player');
const title = document.getElementById('title');
const detail = document.getElementById('detail');
const director = document.getElementById('director');
const status = document.getElementById('status');
let rows = [];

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
  if (!row) return;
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

fetch('../docs/preproduction/cinematic-motion/manifest.json', {signal: AbortSignal.timeout(20000)})
  .then(response => {
    if (!response.ok) throw Error('Manifest unavailable');
    return response.json();
  })
  .then(manifest => {
    if (manifest.version !== 1 || manifest.mode !== 'PRIVATE_2D_MOTION_STUDY' ||
        !Array.isArray(manifest.rows) || !manifest.rows.length ||
        !manifest.rows.every(validRow) ||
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
    director.hidden = true;
  });
