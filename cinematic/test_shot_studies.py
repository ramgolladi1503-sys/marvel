"""Boundary checks for the proposed 2D shot framing."""
import unittest
from panel_renderer import crop_box
from render_shot_studies import CONFIG


class ShotStudyTests(unittest.TestCase):
    def test_crops_stay_inside_source(self):
        for focus in ((0, 0), (1, 1), (.5, .5)):
            for phase in ('establish', 'approach', 'hold'):
                left, top, right, bottom = crop_box((1536, 1024), phase, focus, CONFIG)
                self.assertTrue(0 <= left < right <= 1536)
                self.assertTrue(0 <= top < bottom <= 1024)

    def test_invalid_focus_fails_closed(self):
        for focus in ((float('nan'), .5), (-.1, .5), (.5, 1.1)):
            with self.assertRaises(ValueError):
                crop_box((1536, 1024), 'hold', focus, CONFIG)


if __name__ == '__main__':
    unittest.main()
