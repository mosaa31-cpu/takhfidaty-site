#!/usr/bin/env python3
"""Build the published deal index: site/data/deals-index.json

Why: a /p/<ASIN> page has to outlive its deal (channel posts, Reels links, search
results), but once the deal ends the live feed stops carrying it, so the site has
nothing left to render the page from. data/archive.json keeps every ASIN we ever
published; this script turns it into a small public map the site can read at the
edge.

Output shape (arrays, to keep the file small):
    {"generated": "<unix>", "deals": {"<ASIN>": ["<title>", "<cat>"]}}

Usage: python3 scripts/build_index.py [site_dir]
"""

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'site'))
ARCHIVE = os.path.join(ROOT, 'data', 'archive.json')
OUT_DIR = os.path.join(SITE, 'data')
OUT = os.path.join(OUT_DIR, 'deals-index.json')

MIN_DEALS = 20  # refuse to publish an index that looks broken


def main():
    if not os.path.isfile(ARCHIVE):
        raise SystemExit('ABORT: %s not found' % ARCHIVE)

    with open(ARCHIVE, encoding='utf-8') as fh:
        archive = json.load(fh)

    if not isinstance(archive, dict):
        raise SystemExit('ABORT: archive.json is not an object')

    deals = {}
    for asin, row in archive.items():
        if not isinstance(row, dict):
            continue
        a = str(row.get('asin') or asin).strip().upper()
        title = str(row.get('title') or '').strip()
        cat = str(row.get('cat') or 'other').strip() or 'other'
        if len(a) != 10 or not title:
            continue
        # One entry per ASIN; the longest title wins (later rows are usually fuller).
        prev = deals.get(a)
        if prev is None or len(title) > len(prev[0]):
            deals[a] = [title[:160], cat]

    if len(deals) < MIN_DEALS:
        raise SystemExit('ABORT: only %d usable rows, refusing to publish' % len(deals))

    os.makedirs(OUT_DIR, exist_ok=True)
    payload = {'generated': int(time.time()), 'deals': deals}
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(payload, fh, ensure_ascii=False, separators=(',', ':'))
        fh.write('\n')

    print('index: %d ASINs -> %s (%.0f KB)' % (len(deals), OUT, os.path.getsize(OUT) / 1024.0))


if __name__ == '__main__':
    main()
