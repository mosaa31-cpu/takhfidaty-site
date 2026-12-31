#!/usr/bin/env python3
"""تقرير الكليكات اليومي من الـgo worker مباشرة — من غير أي dump ومن غير أي توكن Cloudflare.

الـWorker (`takhfidaty-go`) هو اللي بيسجّل كل كليك في جدول `clicks` وكل زيارة في `pv`،
وبيعرض الأرقام على `/stats` محمي بمفتاح `STATS_KEY` (نفس السر اللي في الريبو).
قبل ٣١/١٢/٢٠٢٦ السكربت ده كان بيقرا `backups/<date>/d1-takhfidaty-clicks.sql.gz`،
والـdumps وقفت من ٢٧/١٢ فبقى يفشل بـ`no d1 dump in backups/` كل يوم.

بيطلّع نفس الملف: `data/clicks-latest.json` بنفس الحقول.
"""
import collections
import json
import os
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'clicks-latest.json')
STATS_URL = (os.environ.get('CLICKS_STATS_URL') or 'https://takhfidaty-go.mosaa31.workers.dev/stats').strip()
KEY = (os.environ.get('STATS_KEY') or '').strip()
DAYS = int(os.environ.get('CLICKS_REPORT_DAYS') or '7')


def fetch_stats():
    if not KEY:
        raise SystemExit('STATS_KEY is not set')
    url = '%s?k=%s&days=%d' % (STATS_URL, KEY, DAYS)
    req = urllib.request.Request(url, method='GET')
    req.add_header('User-Agent', 'takhfidaty-clicks-report')
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            body = resp.read()
    except urllib.error.HTTPError as exc:
        raise SystemExit('stats request failed: HTTP %s' % exc.code)
    try:
        return json.loads(body or b'{}')
    except ValueError:
        raise SystemExit('stats did not return JSON')


def build(data):
    """نفس شكل المخرَج القديم، مبني على /stats بدل الـdump."""
    daily_pv = data.get('daily_pv') or []
    daily_clicks = data.get('daily_clicks') or []
    totals = data.get('totals') or {}

    pv_by_day = collections.Counter()
    ck_by_day = collections.Counter()
    for r in daily_pv:
        pv_by_day[str(r.get('day'))] += int(r.get('n') or 0)
    for r in daily_clicks:
        ck_by_day[str(r.get('day'))] += int(r.get('n') or 0)

    days = sorted(set(pv_by_day) | set(ck_by_day))
    series = [
        {
            'day': d,
            'views_human': pv_by_day.get(d, 0),
            'clicks_human': ck_by_day.get(d, 0),
            # الأرقام دي بقت لكل الفترة من /stats، مش لكل يوم.
            'views_bot': None,
            'clicks_bot': None,
        }
        for d in days[-7:]
    ]
    today = days[-1] if days else ''

    view_sources = {str(r.get('src') or 'other'): int(r.get('n') or 0)
                    for r in daily_pv if str(r.get('day')) == today}
    click_sources = {str(r.get('src') or 'other'): int(r.get('n') or 0)
                     for r in daily_clicks if str(r.get('day')) == today}

    return {
        'source': 'worker /stats',
        'day': today,
        'views_human': pv_by_day.get(today, 0),
        'clicks_human': ck_by_day.get(today, 0),
        'clicks_bot': int(totals.get('ck_b') or 0),
        'view_sources': dict(collections.Counter(view_sources).most_common(8)),
        'click_sources': dict(collections.Counter(click_sources).most_common(8)),
        'top_products': [{'asin': r.get('asin'), 'clicks': int(r.get('n') or 0)}
                         for r in (data.get('top_asins') or [])[:10]],
        'top_pages': [{'path': r.get('path'), 'views': int(r.get('n') or 0)}
                      for r in (data.get('top_paths') or [])[:10]],
        'last_7_days': series,
        'window_days': data.get('days'),
        'since_day': data.get('since_day'),
    }


def main():
    data = build(fetch_stats())
    if not data['last_7_days']:
        print('stats has no days yet')
        return 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    views = data['views_human']
    clicks = data['clicks_human']
    rate = ('%.1f%%' % (100.0 * clicks / views)) if views else 'n/a'
    print('%s: زيارات بشرية %d · كليكات بشرية %d · كليكات بوت (الفترة) %d · معدل التحويل %s'
          % (data['day'], views, clicks, data['clicks_bot'], rate))
    print('sources:', data['view_sources'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
