"""Synthetic tests for tile receipts and grid coverage."""
import json, tempfile, unittest
from pathlib import Path
from PIL import Image
from assemble_8k import expected, validate_tile, write_json

class TileTests(unittest.TestCase):
    def test_grid_covers_frame_without_core_overlap(self):
        for y in range(4):
            row=[expected(x,y)['core'] for x in range(4)]
            self.assertEqual(row[0][0],0)
            self.assertEqual(row[-1][2],7680)
            self.assertTrue(all(a[2]==b[0] for a,b in zip(row,row[1:])))
            if y<3:self.assertEqual(row[0][3],expected(0,y+1)['core'][1])
        self.assertEqual(expected(0,0)['core'][1],0)
        self.assertEqual(expected(0,3)['core'][3],4800)

    def test_receipt_rejects_changed_source_and_pixels(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as directory:
            stem=Path(directory)/'tile-0-0'
            meta=expected(0,0)
            stem.with_suffix('.json').write_text(json.dumps(meta))
            _,_,w,h=meta['bounds']
            image=Image.new('RGB',(w,h),(1,2,3))
            image.save(stem.with_suffix('.png'))
            source={'test':'synthetic'}
            tile=validate_tile(stem,0,0,source,False)
            write_json(stem.with_suffix('.receipt.json'),{'tile':tile})
            validate_tile(stem,0,0,source)
            with self.assertRaises(ValueError):validate_tile(stem,0,0,{'test':'other'})
            image.putpixel((0,0),(4,5,6))
            image.save(stem.with_suffix('.png'))
            with self.assertRaises(ValueError):validate_tile(stem,0,0,source)

    def test_rejects_wrong_grid_position(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as directory:
            stem=Path(directory)/'tile-0-0'
            stem.with_suffix('.json').write_text(json.dumps(expected(1,0)))
            with self.assertRaises(ValueError):validate_tile(stem,0,0,{},False)

if __name__=='__main__':unittest.main()
