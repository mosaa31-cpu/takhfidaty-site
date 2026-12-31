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




SITE_BASE = 'https://takhfidaty.com'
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








PAGE_SIZE = 48




def week_label(k):
    start = datetime.date.fromisocalendar(k[0], k[1], 1)
    end = start + datetime.timedelta(days=6)
    if (start.year, start.month) == (end.year, end.month):
        return '%s – %s %s %s' % (ar(start.day), ar(end.day), AR_MONTHS[end.month - 1], ar(end.year))
    return '%s %s %s – %s %s %s' % (ar(start.day), AR_MONTHS[start.month - 1], ar(start.year),
                                     ar(end.day), AR_MONTHS[end.month - 1], ar(end.year))




def week_path(k, page=1):
    return '/archive-%04d-w%02d%s' % (k[0], k[1], '' if page == 1 else '-page-' + str(page))




def week_nav(k, number, count):
    chip = 'display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:44px;text-decoration:none'
    prev = week_path(k, number - 1) if number > 1 else ''
    next_ = week_path(k, number + 1) if number < count else ''
    nav = []
    # 2026-12-31 (SEO): the pager used to chain page 1 -> 2 -> 3, so the last page sat 26 clicks
    # from the homepage. Every page of the week is now linked from every page of that week.
    for n in range(1, count + 1):
        href = week_path(k, n)
        if n == number:
            nav.append(f'<span style="{chip}" aria-current="page">{ar(n)}</span>')
        else:
            nav.append(f'<a class="chip" style="{chip}" href="{href}">{ar(n)}</a>')
    links = ''.join(f'<link rel="{r}" href="{SITE_BASE}{l}">\n' for r,l in [('prev',prev),('next',next_)] if l)
    return '<nav aria-label="صفحات الأسبوع" style="display:flex;gap:8px;margin:16px 0">' + ''.join(nav) + '</nav>', links




META_TAIL = ' كل العروض مرصودة من صفحات أمازون، والسعر المعتمد هو اللي في صفحة المنتج.'


def meta_text(text, limit=155, floor=120):
    text = ' '.join((text or '').split())
    if len(text) > limit:
        text = text[:limit].rsplit(' ', 1)[0].rstrip(' ،,.') + '.'
    if len(text) < floor:
        text = text + META_TAIL
        if len(text) > limit:
            chunk = text[:limit]
            ends = list(re.finditer(r'[.؟!]\s', chunk))
            if ends:
                text = chunk[:ends[-1].end()].strip()
            else:
                cut = chunk.rsplit(' ', 1)[0].rstrip(' ،,.')
                words = cut.split()
                while len(words) > 2 and words[-1] in ('من', 'في', 'على', 'مع', 'و', 'أو', 'إلى', 'عن', 'اللي', 'لأن', 'وإن'):
                    words.pop()
                text = ' '.join(words).rstrip(' ،,.') + '…'
    return text


def _write(site, path, heading, body, rows, header, footer, pages, total, head_nav='', desc='', title=''):
    known = [e for e in rows if pages is None or e['asin'] in pages]
    itemlist = json.dumps({'@context':'https://schema.org', '@type':'ItemList',
        'name':heading, 'numberOfItems':len(known), 'itemListElement':[
            {'@type':'ListItem','position':i, 'name':(e.get('title') or '').strip(),
             'url':f"{SITE_BASE}/p/{e['asin']}"} for i,e in enumerate(known,1)]}, ensure_ascii=False).replace('<', '\\u003c')
    page = f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title or heading)} | تخفيضاتي</title>
<meta name="description" content="{html.escape(desc or meta_text(heading))}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0a0a0e">
<link rel="canonical" href="{SITE_BASE}{path}">
{head_nav}
<meta property="og:type" content="website">
<meta property="og:site_name" content="تخفيضاتي">
<meta property="og:title" content="أرشيف العروض — تخفيضاتي">
<meta property="og:description" content="كل عرض اتنشر على الموقع محفوظ هنا بأسابيعه، من غير أسعار.">
<meta property="og:url" content="{SITE_BASE}{path}">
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
<script type="application/ld+json">{itemlist}</script>
</head>
<body>
{header}<main id="main">




<section class="page wrap">
  <h1>{html.escape(heading)}</h1>
  <p>بنحفظ هنا كل عرض اتنشر، من غير أسعار. السعر القديم مش دليل على حاجة، واللينكات بتفتح صفحات المنتجات اللي لسه موجودة على تخفيضاتي.
  الأرشيف بيتحدّث لوحده كل يوم.</p>
  <p><strong>إجمالي العروض المختارة من بداية الأرشيف:</strong> <bdi dir="ltr" style="font-family:system-ui,sans-serif;font-variant-numeric:tabular-nums">{total:,}</bdi> عرض.</p>
  {body}
</section>
</main>
{footer}</body>
</html>
'''
    with open(os.path.join(site, path.lstrip('/') + '.html'), 'w', encoding='utf-8') as out:
        out.write(page)




def _list(rows, pages):
    return '<ul class="arch-list">\n' + ''.join(_row(e, e.get('live'), pages) for e in rows) + '</ul>'




def build(site, history, header, footer, pages=None):
    """Write a short archive index and permanent weekly pages with 48 rows each."""
    now = datetime.datetime.now(TZ).isocalendar()
    cur = (now.year, now.week)
    weeks = {}
    for e in history.values():
        if not re.fullmatch(r'[A-Z0-9]{10}', e.get('asin') or ''):
            continue
        try:
            key = day(e.get('first') or e.get('last')).isocalendar() if e.get('first') or e.get('last') else None
        except (ValueError, TypeError, OSError, OverflowError):
            continue
        if key and (key.year, key.week) <= cur:
            weeks.setdefault((key.year, key.week), []).append(e)
    total = sum(map(len, weeks.values()))
    expected = set()
    for k, rows in weeks.items():
        rows.sort(key=lambda e: (-(e.get('last') or 0), e['asin']))
        count = (len(rows) + PAGE_SIZE - 1) // PAGE_SIZE
        for n in range(1, count + 1):
            path = week_path(k, n)
            expected.add(path.lstrip('/') + '.html')
            page_rows = rows[(n-1)*PAGE_SIZE:n*PAGE_SIZE]
            nav, head_nav = week_nav(k, n, count)
            heading = f'أرشيف أسبوع {week_label(k)}' + (f'، صفحة {ar(n)}' if n > 1 else '')
            page_part = f'، صفحة {ar(n)}' if n > 1 else ''
            page_title = f'أرشيف {week_label(k)}{page_part}'
            page_desc = meta_text(f'أرشيف عروض أسبوع {week_label(k)}{page_part}: كل العروض اللي اخترناها في الأسبوع ده، بروابط لصفحات المنتجات اللي لسه موجودة.')
            body = f'<p><a href="/archive">كل أسابيع الأرشيف</a> · {ar(len(rows))} عرض في الأسبوع ده</p>'
            body += _list(page_rows, pages) + nav
            _write(site, path, heading, body, page_rows, header, footer, pages, total, head_nav,
                   desc=page_desc, title=page_title)
    for name in os.listdir(site):
        if re.fullmatch(r'archive-[0-9]{4}-w[0-9]{2}(?:-page-[0-9]+)?\.html', name) and name not in expected:
            os.remove(os.path.join(site,name))
    current = weeks.get(cur, [])
    sample = current[:24]
    current_cta = (f'<p><a class="btn btn-primary" href="{week_path(cur)}">كل عروض الأسبوع الحالي ({ar(len(current))})</a></p>' if current else '')
    body = f'<h2>الأسبوع الحالي — {week_label(cur)}</h2>' + current_cta
    body += _list(sample, pages) if sample else '<p>مفيش عروض جديدة الأسبوع ده لحد دلوقتي.</p>'
    older = ''.join(f'<li><a class="btn btn-ghost" style="min-height:44px" href="{week_path(k)}">أسبوع {week_label(k)} ({ar(len(weeks[k]))})</a></li>' for k in sorted(weeks, reverse=True) if k < cur)
    body += '<h2>أسابيع سابقة</h2>' + (f'<ul class="arch-weeks" style="display:grid;gap:8px;list-style:none;padding:0">{older}</ul>' if older else '<p>لسه مفيش أسابيع سابقة.</p>')
    index_desc = meta_text('أرشيف تخفيضاتي: كل عرض اتنشر على الموقع محفوظ بأسبوعه، وبروابط لصفحات المنتجات اللي لسه موجودة. الأرشيف بيتحدّث لوحده كل يوم، ومن غير أسعار محفوظة.')
    _write(site, '/archive', 'أرشيف العروض', body, sample, header, footer, pages, total,
           desc=index_desc, title='أرشيف العروض')
    return len(weeks), total
