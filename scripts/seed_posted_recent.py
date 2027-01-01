#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تعبئة قايمة «اتنشر مؤخرًا» من صفحة القناة العامة.

السبب (main، ١/١): `page_used_history` في D1 كانت واقفة، فأول ملف كان هيطلع فاضي
والضمان بيتأخر ٣٫٥ يوم. القناة نفسها فيها الحقيقة: كل بوست فيه لينك `/p/<ASIN>`.

بيشتغل بطريقتين:
  python scripts/seed_posted_recent.py            # يدمج: القناة + D1 (لو متاح)
  python scripts/seed_posted_recent.py --page-only # القناة بس (seed أولي)

مفيش D1 مطلوب للوضع --page-only. مفيش توكن مطلوب للقناة.
"""

import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'site', 'data', 'posted_recent.json')
BASE = 'https://t.me/s/takhfidaty_eg'
UA = 'Mozilla/5.0 (compatible; takhfidaty-build/1.0)'
WANT = 500
MAX_PAGES = 40

ASIN_RE = re.compile(r'/p/([A-Z0-9]{10})')
POST_RE = re.compile(r'data-post="takhfidaty_eg/(\d+)"')


def _get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', 'replace')


def scrape_channel(want=WANT):
    """[asin] من آخر بوستات القناة، الأحدث الأول."""
    asins = []
    seen = set()
    html = _get(BASE)
    pages = 0
    while html and pages < MAX_PAGES and len(asins) < want:
        pages += 1
        ids = [int(x) for x in POST_RE.findall(html)]
        for a in ASIN_RE.findall(html):
            a = a.upper()
            if a not in seen:
                seen.add(a)
                asins.append(a)
        if not ids:
            break
        html = _get('%s?before=%d' % (BASE, min(ids)))
    return asins[:want], pages


def from_d1():
    tok = os.environ.get('CLOUDFLARE_API_TOKEN', '').strip()
    acc = os.environ.get('CLOUDFLARE_ACCOUNT_ID', '').strip()
    db = os.environ.get('WORKER_D1_ID', '819757fd-0e15-4328-9ff3-adf6096893b7')
    if not tok or not acc:
        return []
    sql = ("SELECT asin, MAX(used_at) AS t FROM page_used_history "
           "WHERE kind = 'channel' GROUP BY asin ORDER BY t DESC LIMIT 500")
    req = urllib.request.Request(
        'https://api.cloudflare.com/client/v4/accounts/%s/d1/database/%s/query' % (acc, db),
        data=json.dumps({'sql': sql}).encode(),
        headers={'Authorization': 'Bearer ' + tok, 'content-type': 'application/json'})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=45))
        return [str(x.get('asin') or '').upper() for x in r['result'][0]['results']]
    except Exception as e:
        print('seed: d1 unavailable (%s)' % str(e)[:100])
        return []


def main():
    page_only = '--page-only' in sys.argv
    asins, pages = scrape_channel()
    src = 'channel'
    if not page_only:
        extra = from_d1()
        if extra:
            src = 'channel+d1'
            have = set(asins)
            for a in extra:
                if a and a not in have:
                    have.add(a)
                    asins.append(a)
    asins = [a for a in asins if len(a) == 10 and a.isalnum()][:WANT]
    if not asins:
        print('seed: no asins found, leaving file alone')
        return 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump({'source': src, 'pages': pages, 'count': len(asins), 'asins': asins}, fh, ensure_ascii=False)
    print('seed: wrote %d asins from %s (%d pages)' % (len(asins), src, pages))
    return 0


if __name__ == '__main__':
    sys.exit(main())
