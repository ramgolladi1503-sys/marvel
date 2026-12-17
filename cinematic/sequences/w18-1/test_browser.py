from pathlib import Path
import subprocess
import sys

subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / 'test_browser.py'), 'w18-1'], check=True)
