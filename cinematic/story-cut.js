'use strict';
const el = id => document.getElementById(id);
const pathSelect = el('path'), eventSelect = el('event'), video = el('video'), still = el('still');
let chapters = [], events = {}, studies = {}, policy = {}, chapter = 0, index = 0;
let mode = 'story', held = false, generation = 0, mediaUrl = null;
let shotStudies = {};
let cues = {}, audio = null, audioUrl = null, animation = null, scoreRequest = 0;
function stopScore() {
  scoreRequest++;
  if (audio) { audio.pause(); audio.removeAttribute('src'); audio.load(); audio = null; }
  if (audioUrl) URL.revokeObjectURL(audioUrl);
  audioUrl = null;
  el('score').textContent = 'Play proposed score';
  el('score').disabled = !cues[sequence()[index]];
}
function stopFrame() {
  if (animation) animation.cancel();
  animation = null;
}
const sequence = () => chapters[chapter]?.[mode] || [];

function clearMedia() {
  generation++;
  stopScore();
  stopFrame();
  el('frame-preview').hidden = true;
  el('shot-controls').hidden = true;
  video.pause();
  video.removeAttribute('src');
  video.load();
  video.hidden = still.hidden = true;
  still.removeAttribute('src');
  if (mediaUrl) URL.revokeObjectURL(mediaUrl);
  mediaUrl = null;
  el('placeholder').hidden = false;
  el('media-status').textContent = '';
}
async function checkedBlob(name, sha, token) {
  if (typeof name !== 'string' || name.includes('..') || !/^[a-f0-9]{64}$/.test(sha))
    throw Error('Invalid media reference');
  const response = await fetch('../' + name, {signal: AbortSignal.timeout(30000)});
  if (!response.ok) throw Error('Media unavailable');
  const bytes = await response.arrayBuffer();
  const digest = [...new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))]
    .map(x => x.toString(16).padStart(2, '0')).join('');
  if (digest !== sha || token !== generation) throw Error('Media changed or selection changed');
  return new Blob([bytes], {type: name.endsWith('.mp4') ? 'video/mp4' :
    name.endsWith('.wav') ? 'audio/wav' : name.endsWith('.webp') ? 'image/webp' : 'image/png'});
}
async function showHeld(event, token) {
  const candidates = (event.art || []).filter(a => a.flagReview === 'PASS' &&
    typeof a.image === 'string' && a.image.startsWith('docs/preproduction/cinematic-art/') &&
    !policy.blockedPaths.includes(a.image) && !policy.blockedSha256.includes(a.sha256));
  const study = studies[event.id];
  let name, sha, isVideo = false;
  if (study && study.status === 'HOLD_SOURCE_FIDELITY_REVIEW' &&
      study.clip === 'cinematic-motion/' + event.id + '.mp4' &&
      candidates.some(a => a.image === study.image && a.sha256 === study.sha256)) {
    name = 'docs/preproduction/' + study.clip;
    sha = study.clipSha256;
    isVideo = true;
  } else if (candidates.length) {
    name = candidates[0].image;
    sha = candidates[0].sha256;
  }
  if (!name) {
    el('placeholder').textContent = 'No eligible artwork for this beat.';
    el('media-status').textContent = 'Source and artwork review remain pending.';
    return;
  }
  try {
    const blob = await checkedBlob(name, sha, token);
    if (token !== generation || !held) return;
    mediaUrl = URL.createObjectURL(blob);
    if (isVideo) {
      video.src = mediaUrl;
      video.hidden = false;
    } else {
      still.src = mediaUrl;
      still.alt = 'Held interpretive artwork for ' + event.id;
      still.hidden = false;
      el('frame-preview').hidden = false;
    }
    el('shot-controls').hidden = !(isVideo && shotStudies[event.id]?.sourceSha256 === study.sha256);
    el('placeholder').hidden = true;
    el('media-status').textContent = 'Held interpretive study · Source fidelity and founder approval pending.';
  } catch (_) {
    if (token === generation) {
      el('placeholder').textContent = 'Media could not be verified.';
      el('media-status').textContent = 'Artwork remains unavailable.';
    }
  }
}
function render() {
  clearMedia();
  const ids = sequence(), id = ids[index], event = events[id];
  if (!event) return;
  el('title').textContent = chapters[chapter].title;
  el('position').textContent = (mode === 'story' ? 'Recap' : 'Observation') +
    ' · ' + (index + 1) + ' / ' + ids.length + ' · ' + id;
  el('beat').hidden = true;
  el('beat').textContent = '';
  el('reveal').setAttribute('aria-expanded', 'false');
  el('reveal').disabled = false;
  el('score').disabled = !cues[id];
  el('previous').disabled = index === 0;
  el('next').disabled = index === ids.length - 1;
  el('director').href = 'director.html?scene=' + encodeURIComponent(id);
  el('director').hidden = false;
  el('placeholder').textContent = held ? 'Checking held artwork' : 'Held artwork is hidden.';
  if (held) showHeld(event, generation);
}
function setMode(value) {
  mode = value;
  index = 0;
  eventSelect.replaceChildren();
  sequence().forEach((id, i) => {
    const option = document.createElement('option');
    option.value = i;
    option.textContent = (i + 1) + ' · ' + id;
    eventSelect.append(option);
  });
  eventSelect.disabled = !sequence().length;
  el('recap').setAttribute('aria-pressed', String(mode === 'story'));
  el('observations').setAttribute('aria-pressed', String(mode === 'observations'));
  if (sequence().length) render();
  else {
    clearMedia();
    el('title').textContent = chapters[chapter].title;
    el('position').textContent = 'No observations in this path.';
    el('previous').disabled = el('next').disabled = el('reveal').disabled = el('score').disabled = true;
    el('director').hidden = true;
    el('beat').hidden = true;
  }
}
pathSelect.addEventListener('change', () => { chapter = pathSelect.selectedIndex; setMode('story'); });
eventSelect.addEventListener('change', () => { index = eventSelect.selectedIndex; render(); });
el('recap').onclick = () => setMode('story');
el('observations').onclick = () => setMode('observations');
el('previous').onclick = () => { if (index > 0) { eventSelect.selectedIndex = --index; render(); } };
el('next').onclick = () => { if (index + 1 < sequence().length) { eventSelect.selectedIndex = ++index; render(); } };
el('held').onclick = () => {
  held = !held;
  el('held').textContent = 'Held artwork ' + (held ? 'on' : 'off');
  el('held').setAttribute('aria-pressed', String(held));
  render();
};
el('frame-preview').onclick = () => {
  stopFrame();
  if (still.hidden || matchMedia('(prefers-reduced-motion: reduce)').matches) {
    el('media-status').textContent = 'Reduced motion is enabled. Showing the full still.';
    return;
  }
  animation = still.animate([{transform:'scale(.96)'}, {transform:'scale(1)', offset:0.67},
    {transform:'scale(1)'}], {duration:6000, easing:'ease-in-out'});
  el('media-status').textContent = 'Private 2D framing proposal · Full image hold at the end.';
};
document.querySelectorAll('[data-shot]').forEach(button => {
  button.onclick = async () => {
    const event = events[sequence()[index]], study = shotStudies[event?.id];
    const frame = study?.frames.find(f => f.phase === button.dataset.shot);
    if (!held || !frame || study.status !== 'HOLD_SOURCE_FIDELITY_REVIEW' ||
        !/^docs\/preproduction\/cinematic-shot-studies\/[A-Za-z0-9.-]+\/(establish|approach|hold)\.webp$/.test(frame.file) ||
        !event.art.some(a => a.flagReview === 'PASS' &&
        a.image === study.source && a.sha256 === study.sourceSha256 &&
        !policy.blockedPaths.includes(a.image) && !policy.blockedSha256.includes(a.sha256))) return;
    clearMedia();
    const token = generation;
    el('shot-controls').hidden = false;
    el('placeholder').textContent = 'Checking proposed frame';
    try {
      const blob = await checkedBlob(frame.file, frame.sha256, token);
      if (token !== generation || !held) return;
      mediaUrl = URL.createObjectURL(blob);
      still.src = mediaUrl;
      still.alt = frame.phase + ' crop for ' + event.id;
      still.hidden = false;
      el('placeholder').hidden = true;
      el('media-status').textContent = frame.slotId + ' · Proposed 2D crop · Focus and approval pending.';
    } catch (_) {
      if (token === generation) el('placeholder').textContent = 'Frame could not be verified.';
    }
  };
});
el('motion-study').onclick = () => render();
el('score').onclick = async () => {
  if (audio || audioUrl) { stopScore(); return; }
  const cue = cues[sequence()[index]], token = generation, request = ++scoreRequest;
  if (!cue) return;
  video.pause();
  el('score').disabled = true;
  try {
    const blob = await checkedBlob('docs/preproduction/' + cue.score, cue.scoreSha256, token);
    if (token !== generation || request !== scoreRequest) return;
    audioUrl = URL.createObjectURL(blob);
    audio = new Audio(audioUrl);
    audio.volume = 0.12;
    const active = audio;
    audio.addEventListener('ended', () => { if (audio === active) stopScore(); }, {once:true});
    audio.addEventListener('error', () => {
      if (audio === active) { stopScore(); el('media-status').textContent = 'Score unavailable.'; }
    }, {once:true});
    await audio.play();
    if (token === generation) el('score').textContent = 'Stop proposed score';
  } catch (_) {
    if (token === generation && request === scoreRequest) {
      stopScore(); el('media-status').textContent = 'Score could not be verified or played.';
    }
  } finally {
    if (token === generation && request === scoreRequest) el('score').disabled = false;
  }
};
video.addEventListener('play', stopScore);
el('reveal').onclick = () => {
  const event = events[sequence()[index]];
  if (!event) return;
  el('beat').textContent = event.detail + ' · Source page ' + event.sourcePage;
  el('beat').hidden = false;
  el('reveal').setAttribute('aria-expanded', 'true');
};
Promise.all([
  '../docs/preproduction/CINEMATIC_INDEX.json',
  '../docs/preproduction/cinematic-motion/manifest.json',
  'art_policy.json',
  '../docs/preproduction/CINEMATIC_STORY_CUT_CUES.json',
  '../docs/preproduction/cinematic-shot-studies/manifest.json'
].map(async url => {
  const response = await fetch(url, {signal: AbortSignal.timeout(30000)});
  if (!response.ok) throw Error('Source unavailable');
  return response.json();
})).then(([source, motion, rules, cueIndex, shots]) => {
  if (!Array.isArray(source.chapters) || !source.chapters.length || !source.events ||
      motion.mode !== 'PRIVATE_2D_MOTION_STUDY' || !Array.isArray(motion.rows) ||
      !Array.isArray(rules.blockedPaths) || !Array.isArray(rules.blockedSha256) ||
      cueIndex.version !== 1 || cueIndex.mode !== 'PRIVATE_STORY_CUES' || !cueIndex.events ||
      shots.version !== 1 || shots.mode !== 'PRIVATE_2D_SHOT_STUDIES' || !shots.events)
    throw Error('Invalid data');
  for (const id of Object.keys(source.events)) {
    const cue = cueIndex.events[id];
    if (!cue || cue.status !== 'PRIVATE_PROPOSAL' ||
        !/^cinematic-audio\/[A-Za-z0-9._-]+\.wav$/.test(cue.score) ||
        !/^[a-f0-9]{64}$/.test(cue.scoreSha256)) throw Error('Invalid score cue');
  }
  cues = cueIndex.events;
  shotStudies = shots.events;
  const seen = new Set();
  for (const c of source.chapters) {
    if (!Array.isArray(c.story) || !c.story.length || !Array.isArray(c.observations)) throw Error('Invalid chapter');
    for (const id of [...c.story, ...c.observations]) {
      if (seen.has(id) || source.events[id]?.id !== id) throw Error('Invalid source relationship');
      seen.add(id);
    }
  }
  if (seen.size !== Object.keys(source.events).length) throw Error('Incomplete source coverage');
  chapters = source.chapters;
  events = source.events;
  studies = Object.fromEntries(motion.rows.map(r => [r.eventId, r]));
  policy = rules;
  chapters.forEach(c => {
    const option = document.createElement('option');
    option.textContent = c.title;
    pathSelect.append(option);
  });
  pathSelect.disabled = false;
  el('recap').disabled = el('observations').disabled = el('held').disabled = false;
  setMode('story');
}).catch(() => {
  el('position').textContent = 'Source package unavailable or invalid.';
});
