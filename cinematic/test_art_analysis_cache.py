import tempfile
import unittest
from pathlib import Path
from PIL import Image
from art_analysis_cache import AnalysisCache, digest


class CacheTests(unittest.TestCase):
    def test_content_addressed_and_corrupt_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            image = root / 'source.png'
            Image.new('RGB', (20, 16), 'red').save(image)
            expected = digest(image)
            file = root / 'cache.json'
            cache = AnalysisCache(file)
            first, hit = cache.analyze(image, expected)
            self.assertFalse(hit)
            cache.save()
            second, hit = AnalysisCache(file).analyze(image, expected)
            self.assertTrue(hit)
            self.assertEqual(first, second)
            file.write_text('{broken')
            third, hit = AnalysisCache(file).analyze(image, expected)
            self.assertFalse(hit)
            self.assertEqual(first, third)
            Image.new('RGB', (20, 16), 'blue').save(image)
            with self.assertRaisesRegex(ValueError, 'HASH_MISMATCH'):
                cache.analyze(image, expected)


if __name__ == '__main__':
    unittest.main()
