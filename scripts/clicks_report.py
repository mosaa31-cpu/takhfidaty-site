#!/usr/bin/env python3
"""تقرير الكليكات اليومي من نسخة D1 المحفوظة — بدون أي مفتاح أو API.

الـWorker بيسجّل كل كليك في جدول `clicks` وكل زيارة في جدول `pv`، وworkflow
النسخ اليومي بيحفظ الـD1 في `backups/<date>/d1-takhfidaty-clicks.sql.gz`.
السكربت ده بيقرأ آخر نسخة ويطلّع `data/clicks-latest.json`.
"""
import collections
import glob
import gzip
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'clicks-latest.json')


def latest_dump():
    paths = sorted(glob.glob(os.path.join(ROOT, 'backups', '*', 'd1-takhfidaty-clicks.sql.gz')))
    return paths[-1] if paths else ''


def rows(sql, table):
    out = []
    pat = re.compile(r'INSERT INTO "%s" \(([^)]*)\) VALUES\((.*)\);' % table)
    for m in pat.finditer(sql):
        cols = [c.strip().strip('"') for c in m.group(1).split(',')]
        vals = [v.strip().strip("'") for v in re.findall(r"'[^']*'|[^,]+", m.group(2))]
        out.append(dict(zip(cols, vals)))
    return out


def main():
    dump = latest_dump()
    if not dump:
        print('no d1 dump in backups/')
        return 1
    with gzip.open(dump, 'rt', encoding='utf-8', errors='replace') as fh:
        sql = fh.read()
    clicks = rows(sql, 'clicks')
    pv = rows(sql, 'pv')
    if not clicks and not pv:
        print('dump has no clicks/pv rows')
        return 1

    def human(r):
        return r.get('bot') == '0'

    days = sorted({r['day'] for r in clicks} | {r['day'] for r in pv})
    series = []
    for d in days[-7:]:
        c = [r for r in clicks if r['day'] == d]
        p = [r for r in pv if r['day'] == d]
        series.append({
            'day': d,
            'views_human': sum(1 for r in p if human(r)),
            'views_bot': sum(1 for r in p if not human(r)),
            'clicks_human': sum(1 for r in c if human(r)),
            'clicks_bot': sum(1 for r in c if not human(r)),
        })

    today = series[-1]['day']
    c = [r for r in clicks if r['day'] == today and human(r)]
    p = [r for r in pv if r['day'] == today and human(r)]
    data = {
        'source': os.path.relpath(dump, ROOT),
        'day': today,
        'views_human': len(p),
        'clicks_human': len(c),
        'clicks_bot': sum(1 for r in clicks if r['day'] == today and not human(r)),
        'view_sources': dict(collections.Counter(r.get('src') or 'other' for r in p).most_common(8)),
        'click_sources': dict(collections.Counter(r.get('src') or 'other' for r in c).most_common(8)),
        'top_products': [{'asin': a, 'clicks': n} for a, n in
                         collections.Counter(r.get('asin') or '' for r in c if r.get('asin')).most_common(10)],
        'top_pages': [{'path': a, 'views': n} for a, n in
                      collections.Counter(r.get('path') or '' for r in p).most_common(10)],
        'last_7_days': series,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    rate = ('%.1f%%' % (100.0 * len(c) / len(p))) if p else 'n/a'
    print('%s: زيارات بشرية %d · كليكات بشرية %d · كليكات بوت %d · معدل التحويل %s'
          % (today, len(p), len(c), data['clicks_bot'], rate))
    print('sources:', data['view_sources'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
