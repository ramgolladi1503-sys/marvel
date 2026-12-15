"""Content-addressed analysis cache. Source hashes are verified on every run."""
import hashlib
import json
import os
from pathlib import Path
from PIL import Image, __version__ as PIL_VERSION

VERSION = 'dhash64-v1-pillow-' + PIL_VERSION


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


class AnalysisCache:
    def __init__(self, file=None):
        self.file = Path(file) if file else None
        self.rows = {}
        if self.file:
            try:
                data = json.loads(self.file.read_text())
                if data.get('version') == VERSION and isinstance(data.get('rows'), dict):
                    self.rows = data['rows']
            except (OSError, ValueError, AttributeError):
                pass

    def analyze(self, path, expected):
        actual = digest(path)
        if actual != expected:
            raise ValueError('HASH_MISMATCH')
        row = self.rows.get(actual)
        if (isinstance(row, dict) and row.get('sha256') == actual
            and row.get('version') == VERSION
            and all(type(row.get(k)) is int and row[k] > 0 for k in ('width', 'height'))
            and type(row.get('fingerprint')) is int and 0 <= row['fingerprint'] < 2**64):
            return row, True
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            pixels = list(image.convert('L').resize((9, 8), Image.Resampling.LANCZOS).get_flattened_data())
            fingerprint = sum((pixels[y*9+x] > pixels[y*9+x+1]) << (y*8+x)
                              for y in range(8) for x in range(8))
            row = dict(sha256=actual, version=VERSION, width=image.width,
                       height=image.height, fingerprint=fingerprint)
        self.rows[actual] = row
        return row, False

    def save(self):
        if not self.file:
            return
        try:
            self.file.parent.mkdir(parents=True, exist_ok=True)
            temp = self.file.with_suffix('.' + str(os.getpid()) + '.tmp')
            temp.write_text(json.dumps({'version': VERSION, 'rows': self.rows}, separators=(',', ':')))
            temp.replace(self.file)
        except OSError:
            pass  # Cache failure cannot change audit results.
