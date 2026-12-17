'use strict';
const $ = id => document.getElementById(id);
let rows = [], studies = [], slates = [], current = null, generation = 0, motion = null, audio = null, timer = null, endTimer = null, imageUrl = null;
function stop() {
  if (motion) motion.cancel();
  motion = null;
  if (audio) { audio.pause(); audio.removeAttribute('src'); audio.load(); audio = null; }
  clearTimeout(timer); clearTimeout(endTimer);
  $('stop').disabled = true;
  $('hotspot').hidden = !(current && !current.slate && current.cameraProposal?.origin);
}
function section(title, text) {
  const box = document.createElement('section'), h = document.createElement('h3'), p = document.createElement('p');
  h.textContent = title; p.textContent = text; box.append(h, p); $('details').append(box);
}
async function select(index) {
  const token = ++generation; stop(); current = null;
  if (imageUrl) URL.revokeObjectURL(imageUrl);
  imageUrl = null; $('frame').hidden = $('hotspot').hidden = true; $('still').style.transformOrigin = ''; $('still').hidden = true; $('still').removeAttribute('src');
  $('slate').hidden = true;
  $('beat').hidden = true; $('reveal').setAttribute('aria-expanded', 'false');
  $('play').disabled = $('reveal').disabled = true;
  $('details').replaceChildren(); $('manifest').hidden = $('director').hidden = true;
  const row = rows[index]; if (!row) return;
  $('scene').selectedIndex = index; $('previous').disabled = index === 0; $('next').disabled = index === rows.length - 1;
  if (row.slate) {
    current = row; $('slate').hidden = false; $('slate-id').textContent = row.id;
    $('status').textContent = row.id + ' · ' + row.kind + ' · Neutral production slate';
    $('play').disabled = $('reveal').disabled = false; $('beat').textContent = row.title;
    section('Story path', row.pathTitle); section('Visitor interaction', row.interaction);
    section('Transition', row.transition);
    $('manifest').href = '../data/R15_scene_contracts.json'; $('manifest').textContent = 'Source contract'; $('manifest').hidden = false;
    $('director').href = 'director.html?scene=' + encodeURIComponent(row.id); $('director').hidden = false;
    return;
  }
  $('status').textContent = 'Checking image for ' + row.id;
  try {
    if (!/^docs\/preproduction\/nonproduction-art-checkpoints\/[A-Za-z0-9.-]+\/[A-Za-z0-9._-]+\.png$/.test(row.image) ||
        !/^[a-f0-9]{64}$/.test(row.sha256)) throw Error('Invalid image reference');
    const response = await fetch('../' + row.image, {signal: AbortSignal.timeout(20000)});
    if (!response.ok) throw Error('Image unavailable');
    const bytes = await response.arrayBuffer();
    const digest = [...new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))]
      .map(n => n.toString(16).padStart(2, '0')).join('');
    if (token !== generation) return;
    if (digest !== row.sha256) throw Error('Image hash mismatch');
    imageUrl = URL.createObjectURL(new Blob([bytes], {type:'image/png'}));
    $('still').src = imageUrl; $('still').alt = 'Held scene study ' + row.id; $('still').hidden = false;
    current = row; $('play').disabled = $('reveal').disabled = false;
    $('frame').hidden = false;
    const origin = row.cameraProposal?.origin;
    if (Array.isArray(origin) && origin.length === 2 && origin.every(v => Number.isFinite(v) && v >= 0 && v <= 1)) {
      const position = origin.map(v => (v * 100) + '%');
      $('still').style.transformOrigin = position.join(' ');
      $('hotspot').style.left = position[0]; $('hotspot').style.top = position[1];
      $('hotspot').hidden = false;
    }
    $('status').textContent = row.id + ' · ' + row.kind + ' · Image verified · Source fidelity pending';
    section('Story path', row.pathTitle);
    section('Establish', row.opening.direction);
    section('Progression', row.progression.direction + ' ' + row.progression.visitorAction);
    section('End', row.ending.direction + ' ' + row.ending.transition);
    section('Location cue', row.location || 'Unspecified');
    section('Visual review', row.visualReview?.observation || 'Source fidelity and character likeness remain unverified.');
    if (row.cameraProposal) section('Camera proposal', row.cameraProposal.focus + ' · Check focus against this image.');
    $('beat').textContent = row.title;
    $('manifest').href = '../' + row.manifest; $('manifest').textContent = 'Source checkpoint manifest'; $('manifest').hidden = false;
    $('director').href = 'director.html?scene=' + encodeURIComponent(row.id); $('director').hidden = false;
  } catch (error) {
    if (token === generation) $('status').textContent = 'Image unavailable · ' + error.message;
  }
}
$('scene').onchange = () => select($('scene').selectedIndex);
$('previous').onclick = () => select($('scene').selectedIndex - 1);
$('next').onclick = () => select($('scene').selectedIndex + 1);
$('reveal').onclick = () => { $('beat').hidden = false; $('reveal').setAttribute('aria-expanded', 'true'); };
$('stop').onclick = stop;
$('hotspot').onclick = () => $('reveal').click();
$('play').onclick = () => {
  if (!current) return;
  stop(); const row = current; $('stop').disabled = false; $('hotspot').hidden = true;
  $('beat').hidden = true; $('reveal').setAttribute('aria-expanded', 'false');
  const duration = Math.max(1, Number(row.durationSeconds) || 7) * 1000;
  if (!row.slate && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const proposal = row.cameraProposal;
    const valid = proposal?.method === '2D_STILL_CROP' && proposal.status === 'PROPOSED' &&
      Array.isArray(proposal.frames) && proposal.frames.length >= 2 && proposal.limits &&
      proposal.frames.every(f => [f.at,f.scale,f.xPercent,f.yPercent].every(Number.isFinite) &&
        f.at >= 0 && f.at <= 1 && f.scale >= 1 && f.scale <= proposal.limits.maxScale &&
        Math.abs(f.xPercent) <= proposal.limits.maxOffsetPercent && Math.abs(f.yPercent) <= proposal.limits.maxOffsetPercent);
    const frames = valid ? proposal.frames.map(f => ({offset:f.at,
      transform:`translate(${f.xPercent}%,${f.yPercent}%) scale(${f.scale})`})) : [{transform:'scale(1)'},{transform:'scale(1.04)'}];
    motion = $('still').animate(frames,
      {duration,easing:'ease-in-out',fill:'forwards'});
  }
  if ($('sound').checked && /^cinematic-audio\/[A-Za-z0-9_-]+\.wav$/.test(row.sound.file)) {
    audio = new Audio('../docs/preproduction/' + row.sound.file); audio.volume = .16;
    audio.play().catch(() => { $('status').textContent = 'Score unavailable · Silent preview'; });
  }
  const revealAt = row.slate ? row.revealAt : row.progression.time[0];
  timer = setTimeout(() => { if (current === row) $('reveal').click(); }, Math.min(duration, Math.max(0, revealAt * 1000)));
  if (motion) motion.finished.then(() => { if (current === row) stop(); }).catch(() => {});
  else endTimer = setTimeout(() => { if (current === row) stop(); }, duration);
};
function populate(mode, requested = null) {
  rows = mode === 'slates' ? slates : studies;
  $('scene').replaceChildren();
  let group = null, path = null;
  rows.forEach((r,i) => {
    if (path !== r.pathId) { path = r.pathId; group = document.createElement('optgroup');
      group.label = r.pathTitle; $('scene').append(group); }
    const o = document.createElement('option'); o.value = i; o.textContent = r.id; group.append(o);
  });
  if (!rows.length) { $('status').textContent = 'No scenes available.'; return; }
  const index = requested ? rows.findIndex(r => r.id === requested) : 0;
  $('scene').disabled = false; select(index < 0 ? 0 : index);
}
$('mode').onchange = () => populate($('mode').value);
fetch('../docs/preproduction/CHECKPOINT_REVIEW_INDEX.json').then(r => {
  if (!r.ok) throw Error('Index unavailable'); return r.json();
}).then(data => {
  studies = data.records; slates = data.neutralSlates || [];
  if (data.coverage) $('coverage').textContent = studies.length + ' held scene studies · ' + slates.length +
    ' neutral slates · ' + data.coverage.provisionalEventsWithoutCheckpointStudy + ' provisional set events without a checkpoint study';
  const requested = new URLSearchParams(location.search).get('scene');
  if (requested && slates.some(r => r.id === requested)) $('mode').value = 'slates';
  populate($('mode').value, requested);
}).catch(e => { $('status').textContent = e.message; });
