#!/usr/bin/env python3
"""تخفيضاتي — RSS 2.0 feed of the newest tracked deals -> site/feed.xml.

Why: RSS bots, aggregators and channel tools can pull the offers without
scraping the JavaScript-rendered grid.

Rules that must not change: no prices, no discount percentages, no price dates
(Amazon Associates). An item is a title, its category and a link to its /p/ page.

Usage: imported by update.py, or `python3 scripts/feed.py <site_dir>`.
"""

import html as _html
import os
import time
from email.utils import formatdate

ORIGIN = 'https://takhfidaty.pages.dev'
LIMIT = 100
TITLE = 'تخفيضاتي — عروض امازون مصر المرصودة'
DESC = ('عروض امازون مصر اللي بيرصدها بوت تخفيضاتي، محدّثة أول بأول. '
        'مفيش أسعار محفوظة على الموقع — السعر والحالة على أمازون.')

CAT_LABEL = {
    'fashion': 'أزياء',
    'beauty': 'تجميل وعناية',
    'office': 'مكتبية',
    'arts': 'فنون وحرف',
    'health': 'صحة',
    'pets': 'حيوانات أليفة',
    'tools': 'أدوات',
    'garden': 'حديقة',
    'toys': 'ألعاب',
    'sports': 'رياضة',
    'home': 'المنزل',
    'electronics': 'إلكترونيات',
    'kids': 'أطفال',
    'care': 'عناية',
    'grocery': 'بقالة',
}


def esc(s):
    return _html.escape(str(s), quote=True)


def rows(deals, pages):
    """Newest first, same rules as the grid; only ASINs that really have a page."""
    seen = set()
    out = []
    for d in deals:
        if not isinstance(d, dict):
            continue
        a = (d.get('asin') or '').strip().upper()
        if not a or a in seen or a not in pages:
            continue
        seen.add(a)
        t = (d.get('title') or '').strip()
        if len(t.split()) < 3:
            continue
        if not d.get('cat') or d.get('cat') == 'other':
            continue
        d = dict(d)
        d['asin'] = a
        d['title'] = t
        out.append(d)
    out.sort(key=lambda d: (-(d.get('first') or 0), -(d.get('seen') or 0), d['asin']))
    return out[:LIMIT]


def build(site_dir, deals, pages):
    items = []
    for d in rows(deals, pages):
        link = '%s/p/%s' % (ORIGIN, d['asin'])
        cat = CAT_LABEL.get(d.get('cat'), '')
        ts = d.get('first') or d.get('seen') or int(time.time())
        items.append(
            '    <item>\n'
            '      <title>%s</title>\n'
            '      <link>%s</link>\n'
            '      <guid isPermaLink="true">%s</guid>\n'
            '      <pubDate>%s</pubDate>\n'
            '%s'
            '      <description>%s</description>\n'
            '    </item>' % (
                esc(d['title']), link, link, formatdate(ts, usegmt=True),
                ('      <category>%s</category>\n' % esc(cat)) if cat else '',
                esc('%s — %sالسعر والحالة على أمازون.' % (d['title'], ('القسم: %s. ' % cat) if cat else '')),
            )
        )
    now = formatdate(time.time(), usegmt=True)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
           '  <channel>\n'
           '    <title>%s</title>\n'
           '    <link>%s/</link>\n'
           '    <atom:link href="%s/feed.xml" rel="self" type="application/rss+xml"/>\n'
           '    <description>%s</description>\n'
           '    <language>ar-eg</language>\n'
           '    <lastBuildDate>%s</lastBuildDate>\n'
           '    <ttl>60</ttl>\n'
           '%s\n'
           '  </channel>\n'
           '</rss>\n') % (esc(TITLE), ORIGIN, ORIGIN, esc(DESC), now, '\n'.join(items))

    path = os.path.join(site_dir, 'feed.xml')
    old = open(path, encoding='utf-8').read() if os.path.isfile(path) else None
    if old == xml:
        return False
    open(path, 'w', encoding='utf-8').write(xml)
    return True


def main():
    import json
    import urllib.request
    site = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site'))
    req = urllib.request.Request('https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json',
                                 headers={'User-Agent': 'takhfidaty-feed/1.0'})
    feed = json.loads(urllib.request.urlopen(req, timeout=45).read().decode('utf-8'))
    pages = {f[:-5] for f in os.listdir(os.path.join(site, 'p')) if f.endswith('.html')}
    print('feed rebuilt: %s' % build(site, feed.get('deals') or [], pages))


if __name__ == '__main__':
    main()
