#!/usr/bin/env python3
"""أرشيف العروض — بيتولّد من الفيد ومن ملف تاريخ محلي، مش مكتوب بإيد.


- كل عرض بيترصد بيتسجل في data/archive.json بأول وآخر يوم اتشاف فيه.
- الصفحة بتتقسم بأسابيع (ISO)، والأسبوع الحالي في الأول.
- العرض اللي خرج من الفيد بيتعلّم "انتهى". لينكات المنتجات بتتحط بس لو صفحة
  /p/<ASIN> لسه موجودة، عشان مفيش لينك داخلي يودي على 404.
- مفيش أسعار ولا نسب خصم، زي باقي الموقع.
"""


import datetime
import html
import json
import os
import re
from zoneinfo import ZoneInfo


SITE_BASE = 'https://takhfidaty.pages.dev'
TZ = ZoneInfo("Africa/Cairo")


CAT_LABEL = {
    'electronics': 'إلكترونيات', 'home': 'المنزل', 'fashion': 'أزياء', 'grocery': 'بقالة',
    'beauty': 'جمال', 'sports': 'رياضة', 'kids': 'أطفال', 'office': 'مكتب',
    'tools': 'أدوات', 'arts': 'فنون', 'health': 'صحة', 'pets': 'حيوانات',
    'toys': 'ألعاب', 'garden': 'حديقة', 'care': 'عناية', 'other': 'عروض',
}
AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
             'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
AR_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')




def ar(v):
    return str(v).translate(AR_DIGITS)




def day(ts):
    return datetime.datetime.fromtimestamp(int(ts), TZ)




def merge(history, deals, now=None):
    """Add today's feed to the history. Marks what is still live."""
    now = int(now or datetime.datetime.now(TZ).timestamp())
    live = set()
    for d in deals:
        a = (d.get('asin') or '').strip().upper()
        if not re.fullmatch(r'[A-Z0-9]{10}', a):
            continue
        live.add(a)
        e = history.get(a) or {}
        e['asin'] = a
        e['title'] = (d.get('title') or e.get('title') or '').strip()
        e['cat'] = d.get('cat') or e.get('cat') or 'other'
        first = int(d.get('first') or d.get('seen') or now)
        seen = int(d.get('seen') or now)
        e['first'] = min(int(e.get('first') or first), first)
        e['last'] = max(int(e.get('last') or 0), seen)
        history[a] = e
    for a, e in history.items():
        e['live'] = a in live
    return history




def save(path, history):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(history, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)




def load(path):
    try:
        return json.load(open(path, encoding='utf-8'))
    except Exception:
        return {}




def _row(e, live, pages=None):
    cat = CAT_LABEL.get(e.get('cat') or 'other', 'عروض')
    title = html.escape((e.get('title') or '').strip())
    if len(title) > 90:
        title = html.escape((e.get('title') or '').strip()[:88].rsplit(' ', 1)[0].rstrip()) + '…'
    badge = ('<span class="arch-badge arch-live">متاح دلوقتي</span>' if live
             else '<span class="arch-badge arch-ended">انتهى</span>')
    linked = pages is None or e['asin'] in pages
    name = ('<a href="/p/%s">%s</a>' % (e['asin'], title)) if linked else ('<span>%s</span>' % title)
    return ('      <li class="arch-row">\n'
            '        <div class="arch-main"><span class="chip">%s</span>'
            '%s</div>\n'
            '        %s\n'
            '      </li>\n' % (html.escape(cat), name, badge))




def build(site, history, header, footer, pages=None):
    """Write /archive.html. Returns (number of distinct weeks, rows written)."""
    now = datetime.datetime.now(TZ)
    cur = now.isocalendar()
    weeks = {}
    for e in history.values():
        d = day(e.get('first') or e.get('last') or 0)
        key = d.isocalendar()
        weeks.setdefault((key[0], key[1]), []).append(e)


    def week_label(k):
        start = datetime.date.fromisocalendar(k[0], k[1], 1)
        end = start + datetime.timedelta(days=6)
        if (start.year, start.month) == (end.year, end.month):
            return '%s – %s %s %s' % (ar(start.day), ar(end.day), AR_MONTHS[end.month - 1], ar(end.year))
        return '%s %s – %s %s %s' % (ar(start.day), AR_MONTHS[start.month - 1], ar(end.day),
                                     AR_MONTHS[end.month - 1], ar(end.year))


    keys = sorted(weeks, reverse=True)
    cur_key = (cur[0], cur[1])
    live_rows, old_rows, ended = [], [], []


    if cur_key in weeks:
        live_rows = sorted(weeks[cur_key], key=lambda e: -(e.get('last') or 0))
    for k in keys:
        if k >= cur_key:
            continue
        old_rows.append((k, sorted(weeks[k], key=lambda e: -(e.get('last') or 0))))
    ended = sorted([e for e in history.values() if not e.get('live')],
                   key=lambda e: -(e.get('last') or 0))[:40]


    parts = []
    if live_rows:
        parts.append('<h2>الأسبوع الحالي — %s</h2>\n  <ul class="arch-list">\n%s  </ul>'
                     % (week_label(cur_key),
                        ''.join(_row(e, True, pages) for e in live_rows)))
    else:
        parts.append('<h2>الأسبوع الحالي — %s</h2>\n  <p class="arch-empty">مفيش عروض جديدة الأسبوع ده لحد دلوقتي. '
                     'شوف <a href="/">العروض الحية</a>.</p>' % week_label(cur_key))


    if old_rows:
        parts.append('<h2>أسابيع سابقة</h2>')
        for k, rows in old_rows:
            parts.append('<h3 style="font-size:17px;margin:22px 0 6px">أسبوع %s</h3>\n  <ul class="arch-list">\n%s  </ul>'
                         % (week_label(k), ''.join(_row(e, e.get('live'), pages) for e in rows)))
    else:
        parts.append('<h2>أسابيع سابقة</h2>\n  <p class="arch-empty">لسه مفيش أسابيع سابقة. أول ما يعدّي أسبوع، '
                     'عروضه هتتنقل هنا من غير أسعار.</p>')


    if ended:
        parts.append('<h2>عروض وقفت</h2>\n  <ul class="arch-list">\n%s  </ul>'
                     % ''.join(_row(e, False, pages) for e in ended))


    body = '\n  '.join(parts)
    total = len(history)
    page = f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>أرشيف العروض اللي نزلت قبل كده — تخفيضاتي</title>
<meta name="description" content="كل عرض اتنشر على الموقع محفوظ هنا بأسابيعه، من غير أسعار ولا نسب خصم، ولينك كل عرض بيفتح صفحته على أمازون.">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0a0a0e">
<link rel="canonical" href="{SITE_BASE}/archive">
<meta property="og:type" content="website">
<meta property="og:site_name" content="تخفيضاتي">
<meta property="og:title" content="أرشيف العروض — تخفيضاتي">
<meta property="og:description" content="كل عرض اتنشر على الموقع محفوظ هنا بأسابيعه، من غير أسعار.">
<meta property="og:url" content="{SITE_BASE}/archive">
<meta property="og:image" content="{SITE_BASE}/assets/img/og/og-site.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="ar_EG">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="أرشيف العروض — تخفيضاتي">
<meta name="twitter:description" content="كل عرض اتنشر على الموقع محفوظ هنا بأسابيعه، من غير أسعار.">
<meta name="twitter:image" content="{SITE_BASE}/assets/img/og/og-site.png">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%230a0a0e'/%3E%3Ctext x='32' y='45' font-size='34' font-family='Arial' font-weight='bold' fill='white' text-anchor='middle'%3E%D9%AA%3C/text%3E%3C/svg%3E">
<link rel="preload" href="/fonts/cairo-arabic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
<style>@media(max-width:600px){{.arch-main .chip{{white-space:nowrap;flex-shrink:0}}.arch-main{{flex-wrap:wrap}}}}</style>
</head>
<body>
{header}<main id="main">


<section class="page wrap">
  <h1>أرشيف العروض</h1>
  <p>بنحفظ هنا كل عرض اتنشر، من غير أسعار. السعر القديم مش دليل على حاجة، واللينك بيفتح صفحة المنتج على أمازون بس.
  الأرشيف بيتحدّث لوحده كل يوم، وفيه {ar(total)} عرض اترصدوا لحد دلوقتي.</p>
  {body}
</section>
</main>
{footer}</body>
</html>
'''
    open(os.path.join(site, 'archive.html'), 'w', encoding='utf-8').write(page)
    return len(keys), total
