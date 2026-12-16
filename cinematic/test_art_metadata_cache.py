"""Exercise the local artwork cache with disposable files on the project volume."""
import hashlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

from art_metadata_cache import ArtMetadataCache, ROOT


class ArtMetadataCacheTests(unittest.TestCase):
    def setUp(self):
        cache_dir = ROOT / '.cache'
        cache_dir.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=cache_dir)
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.image = self.folder / 'study.png'
        self.cache = self.folder / 'cache.json'
        Image.new('RGB', (12, 8), 'blue').save(self.image)

    def test_persisted_metadata_matches_source(self):
        with patch.dict(os.environ, {'LOREVERSE_ART_CACHE': '1'}):
            cache = ArtMetadataCache(self.cache)
            digest, size = cache.image(self.image)
            cache.save()
            self.assertEqual(digest, hashlib.sha256(self.image.read_bytes()).hexdigest())
            self.assertEqual(size, [12, 8])
            self.assertEqual(ArtMetadataCache(self.cache).image(self.image), (digest, size))

    def test_changed_or_missing_source_is_not_reused(self):
        with patch.dict(os.environ, {'LOREVERSE_ART_CACHE': '1'}):
            cache = ArtMetadataCache(self.cache)
            old = cache.digest(self.image)
            cache.save()
            Image.new('RGB', (9, 7), 'gold').save(self.image)
            updated = ArtMetadataCache(self.cache)
            self.assertNotEqual(updated.digest(self.image), old)
            self.image.unlink()
            with self.assertRaises(FileNotFoundError):
                updated.digest(self.image)

    def test_disabled_cache_does_not_write(self):
        with patch.dict(os.environ, {'LOREVERSE_ART_CACHE': '0'}):
            cache = ArtMetadataCache(self.cache)
            self.assertEqual(cache.image(self.image)[1], [12, 8])
            cache.save()
            self.assertFalse(self.cache.exists())


if __name__ == '__main__':
    unittest.main()
