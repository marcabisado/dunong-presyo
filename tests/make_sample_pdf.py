#!/usr/bin/env python3
"""Makes a made-up PDF laid out like the DOE's weekly NCR price monitoring file, for testing tools/doe_fetch.py.
The prices are invented. Usage: python3 tests/make_sample_pdf.py OUT.pdf [--style area|heading]"""
import random, sys
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, legal
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, PageBreak

CITIES = ['MAKATI', 'PARAÑAQUE', 'CALOOCAN', 'QUEZON CITY', 'TAGUIG', 'MANILA', 'PASIG', 'MARIKINA', 'VALENZUELA', 'NAVOTAS', 'PASAY', 'MUNTINLUPA']
PRODUCTS = ['RON 100', 'RON 97', 'RON 95', 'RON 91', 'DIESEL', 'DIESEL PLUS', 'KEROSENE']
BRANDS = ['PETRON', 'SHELL', 'CALTEX', 'PHOENIX', 'UNIOIL', 'SEAOIL', 'PTT', 'TOTAL', 'FLYING V', 'INDEPENDENT']
BASE = {'RON 100': 80, 'RON 97': 74, 'RON 95': 67, 'RON 91': 65, 'DIESEL': 81, 'DIESEL PLUS': 85, 'KEROSENE': 108}


def main(out, style='area'):
    rnd = random.Random(7)
    ss = getSampleStyleSheet()
    story = [Paragraph('DEPARTMENT OF ENERGY - OIL INDUSTRY MANAGEMENT BUREAU', ss['Title']),
             Paragraph('PREVAILING RETAIL PUMP PRICES OF PETROLEUM PRODUCTS IN NCR', ss['Heading2']),
             Paragraph('Monitoring Date: December 8-11, 2026', ss['Normal']), Spacer(1, 8)]
    header = ['AREA', 'PRODUCT'] + BRANDS + ['COMMON PRICE', 'OVERALL RANGE']
    for n, city in enumerate(CITIES):
        rows = [header]
        for p in PRODUCTS:
            cells, lows, highs = [], [], []
            for b in BRANDS:
                if (p in ('RON 100', 'KEROSENE') and b not in ('PETRON', 'SHELL', 'CALTEX')) or rnd.random() < 0.12:
                    cells.append('-'); continue
                lo = round(BASE[p] + rnd.uniform(-3, 2), 2); hi = round(lo + rnd.choice([0, 0.5, 1.2, 2.8]), 2)
                lows.append(lo); highs.append(hi)
                cells.append('%.2f - %.2f' % (lo, hi) if hi != lo else '%.2f' % lo)
            common = '#N/A' if len(lows) < 3 else '%.2f' % sorted(lows)[len(lows) // 2]
            rng = '%.2f - %.2f' % (min(lows), max(highs)) if lows else '-'
            rows.append([city if (style == 'area' and p == 'RON 100') else '', p] + cells + [common, rng])
        if style == 'heading':
            story.append(Paragraph(city + (' CITY' if city != 'QUEZON CITY' else ''), ss['Heading3']))
            rows = [r[1:] for r in rows]
        t = Table(rows, repeatRows=1)
        t.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.5, colors.black), ('FONTSIZE', (0, 0), (-1, -1), 6.5)]))
        story += [t, Spacer(1, 10)]
        if n % 3 == 2:
            story.append(PageBreak())
    story.append(Paragraph('NCR SUMMARY', ss['Heading3']))
    srows = [['PRODUCT', 'OVERALL RANGE', 'COMMON PRICE']]
    for p in PRODUCTS:
        srows.append([p, '%.2f - %.2f' % (BASE[p] - 4, BASE[p] + 6), '%.2f' % BASE[p]])
    t = Table(srows); t.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.5, colors.black)]))
    story.append(t)
    SimpleDocTemplate(out, pagesize=landscape(legal)).build(story)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'area')
