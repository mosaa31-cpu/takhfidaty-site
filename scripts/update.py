#!/usr/bin/env python3
"""تخفيضاتي — daily refresh of /p/<ASIN> pages, sitemap and internal links.


What it does, in order:
  1. Fetch the live deals feed (same JSON that powers /deals).
  2. Abort without touching anything if the feed looks broken.
  3. Regenerate one page per live deal in site/p/ (deterministic).
  4. Delete pages for deals that are no longer live.
  5. Rebuild the sitemap: the static pages + one URL per existing /p/ page.
  6. Rewrite the "كل المنتجات" link block in deals.html.
  7. Rewrite the KNOWN map in assets/deals.js (so cards only link to pages that exist).


Usage: python3 scripts/update.py [site_dir]
"""


import datetime
import hashlib
import json
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.request


HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


import archive  # noqa: E402
import entity  # noqa: E402
import notify  # noqa: E402
import quality  # noqa: E402
import feed as rss  # noqa: E402
import articles  # noqa: E402
import categories  # noqa: E402
import deal_of_day  # noqa: E402
import dedupe  # noqa: E402
import gen_pages  # noqa: E402
import prerender  # noqa: E402


FEED = 'https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json'
SPECS = 'https://takhfidaty-specs-test.mosaa31.workers.dev/specs.json'
SITE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'site'))
MIN_DEALS = 50  # a real feed is hundreds; anything less means something is wrong


ASIN_RE = re.compile(r'^[A-Z0-9]{10}$')




def log(msg):
    print(msg, flush=True)


# 2026-12-31 (main): أي خطوة اختيارية لازم تتعلن، مش تتكتشف من اللوج.
OPTIONAL_STEPS = []


def optional_skip(name, err):
    OPTIONAL_STEPS.append('%s: %s' % (name, err))
    log('OPTIONAL-SKIP %s: %s' % (name, err))




SNAPSHOT = os.path.join(SITE, 'data', 'deals.json')
SNAPSHOT_MAX_AGE_H = 24


def _unreachable(exc):
    """الفيد ماوصلناش خالص؟ (503/502/504/timeout/شبكة) — مش 200 بمحتوى قليل."""
    code = getattr(exc, 'code', None)
    if code is not None:
        return int(code) in (500, 502, 503, 504, 522, 524)
    return isinstance(exc, (urllib.error.URLError, TimeoutError, OSError))


def _snapshot_fallback(reason):
    """2027-01-02 (main/Ahmed): عطبة الفيد كانت بتوقف البناء كله، فأي إصلاح كان
    بيقف مستني. دلوقتي لو الفيد مش متاح (503/timeout) بنبني من آخر snapshot —
    بشروط: (١) الفيد مش متاح خالص، مش راجع ناقص؛ (٢) الـsnapshot مش أقدم من ٢٤
    ساعة؛ (٣) تحذير صريح في اللوج بعمره. السايت مش بيعرض أسعار، فالنقص هنا
    منتجات ناقصة مش أسعار غلط."""
    try:
        with open(SNAPSHOT, encoding='utf-8') as fh:
            snap = json.load(fh)
        age_h = (time.time() - os.path.getmtime(SNAPSHOT)) / 3600.0
    except (OSError, ValueError) as e:
        raise SystemExit('ABORT: could not read the deals feed (%s) and no usable snapshot (%s)' % (reason, e))
    if age_h > SNAPSHOT_MAX_AGE_H:
        raise SystemExit('ABORT: could not read the deals feed (%s); the snapshot is %.1fh old (limit %dh)'
                         % (reason, age_h, SNAPSHOT_MAX_AGE_H))
    deals = (snap or {}).get('deals') or []
    if not deals:
        raise SystemExit('ABORT: could not read the deals feed (%s) and the snapshot is empty' % reason)
    log('WARNING: feed unreachable (%s) - building from the last snapshot, age %.1fh, %d deals. '
        'THE DATA IN THIS BUILD IS NOT FRESH.' % (reason, age_h, len(deals)))
    return snap


def fetch_feed():
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(FEED, headers={'User-Agent': 'takhfidaty-daily/1.0'})
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:  # noqa: BLE001 - report and retry
            last = e
            log('feed attempt %d failed: %s' % (attempt + 1, e))
            time.sleep(10)
    if _unreachable(last):
        return _snapshot_fallback(last)
    raise SystemExit('ABORT: could not read the deals feed (%s)' % last)




def fetch_specs():
    """Generated product fields from the specs worker.


    Optional on purpose: any failure here just means the pages keep the
    template bullets they have today.
    """
    try:
        req = urllib.request.Request(SPECS, headers={'User-Agent': 'takhfidaty-daily/1.0'})
        with urllib.request.urlopen(req, timeout=45) as r:
            return (json.loads(r.read().decode('utf-8')) or {}).get('specs') or {}
    except Exception as e:  # noqa: BLE001 - declared optional, reported as OPTIONAL-SKIP
        optional_skip('specs-endpoint', e)
        return {}




def load_local_specs():
    """Specs authored by hand in data/specs.json.


    The worker stays the first source; this file only fills the products the
    worker has nothing for. Missing or broken file = no change in behaviour.
    """
    try:
        path = os.path.join(HERE, '..', 'data', 'specs.json')
        with open(path, encoding='utf-8') as f:
            return (json.load(f) or {}).get('specs') or {}
    except Exception as e:  # noqa: BLE001 - declared optional, reported as OPTIONAL-SKIP
        optional_skip('specs-local', e)
        return {}


def live_asins(deals):
    out = []
    seen = set()
    for d in deals:
        a = (d.get('asin') or '').strip().upper()
        if ASIN_RE.match(a) and a not in seen:
            seen.add(a)
            out.append(a)
    return out




def existing_product(path):
    """Read title/img/cat straight out of an already-built product page."""
    try:
        with open(path, encoding='utf-8') as f:
            html = f.read()
    except OSError:
        return None
    m = re.search(r'<h1>(.*?)</h1>', html, re.S)
    if not m:
        return None
    title = re.sub(r'\s+', ' ', m.group(1)).strip()
    if not title:
        return None
    mi = re.search(r'<img[^>]*src="([^"]+)"', html)
    img = mi.group(1) if mi else ''
    mc = re.findall(r'القسم:\s*([^<]+)</span>', html)
    cat_ar = re.sub(r'\s+', ' ', mc[-1]).strip() if mc else ''
    cat = 'other'
    for slug, v in gen_pages.CAT.items():
        if re.sub(r'\s+', ' ', v[0]).strip() == cat_ar:
            cat = slug
            break
    return {'title': title, 'img': img, 'cat': cat}


_STATE_MAP = None
_STATE_TRIED = False


def worker_states():
    """One call for the whole build instead of one per ASIN.

    2027-01-01 (main/Ahmed): the per-ASIN call read ~828 D1 rows each; ~1,900 ASINs burned
    1.65M rows in the build hour - 30% of the daily D1 read budget - and that alone stopped
    the channel. The bulk endpoint answers the same question in two queries, cached 300s.
    None means it could not be read, and then we do NOT claim the offer ended."""
    global _STATE_MAP, _STATE_TRIED
    if _STATE_TRIED:
        return _STATE_MAP
    _STATE_TRIED = True
    import urllib.request
    url = 'https://amazon-eg-price-tracker.mosaa31.workers.dev/api/published-all'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'takhfidaty-build/1.0'})
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.loads(r.read().decode('utf-8'))
        st = d.get('states') or {}
        _STATE_MAP = st if st else None
    except Exception:
        _STATE_MAP = None
    return _STATE_MAP


def worker_state(asin):
    """live / soft / hard from the worker. None when it cannot be read - and then we do NOT
    claim the offer ended, because a false "انتهى" is the thing that burns trust."""
    m = worker_states()
    if m is None:
        return None
    st = str(m.get(str(asin).upper()) or '')
    return st if st in ('live', 'soft', 'hard') else None


def write_ended_page(asin, e, alts, outdir):
    """Keep a published product page alive with a 'العرض خلص' state + live alternatives."""
    esc, bidi, clip = gen_pages.esc, gen_pages.bidi, gen_pages.clip
    title = gen_pages.ar_name(asin, e['title']).strip()
    cat = e.get('cat') or 'other'
    label = gen_pages.CAT.get(cat, gen_pages.CAT['other'])[0]
    img_src = e.get('img') or 'https://takhfidaty.com/assets/img/earbuds.jpg'
    url = f"https://takhfidaty.com/p/{asin}"
    cat_slug = cat if cat in gen_pages.LINK_CATS else None
    cat_url = ("https://takhfidaty.com/c/%s" % cat_slug) if cat_slug else None
    crumbs = [{"@type": "ListItem", "position": 1, "name": "الرئيسية",
               "item": "https://takhfidaty.com/"}]
    if cat_slug:
        crumbs.append({"@type": "ListItem", "position": 2, "name": label, "item": cat_url})
    crumbs.append({"@type": "ListItem", "position": len(crumbs) + 1, "name": title, "item": url})
    ld = {"@context": "https://schema.org", "@type": "ItemPage", "name": title, "url": url,
          "inLanguage": "ar-EG",
          "mainEntity": {"@type": "Product", "name": title, "sku": asin, "url": url,
                         "image": [img_src], "category": label}}
    ldb = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs}
    def clean_t(s):
        s = re.sub(r'[\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]', '', str(s or ''))
        return re.sub(r'\s+', ' ', s).strip()

    alt_html = ''.join(
        '<a class="card" href="/p/%s"><span class="card-t">%s</span>'
        '<span class="card-meta">شوف البديل</span></a>' % (a, esc(clip(clean_t(t), 78)))
        for a, t in alts)
    crumb_cat = ('<a href="%s">%s</a><span>›</span>' % (cat_url, esc(label))) if cat_url else ''
    allcat = ('<a href="%s">كل %s</a>' % (cat_url, esc(label))) if cat_url else ''
    html = f"""<!DOCTYPE html>

<html lang="ar-EG" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,follow">
<title>{esc(clip(title, 65 - len(' · العرض خلص | تخفيضاتي')))} · العرض خلص | تخفيضاتي</title>
<meta name="description" content="{esc(clip(title,110))} — العرض ده خلص ومبقاش متاح على أمازون. بدائل حية من نفس القسم تحت.">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(clip(title,90))} · العرض خلص">
<meta property="og:image" content="{esc(img_src)}">
<meta property="og:url" content="{url}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%230a0a0e'/%3E%3Ctext x='32' y='45' font-size='34' font-family='Arial' font-weight='bold' fill='white' text-anchor='middle'%3E%D9%AA%3C/text%3E%3C/svg%3E">
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/deals.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(ldb, ensure_ascii=False)}</script>
</head>
<body>
{gen_pages.HEADER}<main id="main">
<section class="section" style="padding-top:26px">
  <div class="wrap">
    <nav class="crumbs" aria-label="مسار التنقل">
      <a href="/">الرئيسية</a><span>›</span>{crumb_cat}<span aria-current="page">{esc(clip(title,60))}</span>
    </nav>
    <style>
      .ended-hero{{display:flex;gap:26px;align-items:flex-start;flex-wrap:wrap;direction:rtl}}
      .ended-copy{{flex:1 1 320px;min-width:260px;text-align:right}}
      .ended-media{{flex:0 0 auto;width:460px;max-width:100%}}
      .ended-media img{{width:100%;height:auto;border-radius:14px;display:block}}
      .ended-box{{border:1px solid #e6c34a;background:#2a2410;border-radius:12px;padding:14px 16px;margin:12px 0;text-align:right;direction:rtl}}
      .ended-box b{{display:block;margin-bottom:6px;font-size:17px}}
      .ended-box span{{display:block;line-height:1.75}}
      @media (max-width:760px){{.ended-hero{{gap:16px}}.ended-copy{{order:1}}.ended-media{{order:2;width:100%}}}}
    </style>
    <div class="ended-hero">
      <div class="ended-copy">
        <span class="chip">القسم: {esc(label)}</span>
        <h1>{esc(bidi(title))}</h1>
        <div class="ended-box">
          <b>العرض ده خلص</b>
          <span>المنتج مش متاح دلوقتي على أمازون، فشلنا اللينك المباشر. الصفحة باقية عشان اللينكات القديمة تفضل شغالة، وتحت فيه بدائل حية من نفس القسم.</span>
        </div>
        <ul class="deal-points">
          <li>الصفحة دي محفوظة كسجل — المنتج كان في قسم {esc(label)}.</li>
          <li>مفيش سعر معروض هنا؛ الأسعار بتتغير على أمازون ومبنحفظهاش.</li>
          <li>اختار بديل حي من نفس القسم تحت.</li>
        </ul>
        <div class="pdp-links">
          {allcat}
          <a href="/">كل العروض الحية</a>
        </div>
      </div>
      <div class="ended-media">
        <img src="{esc(img_src)}" alt="{esc(clean_t(title))}" width="460" height="460" loading="eager" decoding="async">
      </div>
    </div>
    <h2 style="margin-top:26px">بدائل حية من نفس القسم</h2>
    <div class="grid-cards">{alt_html}</div>
    <div class="pdp-meta">
      <span>القسم: {esc(label)}</span>
      <span>الحالة: العرض خلص</span>
      <span>ASIN: {asin}</span>
    </div>
  </div>
</section>
</main>
<style>
.grid-cards{{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px;margin:16px 0 6px}}
.grid-cards .card{{display:flex;flex-direction:column;gap:4px;padding:12px 14px;border:1px solid #e6e2d8;border-radius:12px;background:#fff;text-decoration:none;color:inherit}}
.grid-cards .card-t{{font-size:14px;font-weight:700;line-height:1.7;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
.grid-cards .card-meta{{font-size:12px;opacity:.6}}
[style*="gap:8px 14px"] a + a::before{{content:"·";margin:0 7px;opacity:.45}}
</style>
{gen_pages.FOOTER}"""
    with open(os.path.join(outdir, 'p', asin + '.html'), 'w', encoding='utf-8') as f:
        f.write(html)
    return True


def page_files():
    d = os.path.join(SITE, 'p')
    if not os.path.isdir(d):
        return set()
    return {f[:-5] for f in os.listdir(d) if f.endswith('.html')}




HASHES = os.path.join(os.path.dirname(HERE), 'data', 'page-hashes.json')




def page_hashes():
    """sha1 of every /p/ page, with the asset ?v= stamp normalised out."""
    out = {}
    d = os.path.join(SITE, 'p')
    if not os.path.isdir(d):
        return out
    for f in sorted(os.listdir(d)):
        if not f.endswith('.html'):
            continue
        h = open(os.path.join(d, f), encoding='utf-8').read()
        out[f[:-5]] = hashlib.sha1(ASSET_RE.sub(lambda m: m.group(1), h).encode('utf-8')).hexdigest()
    return out




def sitemap_state():
    """(previous page hashes, previous lastmod per URL)."""
    try:
        hashes = json.load(open(HASHES, encoding='utf-8'))
    except Exception:  # noqa: BLE001 - first run, or a bad file: start clean
        hashes = {}
    lastmods = {}
    path = os.path.join(SITE, 'sitemap.xml')
    if os.path.isfile(path):
        xml = open(path, encoding='utf-8').read()
        for loc, lm in re.findall(r'<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>', xml):
            lastmods[loc] = lm
    return hashes, lastmods




def save_hashes(hashes):
    os.makedirs(os.path.dirname(HASHES), exist_ok=True)
    json.dump(hashes, open(HASHES, 'w', encoding='utf-8'), ensure_ascii=False, sort_keys=True)




def rebuild_sitemap(pages, archive_ok=True, lastmod_for=None):
    path = os.path.join(SITE, 'sitemap.xml')
    old = open(path, encoding='utf-8').read()
    # سطر واحد لكل رابط: القايمة الموروثة بتيجي من خريطة الأمس، و/صفحة/ن
    # بيضيفها مولّد الترقيم تحت، فلو سابناها في keep بتتكتب مرتين.
    keep, _seen = [], set()
    for _u in re.findall(r'<url>(.*?)</url>', old, re.S):
        if '/p/' in _u or '/c/' in _u or '/archive' in _u:
            continue
        _loc = re.search(r'<loc>([^<]+)</loc>', _u)
        _key = _loc.group(1).strip() if _loc else _u.strip()
        if re.search(r'/page/[0-9]+$', _key) or _key in _seen:
            continue
        _seen.add(_key)
        keep.append(_u)
    if archive_ok:
        names = ['archive'] + sorted(f[:-5] for f in os.listdir(SITE)
            if re.fullmatch(r'archive-[0-9]{4}-w[0-9]{2}(?:-page-[0-9]+)?\.html', f))
        for name in names:
            keep.append('<loc>https://takhfidaty.com/%s</loc><lastmod>%s</lastmod>'
                        '<changefreq>daily</changefreq><priority>0.5</priority>' % (name, TODAY))
    body = ''.join('<url>%s</url>\n' % u for u in keep)
    catdir = os.path.join(SITE, 'c')
    cats = sorted(f[:-5] for f in os.listdir(catdir) if f.endswith('.html')) if os.path.isdir(catdir) else []
    body += ''.join(
        '<url><loc>https://takhfidaty.com/c/%s</loc><lastmod>%s</lastmod>'
        '<changefreq>daily</changefreq><priority>0.8</priority></url>\n' % (c, TODAY)
        for c in cats
    )
    body += ''.join(
        '<url><loc>https://takhfidaty.com/p/%s</loc><lastmod>%s</lastmod>'
        '<changefreq>daily</changefreq><priority>0.6</priority></url>\n'
        % (a, (lastmod_for(a) if lastmod_for else TODAY))
        for a in sorted(pages)
    )
    # 2027-01-02 (main): /page/N are noindex,follow duplicates of the homepage listing, so
    # they are no longer announced in any sitemap. Announcing a noindex URL is a contradiction
    # Google reports back as an error, and it spends crawl budget on pages we do not want indexed.

    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + body + '</urlset>\n')
    open(path, 'w', encoding='utf-8').write(xml)
    return len(keep) + len(cats) + len(pages)




ASSET_RE = re.compile(r'(/assets/[A-Za-z0-9._/-]+\.(?:css|js))(?:\?v=[0-9A-Za-z]+)?')


# 2026-12-30 (main): صفحات «العرض خلص» بتتراكم للأبد (653 في 30/12). بعد ENDED_TTL_DAYS
# بتتحول 301 لقسمها وتتشال من الموقع ومن الخرائط.
ENDED_TTL_DAYS = 30
ENDED_AT = os.path.join(os.path.dirname(HERE), 'data', 'ended-at.json')


def load_ended_at():
    try:
        with open(ENDED_AT, encoding='utf-8') as fh:
            d = json.load(fh)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def save_ended_at(d):
    try:
        with open(ENDED_AT, 'w', encoding='utf-8') as fh:
            json.dump(d, fh, ensure_ascii=False, indent=1, sort_keys=True)
    except OSError:
        pass


def add_asin_redirect(site, asin, cat):
    """سطر 301 واحد لكل منتج خلص — published_union بيقراه كمان."""
    path = os.path.join(site, '_redirects')
    cur = ''
    if os.path.exists(path):
        with open(path, encoding='utf-8') as fh:
            cur = fh.read()
    if ('/p/%s ' % asin) in cur or ('/p/%s\t' % asin) in cur:
        return False
    with open(path, 'a', encoding='utf-8') as fh:
        fh.write('\n/p/%s  /c/%s  301\n' % (asin, cat or 'other'))
    return True




def stamp_assets(site):
    """Version CSS/JS by bytes, including multiple releases in a day."""
    changed = 0
    versions = {}

    def version(m):
        uri = m.group(1)
        if uri not in versions:
            p = os.path.join(site, uri.lstrip('/'))
            if os.path.isfile(p):
                with open(p, 'rb') as fh:
                    versions[uri] = hashlib.sha256(fh.read()).hexdigest()[:12]
            else:
                versions[uri] = ''
        return uri + '?v=' + versions[uri] if versions[uri] else m.group(0)
    for root, _dirs, files in os.walk(site):
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(root, f)
            h = open(p, encoding='utf-8').read()
            new = ASSET_RE.sub(version, h)
            if new != h:
                open(p, 'w', encoding='utf-8').write(new)
                changed += 1
    return changed




def titles_for(pages):
    """Read each page's <title> for the anchor text of the link block."""
    out = []
    for a in sorted(pages):
        h = open(os.path.join(SITE, 'p', a + '.html'), encoding='utf-8').read()
        m = re.search(r'<title>([^<]*)</title>', h)
        t = (m.group(1).split(' — ')[0] if m else a).strip()
        if len(t) > 62:
            t = t[:59].rstrip() + '…'
        out.append((a, t))
    return out




PER_PAGE = 60


def _pager(n, total):
    items = []
    for k in range(1, total + 1):
        href = "/" if k == 1 else "/page/%d" % k
        if k == n:
            items.append('<span aria-current="page" style="font-weight:800">%d</span>' % k)
        else:
            items.append('<a href="%s">%d</a>' % (href, k))
    return ('<nav class="pager" style="display:flex;flex-wrap:wrap;gap:10px;'
            'justify-content:center;margin:18px 0;font-size:14px">' + " ".join(items) + "</nav>")


def _products_section(rows, chunk, n, total):
    import html as _html
    links = "\n".join('        <a href="/p/%s">%s</a>' % (a, _html.escape(t)) for a, t in chunk)
    return ('<section class="section" id="all-products" style="padding-top:10px">\n'
            '  <div class="wrap">\n'
            '    <h2 style="font-weight:800;font-size:17px;margin:0 0 6px">كل المنتجات (%d)</h2>\n'
            '    <p style="margin:0 0 10px;font-size:13px;line-height:1.7">صفحة %d من %d · %d منتج في الصفحة.</p>\n'
            '%s\n'
            '    <div style="display:flex;flex-wrap:wrap;gap:9px 16px;margin-top:14px;font-size:13.5px;line-height:1.6">\n'
            '%s\n'
            '    </div>\n'
            '%s\n'
            '  </div>\n'
            '</section>') % (len(rows), n, total, len(chunk), _pager(n, total), links, _pager(n, total))


def paginate_products(rows):
    """Homepage carries 60 products; the rest get real /page/N URLs."""
    rows = list(rows)
    chunks = [rows[i:i + PER_PAGE] for i in range(0, len(rows), PER_PAGE)] or [[]]
    total = len(chunks)
    block = re.compile(r"<!--ALLPRODUCTS:START-->.*?<!--ALLPRODUCTS:END-->", re.S)

    def fill(html, n):
        sec = "<!--ALLPRODUCTS:START-->\n" + _products_section(rows, chunks[n - 1], n, total) + "\n<!--ALLPRODUCTS:END-->"
        return block.sub(lambda m: sec, html)

    changed = 0
    base = None
    for name in ("index.html", "deals.html"):
        p = os.path.join(SITE, name)
        if not os.path.isfile(p):
            continue
        h = open(p, encoding="utf-8").read()
        if "<!--ALLPRODUCTS:START-->" not in h:
            continue
        if base is None:
            base = h
        new_h = fill(h, 1)
        if total > 1 and 'rel="next"' not in new_h:
            new_h = new_h.replace("</head>", '<link rel="next" href="/page/2">\n</head>', 1)
        if new_h != h:
            open(p, "w", encoding="utf-8").write(new_h)
            changed += 1

    if base is None:
        return changed

    for n in range(2, total + 1):
        h = fill(base, n)
        # 2027-01-02 (main): /page/N are the same products the homepage already lists,
        # only re-chunked. They were indexable and in the sitemap, which asks Google to
        # crawl duplicate listings instead of products. noindex,follow keeps the links
        # crawlable while removing the duplicate pages from the index.
        h = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex,follow">', h, count=1)
        h = re.sub(r"<title>[^<]*</title>", "<title>كل المنتجات — صفحة %d | تخفيضاتي</title>" % n, h, count=1)
        h = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + "https://takhfidaty.com/page/%d" % n + m.group(2), h, count=1)
        page_url = "https://takhfidaty.com/page/%d" % n
        h = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + page_url + m.group(2), h, count=1)
        h = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + "كل المنتجات — صفحة %d" % n + m.group(2), h, count=1)
        h = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + "صفحة %d من عروض امازون مصر اللي اخترناها، محدّثة أول بأول. من غير أسعار محفوظة — السعر والحالة على أمازون." % n + m.group(2), h, count=1)
        # الرئيسية جاية بـrel=next لصفحة 2؛ لازم تتشال قبل ما نحط prev/next الصح للصفحة دي
        h = h.replace('<link rel="next" href="/page/2">\n', '', 1)
        if n < total:
            nav = '<link rel="prev" href="%s"><link rel="next" href="/page/%d">\n' % ("/" if n == 2 else "/page/%d" % (n - 1), n + 1)
        else:
            nav = '<link rel="prev" href="%s">\n' % ("/" if n == 2 else "/page/%d" % (n - 1))
        h = h.replace("</head>", nav + "</head>", 1)
        folder = os.path.join(SITE, "page", str(n))
        os.makedirs(folder, exist_ok=True)
        open(os.path.join(folder, "index.html"), "w", encoding="utf-8").write(h)
        open(os.path.join(SITE, "page", "%d.html" % n), "w", encoding="utf-8").write(h)
        changed += 1

    # لو عدد صفحات الترقيم قلّ، الصفحات الزيادة بتفضل بنسخة قديمة (وصف الرئيسية وog:url غلط)
    # وبتفضل في الخريطة كمان. فبنشيلها هنا، والخريطة بتتبني من الملفات اللي على الديسك.
    page_dir = os.path.join(SITE, "page")
    if os.path.isdir(page_dir):
        for name in sorted(os.listdir(page_dir)):
            m = re.match(r"^(\d+)(\.html)?$", name)
            if not m or int(m.group(1)) <= total:
                continue
            path = os.path.join(page_dir, name)
            if os.path.isdir(path):
                shutil.rmtree(path)
            else:
                os.remove(path)
            changed += 1
    return changed


def rebuild_link_block(rows):
    import html as _html
    links = '\n'.join('        <a href="/p/%s">%s</a>' % (a, _html.escape(t)) for a, t in rows)
    section = ('<section class="section" id="all-products" style="padding-top:10px">\n'
               '  <div class="wrap">\n'
               '    <details>\n'
               '      <summary style="cursor:pointer;font-weight:800;font-size:15px">كل المنتجات (%d)</summary>\n'
               '      <p style="margin:10px 0 0;font-size:13px;line-height:1.7">مرتّبين بالاسم، وكل واحد ليه صفحة على الموقع. '
               'الأحدث أول بأول في <a href="/">الصفحة الرئيسية</a>، وكل اللي اخترناه مقسّم بالأسابيع في '
               '<a href="/archive">أرشيف العروض</a>.</p>\n'
               '      <div style="display:flex;flex-wrap:wrap;gap:9px 16px;margin-top:16px;font-size:13.5px;line-height:1.6">\n'
               '%s\n'
               '      </div>\n'
               '    </details>\n'
               '  </div>\n'
               '</section>') % (len(rows), links)
    changed = 0
    for name in ('index.html', 'deals.html'):
        path = os.path.join(SITE, name)
        if not os.path.isfile(path):
            continue
        h = open(path, encoding='utf-8').read()
        if '<!--ALLPRODUCTS:START-->' not in h:
            continue
        new_h = re.sub(r'<!--ALLPRODUCTS:START-->.*?<!--ALLPRODUCTS:END-->',
                       lambda m: '<!--ALLPRODUCTS:START-->\n' + section + '\n<!--ALLPRODUCTS:END-->',
                       h, flags=re.S)
        if new_h != h:
            open(path, 'w', encoding='utf-8').write(new_h)
            changed += 1
    return changed




CLEAN_LINKS = {
    '/index.html': '/',
    # 2027-01-02 (main): /deals بقى صفحة حقيقية (عروض نزلت النهاردة) — مينفعش يتلغي لـ/.
    '/deals.html': '/deals',
    '/articles.html': '/articles',
    '/about.html': '/about',
    '/contact.html': '/contact',
    '/disclosure.html': '/disclosure',
    '/privacy.html': '/privacy',
    '/archive.html': '/archive',
}






def prune_dead_cards(site, pages):
    """Remove any product card / ItemList entry whose product is no longer in the live feed.


    The article blocks and their schema are generated from an older feed, so a deal
    that ended leaves a link to a deleted page. Internal links must never 404.
    A card is matched by any product-link shape it can carry (/p/, /go/ or a direct
    amazon.eg/dp link), and a dead link left in the prose loses its anchor so the
    sentence stays readable. The ItemList is parsed and re-serialised, never
    string-sliced, so the JSON stays valid.
    """
    import json as _json
    changed = 0
    art = os.path.join(site, 'articles')
    if not os.path.isdir(art):
        return 0


    ASIN_HREF = r'(?:/p/|/go/|amazon\.eg/dp/)([A-Z0-9]{10})'


    def keep_block(m):
        blk = m.group(0)
        hit = re.search(ASIN_HREF, blk)
        if hit and hit.group(1) not in pages:
            return ''
        return blk


    def filter_ld(script):
        """Drop the ItemList entries whose product page is dead, and renumber the rest."""
        try:
            ld = _json.loads(script)
        except Exception:
            return script
        els = ld.get('itemListElement')
        if not isinstance(els, list):
            return script
        kept = []
        for e in els:
            a = re.search(r'/p/([A-Z0-9]{10})', (e.get('url') or ''))
            if a and a.group(1) not in pages:
                continue
            kept.append(e)
        if len(kept) == len(els):
            return script
        for n, e in enumerate(kept):
            e['position'] = n + 1
        ld['itemListElement'] = kept
        return _json.dumps(ld, ensure_ascii=False, separators=(',', ':'))


    def rebuild_list(new):
        """Rebuild the ItemList from the cards that survived, so the schema always matches the page."""
        pairs = []
        for m in re.finditer(r'<article class="deal"[^>]*>.*?</article>', new, flags=re.S):
            blk = m.group(0)
            h3 = re.search(r'<h[23] class="deal-title[^"]*">(.*?)</h[23]>', blk, flags=re.S)
            ln = re.search(ASIN_HREF, blk)
            if h3 and ln:
                pairs.append((ln.group(1), h3.group(1).strip()))
        if pairs:
            ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'itemListElement': [
                {'@type': 'ListItem', 'position': i + 1,
                 'url': 'https://takhfidaty.com/p/%s' % a, 'name': t}
                for i, (a, t) in enumerate(pairs)]}
            script = ('<script type="application/ld+json">%s</script>'
                      % _json.dumps(ld, ensure_ascii=False, separators=(',', ':')))
            return re.sub(r'(<!--ARTLIST:START-->)<script type="application/ld\+json">.*?</script>(<!--ARTLIST:END-->)',
                          lambda m: m.group(1) + script + m.group(2), new, flags=re.S)
        # no cards left: the schema must still not advertise a dead product page
        return re.sub(r'(<!--ARTLIST:START-->)<script type="application/ld\+json">(.*?)</script>(<!--ARTLIST:END-->)',
                      lambda m: (m.group(1) + '<script type="application/ld+json">' + filter_ld(m.group(2))
                                 + '</script>' + m.group(3)),
                      new, flags=re.S)


    for f in sorted(os.listdir(art)):
        if not f.endswith('.html'):
            continue
        path = os.path.join(art, f)
        h = open(path, encoding='utf-8').read()
        new = re.sub(r'<article class="deal"[^>]*>.*?</article>\s*', keep_block, h, flags=re.S)
        new = re.sub(r'<a href="/p/([A-Z0-9]{10})"[^>]*>(.*?)</a>',
                     lambda m: m.group(2) if m.group(1) not in pages else m.group(0),
                     new, flags=re.S)
        new = rebuild_list(new)
        if new != h:
            open(path, 'w', encoding='utf-8').write(new)
            changed += 1


    # صفحات الأرشيف كانت بتفضل مربوطة بعروض خلصت: ٦١٢ لينك ميت على ٦٩ صفحة.
    # بنفكّ اللينك ونسيب اسم المنتج كنص (الأرشيف يفضل مقروء)، وبنشيله من الـItemList.
    def archive_ld(script):
        try:
            ld = _json.loads(script)
        except Exception:
            return script
        els = ld.get('itemListElement')
        if not isinstance(els, list):
            return script
        kept = []
        for e in els:
            a = re.search(r'/p/([A-Z0-9]{10})', (e.get('url') or ''))
            if a and a.group(1) not in pages:
                continue
            kept.append(e)
        if len(kept) == len(els):
            return script
        for n, e in enumerate(kept):
            e['position'] = n + 1
        ld['itemListElement'] = kept
        if 'numberOfItems' in ld:
            ld['numberOfItems'] = len(kept)
        return _json.dumps(ld, ensure_ascii=False, separators=(',', ':'))


    for f in sorted(os.listdir(site)):
        if not re.fullmatch(r'archive(?:-[0-9]{4}-w[0-9]{2}(?:-page-[0-9]+)?)?\.html', f):
            continue
        path = os.path.join(site, f)
        try:
            h = open(path, encoding='utf-8').read()
        except OSError:
            continue
        new = re.sub(r'<a href="/p/([A-Z0-9]{10})"[^>]*>(.*?)</a>',
                     lambda m: m.group(2) if m.group(1) not in pages else m.group(0),
                     h, flags=re.S)
        new = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)',
                     lambda m: m.group(1) + archive_ld(m.group(2)) + m.group(3),
                     new, flags=re.S)
        if new != h:
            open(path, 'w', encoding='utf-8').write(new)
            changed += 1
    return changed




def clean_links(site):
    """Internal links straight to the clean URL: every .html link costs a 308 hop."""
    changed = 0
    for root, _dirs, files in os.walk(site):
        for f in files:
            if not f.endswith('.html'):
                continue
            path = os.path.join(root, f)
            h = open(path, encoding='utf-8').read()
            new = h
            for a, b in CLEAN_LINKS.items():
                new = new.replace('href="%s"' % a, 'href="%s"' % b)
            if new != h:
                open(path, 'w', encoding='utf-8').write(new)
                changed += 1
    return changed




def rebuild_known(pages):
    path = os.path.join(SITE, 'assets', 'deals.js')
    s = open(path, encoding='utf-8').read()
    block = ('  /*KNOWN:START*/\n'
             '  var KNOWN = {};\n'
             "  ('" + ','.join(sorted(pages)) + "').split(',').forEach(function (a) { KNOWN[a] = 1; });\n"
             '  /*KNOWN:END*/')
    new = re.sub(r'  /\*KNOWN:START\*/.*?/\*KNOWN:END\*/', lambda m: block, s, flags=re.S)
    if new == s:
        return False
    open(path, 'w', encoding='utf-8').write(new)
    return True





# ── 2026-12-31: لغة «الرصد/التتبع» ممنوعة على أي صفحة عامة (بند في اتفاقية أمازون أسوشيتس).
# المسح بيحصل هنا في آخر البيلد، عشان أي صفحة بتتولد النهاردة أو بعدين تطلع نضيفة،
# ومفيش تعديل يدوي على صفحات مبنية يتعارض مع كوميتات البيلد.
TRACKING_WORDING = [
    ('بنرصد عروض أمازون مصر أول بأول', 'بنختار عروض أمازون مصر'),
    ('بنرصد عروض امازون مصر', 'بنختار عروض امازون مصر'),
    ('بنرصد عروض أمازون مصر', 'بنختار عروض أمازون مصر'),
    ('كل عروض امازون مصر اللي رصدناها', 'كل عروض امازون مصر اللي اخترناها'),
    ('رصد مباشر من بوت تخفيضاتي', 'اختيار مباشر من بوت تخفيضاتي'),
    ('أول ما البوت يرصد عرض جديد', 'أول ما البوت يختار عرض جديد'),
    ('تخفيضاتي بترصد عروض امازون مصر', 'تخفيضاتي بتختار عروض امازون مصر'),
    ('بيرصد نفس الصفحات', 'بيقرا نفس الصفحات'),
    ('بيرصدها كل 5 دقايق', 'بيقراها كل 5 دقايق'),
    ('آخر رصد', 'آخر تحديث'),
    ('رصدناه', 'اخترناه'),
    ('رصدناها', 'اخترناها'),
    ('المرصود', 'المعتاد'),
    ('المرصودة', 'المختارة'),
    ('بنرصد', 'بنختار'),
    ('بيرصد', 'بيختار'),
    ('بترصد', 'بتختار'),
    ('يرصد', 'يختار'),
    ('رصد', 'اختيار'),
    ('بناختيار', 'بنختار'),
    ('بياختيار', 'بيختار'),
    ('تاختيار', 'تختار'),
]


def scrub_tracking_wording(site):
    """مسح نهائي على الملفات المولّدة: صفر «رصد» في أي صفحة عامة."""
    changed = 0
    hits = 0
    for root, _dirs, files in os.walk(site):
        for name in files:
            if not name.endswith(('.html', '.txt', '.xml')):
                continue
            path = os.path.join(root, name)
            try:
                text = open(path, encoding='utf-8').read()
            except (OSError, UnicodeDecodeError):
                continue
            before = text
            for old, new in TRACKING_WORDING:
                if old in text:
                    hits += text.count(old)
                    text = text.replace(old, new)
            if text != before:
                open(path, 'w', encoding='utf-8').write(text)
                changed += 1
    log('tracking wording scrubbed on %d files (%d replacements)' % (changed, hits))
    return changed


def main():
    global TODAY
    TODAY = time.strftime('%Y-%m-%d', time.gmtime())


    if not os.path.isfile(os.path.join(SITE, 'deals.html')):
        raise SystemExit('ABORT: %s does not look like the site root' % SITE)


    feed = fetch_feed()
    deals = [d for d in (feed.get('deals') or []) if isinstance(d, dict)]
    if len(deals) < MIN_DEALS:
        raise SystemExit('ABORT: feed returned only %d deals, refusing to touch the site' % len(deals))


    all_deals = list(deals)                      # كل اللي في الفيد — بيتولّد له صفحة
    deals, dropped = quality.split(deals)        # قاعدة العرض للكروت/الرئيسية بس
    broken_img = quality.check_images(all_deals, os.path.join(os.path.dirname(HERE), 'data', 'images.json'))
    if broken_img:
        deals = [d for d in deals if (d.get('asin') or '').strip().upper() not in broken_img]
        log('dropped %d products with a dead image' % len(broken_img))
    if dropped:
        log('skipped %d products with no real title / no category / no image' % len(dropped))
    deals, dup_dropped = dedupe.unique(deals, os.path.join(os.path.dirname(HERE), 'data', 'prices.json'))
    if dup_dropped:
        log('cards: collapsed %d duplicate listing(s) - same product under another ASIN' % dup_dropped)
    page_deals = [d for d in quality.pageable(all_deals)
                  if (d.get('asin') or '').strip().upper() not in broken_img]
    log('pages: %d product (منهم %d مش ظاهرين في الكروت)' % (len(page_deals), len(page_deals) - len(deals)))


    live = live_asins(deals)
    before = page_files()
    log('feed: %d deals, %d unique ASINs; pages before: %d' % (len(deals), len(live), len(before)))


    cats_avail = categories.available(deals)
    strip_changed = categories.inject_footer_strip(SITE, cats_avail)
    gen_pages.init(os.path.join(SITE, 'deals.html'))
    specs_map = fetch_specs()
    _local = load_local_specs()
    _added = 0
    for _a, _v in _local.items():
        _k = str(_a).strip().upper()
        if _k and _k not in specs_map:
            specs_map[_k] = _v
            _added += 1
    log('generated specs available for %d products (%d من data/specs.json)' % (len(specs_map), _added))
    written = set(gen_pages.render_all(page_deals, SITE, specs_map))


    stale = before - written
    # «العرض خلص»: أي صفحة منتج كانت حية ومخرجتش من الفيد في البيلد ده مبتتشالش — بتتحول
    # لصفحة حية (200) بحالة «العرض خلص» + 6 بدائل حية من نفس القسم. البيانات بتتقرأ من
    # ملف الصفحة نفسه، فمفيش حالة مخزّنة ومفيش صفحات بتضيع.
    bycat = {}
    for d in page_deals:
        a = str(d.get('asin') or '').strip().upper()
        if a:
            bycat.setdefault(gen_pages.effective_cat(d), []).append((a, (d.get('title') or '').strip()))
    ended = 0
    removed = 0
    soft_kept = 0
    expired = 0
    redirected = 0
    ended_at = load_ended_at()
    for a in sorted(stale):
        path = os.path.join(SITE, 'p', a + '.html')
        e = existing_product(path)
        if not e:
            try:
                os.remove(path)
            except OSError:
                pass
            removed += 1
            continue
        pool = [x for x in bycat.get(e['cat'], []) if x[0] != a][:6]
        if len(pool) < 6:
            seen = {x[0] for x in pool}
            for d in page_deals:
                b = str(d.get('asin') or '').strip().upper()
                if b and b != a and b not in seen:
                    pool.append((b, (d.get('title') or '').strip()))
                    seen.add(b)
                if len(pool) >= 6:
                    break
        # 2026-12-30 (main): a product that only left the feed is HIDDEN, not finished. Only a
        # product Amazon itself says is gone gets the "العرض خلص" page; a hidden one keeps its
        # normal page and can come back with a real discount.
        # only a HARD end earns the "العرض خلص" page. soft AND unknown both keep the page:
        # an unreadable state must never become a claim that the offer finished.
        # ٣١/١٢ (أحمد ٢٥/١٢): العرض اللي خلص ميتعرضش. منتج خرج من الفيد عرضه مش
        # شغال، فصفحته بتتحول لصفحة «العرض خلص» + noindex + بره السايت ماب، وبتفضل
        # شغالة 200 لأي لينك قديم. الحالة الوحيدة اللي بتفضل زي ما هي هي إن الوركر
        # مقروش (None): ساعتها منقولش إن العرض خلص لأن ده ممكن يكون كدب.
        st = worker_state(a)
        if st not in ('soft', 'hard'):
            soft_kept += 1
            continue
        first_ended = ended_at.setdefault(a, TODAY)
        try:
            age = (datetime.date.fromisoformat(TODAY) - datetime.date.fromisoformat(first_ended)).days
        except ValueError:
            age = 0
        if age >= ENDED_TTL_DAYS:
            try:
                os.remove(path)
            except OSError:
                pass
            if add_asin_redirect(SITE, a, e.get('cat')):
                redirected += 1
            expired += 1
            ended_at.pop(a, None)
            continue
        write_ended_page(a, e, pool, SITE)
        ended += 1
    log('stale pages: %d kept alive as "العرض خلص", %d left alone (soft-hidden), %d removed (unparseable)'
        % (ended, soft_kept, removed))
    for a in list(ended_at):
        if a in written:
            ended_at.pop(a, None)
    save_ended_at(ended_at)
    log('ended pages: %d expired after %dd -> 301 (%d new rule), %d still tracked'
        % (expired, ENDED_TTL_DAYS, redirected, len(ended_at)))
    # صفحات منتجات اتنشرت قبل الإصلاح وبقت 404: بتتعاد من سجل النشر data/ended-seed.json
    seed_path = os.path.join(os.path.dirname(HERE), 'data', 'ended-seed.json')
    seeded = 0
    try:
        with open(seed_path, encoding='utf-8') as _f:
            seed = json.load(_f)
        if not isinstance(seed, dict):
            seed = {}
    except Exception:
        seed = {}
    for _a, _e in sorted(seed.items()):
        a = str(_a).strip().upper()
        if not a or a in written or not (_e or {}).get('title'):
            continue
        if os.path.exists(os.path.join(SITE, 'p', a + '.html')):
            continue
        ee = {'title': _e.get('title') or '', 'img': _e.get('img') or '', 'cat': _e.get('cat') or 'other'}
        pool = [x for x in bycat.get(ee['cat'], []) if x[0] != a][:6]
        if len(pool) < 6:
            seen = {x[0] for x in pool}
            for d in page_deals:
                b = str(d.get('asin') or '').strip().upper()
                if b and b != a and b not in seen:
                    pool.append((b, (d.get('title') or '').strip()))
                    seen.add(b)
                if len(pool) >= 6:
                    break
        write_ended_page(a, ee, pool, SITE)
        seeded += 1
    log('seeded ended pages from data/ended-seed.json: %d' % seeded)
    pages = page_files()
    # نسخة ثابتة من الفيد للزوار: الصفحات بتقراها من حافة Cloudflare بدل استعلام D1 لكل فتحة.
    # لو الكتابة فشلت البيلد بيلغي نفسه (SystemExit) — مش بننشر نسخة ناقصة.
    snap_dir = os.path.join(SITE, 'data')
    os.makedirs(snap_dir, exist_ok=True)
    snap_path = os.path.join(snap_dir, 'deals.json')
    payload = dict(feed)
    payload['deals'] = deals
    payload['count'] = len(deals)
    tmp_path = snap_path + '.tmp'
    try:
        with open(tmp_path, 'w', encoding='utf-8') as f:
            json.dump(payload, f, ensure_ascii=False)
        os.replace(tmp_path, snap_path)
    except Exception as e:
        raise SystemExit('ABORT: could not write the static feed snapshot: %s' % e)
    if not os.path.exists(snap_path) or os.path.getsize(snap_path) < 1000:
        raise SystemExit('ABORT: static feed snapshot missing or too small')
    log('static feed snapshot: %d deals, %d bytes' % (len(deals), os.path.getsize(snap_path)))

    # /best: بلوك «مختارات» مكتوب في الـHTML بيتجدد مع كل بيلد — الصفحة مش جافاسكريبت بس
    best_path = os.path.join(SITE, 'best.html')
    with open(best_path, encoding='utf-8') as _bf:
        best_html = _bf.read()
    if '<!-- PICKS:START -->' in best_html and '<!-- PICKS:END -->' in best_html:
        picks = []
        for d in page_deals:
            a = str(d.get('asin') or '').strip().upper()
            if not a or not (d.get('title') or '').strip():
                continue
            picks.append((a, (d.get('title') or '').strip(), d.get('img') or '',
                          gen_pages.effective_cat(d)))
            if len(picks) >= 18:
                break
        cards = []
        for a, t, img, cat in picks:
            label = gen_pages.CAT.get(cat, gen_pages.CAT['other'])[0]
            if img:
                media = ('<img crossorigin="anonymous" src="%s" alt="" width="56" height="56"'
                         ' loading="lazy" style="width:56px;height:56px;object-fit:contain;'
                         'border-radius:10px;background:#faf7f0;flex:0 0 56px">' % gen_pages.esc(img))
            else:
                media = ('<span aria-hidden="true" style="width:56px;height:56px;border-radius:10px;'
                         'background:#f3efe6;flex:0 0 56px;display:block"></span>')
            cards.append(
                '    <a class="pick-card" href="/p/%s" style="display:flex;align-items:center;gap:12px;'
                'border:1px solid #e8e0d1;border-radius:14px;padding:10px 12px;text-decoration:none;'
                'color:inherit;background:#fff">%s<span style="display:flex;flex-direction:column;'
                'gap:2px;min-width:0"><b style="font-size:15px;font-weight:700">%s</b>'
                '<span style="font-size:13px;opacity:.65">%s</span></span></a>'
                % (a, media, gen_pages.esc(t[:70]), gen_pages.esc(label)))
        new_block = ('<!-- PICKS:START -->\n  <section class="best-head" style="margin-top:34px">\n'
                     '    <h2>مختارات من الأقسام</h2>\n'
                     '    <p>منتجات من الأقسام اللي بنغطيها — كل صفحة فيها المواصفات اللي تفرق'
                     ' قبل ما تشتري.</p>\n  </section>\n'
                     '  <div class="picks-grid" style="display:grid;grid-template-columns:'
                     'repeat(auto-fill,minmax(260px,1fr));gap:12px;margin-top:14px">\n'
                     + '\n'.join(cards) + '\n  </div>\n  <!-- PICKS:END -->')
        new_best = re.sub(r'<!-- PICKS:START -->.*?<!-- PICKS:END -->',
                          lambda m: new_block, best_html, flags=re.S)
        if new_best != best_html:
            with open(best_path, 'w', encoding='utf-8') as _bf:
                _bf.write(new_best)
        log('best.html picks refreshed: %d products' % len(picks))
    else:
        log('best.html picks markers missing - skipped')


    cat_pages = categories.build(SITE, deals, gen_pages.HEADER, gen_pages.FOOTER)
    # 2026-12-31 (main): بلوك «عرض اليوم» كان مكتوب بإيد في index.html ومفيش حاجة بتحدّثه،
    # فبقى يعرض منتج مبيعاته خلصت. بقى بيتولّد هنا من أعلى عرض متحقق، ولو مفيش عرض صالح بيتشال.
    dod_state, dod_asin = deal_of_day.inject(SITE)
    log('deal-of-day: %s %s' % (dod_state, dod_asin or '-'))
    # 2026-12-31 (main): /best كان بيقول «الاختيارات بتتغير لوحدها» ومفيش حاجة بتعيد توليده —
    # `best_picks` مكانش بيتنادى من أي سكربت ولا وركفلو. فالقايمة وسطر «آخر تحديث» واقفين على
    # آخر مرة اتشغّل فيها بإيد. بقى جزء من البيلد.
    import best_picks
    best_picks.main()
    log('best.html layer refreshed')
    hist_path = os.path.join(os.path.dirname(HERE), 'data', 'archive.json')
    history = archive.load(hist_path)
    archive.merge(history, deals)
    archive.save(hist_path, history)
    arch_weeks, arch_total = archive.build(SITE, history, gen_pages.HEADER, gen_pages.FOOTER, pages)
    art_changed = articles.apply(SITE, deals, categories, cats_avail)
    added = len(written - before)
    try:
        import index_articles
        idx_changed = index_articles.apply(SITE)
    except Exception:
        idx_changed = False
    entity_changed = entity.apply(SITE)
    old_hashes, old_lastmods = sitemap_state()
    new_hashes = page_hashes()


    def _lastmod(asin):
        url = 'https://takhfidaty.com/p/%s' % asin
        if old_hashes.get(asin) and old_hashes.get(asin) == new_hashes.get(asin) and url in old_lastmods:
            return old_lastmods[url]
        return TODAY


    _titles = dict(titles_for(pages))
    _live = []
    _seen = set()
    for _d in deals:
        _a = (_d.get("asin") or "").strip().upper()
        if _a in _titles and _a not in _seen:
            _seen.add(_a)
            _live.append((_a, _titles[_a]))
    _feed_n = len(_live)
    # ٣١/١٢: «كل المنتجات» كانت بتتبني من الفيد الحي بس، فصفحات المنتجات الحية اللي
    # الفيد مش شايلها (٣٦٥ صفحة) مكانش ليها أي لينك داخلي. بتتضاف بعد عروض الفيد،
    # وبتستثنى منها صفحات «العرض خلص» والـnoindex لأنها مش بتتعرض.
    for _a in sorted(_titles):
        if _a in _seen:
            continue
        _p = os.path.join(SITE, 'p', _a + '.html')
        try:
            with open(_p, encoding='utf-8') as _fh:
                _body = _fh.read()
        except OSError:
            continue
        if 'ended-box' in _body or 'noindex' in _body[:20000]:
            continue
        _seen.add(_a)
        _live.append((_a, _titles[_a]))
    try:
        import all_products
        all_products.build(SITE)
    except Exception as _e:  # الخريطة مش بتوقف البيلد
        log('all-products page: %s' % _e)
    log('all-products: %d links (%d from the feed, %d live pages outside it)'
        % (len(_live), _feed_n, len(_live) - _feed_n))
    block_changed = paginate_products(_live)

    _ended_pages = {a for a in ended_at if os.path.exists(os.path.join(SITE, 'p', a + '.html'))}
    _sm_pages = pages - _ended_pages
    total_urls = rebuild_sitemap(_sm_pages, archive_ok=True, lastmod_for=_lastmod)
    save_hashes(new_hashes)
    feed_changed = rss.build(SITE, deals, pages)
    notify_changed = notify.inject(SITE)
    known_changed = rebuild_known(pages)
    dead_cards = prune_dead_cards(SITE, {a for a, _t in _live})
    clean_changed = clean_links(SITE)
    try:                                   # أسماء عربية لكل العروض، في حدود ميزانية البيلد
        from title_ar import warm as warm_names
        warm_names(deals)
    except Exception:
        pass
    prerendered = prerender.inject(SITE, deals, pages, feed.get('data_as_of'))
    stamped = stamp_assets(SITE)


    log('pages: %d (added %d, removed %d) - rewrote %d, skipped %d unchanged'
        % (len(pages), added, removed, gen_pages.WRITTEN, gen_pages.SKIPPED))
    log('sitemap: %d urls (%d static + %d /c/ + %d /p/)' % (total_urls, total_urls - len(_sm_pages) - len(cat_pages), len(cat_pages), len(_sm_pages)))
    log('category pages: %d; footer strip updated on %d files' % (len(cat_pages), strip_changed))
    log('articles updated: %d' % art_changed)
    log('articles index rebuilt: %s' % idx_changed)
    log('notify tags injected: %d pages' % notify_changed)
    log('structured data cleaned on %d pages' % entity_changed)
    log('feed.xml changed: %s' % feed_changed)
    log('archive: %d weeks, %d deals' % (arch_weeks, arch_total))

    log('deals.html link block changed: %s' % block_changed)
    log('deals.js KNOWN changed: %s' % known_changed)
    log('dead product cards pruned on %d article files' % dead_cards)
    log('clean-URL links fixed on %d files' % clean_changed)
    log('homepage prerender changed: %s' % prerendered)
    log('asset version stamped on %d files' % stamped)
    if (added == 0 and removed == 0 and not block_changed and not known_changed
            and not clean_changed and not prerendered and not stamped):
        log('nothing changed today')

    scrub_tracking_wording('site')


    # 2027-01-01 (main): قايمة «اتنشر مؤخرًا» للقناة — بتتكتب من صفحة القناة العامة
    # + page_used_history لو متاحة. الوركر بيقراها ويستبعد اللي فيها، فالتكرار عبر
    # حدود اليوم (الفيد بيتغير كل بناء) بيتقفل. لو فشلت، البناء بيكمل عادي.
    try:
        import seed_posted_recent
        seed_posted_recent.main()
    except Exception as e:
        log('seed_posted_recent failed: %s' % e)
    # 2027-01-01 (main): الرئيسية بترتب #١ و#٢ على «عروض امازون مصر» — لازم توصّل سلطة
    # للمقالات الموسّعة. نص بس، نفس الستايل الموجود.
    try:
        import home_article_links
        home_article_links.apply()
    except Exception as e:
        log('home_article_links failed: %s' % e)

    # 2027-01-01 (main/Ahmed): بند امتثال — ممنوع أي وعد بتنبيه سعري في أي صفحة.
    # + دفعتين توسيع للمقالات المعلوماتية. كلهم idempotent وبيتعادوا كل بناء،
    # فمحتواهم بيفضل موجود مهما اتولدت الصفحات من جديد.
    try:
        import compliance_scrub
        compliance_scrub.scrub()
    except Exception as e:
        log('compliance_scrub failed: %s' % e)
    try:
        import thin_batch1
        thin_batch1.apply_all()
    except Exception as e:
        log('thin_batch1 failed: %s' % e)
    try:
        import thin_batch2
        thin_batch2.apply_all()
    except Exception as e:
        log('thin_batch2 failed: %s' % e)
    try:
        import thin_batch3
        thin_batch3.apply_all()
    except Exception as e:
        log('thin_batch3 failed: %s' % e)
    # 2027-01-01 (main/Ahmed): آخر ٣٢ صفحة soft-hidden كانت شايلة القالب القديم بتاع
    # «لمين مناسب». الباسبورت ده بيستبدله بفقرة مولّدة. لازم يشتغل بعد توليد الصفحات.
    try:
        import legacy_suits_fix
        legacy_suits_fix.run()
    except Exception as e:
        log('legacy_suits_fix failed: %s' % e)


    # 2026-12-31 (main): الخطوات الاختيارية بتتعلن مرة واحدة في الآخر، عشان الوركفلو
    # يعرضها في الـsummary كخطوات optional معلَنة — مش تتكتشف بالصدفة من اللوج.
    if OPTIONAL_STEPS:
        log('OPTIONAL-SKIP-TOTAL %d: %s' % (len(OPTIONAL_STEPS), ' | '.join(OPTIONAL_STEPS)))
    else:
        log('OPTIONAL-SKIP-TOTAL 0')




if __name__ == '__main__':
    main()
