"""Verify score media, source coverage and actual local browser playback."""
from pathlib import Path
import json
import wave
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
out = root / 'docs/preproduction'
read = lambda p: json.loads(p.read_text())
plan = read(out / 'CINEMATIC_DIRECTOR.json')
score = read(out / 'cinematic-audio/manifest.json')
contracts = read(root / 'data/R15_scene_contracts.json')
scenes = [s for p in plan['paths'] for s in p['recap'] + p['observations']]
assert len(plan['paths']) == 205 and len(scenes) == 2139
assert {s['id'] for s in scenes} == set(contracts)
tracks = {t['id'] for t in score['tracks']}
for t in score['tracks']:
    for file in [t['mix'], *t['stems'].values()]:
        with wave.open(str(out / 'cinematic-audio' / file)) as f:
            assert f.getframerate() == 44100 and f.getnchannels() == 2 and f.getnframes() > 0
for s in scenes:
    assert s['sound']['track'] in tracks
    assert (out / s['sound']['file']).is_file()
checks = ['Source coverage', 'All mixes and stems are stereo PCM WAV', 'All scene cues resolve']
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless=True)
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8767/cinematic/director.html')
    reveal = page.get_by_role('button', name='Reveal story beat')
    reveal.wait_for(state='visible', timeout=60000)
    assert reveal.is_visible() and not page.locator('#revealed-beat').is_visible()
    reveal.click()
    assert page.locator('#revealed-beat').is_visible()
    checks.append('Story beat requires explicit reveal')
    page.get_by_role('button', name='Play cue').click()
    page.wait_for_function("Array.from(document.querySelectorAll('audio')).some(a=>a.src.endsWith('.wav') && a.currentTime>0.1)")
    checks.append('Director cue plays in Chrome')
    page.get_by_role('button', name='Play recap score').click()
    page.wait_for_function("Array.from(document.querySelectorAll('audio')).some(a=>a.src.endsWith('.m4a') && a.currentTime>0.1)")
    checks.append('Timed recap score plays in Chrome')
    page.get_by_role('button', name='Preview shot + score').click()
    page.wait_for_function("document.querySelector('#preview-status')?.textContent.startsWith('Playing')")
    page.get_by_role('button', name='Stop preview').click()
    assert page.locator('#preview-status').inner_text() == 'Stopped'
    checks.append('Shot preview starts and stops')
    page.get_by_role('button', name='Preview recap + score').click()
    page.wait_for_function("document.querySelector('#preview-status')?.textContent === 'Playing w1-2'", timeout=15000)
    page.get_by_role('button', name='Stop preview').click()
    checks.append('Recap preview advances in source order')
    page.get_by_role('searchbox').fill('Iron Man (2008')
    assert page.locator('#paths button').count() == 1
    assert not errors
    checks += ['Story search', 'No browser errors']
    browser.close()
result = {'status':'PASS','checks':checks,'tracks':len(tracks),'scenes':len(scenes)}
(out / 'cinematic-qa/director-tests.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
