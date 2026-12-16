"""Exercise consent, source links and responsive review in local Chrome."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import hashlib,json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/preproduction/cinematic-qa'
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def main():
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(ROOT)))
    Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/cinematic/production-review.html?event=w1-s2'
    result={'scope':'Local review UI and consent. No artistic approval.','checks':{}}
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True)
            page=browser.new_page(viewport={'width':1280,'height':900})
            requests=[];errors=[]
            page.on('request',lambda r:requests.append(r.url))
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url,wait_until='networkidle')
            assert not any('/production-review/paths/' in x or x.endswith(('.png','.webp','.wav','.glb')) for x in requests)
            assert page.locator('#scene').is_hidden()
            result['checks']['noSceneMediaBeforeConsent']=True
            page.locator('#allow').click()
            page.wait_for_function("document.querySelector('#heading').textContent.startsWith('w1-s2')")
            assert page.locator('#event').input_value()=='w1-s2'
            assert page.locator('#spatial a').count()>=2
            page.locator('#frames button').first.click()
            page.wait_for_function("document.querySelector('#image').complete && document.querySelector('#image').naturalWidth>0")
            OUT.mkdir(parents=True,exist_ok=True)
            page.screenshot(path=str(OUT/'production-review-scene.png'),full_page=True)
            assert not page.locator('#cut-sound').is_checked()
            page.locator('#cut-sound').check()
            page.locator('#play-cuts').click()
            page.wait_for_function("document.querySelector('#cut-status').textContent.includes('2D framing cuts')")
            page.locator('#play-cuts').click()
            assert 'Resume' in page.locator('#play-cuts').inner_text()
            page.locator('#stop-cuts').click()
            assert 'limited to cuts' in page.locator('#cut-status').inner_text()
            result['checks']['timedCutsPauseAndStop']=True
            with page.expect_response(lambda r: 'cinematic-audio/' in r.url) as legacy_score:
                page.locator('#sound').click()
            assert legacy_score.value.ok
            page.wait_for_function("document.querySelector('#audio').src.startsWith('blob:')")
            previous_audio=page.locator('#audio').get_attribute('src')
            with page.expect_response(lambda r: 'cinematic-reels/w1.m4a' in r.url) as reel:
                page.locator('#reel').click()
            assert reel.value.ok
            page.wait_for_function("old => document.querySelector('#audio').src.startsWith('blob:') && document.querySelector('#audio').src !== old",arg=previous_audio)
            result['checks']['eventDeepLinkFramesSoundAndSpatial']=True
            page.locator('#lock').click()
            assert page.locator('#scene').is_hidden() and page.locator('#image').get_attribute('src') is None
            page.locator('#search').fill('w7')
            page.locator('#path').select_option('w7')
            page.locator('#allow').click()
            page.wait_for_function("!document.querySelector('#scene').hidden")
            page.locator('#event').select_option('w7-1')
            assert 'Editorial camera proposal' in page.locator('#direction-status').inner_text()
            assert 'Original timed score study' in page.locator('#sound-note').inner_text()
            with page.expect_response(lambda r: 'cinematic-editorial-audio/w7-1.wav' in r.url) as score:
                page.locator('#sound').click()
            assert score.value.ok
            page.wait_for_function("document.querySelector('#audio').src.startsWith('blob:')")
            assert page.locator('#source-link').get_attribute('href').startswith('https:')
            result['checks']['editorialSourceLink']=True
            page.locator('#lock').click()
            page.locator('#search').fill('w6')
            page.locator('#path').select_option('w6')
            page.locator('#allow').click()
            page.wait_for_function("!document.querySelector('#scene').hidden")
            page.locator('#event').select_option('w6-s8')
            assert page.locator('#frames button').count()==0
            assert 'withheld' in page.locator('#visual-status').inner_text()
            assert page.locator('#play-cuts').is_disabled()
            page.locator('#lock').click()
            page.locator('#search').fill('w11')
            page.locator('#path').select_option('w11')
            page.locator('#allow').click()
            page.wait_for_function("!document.querySelector('#scene').hidden")
            page.locator('#event').select_option('w11-s3')
            assert page.locator('#frames button').count()==0
            assert page.locator('#art-links button').count()==0
            assert page.locator('#play-cuts').is_disabled()
            result['checks']['blockedSceneWithheld']=True
            page.locator('#screens-tab').click()
            page.locator('#screen').select_option('15')
            assert page.locator('#screen-captures a').count()==0
            for check in page.locator('#screen-captures input').all():check.check()
            page.locator('#screen-captures button').click()
            assert page.locator('#screen-captures a').count()==2
            result['checks']['screenCaptureTitleGate']=True
            page.locator('#edges button').first.click()
            assert page.locator('#transition-detail h3').count()==1
            page.locator('#transition-detail button').click()
            assert page.locator('#screen').input_value()!='15'
            assert page.locator('#screen-link').get_attribute('href').endswith('navigation-review.html?screen='+page.locator('#screen').input_value())
            result['checks']['screenTransitionLinks']=True
            page.set_viewport_size({'width':390,'height':844})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.screenshot(path=str(OUT/'production-review-mobile.png'),full_page=True)
            result['checks']['mobileFit']=True
            assert not errors,errors
            result['browser']=browser.version
            result['checks']['noPageErrors']=True
            browser.close()
        result['status']='PASS'
    finally:
        server.shutdown();server.server_close()
    OUT.mkdir(parents=True,exist_ok=True)
    result['sources']={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in
        ['cinematic/production-review.html','cinematic/production-review.js',
         'docs/preproduction/production-review/catalog.json','docs/preproduction/cinematic-qa/production-review-scene.png',
         'docs/preproduction/cinematic-qa/production-review-mobile.png']}
    (OUT/'production-review-browser.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS production review browser checks')
if __name__=='__main__':main()
