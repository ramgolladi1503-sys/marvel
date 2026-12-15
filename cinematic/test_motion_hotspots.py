import json
import unittest
from build_motion_hotspots import BASE, POINTS, build


class MotionHotspotTests(unittest.TestCase):
    def test_source_bound_manifest_is_current(self):
        actual = json.loads((BASE / 'cinematic-motion/hotspots.json').read_text())
        self.assertEqual(actual, build())

    def test_points_and_camera_are_bounded(self):
        data = build()['events']
        self.assertEqual(set(data), set(POINTS))
        for event, point in data.items():
            with self.subTest(event=event):
                self.assertTrue(0 < point['x'] < point['sourceWidth'])
                self.assertTrue(0 < point['y'] < point['sourceHeight'])
                start, end, x_bias, y_bias = point['camera']
                self.assertTrue(1 <= start <= 1.04 and 1 <= end <= 1.04)
                self.assertTrue(abs(x_bias) <= 0.5 and abs(y_bias) <= 0.5)


if __name__ == '__main__':
    unittest.main()
