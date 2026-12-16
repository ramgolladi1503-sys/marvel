"""Launch an isolated Chrome and check the local checkpoint viewer."""
import os
from pathlib import Path
import subprocess
import tempfile
import time

chrome = os.environ.get('CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
with tempfile.TemporaryDirectory(prefix='loreverse-sound-qa-', ignore_cleanup_errors=True) as profile:
    process = subprocess.Popen([chrome, '--headless=new', '--disable-gpu', '--no-first-run',
        '--no-default-browser-check', '--remote-debugging-port=0', '--user-data-dir=' + profile,
        'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        port_file = Path(profile) / 'DevToolsActivePort'
        for _ in range(100):
            if port_file.exists():
                break
            if process.poll() is not None:
                raise RuntimeError('Chrome exited before opening its debug port')
            time.sleep(.1)
        else:
            raise RuntimeError('Chrome debug port unavailable')
        env = dict(os.environ, CHROME_DEBUG_PORT=port_file.read_text().splitlines()[0])
        subprocess.run(['node', str(Path(__file__).with_name('check_sound_browser.mjs'))], env=env, check=True, timeout=45)
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
