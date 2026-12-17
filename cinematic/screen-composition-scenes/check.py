"""Capture private composition with isolated Chrome and local HTTP."""
import os
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
CHROME = os.environ.get('CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    (ROOT / 'docs/preproduction/screen-composition-scenes').mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with tempfile.TemporaryDirectory(prefix='loreverse-pilot-', ignore_cleanup_errors=True) as profile:
            process = subprocess.Popen([CHROME, '--headless=new', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-first-run',
                '--remote-debugging-port=0', '--user-data-dir=' + profile, 'about:blank'],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                port = Path(profile) / 'DevToolsActivePort'
                for _ in range(100):
                    if port.exists():
                        break
                    if process.poll() is not None:
                        raise RuntimeError('Chrome exited')
                    time.sleep(.1)
                else:
                    raise RuntimeError('Chrome debug port unavailable')
                env = dict(os.environ, CHROME_DEBUG_PORT=port.read_text().splitlines()[0],
                           PILOT_URL=f'http://127.0.0.1:{server.server_port}')
                subprocess.run(['node', str(Path(__file__).with_suffix('.mjs'))], cwd=ROOT,
                               env=env, check=True, timeout=180)
            finally:
                process.terminate()
                process.wait(timeout=10)
    finally:
        server.shutdown()
        thread.join()
    print('PASS: desktop and mobile composition captures')


if __name__ == '__main__':
    main()
