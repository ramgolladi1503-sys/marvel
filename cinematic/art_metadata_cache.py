"""Cache verified artwork metadata for unchanged local files.

This is a local performance cache, not an approval record. Full integrity audits
must still read image bytes independently. Set LOREVERSE_ART_CACHE=0 to bypass.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

from PIL import Image, __version__ as PIL_VERSION

ROOT = Path(__file__).resolve().parents[1]
VERSION = 'art-metadata-v1-pillow-' + PIL_VERSION
DEFAULT_FILE = ROOT / '.cache' / 'art-metadata.json'
SHA256 = re.compile(r'[a-f0-9]{64}\Z')


def identity(path):
    stat = path.stat()
    return [stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns, stat.st_ino, stat.st_dev]


def valid_row(row):
    return (isinstance(row, dict) and isinstance(row.get('identity'), list)
            and len(row['identity']) == 5
            and all(type(n) is int and n >= 0 for n in row['identity'])
            and isinstance(row.get('sha256'), str) and SHA256.fullmatch(row['sha256'])
            and (row.get('size') is None or (
                isinstance(row['size'], list) and len(row['size']) == 2
                and all(type(n) is int and n > 0 for n in row['size']))))


class ArtMetadataCache:
    def __init__(self, file=DEFAULT_FILE):
        self.enabled = os.environ.get('LOREVERSE_ART_CACHE') != '0'
        self.file = Path(file)
        self.rows = {}
        self.dirty = False
        if self.enabled:
            self.rows = self._load()

    def _load(self):
        try:
            data = json.loads(self.file.read_text())
        except FileNotFoundError:
            return {}
        except (ValueError, UnicodeError):
            # Invalid cache content is never trusted. Recompute from source.
            return {}
        if not isinstance(data, dict) or data.get('version') != VERSION:
            return {}
        rows = data.get('rows')
        if not isinstance(rows, dict):
            return {}
        return {key: row for key, row in rows.items()
                if isinstance(key, str) and valid_row(row)}

    def _read(self, path, image_metadata):
        path = Path(path).resolve()
        before = identity(path)
        key = str(path)
        row = self.rows.get(key) if self.enabled else None
        if row and row['identity'] == before and (not image_metadata or row['size'] is not None):
            if identity(path) != before:
                raise OSError('Artwork changed while reading cache: ' + str(path))
            return row

        with path.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        size = None
        if image_metadata:
            with Image.open(path) as image:
                image.verify()
            with Image.open(path) as image:
                size = list(image.size)
        if identity(path) != before:
            raise OSError('Artwork changed while reading: ' + str(path))
        row = {'identity': before, 'sha256': digest, 'size': size}
        if self.enabled:
            # Retain verified dimensions if a caller only requested the digest.
            old = self.rows.get(key)
            if old and old['identity'] == before and old['sha256'] == digest and size is None:
                row['size'] = old['size']
            self.rows[key] = row
            self.dirty = True
        return row

    def digest(self, path):
        return self._read(path, False)['sha256']

    def image(self, path):
        row = self._read(path, True)
        return row['sha256'], list(row['size'])

    def save(self):
        if not self.enabled or not self.dirty:
            return
        self.file.parent.mkdir(parents=True, exist_ok=True)
        # Concurrent writers may lose cache entries, but cannot change results.
        merged = self._load()
        merged.update(self.rows)
        name = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8',
                                             dir=self.file.parent, suffix='.tmp',
                                             delete=False) as stream:
                name = stream.name
                json.dump({'version': VERSION, 'rows': merged}, stream, separators=(',', ':'))
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(name, self.file)
            name = None
            self.dirty = False
        finally:
            if name is not None:
                os.unlink(name)
