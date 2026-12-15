import importlib.util
from pathlib import Path
import unittest
from PIL import Image

MODULE = Path(__file__).with_name('panel_renderer.py')

class PanelTests(unittest.TestCase):
    def renderer(self):
        self.assertTrue(MODULE.exists(), 'panel renderer is missing')
        spec = importlib.util.spec_from_file_location('panel_renderer', MODULE)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_establish_preserves_entire_source(self):
        r = self.renderer()
        self.assertEqual(r.crop_box((1600, 1000), 'establish', (.2, .7), self.style()),
                         (0, 0, 1600, 1000))

    def test_focus_is_retained_in_all_frames(self):
        r = self.renderer()
        for phase in ('establish', 'approach', 'hold'):
            l, t, right, bottom = r.crop_box((1600, 1000), phase, (.95, .1), self.style())
            self.assertTrue(0 <= l < right <= 1600 and 0 <= t < bottom <= 1000)
            self.assertTrue(l <= 1520 <= right and t <= 100 <= bottom)

    def test_render_dimensions_and_distinct_framing(self):
        r = self.renderer()
        im = Image.new('RGB', (1600, 1000))
        boxes = [r.crop_box(im.size, p, (.4, .4), self.style())
                 for p in ('establish', 'approach', 'hold')]
        self.assertEqual(len(set(boxes)), 3)
        for p in ('establish', 'approach', 'hold'):
            self.assertEqual(r.render_frame(im, p, (.4, .4), self.style()).size, (1440, 810))

    def test_invalid_focus_and_phase_fail_closed(self):
        r = self.renderer()
        for phase, focus in [('unknown', (.5, .5)), ('hold', (1.1, .5)), ('hold', (float('nan'), .5))]:
            with self.assertRaises(ValueError):
                r.crop_box((1600, 1000), phase, focus, self.style())

    @staticmethod
    def style():
        return {'width': 1440, 'height': 810, 'background': '#050811',
                'scales': {'establish': 1, 'approach': 1.10, 'hold': 1.23}}

if __name__ == '__main__':
    unittest.main()
