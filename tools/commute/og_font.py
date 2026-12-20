#!/usr/bin/env python3
"""Make assets/commute-og-font.bin: the letters the report server draws on a shared trip's preview picture.

The server (worker/worker.js, /t/<id>.png) has no fonts, so this script draws each letter once with Pillow
and packs them into one gray picture with their sizes. The file is zlib-compressed:
  b'CMF1' + uint32 (big-endian) length of the JSON + JSON {fonts: {B: {size, asc, desc, g: {char: [x, y, w, h, dx, dy, adv]}}, R: ...}, w, h} + gray bytes (w*h).
dx/dy place the glyph's top-left corner from the pen position on the baseline.
Fonts: DejaVu Sans (free license, https://dejavu-fonts.github.io), the same as assets/commute-og.png.
Run again only to add letters or change sizes:  python3 tools/commute/og_font.py
"""
import json, os, struct, zlib
from PIL import Image, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONTS = {'B': ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 68), 'R': ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 32)}
CHARS = ''.join(chr(c) for c in range(32, 127)) + ''.join(chr(c) for c in range(160, 256)) + '₱›→–—‘’“”…•'
WIDTH = 1024


def main():
    glyphs, meta = [], {}
    for key, (path, size) in FONTS.items():
        f = ImageFont.truetype(path, size)
        asc, desc = f.getmetrics()
        meta[key] = {'size': size, 'asc': asc, 'desc': desc, 'g': {}}
        for ch in CHARS:
            mask, (ox, oy) = f.getmask2(ch, anchor='ls')
            adv = f.getlength(ch)
            w, h = mask.size
            im = Image.frombytes('L', (w, h), bytes(mask)) if w and h else None
            glyphs.append((key, ch, im, ox, oy, round(adv, 2)))
    # pack in rows, tallest first
    order = sorted(range(len(glyphs)), key=lambda i: -(glyphs[i][2].size[1] if glyphs[i][2] else 0))
    x = y = rowh = 0
    place = {}
    for i in order:
        im = glyphs[i][2]
        w, h = im.size if im else (0, 0)
        if x + w + 1 > WIDTH:
            x, y, rowh = 0, y + rowh + 1, 0
        place[i] = (x, y)
        x += w + 1
        rowh = max(rowh, h)
    H = y + rowh + 1
    atlas = Image.new('L', (WIDTH, H), 0)
    for i, (key, ch, im, ox, oy, adv) in enumerate(glyphs):
        px, py = place[i]
        if im:
            atlas.paste(im, (px, py))
        w, h = im.size if im else (0, 0)
        meta[key]['g'][ch] = [px, py, w, h, ox, oy, adv]
    head = json.dumps({'w': WIDTH, 'h': H, 'fonts': meta}, ensure_ascii=False, separators=(',', ':')).encode()
    raw = b'CMF1' + struct.pack('>I', len(head)) + head + atlas.tobytes()
    out = os.path.join(ROOT, 'assets', 'commute-og-font.bin')
    with open(out, 'wb') as fh:
        fh.write(zlib.compress(raw, 9))
    print(out, WIDTH, 'x', H, os.path.getsize(out), 'bytes')


if __name__ == '__main__':
    main()
