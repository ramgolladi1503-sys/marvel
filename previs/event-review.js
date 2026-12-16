'use strict';
(async () => {
 const el = id => document.getElementById(id);
 const read = async path => {
  const r = await fetch('../' + path, {signal: AbortSignal.timeout(30000)});
  if (!r.ok) throw Error('Evidence unavailable');
  return r.json();
 };
 const fail = e => { el('error').hidden = false; el('error').textContent = e.message; };
 try {
  const audit = await read('docs/preproduction/WEBGL_EVENT_FRAME_AUDIT.json');
  el('coverage').textContent = audit.eventsWithStoredEvidence + ' of ' + audit.sourceEvents +
   ' events have stored WebGL captures · ' + audit.storedFrameSlots + ' frame slots · 0 approved panels';
  let index = 0, row, manifest, request = 0;
  const draw = () => {
   const frame = row.frames[index];
   el('frame').src = '../' + frame.file;
   el('phase').textContent = 'Frame ' + (index + 1) + ' of ' + row.frames.length;
   el('metrics').textContent = frame.drawElements + ' draw calls · ' + frame.triangles +
    ' triangles · ' + frame.nonclearPixels + ' nonclear pixels · ' + (frame.renderer || 'Renderer unrecorded');
   el('previous').disabled = index === 0;
   el('next').disabled = index === row.frames.length - 1;
   const id = encodeURIComponent(manifest.asset.id);
   el('live').href = 'stage.html?id=' + id + '&scene=' + encodeURIComponent(row.sceneKey) + '&frame=' + index + '&ui=1';
  };
  const select = async () => {
   const token = ++request;
   row = audit.events.find(e => e.eventId === el('event').value);
   if (!row) throw Error('Unknown event');
   const current = row;
   el('review').setAttribute('aria-busy', 'true');
   const data = await read(current.manifest);
   if (token !== request) return;
   manifest = data; index = 0;
   el('source').textContent = data.sourceDetail + ' · source page ' + data.sourcePage;
   el('manifest').href = '../' + current.manifest;
   draw(); el('review').removeAttribute('aria-busy');
  };
  el('allow').onclick = async () => {
   el('allow').disabled = true;
   for (const r of audit.events) {
    const option = document.createElement('option'); option.value = r.eventId; option.textContent = r.eventId;
    el('event').append(option);
   }
   if (!audit.events.length) throw Error('No stored events');
   await select(); el('review').hidden = false; el('allow').hidden = true;
  };
  el('event').onchange = () => select().catch(fail);
  el('previous').onclick = () => { if (index > 0) { index--; draw(); } };
  el('next').onclick = () => { if (index < row.frames.length - 1) { index++; draw(); } };
  const allow = el('allow').onclick;
  el('allow').onclick = () => allow().catch(fail);
 } catch (e) { fail(e); }
})();
