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
const hotspot = document.getElementById('hotspot');
let points = {};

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

function validPoint(p, row) {
  return p && p.imageSha256 === row.sha256 && p.clipSha256 === row.clipSha256 &&
    Number.isFinite(p.sourceWidth) && p.sourceWidth > 0 &&
    Number.isFinite(p.sourceHeight) && p.sourceHeight > 0 &&
    Number.isFinite(p.x) && p.x > 0 && p.x < p.sourceWidth &&
    Number.isFinite(p.y) && p.y > 0 && p.y < p.sourceHeight &&
    typeof p.label === 'string' && Array.isArray(p.camera) && p.camera.length === 4 &&
    p.camera.every(Number.isFinite) && p.camera[0] >= 1 && p.camera[1] >= 1 &&
    Math.abs(p.camera[2]) <= 0.5 && Math.abs(p.camera[3]) <= 0.5;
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
  const point = points[row.eventId];
  hotspot.hidden = !point;
  if (point) {
    hotspot.setAttribute('aria-label', 'Reveal story detail · Proposed focus');
    hotspot.title = 'Proposed focus · Source review pending';
    positionHotspot();
  }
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
function positionHotspot() {
  const row = rows[current], point = row && points[row.eventId];
  if (!point) { hotspot.hidden = true; return; }
  const [start, end, bx, by] = point.camera;
  const t = Math.min(1, Math.max(0, player.currentTime / 4));
  const z = start + (end - start) * (t * t * (3 - 2 * t));
  const scale = Math.min(1320 / point.sourceWidth, 880 / point.sourceHeight);
  const x = (1706 - point.sourceWidth * scale) / 2 + point.x * scale;
  const y = (960 - point.sourceHeight * scale) / 2 + point.y * scale;
  const left = (x - (1706 - 1706 / z) * (0.5 + bx)) / (1706 / z);
  const top = (y - (960 - 960 / z) * (0.5 + by)) / (960 / z);
  hotspot.style.left = (100 * left) + '%';
  hotspot.style.top = (100 * top) + '%';
}
player.addEventListener('timeupdate', positionHotspot);
player.addEventListener('loadedmetadata', positionHotspot);
hotspot.addEventListener('click', () => reveal.click());
reveal.addEventListener('click', () => {
  const source = sourceEvents[rows[current]?.eventId];
  if (!source) return;
  beat.textContent = source.detail + ' · Source page ' + source.sourcePage;
  beat.hidden = false;
  reveal.setAttribute('aria-expanded', 'true');
});

Promise.all([
  fetch('../docs/preproduction/cinematic-motion/manifest.json', {signal: AbortSignal.timeout(20000)}),
  fetch('../docs/preproduction/CINEMATIC_INDEX.json', {signal: AbortSignal.timeout(20000)}),
  fetch('../docs/preproduction/cinematic-motion/hotspots.json', {signal: AbortSignal.timeout(20000)})
].map(async response => {
  const r = await response;
  if (!r.ok) throw Error('Study data unavailable');
  return r.json();
})).then(([manifest, index, hotspots]) => {
  sourceEvents = index.events || {};
  if (hotspots.version !== 1 || hotspots.mode !== 'PRIVATE_2D_HOTSPOTS' || !hotspots.events)
    throw Error('Invalid hotspots');
  points = hotspots.events;
    if (manifest.version !== 1 || manifest.mode !== 'PRIVATE_2D_MOTION_STUDY' ||
        !Array.isArray(manifest.rows) || !manifest.rows.length ||
        !manifest.rows.every(row => validRow(row) && sourceEvents[row.eventId]?.id === row.eventId &&
          typeof sourceEvents[row.eventId].detail === 'string' && Number.isInteger(sourceEvents[row.eventId].sourcePage) &&
          validPoint(points[row.eventId], row)) ||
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
    hotspot.hidden = true;
    director.hidden = true;
  });
