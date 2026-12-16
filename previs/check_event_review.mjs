// Verify stored review navigation and one actual live WebGL scene.
const base = process.env.REVIEW_URL, port = process.env.CHROME_DEBUG_PORT;
if (!/^http:\/\/127\.0\.0\.1:\d+$/.test(base || '') || !/^\d+$/.test(port || ''))
 throw Error('Local server and Chrome debug port required');
const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
let socket;
try {
 const targets = await (await fetch('http://127.0.0.1:' + port + '/json/list')).json();
 socket = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl);
 await new Promise((resolve, reject) => {socket.onopen = resolve; socket.onerror = reject;});
 let id = 0;
 const pending = new Map();
 socket.onmessage = e => {
  const m = JSON.parse(e.data);
  if (!pending.has(m.id)) return;
  const {resolve, reject, timer} = pending.get(m.id);
  clearTimeout(timer); pending.delete(m.id);
  if (m.error) reject(Error(m.error.message)); else resolve(m.result);
 };
 const send = (method, params = {}) => new Promise((resolve, reject) => {
  const key = ++id, timer = setTimeout(() => {pending.delete(key); reject(Error('CDP timeout'));}, 15000);
  pending.set(key, {resolve, reject, timer}); socket.send(JSON.stringify({id:key, method, params}));
 });
 const evaluate = async expression => {
  const r = await send('Runtime.evaluate', {expression, returnByValue:true, awaitPromise:true});
  if (r.exceptionDetails) throw Error(r.exceptionDetails.text);
  return r.result.value;
 };
 const wait = async expression => {
  for (let i=0; i<200; i++) {
   try {if (await evaluate(expression)) return;} catch {}
   await delay(100);
  }
  throw Error('Timed out: ' + expression);
 };
 await send('Page.enable');
 await send('Page.navigate', {url:base + '/previs/event-review.html'});
 await wait("!!document.querySelector('#allow') && document.querySelector('#coverage').textContent.includes('stored WebGL')");
 await evaluate("document.querySelector('#allow').click()");
 await wait("!document.querySelector('#review').hidden && document.querySelector('#frame').naturalWidth > 0");
 await evaluate("document.querySelector('#event').value='w3-s5'; document.querySelector('#event').dispatchEvent(new Event('change'))");
 await wait("document.querySelector('#live').href.includes('expo_kitchen_v1')");
 await evaluate("document.querySelector('#next').click()");
 const link = await evaluate("document.querySelector('#live').href");
 if (!link.includes('frame=1') || !link.includes('scene=expo_kitchen_v1')) throw Error('Wrong live frame');
 await send('Page.navigate', {url:link});
 await wait('window.studyReady || window.studyError');
 const error = await evaluate('window.studyError');
 if (error) throw Error(error);
 const frame = await evaluate('study.evidence()');
 if (!(frame.drawElements > 0 && frame.triangles > 0 && frame.nonclearPixels > 100 && frame.glError === 0))
  throw Error('Invalid WebGL evidence');
 await evaluate("document.querySelector('#play').click()");
 await wait('JSON.stringify(study.pose().eye) !== ' + JSON.stringify(JSON.stringify(frame.eye)));
 await evaluate("document.querySelector('#reset').click(); document.querySelector('[aria-label=\"Reveal observation\"]').click()");
 const revealed = await evaluate("!document.querySelector('[role=status]').hidden");
 if (!revealed) throw Error('Source reveal failed');
 console.log(JSON.stringify({status:'PASS', eventId:'w3-s5', storedNavigation:true, liveFrame:frame,
  cameraMoved:true, sourceReveal:true, browser:(await send('Browser.getVersion')).product}));
} finally {socket?.close();}
