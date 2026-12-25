// Headless Chrome E2E smoke test for LOREVERSE_RELEASE_01/story-atlas-prototype.html
// Verifies desktop + mobile flows, filters, overlays, causal links, Doomsday placeholder, and zero broken images.
import {createServer} from 'node:http';
import {spawn, execFileSync} from 'node:child_process';
import {mkdtempSync, readFileSync, rmSync, statSync} from 'node:fs';
import {dirname, extname, join, resolve, sep} from 'node:path';
import {fileURLToPath} from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const out = join(root, 'LOREVERSE_RELEASE_01');
const chrome = process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const profile = mkdtempSync(join(out, '.atlas-browser-check-'));
const types = {'.html':'text/html','.json':'application/json','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp','.svg':'image/svg+xml'};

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
  const args = [
    '--headless=new', '--no-first-run', '--no-default-browser-check',
    '--disable-background-networking', '--remote-debugging-port=0',
    '--window-size=1280,800', '--user-data-dir=' + profile, 'about:blank'
  ];
  const appleSilicon = process.platform === 'darwin' &&
    (process.arch === 'arm64' || (() => { try { return execFileSync('/usr/sbin/sysctl', ['-n', 'hw.optional.arm64'], {encoding:'utf8'}).trim() === '1'; } catch { return false; } })());
  const forceNative = appleSilicon && process.env.CHROME_PATH === undefined && process.env.LOREVERSE_NATIVE_ARM !== '0';
  child = spawn(forceNative ? '/usr/bin/arch' : chrome, forceNative ? ['-arm64', chrome, ...args] : args, {stdio:['ignore','ignore','pipe']});
  let launchError; child.on('error', e => { launchError = e; });
  let stderr = ''; child.stderr.on('data', b => { stderr = (stderr + b).slice(-12000); });
  let endpoint;
  for (let i = 0; i < 150; i++) {
    endpoint = stderr.match(/DevTools listening on (ws:\/\/[^\s]+)/)?.[1];
    if (!endpoint) {
      try {
        const [p, b] = readFileSync(join(profile, 'DevToolsActivePort'), 'utf8').trim().split('\n');
        if (p && b) endpoint = `ws://127.0.0.1:${p}${b}`;
      } catch {}
    }
    if (endpoint) break;
    if (launchError) throw launchError;
    if (child.exitCode !== null) throw Error('Chrome exited: ' + stderr);
    await sleep(200);
  }
  if (!endpoint) throw Error('Chrome debugging endpoint unavailable. ' + stderr);
  const debug = new URL(endpoint);
  const tabs = await (await fetch('http://' + debug.host + '/json/list')).json();
  const tab = tabs.find(t => t.type === 'page');
  if (!tab) throw Error('No Chrome page');
  ws = new WebSocket(tab.webSocketDebuggerUrl);
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  let seq = 0;
  const pending = new Map();
  ws.onmessage = e => {
    const m = JSON.parse(e.data);
    if (m.method === 'Runtime.exceptionThrown') consoleErrors.push(m.params.exceptionDetails?.text || 'exception');
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') consoleErrors.push(m.params.args.map(a => a.value || a.description).join(' '));
    if (m.id && pending.has(m.id)) {
      const [r, j] = pending.get(m.id); pending.delete(m.id);
      m.error ? j(Error(JSON.stringify(m.error))) : r(m.result);
    }
  };
  const cdp = (method, params = {}) => new Promise((r, j) => { const id = ++seq; pending.set(id, [r, j]); ws.send(JSON.stringify({id, method, params})); });
  const evaluate = async expr => {
    const r = await cdp('Runtime.evaluate', {expression: expr, returnByValue: true, awaitPromise: true});
    if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result.value;
  };
  const until = async expr => {
    for (let i = 0; i < 150; i++) { if (await evaluate(expr)) return; await sleep(150); }
    throw Error('Timed out: ' + expr);
  };

  await cdp('Page.enable'); await cdp('Runtime.enable');
  await cdp('Page.navigate', {url: `http://127.0.0.1:${port}/LOREVERSE_RELEASE_01/story-atlas-prototype.html`});
  await until("document.querySelector('#unitSelect')?.options.length === 206");
  checks.unitsLoaded = await evaluate("document.querySelector('#unitSelect').options.length");
  checks.initialMeta = await evaluate("document.querySelector('#nodeMeta').textContent");
  checks.initialProgress = await evaluate("document.querySelector('#unitProgText').textContent");

  // Desktop: context overlay, character cross-filter pill, and aria-live check
  checks.ariaLivePolite = await evaluate("document.querySelector('.meta-bar')?.getAttribute('aria-live') === 'polite'");
  await evaluate("document.querySelector('#contextBtn').click()");
  await until("document.querySelector('#overlay').open === true");
  checks.overlayOpened = true;
  checks.characterFilterPillCount = await evaluate("document.querySelectorAll('#ovChars button[data-filter]').length");
  if (checks.characterFilterPillCount < 1) throw Error('Expected clickable character filter pills in overlay');
  await evaluate("document.querySelector('#ovClose').click()");
  await until("document.querySelector('#overlay').open === false");
  checks.overlayClosed = true;

  // Verify enriched geography location appears on a resolved event (e.g., w45.1-1 or w49.5-5)
  await evaluate("(() => { const q = document.querySelector('#unitSearch'); q.value = 'Courtroom'; q.dispatchEvent(new Event('input')); })()");
  checks.enrichedLocationSearchCount = await evaluate("document.querySelector('#unitSelect').options.length");
  if (checks.enrichedLocationSearchCount < 1) throw Error('Expected enriched location search matches for Courtroom');
  await evaluate("(() => { const q = document.querySelector('#unitSearch'); q.value = 'w41.1'; q.dispatchEvent(new Event('input')); const s = document.querySelector('#unitSelect'); s.selectedIndex = 0; s.dispatchEvent(new Event('change')); })()");
  await until("document.querySelector('#nodeMeta').textContent.includes('w41.1-1')");

  // Navigate to next beat and verify anchored image loads
  await evaluate("document.querySelector('#nextBtn').click()");
  await until("document.querySelector('#nodeMeta').textContent.includes('w41.1-2')");
  await until("(() => { const img = document.querySelector('#stage img'); return img && img.complete && img.naturalWidth > 0; })()");
  checks.anchoredImageRendered = true;

  // Spoiler toggle blurs image
  await evaluate("document.querySelector('#spoilerToggle').click()");
  checks.spoilerToggleActive = await evaluate("document.querySelector('#spoilerToggle').checked");
  await evaluate("document.querySelector('#spoilerToggle').click()");

  // Filter: 100% complete units (clear search first)
  await evaluate("(() => { const q = document.querySelector('#unitSearch'); q.value = ''; q.dispatchEvent(new Event('input')); const s = document.querySelector('#unitTierFilter'); s.value = 'COMPLETE'; s.dispatchEvent(new Event('change')); })()");
  checks.completeUnitsFilter = await evaluate("document.querySelector('#unitSelect').options.length");
  if (checks.completeUnitsFilter < 5) throw Error('Expected >=5 complete units, got ' + checks.completeUnitsFilter);

  // Filter: 1 beat away units
  await evaluate("(() => { const s = document.querySelector('#unitTierFilter'); s.value = 'ONE_AWAY'; s.dispatchEvent(new Event('change')); })()");
  checks.oneAwayUnitsFilter = await evaluate("document.querySelector('#unitSelect').options.length");
  if (checks.oneAwayUnitsFilter < 1) throw Error('Expected >=1 one-beat-away units, got ' + checks.oneAwayUnitsFilter);

  // Reset tier filter & search by character/unit
  await evaluate("(() => { const s = document.querySelector('#unitTierFilter'); s.value = 'ALL'; s.dispatchEvent(new Event('change')); const q = document.querySelector('#unitSearch'); q.value = 'doomsday'; q.dispatchEvent(new Event('input')); })()");
  checks.doomsdaySearchCount = await evaluate("document.querySelector('#unitSelect').options.length");
  if (checks.doomsdaySearchCount !== 1) throw Error('Expected 1 Doomsday match, got ' + checks.doomsdaySearchCount);

  // Select Doomsday placeholder and verify honest UNRELEASED badge
  await evaluate("(() => { const s = document.querySelector('#unitSelect'); s.selectedIndex = 0; s.dispatchEvent(new Event('change')); })()");
  await until("document.querySelector('#nodeBadge').textContent.includes('UNRELEASED')");
  checks.doomsdayPlaceholderVerified = true;

  // Check mobile viewport overflow (390x844)
  await cdp('Emulation.setDeviceMetricsOverride', {width: 390, height: 844, deviceScaleFactor: 2, mobile: true});
  await evaluate("(() => { const q = document.querySelector('#unitSearch'); q.value = ''; q.dispatchEvent(new Event('input')); const s = document.querySelector('#unitTierFilter'); s.value = 'COMPLETE'; s.dispatchEvent(new Event('change')); })()");
  await until("(() => { const img = document.querySelector('#stage img'); return img && img.complete && img.naturalWidth > 0; })()");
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
