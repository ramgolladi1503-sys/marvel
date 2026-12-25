// Local Chrome smoke check for the private release viewer. No external requests.
import {createServer} from 'node:http';
import {spawn, execFileSync} from 'node:child_process';
import {mkdtempSync, readFileSync, rmSync, statSync, mkdirSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {dirname, extname, join, resolve, sep} from 'node:path';
import {fileURLToPath} from 'node:url';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'..');
const out=join(root,'LOREVERSE_RELEASE_01');
const chrome=process.env.CHROME_PATH||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const profile=mkdtempSync(join(out,'.browser-check-'));
const types={'.html':'text/html','.json':'application/json','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.wav':'audio/wav'};
const server=createServer((req,res)=>{try{
  const pathname=decodeURIComponent(new URL(req.url,'http://localhost').pathname);
  const file=resolve(root,'.'+pathname);
  if(!file.startsWith(root+sep)||!statSync(file).isFile())throw Error('not found');
  const body=readFileSync(file),headers={'Content-Type':types[extname(file)]||'application/octet-stream','Accept-Ranges':'bytes'};
  const range=req.headers.range?.match(/^bytes=(\d+)-(\d*)$/);
  if(range){const start=Number(range[1]),end=Math.min(range[2]?Number(range[2]):body.length-1,body.length-1);
    if(start>end||start>=body.length){res.writeHead(416,{'Content-Range':'bytes */'+body.length});res.end();return}
    const part=body.subarray(start,end+1);res.writeHead(206,{...headers,'Content-Range':`bytes ${start}-${end}/${body.length}`,'Content-Length':part.length});res.end(part);return}
  res.writeHead(200,{...headers,'Content-Length':body.length});res.end(body);
}catch{res.writeHead(404);res.end();}});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let child,ws;const checks={};
try{
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const port=server.address().port;
  // Force the native slice on Apple Silicon. A universal Chrome executable can
  // otherwise stall in Rosetta's dynamic loader when launched by a translated Node.
  const args=['--headless=new','--no-first-run','--no-default-browser-check',
    '--disable-background-networking','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'];
  // `sysctl.proc_translated` can report translation even when the Node slice is arm64.
  // Explicit arch is safe only on Apple Silicon.
  const appleSilicon = process.platform === 'darwin' &&
    (process.arch === 'arm64' || (() => { try { return execFileSync('/usr/sbin/sysctl',['-n','hw.optional.arm64'],{encoding:'utf8'}).trim()==='1'; } catch { return false; } })());
  const forceNative = appleSilicon && process.env.CHROME_PATH === undefined && process.env.LOREVERSE_NATIVE_ARM !== '0';
  child=spawn(forceNative ? '/usr/bin/arch' : chrome,forceNative ? ['-arm64',chrome,...args] : args,{stdio:['ignore','ignore','pipe']});
  let launchError;child.on('error',e=>{launchError=e});
  let stderr='';child.stderr.on('data',b=>{stderr=(stderr+b).slice(-12000)});
  let endpoint;for(let i=0;i<150;i++){endpoint=stderr.match(/DevTools listening on (ws:\/\/[^\s]+)/)?.[1];
    if(!endpoint){try{const [port,browser]=readFileSync(join(profile,'DevToolsActivePort'),'utf8').trim().split('\n');if(port&&browser)endpoint=`ws://127.0.0.1:${port}${browser}`}catch{}}
    if(endpoint)break;if(launchError)throw launchError;if(child.exitCode!==null)throw Error('Chrome exited: '+stderr);await sleep(200)}
  if(!endpoint)throw Error('Chrome debugging endpoint unavailable. '+stderr);
  const debug=new URL(endpoint);const tabs=await (await fetch('http://'+debug.host+'/json/list')).json();
  const tab=tabs.find(t=>t.type==='page');if(!tab)throw Error('No Chrome page');
  ws=new WebSocket(tab.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
  let seq=0;const pending=new Map();ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id&&pending.has(m.id)){const [r,j]=pending.get(m.id);pending.delete(m.id);m.error?j(Error(JSON.stringify(m.error))):r(m.result)}};
  function cdp(method,params={}){return new Promise((r,j)=>{const id=++seq;pending.set(id,[r,j]);ws.send(JSON.stringify({id,method,params}))})}
  async function evaluate(expression){const r=await cdp('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value}
  async function until(expression){for(let i=0;i<150;i++){if(await evaluate(expression))return;await sleep(200)}throw Error('Timed out: '+expression)}
  await cdp('Page.enable');await cdp('Runtime.enable');
  await cdp('Page.navigate',{url:`http://127.0.0.1:${port}/LOREVERSE_RELEASE_01/index.html`});
  await until("document.querySelector('#paths')?.options.length === 205");
  checks.paths=await evaluate("document.querySelector('#paths').options.length");
  checks.restrictionRegister=await evaluate("!!panelDependencies && Object.keys(panelDependencies.panels).length > 0");
  if(!checks.restrictionRegister)throw Error('Restriction register missing or stale');
  await evaluate("(()=>{const dep=Object.values(panelDependencies.panels)[0],p=data.paths.find(p=>p.eventIds.includes(dep.eventId));selectPath(p.id,p.recapEventIds.includes(dep.eventId)?'recap':'observation',dep.eventId);const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Open this story path');if(b)b.click()})()");
  checks.restrictionEvidence=await evaluate("document.querySelector('#scene').textContent.includes(Object.values(panelDependencies.panels)[0].evidence[0])");
  if(!checks.restrictionEvidence)throw Error('Restricted panel evidence missing in viewer');
  await cdp('Page.navigate',{url:`http://127.0.0.1:${port}/LOREVERSE_RELEASE_01/index.html`});
  await until("document.querySelector('#paths')?.options.length === 205");

  checks.anchorIndex=await evaluate("anchorIndex?.anchoredEvents > 0 && anchorIndex?.totalEvents === 2139");
  if(!checks.anchorIndex)throw Error('Anchor index missing or stale');
  await evaluate("(()=>{const p=data.paths.find(p=>p.eventIds.includes('w48.5-s1'));selectPath(p.id,p.recapEventIds.includes('w48.5-s1')?'recap':'observation','w48.5-s1');for(const label of ['Open this story path','Enable private production study']){const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent===label);if(b)b.click()}})()");
  await until("[...document.querySelectorAll('#scene img')].some(i=>i.complete&&i.naturalWidth>0)");
  checks.anchorDisplayed=await evaluate("document.querySelector('#scene').textContent.includes('Visual anchor · locally reviewed · provisional')");
  if(!checks.anchorDisplayed)throw Error('Anchor badge missing');
  await cdp('Page.navigate',{url:`http://127.0.0.1:${port}/LOREVERSE_RELEASE_01/index.html`});
  await until("document.querySelector('#paths')?.options.length === 205");

  checks.consentGate=await evaluate("document.querySelector('#scene button')?.textContent === 'Open this story path' && document.querySelectorAll('#scene img').length === 0");
  await evaluate("document.querySelector('#scene button').click()");
  await until("document.querySelector('#scene h2')?.textContent === 'w1-1'");
  checks.sceneLoaded=true;
  await evaluate("document.querySelector('#next').click()");
  await until("document.querySelector('#scene h2')?.textContent === 'w1-2'");
  await until("[...document.querySelectorAll('#scene img')].some(i => i.complete && i.naturalWidth > 0)");
  checks.nextAndArtwork=true;
  await evaluate("[...document.querySelectorAll('#scene button')].find(b => b.textContent === 'Reveal next beat').click()");
  await evaluate("[...document.querySelectorAll('#scene button')].find(b => b.textContent === 'Reveal next beat').click()");
  checks.sceneReveal=await evaluate("document.querySelector('#scene').textContent.includes(data.events['w1-2'].source.detail)");
  if(!checks.sceneReveal)throw Error('Scene progression failed');
  checks.silentDefault=await evaluate("[...document.querySelectorAll('#scene audio')].every(a => a.paused)");
  await until("[...document.querySelectorAll('#scene button')].some(b => b.textContent === 'Play proposed crop')");
  await evaluate("[...document.querySelectorAll('#scene button')].find(b => b.textContent === 'Play proposed crop').click()");
  checks.cameraPreview=await evaluate("document.querySelector('#scene').getAnimations({subtree:true}).length > 0");
  await evaluate("[...document.querySelectorAll('#scene button')].find(b => b.textContent === 'Reset camera').click()");
  checks.cameraReset=await evaluate("document.querySelector('#scene').getAnimations({subtree:true}).length === 0");
  if(!checks.silentDefault||!checks.cameraPreview||!checks.cameraReset)throw Error('Preview controls failed');
  await evaluate("(()=>{const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent.startsWith('Navigate to '));window.expectedRailTarget=b.textContent.slice(12);b.click()})()");
  checks.sourceRailNavigation=await evaluate("document.querySelector('#scene h2').textContent===window.expectedRailTarget");
  if(!checks.sourceRailNavigation)throw Error('Source rail navigation failed');
  await evaluate("document.querySelector('#rail').value='observation';document.querySelector('#rail').dispatchEvent(new Event('change'))");
  await until("document.querySelector('#scene h2')?.textContent === 'w1-s1'");checks.observationRail=true;
  await evaluate("document.querySelector('#paths').selectedIndex=1;document.querySelector('#paths').dispatchEvent(new Event('change'))");
  await until("document.querySelector('#scene button')?.textContent === 'Open this story path'");
  checks.newPathConsent=await evaluate("document.querySelectorAll('#scene img').length === 0");
  await evaluate("(()=>{const p=data.paths.find(p=>p.eventIds.some(id=>data.events[id].neutralTreatment));const id=p.eventIds.find(id=>data.events[id].neutralTreatment);selectPath(p.id,p.recapEventIds.includes(id)?'recap':'observation',id);const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Open this story path');if(b)b.click()})()");
  await until("document.querySelector('#scene')?.textContent.includes('Neutral source study')");
  await evaluate("[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Reveal next step').click()");
  checks.neutralStudy=await evaluate("document.querySelector('#scene')?.textContent.includes('Step 2 of 3') && document.querySelectorAll('#scene img').length===0");
  if(!checks.neutralStudy)throw Error('Neutral study failed');
  await evaluate("(()=>{const p=data.paths.find(p=>p.eventIds.includes('w13-s3'));selectPath(p.id,p.recapEventIds.includes('w13-s3')?'recap':'observation','w13-s3');const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Open this story path');if(b)b.click()})()");
  checks.sourceTextStudy=await evaluate("(()=>{const h=[...document.querySelectorAll('#scene h3')].find(h=>h.textContent==='Source text study');if(!h)return false;const section=h.parentElement;section.querySelector('button').click();return section.textContent.includes('Reveal')})()");
  if(!checks.sourceTextStudy)throw Error('Source text study failed');
  await evaluate("(()=>{const p=data.paths.find(p=>p.eventIds.includes('w4-s1'));selectPath(p.id,p.recapEventIds.includes('w4-s1')?'recap':'observation','w4-s1');const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Open this story path');if(b)b.click()})()");
  checks.r16PilotDisclosure=await evaluate("document.querySelector('#scene').textContent.includes('Visual policy · R16 · INDIVIDUAL_PREFLIGHT_REQUIRED') && document.querySelector('#scene').textContent.includes('not canonical frame accuracy, rights clearance or founder approval.') && document.querySelector('#scene').textContent.includes('PROVISIONAL_INTERPRETIVE_ART')");
  if(!checks.r16PilotDisclosure)throw Error('R16 provisional artwork disclosure missing');
  const productionButton=await evaluate("[...document.querySelectorAll('#scene button')].some(b=>b.textContent==='Enable private production study')");
  if(productionButton)await evaluate("[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Enable private production study').click()");
  await until("[...document.querySelectorAll('#scene img')].some(i=>i.complete&&i.naturalWidth>0)");
  checks.r16PilotArtworkDisplayed=true;
  await evaluate("(()=>{const p=data.paths.find(p=>p.eventIds.includes('w39.2-s1'));selectPath(p.id,p.recapEventIds.includes('w39.2-s1')?'recap':'observation','w39.2-s1');const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Open this story path');if(b)b.click()})()");
  checks.productionGate=await evaluate("document.querySelectorAll('#scene img').length===0 && [...document.querySelectorAll('#scene button')].some(b=>b.textContent==='Enable private production study')");
  await evaluate("[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Enable private production study').click()");
  await until("[...document.querySelectorAll('#scene img')].some(i=>i.complete && i.naturalWidth>0)");
  checks.productionPreview=true;
  await evaluate("[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Play proposed crop').click()");
  checks.productionCamera=await evaluate("document.querySelector('#scene').getAnimations({subtree:true}).length>0");
  if(!checks.productionCamera)throw Error('Production camera study failed');
  await evaluate("[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Reveal next beat').click()");
  checks.productionProgression=await evaluate("document.querySelector('#scene').textContent.includes('Step 2 of 4')");
  await evaluate("[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Reveal next beat').click()");
  checks.productionReveal=await evaluate("document.querySelector('#scene').textContent.includes('Step 3 of 4')");
  if(!checks.productionProgression||!checks.productionReveal)throw Error('Production progression failed');
  await evaluate("[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Mobile composition').click()");
  checks.mobileComposition=await evaluate("(()=>{const f=document.querySelector('.composition');const r=f.getBoundingClientRect();return f.classList.contains('mobile')&&Math.abs(r.width/r.height-9/16)<0.02})()");
  await evaluate("[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Reveal source beat').click()");
  checks.compositionReveal=await evaluate("document.querySelector('.composition footer').textContent.includes(data.events['w39.2-s1'].source.detail)");
  if(!checks.mobileComposition||!checks.compositionReveal)throw Error('Composition review failed');
  if(process.env.LOREVERSE_CAPTURE_COMPOSITIONS==='1'){
    await evaluate("(()=>{const p=data.paths.find(p=>p.eventIds.includes('w32-s3'));selectPath(p.id,p.recapEventIds.includes('w32-s3')?'recap':'observation','w32-s3');for(const label of ['Open this story path','Enable private production study']){const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent===label);if(b)b.click()}})()");
    await until("document.querySelector('.composition img')?.complete && document.querySelector('.composition img').naturalWidth>0");
    const folder=join(out,'composition-evidence');mkdirSync(folder,{recursive:true});const entries=[];
    for(const mode of ['Desktop','Mobile']){
      const viewport=mode==='Desktop'?{width:1280,height:900,deviceScaleFactor:1,mobile:false}:{width:390,height:844,deviceScaleFactor:1,mobile:true};
      await cdp('Emulation.setDeviceMetricsOverride',viewport);
      await evaluate(`[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='${mode} composition').click()`);
      const clip=await evaluate("(()=>{const r=document.querySelector('.composition').getBoundingClientRect();return {x:r.x+scrollX,y:r.y+scrollY,width:r.width,height:r.height,scale:1}})()");
      const shot=await cdp('Page.captureScreenshot',{format:'png',clip,captureBeyondViewport:true});
      const bytes=Buffer.from(shot.data,'base64'),name='w32-s3-'+mode.toLowerCase()+'.png';writeFileSync(join(folder,name),bytes);
      entries.push({eventId:'w32-s3',mode:mode.toLowerCase(),file:'LOREVERSE_RELEASE_01/composition-evidence/'+name,
        sha256:createHash('sha256').update(bytes).digest('hex'),clip,viewport,sourceImage:await evaluate("data.events['w32-s3'].artwork[0].sha256")});
    }
    await cdp('Emulation.clearDeviceMetricsOverride');
    writeFileSync(join(folder,'manifest.json'),JSON.stringify({capturedAtUtc:new Date().toISOString(),browser:await evaluate('navigator.userAgent'),scope:'Private review composition viewport only',entries},null,2)+'\n');
  }
  await evaluate("(()=>{const e=Object.values(data.events).find(e=>e.editorialComparison);const p=data.paths.find(p=>p.eventIds.includes(e.id));selectPath(p.id,p.recapEventIds.includes(e.id)?'recap':'observation',e.id);const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Open this story path');if(b)b.click()})()");
  checks.editorialComparison=await evaluate("document.querySelector('#scene').textContent.includes('Held artwork comparison')");
  if(!checks.editorialComparison)throw Error('Editorial comparison failed');
  await evaluate("(()=>{const p=data.paths.find(p=>p.eventIds.includes('w30-5'));selectPath(p.id,p.recapEventIds.includes('w30-5')?'recap':'observation','w30-5');for(const label of ['Open this story path','Enable private production study']){const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent===label);if(b)b.click()}})()");
  await until("[...document.querySelectorAll('#scene img')].some(i=>i.alt==='w30-5/2'&&i.complete&&i.naturalWidth>0)");
  checks.distinctShot=await evaluate("(()=>{const e=data.events['w30-5'];const p=e.panels.find(p=>p.id==='w30-5/2');return p.independentShot&&p.sha256!==e.artwork[0].sha256&&p.shotStatus==='PROVISIONAL_CONTINUITY_REVIEW'})()");
  if(!checks.distinctShot)throw Error('Distinct shot review failed');
  await evaluate("[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Next shot').click()");
  checks.shotSequence=await evaluate("document.querySelector('#scene').textContent.includes('Shot 2 of 2 · w30-5/2')");
  await evaluate("[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Previous shot').click()");
  if(!checks.shotSequence)throw Error('Distinct shot sequence failed');
  checks.studySoundSilent=await evaluate("(()=>{const a=document.querySelector('#scene audio');if(!a)return false;window.testAudio=a;a.preload='metadata';a.load();return a.paused})()");
  await until("window.testAudio && window.testAudio.readyState>=1");
  checks.studySoundLoaded=await evaluate("Number.isFinite(window.testAudio.duration)&&window.testAudio.duration>0");
  const play=await cdp('Runtime.evaluate',{expression:"window.testAudio.play().then(()=>true).catch(()=>false)",awaitPromise:true,returnByValue:true,userGesture:true});
  checks.studySoundPlaying=play.result.value===true;
  await evaluate("document.querySelector('#next').click()");
  checks.studySoundStopped=await evaluate("window.testAudio.paused");
  if(!checks.studySoundSilent||!checks.studySoundLoaded||!checks.studySoundPlaying||!checks.studySoundStopped)throw Error('Study sound controls failed');
  await evaluate("(()=>{const p=data.paths.find(p=>p.eventIds.includes('w36-s7'));selectPath(p.id,p.recapEventIds.includes('w36-s7')?'recap':'observation','w36-s7');const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Open this story path');if(b)b.click()})()");
  checks.sealedShotGate=await evaluate("!document.querySelector('#scene .card h3')?.textContent.includes('Distinct shot review')&&[...document.querySelectorAll('#scene button')].some(b=>b.textContent==='Enable private production study')");
  await evaluate("[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Enable private production study').click()");
  await evaluate("[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Next shot').click()");
  checks.sealedShotSequence=await evaluate("document.querySelector('#scene').textContent.includes('Shot 2 of 2 · w36-s7/2')&&document.querySelector('#scene').textContent.includes('Proposed shot direction')");
  if(!checks.sealedShotGate||!checks.sealedShotSequence)throw Error('Sealed source shot review failed');
  await evaluate("(()=>{const p=data.paths.find(p=>p.eventIds.includes('w3-6'));selectPath(p.id,p.recapEventIds.includes('w3-6')?'recap':'observation','w3-6');for(const label of ['Open this story path','Enable private production study']){const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent===label);if(b)b.click()}})()");
  await until("['w3-6/1','w3-6/3'].every(id=>[...document.querySelectorAll('#scene img')].some(i=>i.alt===id&&i.complete&&i.naturalWidth>0))");
  checks.workshopPanelsLoaded=true;
  for(const id of ['w64-s5','w8-s2','w20-s3','w72-s1','w74-s1','w65-s3','w30-s6','w60-s5','w24-s6','w40.4-s1','w65-s5','w57-s5','w57-s3','w4-s3','w12-4','w66-s5','w24-s4','w22-s1','w25-s1','w27-s3','w5-s5','w5-s4','w81-s5','w65-s2','w59-s3','w44.5-s1','w27-1','w37-s2','w37-s6','w35-s3','w70-s2']){
    await evaluate(`(()=>{const p=data.paths.find(p=>p.eventIds.includes('${id}'));selectPath(p.id,p.recapEventIds.includes('${id}')?'recap':'observation','${id}');for(const label of ['Open this story path','Enable private production study']){const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent===label);if(b)b.click()}})()`);
    await until(`data.events['${id}'].panels.every(p=>[...document.querySelectorAll('#scene img')].some(i=>i.alt===p.id&&i.complete&&i.naturalWidth>0))`);
  }
  checks.newStudyPanelsLoaded=true;
  await evaluate("(()=>{const p=data.paths.find(p=>p.eventIds.includes('w37-s6'));selectPath(p.id,p.recapEventIds.includes('w37-s6')?'recap':'observation','w37-s6');for(const label of ['Open this story path','Enable private production study','Next shot','Next shot']){const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent===label);if(b)b.click()}})()");
  checks.generatedSequence=await evaluate("document.querySelector('#scene').textContent.includes('Hold 3 of 3 · w37-s6/3') && data.events['w37-s6'].panels.every(p=>p.visualVerification?.decision==='VERIFIED_VISUAL_INTERPRETIVE')");
  if(!checks.generatedSequence)throw Error('Generated shelter sequence failed');

  await evaluate("(()=>{const p=data.paths.find(p=>p.eventIds.includes('w24-s6'));selectPath(p.id,p.recapEventIds.includes('w24-s6')?'recap':'observation','w24-s6');for(const label of ['Open this story path','Enable private production study','Next shot','Next shot']){const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent===label);if(b)b.click()}})()");
  checks.focusAndHold=await evaluate("document.querySelector('#scene').textContent.includes('Hold 3 of 3 · w24-s6/3') && data.events['w24-s6'].panels.every(p=>p.visualVerification?.decision==='VERIFIED_VISUAL_INTERPRETIVE')");
  if(!checks.focusAndHold)throw Error('Reviewed focus and hold failed');

  await evaluate("(()=>{const p=data.paths.find(p=>p.eventIds.includes('w65-s2'));selectPath(p.id,p.recapEventIds.includes('w65-s2')?'recap':'observation','w65-s2');for(const label of ['Open this story path','Enable private production study','Next shot','Next shot']){const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent===label);if(b)b.click()}})()");
  checks.visualVerification=await evaluate("data.events['w65-s2'].panels.every(p=>p.visualVerification?.decision==='VERIFIED_VISUAL_INTERPRETIVE') && document.querySelector('#scene').textContent.includes('Hold 3 of 3 · w65-s2/3')");
  if(!checks.visualVerification)throw Error('Visual verification or hold display failed');

  await evaluate("(()=>{const p=data.paths.find(p=>p.eventIds.includes('w49.2-s1'));selectPath(p.id,p.recapEventIds.includes('w49.2-s1')?'recap':'observation','w49.2-s1');for(const label of ['Open this story path','Enable private production study','Next shot']){const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent===label);if(b)b.click()}})()");
  checks.shotMusicSilent=await evaluate("(()=>{const a=[...document.querySelectorAll('#scene audio')].find(a=>a.src.includes('arrival.wav'));if(!a)return false;window.shotAudio=a;a.preload='metadata';a.load();return a.paused})()");
  await until("window.shotAudio && window.shotAudio.readyState>=1");
  const shotPlay=await cdp('Runtime.evaluate',{expression:"window.shotAudio.play().then(()=>true).catch(()=>false)",awaitPromise:true,returnByValue:true,userGesture:true});
  checks.shotMusicPlaying=shotPlay.result.value===true;
  await evaluate("[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Next shot').click()");
  checks.shotMusicStopped=await evaluate("window.shotAudio.paused");
  if(!checks.shotMusicSilent||!checks.shotMusicPlaying||!checks.shotMusicStopped)throw Error('Shot music controls failed');
  checks.threeShotSequence=await evaluate("document.querySelector('#scene').textContent.includes('Shot 3 of 3 · w49.2-s1/3')&&[...document.querySelectorAll('#scene a')].some(a=>a.textContent==='Open distinct-shot contact sheet')");
  if(!checks.threeShotSequence)throw Error('Three-shot sequence failed');
  for(const id of ['w33-6','w16-8','w40.5-7','w42.1-2','what2.1-s1','what2.2-s1','what2.8-s1','w41.5-s1','w27-9','w27-11','w23-6','w23-10','w13-s3','w13-s4','w13-s1','w52.6-4','w39.7-7','w77-s4','w30-s5','w12-s3','w30-2','w3-3','w3-7','w3-8','w40.2-5','w40.2-7','w40.3-2','w40.4-3','w40.4-4','w53.5-1','w29-8','w34-3','w48.2-6','what2.1-8','w54.4-3','what2.5-1','w43.1-s1','w56-s1','w58-s4','w75-s5','w10-8','w1-s4','w2-2','w6-10','w4-10','w8-s5','w9-3','w9-7','w10-4','w10-7','w16-4','w16-5','w16-6','w2-8','w20-4','w17-1','w9-10','w3-s6','w8-8','w2-4','w1-1','w1-6','w1-9','w1-s2','w1-s3','w2-9','w9-9','w6-6','w16-3','w12-s7','w13-s7','w4-9','w4-s4','w5-s3','w5-s6','w6-3','w7-5','w7-s7','w10-10','w10-s4','w10-s5','w17-6','w17-7','w19-9','w21-s3','w26-s7','w37-8','w49.6-3','w60-s3','w62-s1','w66-s1','w69-s4']){
    await evaluate(`(()=>{const p=data.paths.find(p=>p.eventIds.includes('${id}'));selectPath(p.id,p.recapEventIds.includes('${id}')?'recap':'observation','${id}');for(const label of ['Open this story path','Enable private production study']){const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent===label);if(b)b.click()}})()`);
    await until(`document.querySelector('#scene h2')?.textContent==='${id}'`);
    const expectedImage=await evaluate(`anchorIndex.events['${id}'].image`);
    await evaluate(`[...document.querySelectorAll('#scene img')].find(i=>i.src.endsWith('${expectedImage}'))?.scrollIntoView({block:'center'})`);
    await until(`[...document.querySelectorAll('#scene img')].some(i=>i.complete&&i.naturalWidth>0&&i.src.endsWith('${expectedImage}'))`);
  }
  for(const id of ['w53.5-7','w53.3-4','w54.1-1','w75-3','w77-6','w70-2','w58-s5','w43.2-3','what1.7-2','w44.3-6','w44.3-2','what1.7-1','w53.5-s1','w54.6-2']){
    await evaluate(`(()=>{const p=data.paths.find(p=>p.eventIds.includes('${id}'));selectPath(p.id,p.recapEventIds.includes('${id}')?'recap':'observation','${id}');for(const label of ['Open this story path','Enable private production study']){const b=[...document.querySelectorAll('#scene button')].find(b=>b.textContent===label);if(b)b.click()}})()`);
    await until(`document.querySelector('#scene h2')?.textContent==='${id}'`);
    const expectedImage=await evaluate(`anchorIndex.events['${id}'].image`);
    await evaluate(`[...document.querySelectorAll('#scene img')].find(i=>i.src.endsWith('${expectedImage}'))?.scrollIntoView({block:'center'})`);
    await until(`[...document.querySelectorAll('#scene img')].some(i=>i.complete&&i.naturalWidth>0&&i.src.endsWith('${expectedImage}'))`);
  }
  checks.newVisualAnchorsDisplayed=true;
  if(!checks.productionGate)throw Error('Production study gate failed');
  checks.productionGates=await evaluate("(()=>{productionStudies.clear();let n=0;for(const e of Object.values(data.events)){const restricted=e.artwork.filter(a=>a.reviewMode==='PRODUCTION_ONLY');if(!restricted.length)continue;const p=data.paths.find(p=>p.eventIds.includes(e.id));selectPath(p.id,p.recapEventIds.includes(e.id)?'recap':'observation',e.id);const open=[...document.querySelectorAll('#scene button')].find(b=>b.textContent==='Open this story path');if(open)open.click();const visible=[...document.querySelectorAll('#scene img')].some(i=>restricted.some(a=>i.src===new URL(assetPath(a.path),location.href).href));const gate=[...document.querySelectorAll('#scene button')].some(b=>b.textContent==='Enable private production study');if(visible||!gate){window.gateFailure={eventId:e.id,visible,gate,text:document.querySelector('#scene').textContent};return false}n++}return n})()");
  const expectedProductionGates=await evaluate("Object.values(data.events).filter(e=>e.artwork.some(a=>a.reviewMode==='PRODUCTION_ONLY')).length");
  if(checks.productionGates!==expectedProductionGates||!expectedProductionGates){checks.gateFailure=await evaluate('window.gateFailure');throw Error('A provisional study bypassed its gate');}
  if(!checks.consentGate||!checks.newPathConsent)throw Error('Consent gate failed');
  console.log(JSON.stringify({status:'PASS',checks},null,2));
}catch(e){console.log(JSON.stringify({status:'FAIL',checks,error:String(e)},null,2));process.exitCode=1}
finally{if(ws)ws.close();if(child){child.kill();await new Promise(r=>{if(child.exitCode!==null)return r();child.once('exit',r);setTimeout(r,3000).unref()})}server.closeAllConnections?.();await new Promise(r=>server.close(r));rmSync(profile,{recursive:true,force:true,maxRetries:3,retryDelay:200})}
