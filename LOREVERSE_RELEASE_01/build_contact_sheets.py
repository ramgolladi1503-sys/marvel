#!/usr/bin/env python3
"""Create private contact sheets from the release's sealed held artwork."""
import argparse
import hashlib
import json
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'LOREVERSE_RELEASE_01'
INDEX = OUT / 'release-index.json'
SHEETS = OUT / 'contact-sheets'
PER_SHEET = 12
GLYPHS = {
    '0':'01110100011001110101110011000101110','1':'00100011000010000100001000010001110',
    '2':'01110100010000100010001000100011111','3':'11110000010000101110000010000111110',
    '4':'00010001100101010010111110001000010','5':'11111100001111000001000011000101110',
    '6':'00110010001000011110100011000101110','7':'11111000010001000100010000100001000',
    '8':'01110100011000101110100011000101110','9':'01110100011000101111000010001001100',
    'w':'00000000001000110001101011010101010','s':'00000000000111110000011100000111110',
    'a':'00000000000111000001011111000101111','h':'10000100001011011001100011000110001',
    't':'00100001001111100100001000010000110',
    'o':'00000000000111010001100011000101110','l':'10000100001000010000100001000001111',
    'd':'00001000010110110011100011000101111',
    '-':'00000000000000011111000000000000000','.':'00000000000000000000000000011000110',
    ' ':'00000000000000000000000000000000000',
}

def label_file(path, text):
    # A small portable bitmap label avoids depending on FFmpeg's drawtext filter.
    width, height = 360, 30
    pixels = bytearray(bytes((5, 8, 17)) * width * height)
    for n, char in enumerate(text):
        glyph = GLYPHS[char]
        for y in range(7):
            for x in range(5):
                if glyph[y*5+x] == '1':
                    for dy in range(2):
                        for dx in range(2):
                            pos = ((8+y*2+dy)*width+8+n*12+x*2+dx)*3
                            pixels[pos:pos+3] = bytes((170, 231, 239))
    path.write_bytes(f'P6\n{width} {height}\n255\n'.encode()+pixels)

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def artwork(index):
    return [(eid, art) for eid, event in index['events'].items() for art in event['artwork']
            if art.get('reviewMode') != 'PRODUCTION_ONLY']

def write():
    index = json.loads(INDEX.read_text())
    rows = artwork(index)
    SHEETS.mkdir(exist_ok=True)
    by_unit = defaultdict(list)
    for eid, art in rows:
        unit = index['events'][eid]['source']['unit']
        if not all(c.isalnum() or c == '.' for c in unit):
            raise ValueError('Unsafe story path label')
        by_unit[unit].append((eid, art))
    groups = [(f'sheet-{unit}-{start//PER_SHEET+1:02d}.jpg', group[start:start+PER_SHEET])
              for unit, group in by_unit.items() for start in range(0, len(group), PER_SHEET)]
    for name, group in groups:
        args = ['ffmpeg', '-v', 'error', '-filter_complex_threads', '1']
        filters = []
        for i, (eid, art) in enumerate(group):
            source = (ROOT / art['path']).resolve()
            if not source.is_relative_to(ROOT) or sha(source) != art['sha256']:
                raise ValueError('Artwork path or hash mismatch: '+eid)
            if not all(c.isalnum() or c in '.-' for c in eid):
                raise ValueError('Unsafe event label')
            args += ['-threads', '1', '-i', str(source)]
            filters.append(f'[{i}:v]scale=360:240:force_original_aspect_ratio=decrease,'
                           f'pad=360:240:(ow-iw)/2:(oh-ih)/2:color=0x050811,setsar=1[v{i}]')
            filters.append(f'[v{i}][{len(group)+i}:v]vstack=inputs=2,setsar=1[t{i}]')
        # Pad the final sheet to a complete 4 by 3 grid.
        for i in range(len(group), PER_SHEET):
            filters.append(f'color=c=0x050811:s=360x270,setsar=1[t{i}]')
        for row in range(3):
            filters.append(''.join(f'[t{row*4+col}]' for col in range(4))+f'hstack=inputs=4[r{row}]')
        filters.append('[r0][r1][r2]vstack=inputs=3[out]')
        with tempfile.TemporaryDirectory(dir=SHEETS) as tmp:
            for i, (eid, _) in enumerate(group):
                label = Path(tmp) / f'label-{i}.ppm'
                label_file(label, eid + ' hold')
                args += ['-threads', '1', '-i', str(label)]
            target = Path(tmp) / name
            subprocess.run(args+['-filter_complex',';'.join(filters),'-map','[out]',
                                 '-frames:v','1','-threads','1','-q:v','3',str(target)], check=True)
            target.replace(SHEETS / name)
        relative = (SHEETS / name).relative_to(ROOT).as_posix()
        sheet_hash = sha(SHEETS / name)
        for cell, (eid, art) in enumerate(group):
            art['contactSheet'] = relative
            art['sheetSha256'] = sheet_hash
            art['sheetCell'] = cell+1
            index['events'][eid].setdefault('contactSheet', relative)
    tmp = INDEX.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(index, ensure_ascii=False, separators=(',', ':'))+'\n')
    tmp.replace(INDEX)
    print(f'Wrote {len(groups)} contact sheets for {len(rows)} associations')

def check():
    index = json.loads(INDEX.read_text())
    hashes = {}
    for eid, art in artwork(index):
        path = (ROOT / art['contactSheet']).resolve()
        if not path.is_relative_to(SHEETS) or not 1 <= art['sheetCell'] <= PER_SHEET:
            raise ValueError('Invalid contact sheet reference: '+eid)
        if path not in hashes:
            hashes[path] = sha(path)
        if hashes[path] != art['sheetSha256']:
            raise ValueError('Contact sheet hash mismatch: '+eid)
    print(f'PASS: {len(hashes)} contact sheets verified')

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--write', action='store_true')
    g.add_argument('--check', action='store_true')
    args = p.parse_args()
    if args.write:
        write()
    check()
