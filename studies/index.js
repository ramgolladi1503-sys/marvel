'use strict';
(async () => {
 const status = document.querySelector('#status'), allow = document.querySelector('#allow');
 try {
  const response = await fetch('index.json');
  if (!response.ok) throw Error('Study index unavailable');
  const index = await response.json();
  status.textContent = index.studyRevisions + ' study revisions · ' + index.uniqueEvents + ' events · ' + index.approved + ' approved';
  allow.onclick = () => {
   const section = document.querySelector('#studies');
   for (const study of index.studies) {
    const card = document.createElement('article'), title = document.createElement('h2');
    title.textContent = study.eventId + ' · ' + study.id + (study.supersededBy ? ' · earlier revision' : '');
    const image = document.createElement('img');
    image.src = study.id + '/webgl-screenshot.png';
    image.alt = 'Stored browser capture of ' + study.id;
    const note = document.createElement('p'); note.textContent = study.limitations.join(' · ');
    const link = document.createElement('a'); link.href = study.id + '/view.html'; link.textContent = 'Open live geometry';
    card.append(title, image, note, link); section.append(card);
   }
   section.hidden = false; allow.hidden = true;
  };
 } catch (e) { status.textContent = e.message; allow.disabled = true; }
})();
