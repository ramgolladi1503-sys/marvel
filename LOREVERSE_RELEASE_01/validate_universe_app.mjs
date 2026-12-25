// Headless Chrome E2E verification for the 4-mode decoupled Loreverse Universe App
import {createServer} from 'node:http';
import {spawn, execFileSync} from 'node:child_process';
import {mkdtempSync, readFileSync, rmSync, statSync} from 'node:fs';
import {dirname, extname, join, resolve, sep} from 'node:path';
import {fileURLToPath} from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const out = join(root, 'LOREVERSE_RELEASE_01');
const chrome = process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const profile = mkdtempSync(join(out, '.universe-check-'));
const types = {'.html':'text/html','.js':'application/javascript','.json':'application/json','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp','.svg':'image/svg+xml'};

const server = createServer((req, res) => {
  try {
    const pathname = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
    const file = resolve(root, '.' + pathname);
    if (!file.startsWith(root + sep) || !statSync(file).isFile()) throw Error('not found');
    const body = readFileSync(file);
    res.writeHead(200, {'Content-Type': types[extname(file)] || 'application/octet-stream', 'Content-Length': body.length});
    res.end(body);
  } catch {
    res.writeHead(404); res.end();
  }
});

const sleep = ms => new Promise(r => setTimeout(r, ms));
let child, ws;
const checks = {};
const consoleErrors = [];

try {
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const port = server.address().port;
  const args = ['--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--remote-debugging-port=0','--window-size=1280,800','--user-data-dir='+profile,'about:blank'];
  const appleSilicon = process.platform === 'darwin' && (process.arch === 'arm64' || (() => { try { return execFileSync('/usr/sbin/sysctl',['-n','hw.optional.arm64'],{encoding:'utf8'}).trim()==='1'; } catch { return false; } })());
  const forceNative = appleSilicon && process.env.CHROME_PATH === undefined && process.env.LOREVERSE_NATIVE_ARM !== '0';
  child = spawn(forceNative ? '/usr/bin/arch' : chrome, forceNative ? ['-arm64', chrome, ...args] : args, {stdio:['ignore','ignore','pipe']});
  let launchError; child.on('error', e => { launchError = e; });
  let stderr = ''; child.stderr.on('data', b => { stderr = (stderr + b).slice(-12000); });
  let endpoint;
  for (let i = 0; i < 150; i++) {
    endpoint = stderr.match(/DevTools listening on (ws:\/\/[^\s]+)/)?.[1];
    if (!endpoint) { try { const [p, b] = readFileSync(join(profile, 'DevToolsActivePort'), 'utf8').trim().split('\n'); if (p && b) endpoint = `ws://127.0.0.1:${p}${b}`; } catch {} }
    if (endpoint) break;
    if (launchError) throw launchError;
    if (child.exitCode !== null) throw Error('Chrome exited: ' + stderr);
    await sleep(200);
  }
  if (!endpoint) throw Error('Chrome debugging endpoint unavailable. ' + stderr);
  const debug = new URL(endpoint);
  const tabs = await (await fetch('http://' + debug.host + '/json/list')).json();
  const tab = tabs.find(t => t.type === 'page');
  ws = new WebSocket(tab.webSocketDebuggerUrl);
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  let seq = 0; const pending = new Map();
  ws.onmessage = e => {
    const m = JSON.parse(e.data);
    if (m.method === 'Runtime.exceptionThrown') consoleErrors.push(m.params.exceptionDetails?.text || 'exception');
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') consoleErrors.push(m.params.args.map(a => a.value || a.description).join(' '));
    if (m.id && pending.has(m.id)) { const [r, j] = pending.get(m.id); pending.delete(m.id); m.error ? j(Error(JSON.stringify(m.error))) : r(m.result); }
  };
  const cdp = (method, params = {}) => new Promise((r, j) => { const id = ++seq; pending.set(id, [r, j]); ws.send(JSON.stringify({id, method, params})); });
  const evaluate = async expr => {
    const r = await cdp('Runtime.evaluate', {expression: expr, returnByValue: true, awaitPromise: true});
    if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result.value;
  };
  const until = async expr => { for (let i = 0; i < 150; i++) { if (await evaluate(expr)) return; await sleep(150); } throw Error('Timed out: ' + expr); };

  await cdp('Page.enable'); await cdp('Runtime.enable');
  await cdp('Page.navigate', {url: `http://127.0.0.1:${port}/LOREVERSE_RELEASE_01/loreverse-universe.html`});
  await until("document.querySelector('#corpusSummary')?.textContent.includes('Graph OK')");
  checks.summary = await evaluate("document.querySelector('#corpusSummary').textContent");

  // Mode 1: Atlas constellation + accessible list toggle
  checks.atlasNodeCount = await evaluate("document.querySelectorAll('#atlasSvg .atlas-node').length");
  if (checks.atlasNodeCount !== 206) throw Error('Expected 206 Atlas nodes, got ' + checks.atlasNodeCount);
  await evaluate("document.querySelector('#atlasListToggle').click()");
  checks.atlasListVisible = await evaluate("!document.querySelector('#atlasListWrap').classList.contains('hidden')");
  await evaluate("document.querySelector('#atlasListToggle').click()");

  // Mode 2: Story Timeline + Tony Stark journey
  await evaluate("document.querySelector('[data-journey=\"tony\"]').click()");
  await until("!document.querySelector('#view-timeline').classList.contains('hidden')");
  checks.tonyTimelineCount = await evaluate("document.querySelectorAll('#timelineTrack .timeline-card').length");
  if (checks.tonyTimelineCount < 3) throw Error('Expected >=3 Tony Stark timeline cards, got ' + checks.tonyTimelineCount);

  // Clear search and test Mode 3: Causality Network + accessible list
  await evaluate("(() => { const q = document.querySelector('#globalSearch'); q.value = ''; q.dispatchEvent(new Event('input')); })()");
  await evaluate("document.querySelector('[data-mode=\"network\"]').click()");
  await until("document.querySelectorAll('#netSvg .net-node').length >= 2");
  checks.networkNodeCount = await evaluate("document.querySelectorAll('#netSvg .net-node').length");
  await evaluate("document.querySelector('#netListToggle').click()");
  checks.networkListVisible = await evaluate("!document.querySelector('#netListWrap').classList.contains('hidden')");

  // Mode 4: Immersive Story Explorer via TVA journey (event WITH artwork)
  await evaluate("document.querySelector('[data-journey=\"tva\"]').click()");
  await until("!document.querySelector('#view-explorer').classList.contains('hidden')");
  await until("(() => { const i = document.querySelector('#stage img'); return i && i.complete && i.naturalWidth > 0; })()");
  checks.explorerArtworkLoaded = true;
  checks.hashAfterTva = await evaluate("location.hash");

  // Context overlay open/close
  await evaluate("document.querySelector('#contextBtn').click()");
  await until("document.querySelector('#overlay').open === true");
  await evaluate("document.querySelector('#ovClose').click()");
  checks.overlayCycleOk = true;

  // Deep-link directly to Doomsday placeholder (event WITHOUT artwork)
  await cdp('Page.navigate', {url: `http://127.0.0.1:${port}/LOREVERSE_RELEASE_01/loreverse-universe.html#mode=explorer&unit=future-doomsday&event=doomsday-placeholder-1`});
  await until("document.querySelector('#expBadge')?.textContent.includes('Unreleased')");
  checks.doomsdayDeepLinkVerified = true;

  // Mobile viewport check (390x844)
  await cdp('Emulation.setDeviceMetricsOverride', {width: 390, height: 844, deviceScaleFactor: 2, mobile: true});
  await evaluate("document.querySelector('[data-mode=\"atlas\"]').click()");
  await sleep(150);
  checks.mobileNoHorizontalOverflow = await evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1");
  checks.mobileScrollWidth = await evaluate("document.documentElement.scrollWidth");

  checks.consoleErrorCount = consoleErrors.length;
  if (consoleErrors.length) throw Error('Console errors: ' + consoleErrors.join(' | '));
  console.log(JSON.stringify({status: 'PASS', checks}, null, 2));
} catch (e) {
  console.log(JSON.stringify({status: 'FAIL', checks, consoleErrors, error: String(e)}, null, 2));
  process.exitCode = 1;
} finally {
  if (ws) ws.close();
  if (child) { child.kill(); await new Promise(r => { if (child.exitCode !== null) return r(); child.once('exit', r); setTimeout(r, 3000).unref(); }); }
  server.closeAllConnections?.();
  await new Promise(r => server.close(r));
  rmSync(profile, {recursive: true, force: true, maxRetries: 3, retryDelay: 200});
}
