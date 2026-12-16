"""Exercise silent fallback and late optional data during a timed preview."""
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
from test_motion_browser import ROOT, CHROME, QuietHandler


def run():
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=CHROME, headless=True)
                try:
                    page = browser.new_page(reduced_motion="reduce")
                    errors = []
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.add_init_script("""(() => {
                      const fetchOriginal=window.fetch;
                      window.fetch=(...args)=>{
                        const result=fetchOriginal(...args);
                        return String(args[0]).includes('CINEMATIC_VISUAL_BRIEFS.json')
                          ? result.then(r=>new Promise(resolve=>setTimeout(()=>resolve(r),2500))) : result;
                      };
                      HTMLMediaElement.prototype.play=function(){return Promise.reject(new Error('Test failure'));};
                    })();""")
                    page.goto(f'http://127.0.0.1:{server.server_port}/cinematic/director.html?scene=w39.1-1')
                    page.locator('#review-held').click()
                    page.get_by_role('button', name='Preview shot + score').click()
                    page.wait_for_function("document.querySelector('#preview-status')?.textContent.includes('Silent preview')")
                    page.wait_for_timeout(3000)
                    assert 'Silent preview' in page.locator('#preview-status').inner_text()
                    page.get_by_role('button', name='Stop preview').click()
                    assert not errors, errors
                    print('PASS: rejected audio stays silent and late optional data does not interrupt playback')
                finally:
                    browser.close()
        finally:
            server.shutdown()
            thread.join(timeout=5)


if __name__ == '__main__':
    run()
