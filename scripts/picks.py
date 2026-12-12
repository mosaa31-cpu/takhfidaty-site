#!/usr/bin/env python3
"""شريط «عروض مختارة» في /deals — بيتحدّث كل يوم من الفيد.

- أي كارت قديم لسه عروضه موجودة في الفيد بيفضل زي ما هو (بكلامه المكتوب وأي /go/ لينك).
- أي كارت منتجه خرج من الفيد بيتشال، وبيتحط مكانه كارت من العروض الحية.
- الكلام مكتوب بحيث يوصف اللي بنعمله فعلًا (رصد من صفحة أمازون)، ومفيش أي ادعاء تجربة شخصية.
"""

import html
import os
import re

GUIDE = {
    'electronics': '/articles/earbuds-guide',
    'home': '/articles/cookware-granite',
    'fashion': '/articles/online-returns',
    'grocery': '/articles/grocery-online',
    'beauty': '/articles/online-returns',
    'sports': '/articles/online-returns',
    'kids': '/articles/online-returns',
    'office': '/articles/online-returns',
    'tools': '/articles/warranty-guide',
    'arts': '/articles/fake-reviews',
    'health': '/articles/warranty-guide',
    'pets': '/articles/online-returns',
    'other': '/articles/real-discount',
}
LABEL = {
    'electronics': 'إلكترونيات', 'home': 'المنزل', 'fashion': 'أزياء', 'grocery': 'بقالة',
    'beauty': 'جمال', 'sports': 'رياضة', 'kids': 'أطفال', 'office': 'مكتب',
    'tools': 'أدوات', 'arts': 'فنون', 'health': 'صحة', 'pets': 'حيوانات',
    'toys': 'ألعاب', 'garden': 'حديقة', 'care': 'عناية', 'other': 'عروض',
}
COUNT = 8
SECTION_START = '<!--PICKS:START-->'
SECTION_END = '<!--PICKS:END-->'


def _go_map(site):
    path = os.path.join(site, '_redirects')
    out = {}
    try:
        for line in open(path, encoding='utf-8'):
            m = re.match(r'^/go/([a-z0-9-]+)\s+https://www\.amazon\.eg/dp/([A-Z0-9]{10})', line)
            if m:
                out[m.group(1)] = m.group(2)
    except OSError:
        pass
    return out


def _card_asin(card, go):
    m = re.search(r'href="/go/([a-z0-9-]+)"', card)
    if m and m.group(1) in go:
        return go[m.group(1)]
    m = re.search(r'href="/p/([A-Z0-9]{10})"', card)
    return m.group(1) if m else None


def _clip(t, n):
    t = (t or '').strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0].rstrip(' ،,.') + '…'


def _gen_card(d):
    asin = (d.get('asin') or '').strip().upper()
    title = html.escape((d.get('title') or '').strip())
    img = html.escape(d.get('img') or '')
    cat = d.get('cat') or 'other'
    guide = GUIDE.get(cat, '/articles/real-discount')
    return '''<article class="deal">
  <div class="deal-media"><img src="%s" alt="%s" loading="lazy" width="600" height="600"></div>
  <div class="deal-body">
    <span class="chip">%s</span>
    <h3 class="deal-title">%s</h3>
    <p class="deal-note">من العروض اللي رصدناها في قسم %s على أمازون مصر.</p>
    <div class="price-block"><div class="price-on-amazon"><b>السعر على أمازون</b><span>السعر والحالة بيتغيروا على أمازون، فالسعر المعتمد هو اللي بتشوفه هناك.</span></div></div>
    <a class="btn btn-deal" href="/p/%s">شوف التفاصيل</a>
    <a class="deal-guide" href="%s">اقرأ قبل ما تشتري</a>
  </div>
</article>''' % (img, title, html.escape(LABEL.get(cat, 'عروض')), _clip(title, 110),
                 html.escape(LABEL.get(cat, 'عروض')), asin, guide)


def build(site, deals):
    """Rewrite the picks section in deals.html. Returns (kept, added)."""
    path = os.path.join(site, 'deals.html')
    page = open(path, encoding='utf-8').read()
    if 'id="picks"' not in page:
        return 0, 0

    go = _go_map(site)
    live = {}
    for d in deals:
        a = (d.get('asin') or '').strip().upper()
        if re.fullmatch(r'[A-Z0-9]{10}', a):
            live.setdefault(a, d)

    # existing section (markers or the legacy static block)
    if SECTION_START in page:
        old = re.search(re.escape(SECTION_START) + '.*?' + re.escape(SECTION_END), page, re.S)
        section = old.group(0)
    else:
        start = page.index('<section class="section" id="picks"')
        end = page.index('</section>', start) + len('</section>')
        section = page[start:end]

    cards = re.findall(r'<article class="deal".*?</article>', section, re.S)
    kept, used, out = 0, set(), []
    for c in cards:
        a = _card_asin(c, go)
        if a and a in live and a not in used:
            out.append(c)
            used.add(a)
            kept += 1

    added = 0
    if len(out) < COUNT:
        # one per category first, then anything else
        by_cat = {}
        for a, d in live.items():
            if a in used:
                continue
            by_cat.setdefault(d.get('cat') or 'other', []).append(d)
        order = sorted(by_cat, key=lambda c: -len(by_cat[c]))
        while len(out) < COUNT:
            progressed = False
            for c in list(order):
                pool = [d for d in by_cat.get(c, []) if (d.get('asin') or '').upper() not in used]
                if pool:
                    d = pool[0]
                    out.append(_gen_card(d))
                    used.add((d.get('asin') or '').upper())
                    added += 1
                    progressed = True
                if len(out) >= COUNT:
                    break
            if not progressed:
                break

    head = '''<div class="section-head">
      <div>
        <div class="kicker">عروض مختارة</div>
        <h2>عروض اخترناها من اللي رصدناه</h2>
        <p>%d عروض من اللي رصدناه على أمازون مصر، وكل واحد جنبه اللي تراجعه قبل ما تدفع.</p>
      </div>
    </div>
    <div class="deals-grid" id="picks-grid">
%s
    </div>''' % (len(out), '\n'.join(out))

    new_section = (SECTION_START + '\n<section class="section" id="picks" style="padding-top:10px">\n'
                   '  <div class="wrap">\n    ' + head + '\n  </div>\n</section>\n' + SECTION_END)

    if SECTION_START in page:
        page = re.sub(re.escape(SECTION_START) + '.*?' + re.escape(SECTION_END),
                      lambda m: new_section, page, flags=re.S)
    else:
        page = page.replace(section, new_section, 1)
    open(path, 'w', encoding='utf-8').write(page)
    return kept, added
