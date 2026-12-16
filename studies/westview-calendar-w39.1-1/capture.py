"""Run the event review and a live geometry smoke check in isolated Chrome."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import os
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
CHROME = os.environ.get('CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with tempfile.TemporaryDirectory(prefix='loreverse-webgl-', ignore_cleanup_errors=True) as profile:
                process = subprocess.Popen([CHROME, '--headless=new', '--use-angle=swiftshader',
                    '--enable-unsafe-swiftshader', '--no-first-run', '--remote-debugging-port=0',
                    '--user-data-dir=' + profile, 'about:blank'],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                try:
                    port_file = Path(profile) / 'DevToolsActivePort'
                    for _ in range(150):
                        if port_file.exists():
                            break
                        if process.poll() is not None:
                            raise RuntimeError('Chrome exited')
                        time.sleep(.1)
                    else:
                        raise RuntimeError('Chrome debug port unavailable')
                    env = dict(os.environ, CHROME_DEBUG_PORT=port_file.read_text().splitlines()[0],
                               REVIEW_URL=f'http://127.0.0.1:{server.server_port}')
                    subprocess.run(['node', str(ROOT / 'studies/westview-calendar-w39.1-1/capture.mjs')],
                                   cwd=ROOT, env=env, check=True, timeout=90)
                finally:
                    process.terminate()
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()
        finally:
            server.shutdown()
            thread.join()


if __name__ == '__main__':
    main()
