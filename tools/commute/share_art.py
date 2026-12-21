#!/usr/bin/env python3
"""Make the "share the app" pictures for Commute Mo:
  assets/commute-qr.svg     QR code of the app link, shown big on the phone so a friend can scan it
  assets/commute-poster.png A4 poster (150 dpi) with the QR code, to print and put up in terminals, stores and schools

The QR code holds LINK below. Fonts: DejaVu Sans (free license), like assets/commute-og.png. Needs segno and Pillow:
  pip install segno pillow && python3 tools/commute/share_art.py
"""
import io, os
import segno
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LINK = 'https://presyo.dunong.org/commute/'
SHOWN = 'presyo.dunong.org/commute'
NAVY, YELLOW, RED, INK, SOFT = (16, 31, 64), (255, 200, 40), (214, 40, 40), (19, 35, 58), (80, 92, 110)
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
REG = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def font(path, size):
    return ImageFont.truetype(path, size)


def centered(d, y, text, f, fill, w):
    tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, y), text, font=f, fill=fill)


def wrap(d, text, f, maxw):
    lines, cur = [], ''
    for word in text.split():
        nxt = (cur + ' ' + word).strip()
        if d.textlength(nxt, font=f) <= maxw: cur = nxt
        else: lines.append(cur); cur = word
    return lines + [cur]


def main():
    qr = segno.make(LINK, error='h')
    qr.save(os.path.join(ROOT, 'assets/commute-qr.svg'), scale=8, border=4, dark='#101f40', xmldecl=False, svgns=True, title='Commute Mo: ' + LINK)

    W, H = 1240, 1754
    im = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(im)
    # navy top band with the app icon and name
    d.rectangle([0, 0, W, 270], fill=NAVY)
    icon = Image.open(os.path.join(ROOT, 'assets/commute-icon-512.png')).convert('RGBA').resize((190, 190), Image.LANCZOS)
    mask = Image.new('L', icon.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, 189, 189], 40, fill=255)
    name = font(BOLD, 104)
    nw = d.textlength('Commute Mo', font=name)
    x0 = int((W - (190 + 40 + nw)) / 2)
    im.paste(icon, (x0, 40), mask)
    d.text((x0 + 230, 135), 'Commute Mo', font=name, fill='white', anchor='lm')
    d.rectangle([0, 270, W, 284], fill=YELLOW)

    centered(d, 320, 'Saan ka pupunta?', font(BOLD, 84), INK, W)
    centered(d, 425, 'Alamin ang ruta at pamasahe', font(BOLD, 58), RED, W)
    centered(d, 500, 'sa jeep, bus, P2P, UV, LRT at MRT', font(REG, 46), INK, W)

    # the QR code, big, with a yellow frame
    buf = io.BytesIO(); qr.save(buf, kind='png', scale=20, border=2, dark=NAVY)
    code = Image.open(buf).convert('RGB')
    side = 620
    code = code.resize((side, side), Image.NEAREST)
    qx, qy = (W - side) // 2, 600
    d.rounded_rectangle([qx - 26, qy - 26, qx + side + 26, qy + side + 26], 36, fill=YELLOW)
    im.paste(code, (qx, qy))

    y = qy + side + 56
    centered(d, y, 'I-scan gamit ang camera ng phone', font(BOLD, 50), INK, W)
    centered(d, y + 68, 'o buksan ang ' + SHOWN, font(REG, 42), INK, W)
    y += 150
    for line in wrap(d, 'Libre. Gumagana kahit walang signal, at puwedeng i-install bilang app sa phone.', font(REG, 36), W - 200):
        centered(d, y, line, font(REG, 36), SOFT, W); y += 48
    y += 10
    for line in wrap(d, 'Scan to see the route, fare and travel time for any commute. Free, and it works offline.', font(REG, 30), W - 200):
        centered(d, y, line, font(REG, 30), SOFT, W); y += 40

    d.rectangle([0, H - 90, W, H], fill=NAVY)
    centered(d, H - 68, 'Hindi app ng DOTr o LTFRB. Laging sundin ang pamasaheng nakapaskil.  ·  Made by Dunong', font(REG, 24), (220, 226, 236), W)
    im.save(os.path.join(ROOT, 'assets/commute-poster.png'), dpi=(150, 150))


if __name__ == '__main__':
    main()
