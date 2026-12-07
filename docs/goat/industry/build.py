"""Build index.html in this directory from page.html, extra.css and figures.py.

The base style is the goat CLI page's own style block, so the goat pages share one sheet.
Run from anywhere: python3 docs/goat/industry/build.py (figures.py needs segno for the QR code).
"""
import os
import re
import sys

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import figures as figs  # noqa: E402

W = os.path.normpath(os.path.join(D, '..', '..', '..'))
g = open(W + '/docs/goat/goat-cli/index.html').read()
style = g[g.index('<style>') + 7:g.index('</style>')]
style = style.replace("/* Layout: an operator's terminal on the field-map sheet of the goat pages.", "/* Layout: the field-map sheet of the goat pages; the first screen is a map of where a product joins goat.", 1)
body = open(D + '/page.html').read().replace('%%FIT%%', figs.fit_svg()).replace('%%NATIONS%%', figs.nations_svg()).replace('%%QR%%', figs.qr_svg())
body = re.sub(r'%%G:(\w+)%%', lambda m: figs.glyph(m.group(1)), body)
HEAD_NAV = '''<link rel="preload" href="../../design-system/fonts/geist-latin.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="stylesheet" href="../../design-system/sitenav.css">\n<script src="../../design-system/sitenav.js" defer></script>\n'''
head = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Build on goat: connect your product to the goat data fabric</title>
<meta name="description" content="Where a product fits on goat, the open-source data fabric U.S. and allied forces run; the open standards it is built from; the Apache-2.0 license, which allows any use including commercial; and the path an engineer follows to a working, listed integration.">
<link rel="icon" href="data:image/svg+xml,%3Csvg viewBox='0 0 64 64' xmlns='http://www.w3.org/2000/svg' fill='none' stroke='%231c6a3d' stroke-width='4'%3E%3Cpath d='M24 22L12 18L6 28L10 40L18 44M40 22L52 18L58 28L54 40L46 44M24 22L26 38L32 48L38 38L40 22'/%3E%3C/svg%3E">
''' + HEAD_NAV + '''<style>'''
open(W + '/docs/goat/industry/index.html', 'w').write(head + style + open(D + '/extra.css').read() + '</style>\n</head>\n' + body)
print('ok')
