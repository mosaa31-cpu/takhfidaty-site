#!/usr/bin/env python3
"""Regenerate site/all-products.html — one link to every published product page.

The page is the cheapest crawl path we have: it hangs off the home page and it is
the only place a product page that carries no current discount can be reached
from, because the section listings show live offers only.

Rules: a page with the 'العرض خلص' box and a page marked noindex are not listed -
they are not shown anywhere else either, and a crawl path must lead to pages that
are actually on display.
"""
import html
import os
import re
import sys

SITE = next((a for a in sys.argv[1:] if not a.startswith('-')), 'site')
PAGE = os.path.join(SITE, 'all-products.html')


def rows():
    folder = os.path.join(SITE, 'p')
    out = []
    for name in sorted(os.listdir(folder)):
        if not name.endswith('.html'):
            continue
        try:
            body = open(os.path.join(folder, name), encoding='utf-8').read()
        except OSError:
            continue
        if 'ended-box' in body or 'noindex' in body[:20000]:
            continue
        m = re.search(r'<title>(.*?)</title>', body, re.S)
        title = re.sub(r'\s+', ' ', html.unescape(m.group(1))).strip() if m else name[:-5]
        out.append((name[:-5], title))
    return out


def build(site=SITE):
    global SITE
    SITE = site
    path = os.path.join(site, 'all-products.html')
    try:
        doc = open(path, encoding='utf-8').read()
    except OSError:
        return 0
    items = rows()
    listing = '\n'.join('<li><a href="/p/%s">%s</a></li>' % (a, html.escape(t)) for a, t in items)
    new, n = re.subn(r'(<ul class="[^"]*">\n?).*?(\n?\s*</ul>)',
                     lambda m: m.group(1) + listing + m.group(2), doc, count=1, flags=re.S)
    if not n:
        new, n = re.subn(r'(<ul[^>]*>).*?(</ul>)',
                         lambda m: m.group(1) + '\n' + listing + '\n' + m.group(2), doc, count=1, flags=re.S)
    if not n:
        print('all-products: no <ul> found, left alone')
        return 0
    if new != doc:
        open(path, 'w', encoding='utf-8').write(new)
    print('all-products: %d links written' % len(items))
    return len(items)


if __name__ == '__main__':
    build()
