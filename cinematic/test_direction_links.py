"""Validate authored direction against source contracts and playable score files."""
from pathlib import Path
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/preproduction'
read = lambda p: json.loads(p.read_text())


class DirectionLinks(unittest.TestCase):
    def test_source_and_audio_links(self):
        contracts = read(ROOT / 'data/R15_scene_contracts.json')
        tracks = {r['id'] for r in read(OUT / 'cinematic-audio/manifest.json')['tracks']}
        files = sorted(OUT.glob('STARK_SCENE_DIRECTION_*.json'))
        files += sorted(OUT.glob('WORLD_SCENE_DIRECTION_*.json'))
        files += sorted(OUT.glob('WHAT_SCENE_DIRECTION_*.json'))
        self.assertTrue(files)
        seen, audio = set(), set()
        for file in files:
            for row in read(file)['records']:
                eid = row['eventId']
                self.assertNotIn(eid, seen)
                seen.add(eid)
                source = contracts[eid]['source']
                self.assertEqual(row['sourceDetail'], source['source_detail'])
                self.assertEqual(row['permission'], source['unit'])
                self.assertNotIn(row['camera']['focus'].strip().lower(), {'the','a','an','he','she','they','it'})
                self.assertIn(row['sound']['track'], tracks)
                self.assertEqual(row['sound']['default'], 'OFF')
                audio.add(row['sound']['file'])
        for file in audio:
            self.assertTrue((OUT / file).is_file(), file)
        self.assertEqual(seen, set(contracts))


if __name__ == '__main__':
    unittest.main()
