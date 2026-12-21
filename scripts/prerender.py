#!/usr/bin/env python3
"""تخفيضاتي — prerender the first page of the deals grid into the homepage.

Why: the deals grid is drawn by JavaScript, so a crawler that does not run JS
sees an empty <div> — no product titles, no images, no links to /p/. This
module writes the same first page as real HTML inside the grid, plus a real
status line and an ItemList of the product pages it links to.

The markup mirrors site/assets/deals.js (card(), the filter/sort rules and the
PAGE size) so the JS render replaces it with the same thing.

Usage: imported by update.py, or `python3 scripts/prerender.py <site_dir>`.
"""

import html as _html
import json
import os
import re
import time

PAGE = 48
TAG = 'takhfidaty00-21'# no valid Amazon.eg tag yet (the Associates account is on amazon.ae)
TAGQ = ('?tag=' + TAG) if TAG else ''
AMZ = 'https://www.amazon.eg/dp/'
ORIGIN = 'https://takhfidaty.pages.dev'

CAT_LABEL = {
    'fashion': 'أزياء',
    'beauty': 'تجميل',
    'office': 'مكتبية',
    'arts': 'فنون وحرف',
    'health': 'صحة وعناية',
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
    'other': 'أقسام تانية',
}

GUIDE = {
    'electronics': '/articles/charger-guide',
    'home': '/articles/warranty-guide',
    'sports': '/articles/warranty-guide',
    'kids': '/articles/fake-reviews',
    'care': '/articles/online-returns',
    'grocery': '/articles/grocery-online',
    'other': '/articles/real-discount',
}

AR_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def ar(n):
    return str(n).translate(AR_DIGITS)


def esc(s):
    return _html.escape(str(s), quote=True)


TRACKER = "https://amazon-eg-price-tracker.mosaa31.workers.dev/api/product?asin="
_AR_CACHE = {}
_AR_FAILS = [0]
_LATIN = re.compile(r"[A-Za-z]{3,}")


def ar_name(asin, title):
    """Arabic product name from the bot API; keep the original on any failure."""
    title = (title or "").strip()
    if not _LATIN.search(title):
        return title
    if asin in _AR_CACHE:
        return _AR_CACHE[asin] or title
    if _AR_FAILS[0] >= 8:
        return title
    try:
        req = urllib.request.Request(TRACKER + asin, headers={"user-agent": "takhfidaty-prerender"})
        with urllib.request.urlopen(req, timeout=8) as r:
            j = json.loads(r.read().decode("utf-8"))
        got = (j.get("title") or "").strip()
        if got:
            _AR_CACHE[asin] = got
            _AR_FAILS[0] = 0
            return got
    except Exception:
        _AR_FAILS[0] += 1
    _AR_CACHE[asin] = ""
    return title


def clean(deals):
    """Same rules as deals.js load(): dedupe, drop thin titles, no cat, no image."""
    seen = set()
    out = []
    for d in deals:
        if not isinstance(d, dict):
            continue
        a = (d.get('asin') or '').strip().upper()
        if not a or a in seen:
            continue
        seen.add(a)
        t = (d.get('title') or '').strip()
        if len(t.split()) < 3:
            continue
        c = (d.get('cat') or '').strip()
        if not c or c == 'other':
            continue
        if not d.get('img'):
            continue
        d = dict(d)
        d['asin'] = a
        d['title'] = ar_name(a, t)
        out.append(d)
    # newest detected first, then most recently seen, then a stable tiebreak
    out.sort(key=lambda d: (-(d.get('first') or 0), -(d.get('seen') or 0), d['asin']))
    return out


def card(d, known, eager):
    a = d['asin']
    title = esc(d['title'])
    img = esc(d.get('img') or '')
    chip = esc(CAT_LABEL.get(d.get('cat'), CAT_LABEL['other']))
    load = ' loading="eager"' if eager else ' loading="lazy"'
    if a in known:
        btn = ('<a class="btn btn-deal" href="/p/%s">شوف السعر على أمازون</a>' % a)
    else:
        btn = ('<a class="btn btn-deal" href="%s%s%s" target="_blank" '
               'rel="nofollow sponsored noopener">شوف السعر على أمازون</a>' % (AMZ, a, TAGQ))
    guide = GUIDE.get(d.get('cat')) or GUIDE['other']
    return ('<article class="deal" data-asin="%s">'
            '<div class="deal-media"><img src="%s" alt="%s" width="300" height="300" '
            'decoding="async" class="is-loaded"%s></div>'
            '<div class="deal-body"><span class="chip">%s</span>'
            '<h2 class="deal-title live-title">%s</h2>'
            '<p class="live-note">السعر والحالة على أمازون، وبيتغيروا في أي وقت.</p>'
            '%s<a class="deal-guide" href="%s">اقرأ قبل ما تشتري</a></div></article>'
            % (a, img, title, load, chip, title, btn, guide))


def cairo_clock(ts):
    if not ts:
        return ''
    t = time.gmtime(int(ts) + 2 * 3600)  # Egypt is UTC+2 in winter (no DST in Dec-Feb)
    return '%02d:%02d' % (t.tm_hour, t.tm_min)


def grid_html(deals, known):
    first = deals[:PAGE]
    return '\n'.join(card(d, known, i < 4) for i, d in enumerate(first))


def itemlist_html(deals, known):
    items = []
    pos = 0
    for d in deals[:PAGE]:
        if d['asin'] not in known:
            continue
        pos += 1
        items.append({'@type': 'ListItem', 'position': pos, 'url': '%s/p/%s' % (ORIGIN, d['asin'])})
    if not items:
        return ''
    data = {
        '@context': 'https://schema.org',
        '@type': 'ItemList',
        'name': 'عروض أمازون مصر المرصودة',
        'numberOfItems': len(items),
        'itemListOrder': 'https://schema.org/ItemListOrderDescending',
        'itemListElement': items,
    }
    return ('<script type="application/ld+json">%s</script>'
            % json.dumps(data, ensure_ascii=False, separators=(',', ':')))


def inject(site_dir, deals, known, generated_at=None):
    """Write the prerendered first page into index.html. Returns True if changed."""
    path = os.path.join(site_dir, 'index.html')
    if not os.path.isfile(path):
        return False
    src = open(path, encoding='utf-8').read()
    if '<!--TKGRID:START-->' not in src:
        return False

    rows = clean(deals)
    if len(rows) < PAGE // 2:
        return False  # feed looks wrong; keep whatever is already there

    cards = grid_html(rows, known)
    shown = min(PAGE, len(rows))
    status = 'بيتم عرض %s–%s من %s عرض' % (ar(1), ar(shown), ar(len(rows)))
    cats = sorted({d.get('cat') for d in rows if d.get('cat')})
    clock = cairo_clock(generated_at)

    out = re.sub(r'<!--TKGRID:START-->.*?<!--TKGRID:END-->',
                 lambda m: '<!--TKGRID:START-->\n' + cards + '\n<!--TKGRID:END-->',
                 src, flags=re.S)
    # the grid is no longer empty, so drop the loading state and its reserve
    out = out.replace('<div class="deals-grid is-loading" id="live-grid" aria-busy="true">',
                      '<div class="deals-grid" id="live-grid">')
    out = re.sub(r'(<p class="live-status" id="live-status"[^>]*>).*?(</p>)',
                 lambda m: m.group(1) + status + m.group(2), out, count=1, flags=re.S)
    out = re.sub(r'(<b id="stat-count">).*?(</b>)',
                 lambda m: m.group(1) + ar(len(rows)) + m.group(2), out, count=1)
    out = re.sub(r'(<b id="stat-cats">).*?(</b>)',
                 lambda m: m.group(1) + ar(len(cats)) + m.group(2), out, count=1)
    if clock:
        out = re.sub(r'(<b id="stat-updated">).*?(</b>)',
                     lambda m: m.group(1) + clock + m.group(2), out, count=1)
    il = itemlist_html(rows, known)
    if '<!--TKITEMLIST:START-->' in out:
        out = re.sub(r'<!--TKITEMLIST:START-->.*?<!--TKITEMLIST:END-->',
                     lambda m: '<!--TKITEMLIST:START-->' + il + '<!--TKITEMLIST:END-->',
                     out, flags=re.S)

    if out == src:
        return False
    open(path, 'w', encoding='utf-8').write(out)
    return True


def main():
    site = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site'))
    import urllib.request
    req = urllib.request.Request('https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json',
                                 headers={'User-Agent': 'takhfidaty-prerender/1.0'})
    feed = json.loads(urllib.request.urlopen(req, timeout=45).read().decode('utf-8'))
    deals = feed.get('deals') or []
    pages = {f[:-5] for f in os.listdir(os.path.join(site, 'p')) if f.endswith('.html')}
    print('prerendered: %s' % inject(site, deals, pages, feed.get('generated_at')))


if __name__ == '__main__':
    main()
