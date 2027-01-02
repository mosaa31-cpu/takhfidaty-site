#!/usr/bin/env python3
"""Split the sitemap into what Google should crawl first, and build the HTML sitemap.

Runs after scripts/sitemap_polish.py, which owns the honest lastmod values.

What it writes on every run:

  site/sitemap.xml           the strong pages: home, the fixed pages, /c/, /articles,
                             /q/, /seasons. No /p/ pages: 509 product pages of ~150
                             words each are near-duplicates of one another, and putting
                             them in front of Google spends crawl budget on pages it
                             will not index. They stay linked from the site and listed
                             in the products file, so nothing is hidden.
  (sitemap-products.xml stopped being written when TOP_PRODUCTS > 0)
  site/sitemap-questions.xml the question pages, cleaned the same way
  site/robots.txt            lists the three files above
  site/sitemap.html          one HTML page listing every category, article and
                             question page, so discovery does not depend on XML alone

Rules it enforces:

  * no <changefreq> and no <priority> - Google ignores both, and a file that says
    "everything changed today, everything is important" teaches it to ignore the
    file.
  * no archive-* or /c/<cat>-page-N pagination pages - thin listings that only
    spend crawl budget.
  * lastmod follows the page's own content. The site-wide chrome (header, footer,
    asset stamps, the "آخر رصد" clock, the related-products block) changes on every
    daily build, so hashing the whole file would date every page today, every day.
    This script hashes <title> + <main> instead and keeps the date in
    data/lastmod-state.json: a page's date only moves when its own content does.

Usage:
  python scripts/sitemap_split.py [site]
"""
import datetime
import hashlib
import html
import json
import os
import re
import subprocess
import sys
from zoneinfo import ZoneInfo

BASE = 'https://takhfidaty.com'
SITE = next((a for a in sys.argv[1:] if not a.startswith('-')), 'site')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SITEMAP = os.path.join(SITE, 'sitemap.xml')
PRODUCTS = os.path.join(SITE, 'sitemap-products.xml')
QUESTIONS = os.path.join(SITE, 'sitemap-questions.xml')
CORE = os.path.join(SITE, 'sitemap-core.xml')
HEADERS = os.path.join(SITE, '_headers')
ROBOTS = os.path.join(SITE, 'robots.txt')
HTMLMAP = os.path.join(SITE, 'sitemap.html')
STATE = os.path.join(ROOT, 'data', 'lastmod-state.json')
# قائمة المنتجات المثبَّتة في الخريطة: تفضل زي ما هي بين البنائين (صفر اهتزاز).
PINS = os.path.join(ROOT, 'data', 'sitemap-pinned.json')
# 2027-01-02 (main): حد أدنى ضد عطبة الفيد. الفيد لما بيرجع ناقص، البناء بيبني خريطة
# ناقصة، وجوجل ممكن يقرا النسخة دي. لو عدد صفحات المنتج الحية نزل تحت ٧٠٪ من آخر عدد
# سليم، بنستخدم snapshot آخر نسخة سليمة وبنطبع تحذير بدل ما ننشر النقص.
COUNT_STATE = os.path.join(ROOT, 'data', 'sitemap-count-state.json')
SNAP_PRODUCTS = os.path.join(ROOT, 'data', 'sitemap-products-snapshot.json')
FLOOR_RATIO = 0.7
TODAY = datetime.datetime.now(ZoneInfo('Africa/Cairo')).date().isoformat()

TOP_PRODUCTS = 150   # 0 = كل صفحات المنتج في الخريطة المقدَّمة (الوضع القديم)

# سقف القسم الواحد في قائمة المنتجات المقدَّمة (٦٠٪ من TOP_PRODUCTS)
TOP_CAT_SHARE = 0.6
ARCHIVE_RE = re.compile(r'/archive')
PAGER_RE = re.compile(r'/c/[A-Za-z0-9-]+-page-[0-9]+$')
URL_RE = re.compile(r'<url>\s*<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>.*?</url>', re.S)

MAP_TITLE = 'خريطة موقع تخفيضاتي — كل الأقسام والمقالات'
MAP_DESC = ('كل صفحات موقع تخفيضاتي في مكان واحد: أقسام العروض، مقالات وأدلة الشراء، '
            'وصفحات الأسئلة اللي بتشرح إزاي تشتري من أمازون مصر.')


def read_urls(path):
    """[(url, lastmod)] from a urlset, archive pages already dropped."""
    if not os.path.isfile(path):
        return []
    with open(path, encoding='utf-8') as fh:
        xml = fh.read()
    out = []
    for match in URL_RE.finditer(xml):
        url, lastmod = match.group(1).strip(), match.group(2).strip()
        if ARCHIVE_RE.search(url) or PAGER_RE.search(url):
            continue
        out.append((url, lastmod))
    return out


def dedupe(rows, seen=None):
    """سطر واحد لكل رابط في الخريطة، وأحدث lastmod هو اللي بيفضل."""
    seen = set() if seen is None else seen
    out, at = [], {}
    for url, lastmod in rows:
        if url in seen:
            if url in at and lastmod > out[at[url]][1]:
                out[at[url]] = (url, lastmod)
            continue
        seen.add(url)
        at[url] = len(out)
        out.append((url, lastmod))
    return out


def urlset(items):
    body = ''.join('<url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % (u, _iso(d)) for u, d in items)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + body + '</urlset>\n')


def write(path, text):
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)


def page_title(path):
    """The page's own <title>, or '' when it cannot be read."""
    try:
        with open(path, encoding='utf-8') as fh:
            head = fh.read(6000)
    except OSError:
        return ''
    match = re.search(r'<title>(.*?)</title>', head, re.S)
    if not match:
        return ''
    return re.sub(r'\s+', ' ', html.unescape(match.group(1))).strip()


def listing(subdir, prefix):
    """[(href, title)] for every page file in a directory, index files skipped."""
    folder = os.path.join(SITE, subdir)
    if not os.path.isdir(folder):
        return []
    rows = []
    for name in sorted(os.listdir(folder)):
        if not name.endswith('.html') or name == 'index.html':
            continue
        slug = name[:-5]
        title = page_title(os.path.join(folder, name)) or slug
        rows.append(('%s%s' % (prefix, slug), title))
    return rows



def product_listing():
    """[(label, [(href, title)])] — كل صفحة منتج منشورة، مجمّعة بالقسم.

    صفحات «العرض خلص» والصفحات الـnoindex مش بتتعلن هنا: الخريطة دي مسار زحف
    ولينك داخلي، والاتنين لازم يودّوا على صفحات بتتعرض فعلًا.
    """
    folder = os.path.join(SITE, 'p')
    if not os.path.isdir(folder):
        return []
    groups = {}
    for name in sorted(os.listdir(folder)):
        if not name.endswith('.html'):
            continue
        path = os.path.join(folder, name)
        try:
            with open(path, encoding='utf-8') as fh:
                body = fh.read()
        except OSError:
            continue
        if 'ended-box' in body or 'noindex' in body[:20000]:
            continue
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', body, re.S)
        title = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h1.group(1))).strip() if h1 else ''
        title = html.unescape(title) or name[:-5]
        cats = re.findall(r'القسم:\s*([^<]+)</span>', body)
        label = re.sub(r'\s+', ' ', html.unescape(cats[-1])).strip() if cats else 'منتجات'
        groups.setdefault(label, []).append(('/p/' + name[:-5], title))
    return sorted(groups.items())


def block(heading, rows):
    if not rows:
        return ''
    items = ''.join('<li><a href="%s">%s</a></li>\n' % (href, html.escape(title))
                    for href, title in rows)
    return '<h2>%s</h2>\n<ul>\n%s</ul>\n' % (heading, items)


VOLATILE = (
    (re.compile(r'(/assets/[\w./-]+\.(?:css|js))\?v=[0-9A-Za-z]+'), r'\1'),
    (re.compile(r'<div class="pdp-related">.*?</div>', re.S), ''),
    (re.compile(r'<span data-last-seen="\d+">آخر (?:رصد|تحديث):[^<]*</span>'), ''),
    (re.compile(r'data-last-seen="\d+"'), 'data-last-seen=""'),
    (re.compile(r'(<b id="stat-updated">)[^<]*(</b>)'), r'\1\2'),
    # 2027-01-02 (main): كروت العروض الحية جوه المقالات وأقسام /c/ بتتبدّل كل بناء،
    # فكانت بتخلي هاش كل صفحة يتغير كل يوم وlastmod يبقى النهاردة لكل الصفحات.
    # المحتوى التحريري هو اللي يحدد التاريخ، مش الكروت.
    (re.compile(r'<!--ARTPRODUCTS:START-->.*?<!--ARTPRODUCTS:END-->', re.S), ''),
    (re.compile(r'<article class="deal".*?</article>', re.S), ''),
    (re.compile(r'<p class="best-updated">.*?</p>', re.S), ''),
    (re.compile(r'<div class="live-facts".*?</div>\s*</div>', re.S), ''),
)


def local_file(url):
    """The file on disk behind a sitemap URL, or None."""
    path = url[len(BASE):].split('?')[0].split('#')[0].strip('/')
    if not path:
        return os.path.join(SITE, 'index.html')
    for cand in (os.path.join(SITE, path + '.html'), os.path.join(SITE, path, 'index.html')):
        if os.path.isfile(cand):
            return cand
    return None


# خطوات التطبيع اللي بتعدّل الصفحات بعد توليدها في نفس البيلد: توحيد الدومين،
# الأرقام الهندية، وخلايا bidi. الهاش بيتحسب على الشكل النهائي ده، فترتيب
# الخطوات في الوركفلو مش فارق: الصفحة اللي محتواها ما اتغيّرش بيفضل نفس الهاش.
AR_DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
TD_CELL = re.compile(r'(<td[^>]*>)((?:(?!</td>)[\s\S])*?)(</td>)')


def normalize_page(blob):
    blob = blob.replace('takhfidaty.pages.dev', 'takhfidaty.com').translate(AR_DIGITS)

    def _cell(m):
        pre, cell, post = m.groups()
        plain = re.sub(r'<[^>]+>', '', cell).strip()
        if plain and len(plain) > 2 and plain.isascii() and 'dir="ltr"' not in cell:
            return pre + '<span dir="ltr">' + cell + '</span>' + post
        return m.group(0)

    return TD_CELL.sub(_cell, blob)


def stable_digest(path):
    """A hash of the page's own content: title plus <main>, chrome stripped out."""
    try:
        with open(path, encoding='utf-8') as fh:
            text = fh.read()
    except OSError:
        return None
    main = re.search(r'<main[^>]*>.*?</main>', text, re.S)
    title = re.search(r'<title>(.*?)</title>', text, re.S)
    blob = (title.group(1) if title else '') + (main.group(0) if main else text)
    for pattern, repl in VOLATILE:
        blob = pattern.sub(repl, blob)
    blob = normalize_page(blob)
    return hashlib.sha256(blob.encode('utf-8')).hexdigest()


def load_state():
    try:
        with open(STATE, encoding='utf-8') as fh:
            value = json.load(fh)
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError):
        return {}


def save_state(state):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE + '.tmp', 'w', encoding='utf-8') as fh:
        json.dump(state, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write('\n')
    os.replace(STATE + '.tmp', STATE)


def content_size(url):
    """How much content of its own a page carries, in bytes of <main>."""
    path = local_file(url)
    if not path:
        return 0
    try:
        with open(path, encoding='utf-8') as fh:
            text = fh.read()
    except OSError:
        return 0
    main = re.search(r'<main[^>]*>.*?</main>', text, re.S)
    return len(main.group(0)) if main else 0


def dated(rows, state):
    """Give every URL a lastmod that only moves when its own content moves."""
    out = []
    for url, lastmod in rows:
        path = local_file(url)
        digest = stable_digest(path) if path else None
        if digest is None:
            out.append((url, lastmod))
            continue
        previous = state.get(url)
        if isinstance(previous, list) and len(previous) == 2 and previous[0] == digest:
            out.append((url, previous[1]))
        else:
            out.append((url, TODAY))
        state[url] = [digest, out[-1][1]]
    return out


def build_html_map():
    """site/sitemap.html - the crawl path that does not depend on XML sitemaps."""
    index_path = os.path.join(SITE, 'index.html')
    if not os.path.isfile(index_path):
        print('sitemap-split: no %s, HTML sitemap skipped' % index_path)
        return False
    with open(index_path, encoding='utf-8') as fh:
        page = fh.read()
    head_m = re.search(r'<head>.*?</head>', page, re.S)
    body_m = re.search(r'<body[^>]*>', page)
    main_at = page.find('<main id="main">')
    foot_at = page.find('<footer class="site-footer">')
    if not (head_m and body_m and main_at > 0 and foot_at > 0):
        print('sitemap-split: index.html has an unexpected shape, HTML sitemap skipped')
        return False
    head = head_m.group(0)
    header = page[body_m.end():main_at]
    footer = page[foot_at:]

    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % MAP_TITLE, head, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  '<meta name="description" content="%s">' % MAP_DESC, head)
    head = re.sub(r'<meta name="robots" content="[^"]*">',
                  '<meta name="robots" content="index,follow">', head)
    head = re.sub(r'<link rel="canonical" href="[^"]*">',
                  '<link rel="canonical" href="%s/sitemap">' % BASE, head)
    head = re.sub(r'<meta property="og:type" content="[^"]*">',
                  '<meta property="og:type" content="website">', head)
    head = re.sub(r'<meta property="og:title" content="[^"]*">',
                  '<meta property="og:title" content="%s">' % MAP_TITLE, head)
    head = re.sub(r'<meta property="og:description" content="[^"]*">',
                  '<meta property="og:description" content="%s">' % MAP_DESC, head)
    head = re.sub(r'<meta property="og:url" content="[^"]*">',
                  '<meta property="og:url" content="%s/sitemap">' % BASE, head)

    fixed = []
    for href, label in (
            ('/', 'الرئيسية — أحدث العروض'),
            ('/best', 'أقوى العروض دلوقتي'),
            ('/q', 'أسئلة عن الشراء من أمازون مصر'),
            ('/articles', 'كل المقالات وأدلة الشراء'),
            ('/seasons', 'مواسم تخفيضات أمازون مصر'),
            ('/about', 'إزاي بنختار العروض'),
            ('/contact', 'اتصل بنا'),
            ('/disclosure', 'الإفصاح'),
            ('/privacy', 'الخصوصية'),
            ('/cookies', 'الكوكيز')):
        rel = href.strip('/')
        cand = os.path.join(SITE, 'index.html') if not rel else os.path.join(SITE, rel + '.html')
        if not rel:
            fixed.append((href, label))
        elif os.path.isfile(cand) or os.path.isfile(os.path.join(SITE, rel, 'index.html')):
            fixed.append((href, label))

    # المدونة على بلوجر: مسار زحف خارجي مربوط من صفحة مفهرسة
    fixed.append(('https://takhfidaty-guides.blogspot.com/', 'مدونة تخفيضاتي على بلوجر'))

    body = ('<h1>خريطة الموقع</h1>\n'
            '<p>كل صفحات تخفيضاتي في مكان واحد. لو بتدور على حاجة معيّنة، '
            'ابدأ من القسم أو المقال اللي يخصك.</p>\n'
            + block('صفحات الموقع', fixed)
            + block('الأقسام', listing('c', '/c/'))
            + block('المقالات وأدلة الشراء', listing('articles', '/articles/'))
            + block('أسئلة عن الشراء من أمازون مصر', listing('q', '/q/'))
            + ''.join(block('منتجات %s' % _lbl, _rows) for _lbl, _rows in product_listing()))

    doc = ('<!doctype html>\n<html lang="ar" dir="rtl">\n' + head + '\n' + header
           + '<main id="main">\n<section class="page wrap">\n' + body
           + '</section>\n</main>\n' + footer)
    write(HTMLMAP, doc)
    return True


FIXED = (
    ('/', 'index.html'),
    ('/articles', 'articles.html'),
    ('/seasons', 'seasons.html'),
    ('/best', 'best.html'),
    ('/about', 'about.html'),
    # 2027-01-02 (main): contact / disclosure / privacy are noindex,follow utility pages.
    # They stay linked from the footer but are no longer announced in the core sitemap.
    ('/cookies', 'cookies.html'),
)


def extra_pages(seen):
    """The fixed pages and every article, read from disk instead of the old sitemap.

    update.py builds its static list by keeping the non-/p/ non-/c/ URLs of the
    previous site/sitemap.xml, and that file is now a <sitemapindex>, so nothing
    survives the round trip: without this the core file would carry only /c/ and
    /p/ URLs and the articles would sit in no sitemap at all. dated() still owns
    the lastmod values, so a page's date only moves when its own content does.
    """
    out = []
    for url, rel in FIXED:
        full = BASE + url
        if full in seen:
            continue
        if os.path.isfile(os.path.join(SITE, rel)) or os.path.isfile(
                os.path.join(SITE, rel.replace('.html', ''), 'index.html')):
            out.append((full, TODAY))
            seen.add(full)
    # /archive و /archive-YYYY-www[-page-N] صفحات حقيقية ومربوطة من الفوتر:
    # إشارة واحدة واضحة إنها معلنة، بدل ما تكون مربوطة ومش في الخريطة.
    # /archive بس في الملف الأساسي؛ صفحات الأسابيع بتتعلن في ملف المنتجات (rest)
    # عشان الخريطة الأساسية تفضل للصفحات اللي تستاهل زحف أول.
    if os.path.isfile(os.path.join(SITE, 'archive.html')):
        full = BASE + '/archive'
        if full not in seen:
            out.append((full, TODAY))
            seen.add(full)
    articles = os.path.join(SITE, 'articles')
    if os.path.isdir(articles):
        for name in sorted(os.listdir(articles)):
            if not name.endswith('.html') or name == 'index.html':
                continue
            full = '%s/articles/%s' % (BASE, name[:-5])
            if full in seen:
                continue
            out.append((full, TODAY))
            seen.add(full)
    return out



def _product_signals(site, urls):
    """(المجموعة المربوطة من مقالات مفهرسة, قاموس ASIN->قسم)."""
    linked = set()
    art = os.path.join(site, 'articles')
    if os.path.isdir(art):
        for name in os.listdir(art):
            if not name.endswith('.html'):
                continue
            try:
                body = open(os.path.join(art, name), encoding='utf-8').read()
            except OSError:
                continue
            linked.update(re.findall(r'href="/p/([A-Z0-9]{10})"', body))
    cats = {}
    for url in urls:
        asin = url.rsplit('/', 1)[-1]
        p = os.path.join(site, 'p', asin + '.html')
        if not os.path.isfile(p):
            continue
        try:
            body = open(p, encoding='utf-8').read()
        except OSError:
            continue
        m = re.search(r'/c/([a-z-]+)', body)
        cats[asin] = m.group(1) if m else 'other'
    return linked, cats


def _load_pins():
    try:
        with open(PINS, encoding='utf-8') as f:
            data = json.load(f)
        return [u for u in data if isinstance(u, str)]
    except (OSError, ValueError):
        return []


def _save_pins(urls):
    os.makedirs(os.path.dirname(PINS), exist_ok=True)
    with open(PINS, 'w', encoding='utf-8') as f:
        json.dump(urls, f, ensure_ascii=False, indent=1)


MIN_UNIQUE_TOKENS = 20   # أقل محتوى فريد مقبول لصفحة تتقدّم لجوجل
QUALIFIED_MIN = 120      # معيار صفحة المنتج اللي بتتعلن في sitemap-products.xml
CORE_MIN = 120           # نفس المعيار على الخريطة الأساسية: مفيش صفحة تحته تتعلن


def _unique_scores(site, urls):
    """عدد الكلمات الفريدة لكل صفحة منتج = كلماتها ناقص كلمات القالب المشترك.

    القالب بيشكّل ~٨٦٪ من الصفحة، فحجم الملف مش مقياس للمحتوى. المقياس ده
    بيرتّب الصفحات اللي فيها كلام خاص بيها فعلًا.
    """
    from collections import Counter
    docs = {}
    for u in urls:
        asin = u.rsplit('/', 1)[-1]
        path = os.path.join(site, 'p', asin + '.html')
        try:
            with open(path, encoding='utf-8', errors='ignore') as f:
                body = f.read()
        except OSError:
            continue
        i, j = body.find('<main'), body.find('</main>')
        if i >= 0 and j > i:
            body = body[i:j]
        body = re.sub(r'<script.*?</script>', ' ', body, flags=re.S)
        toks = re.findall(r'[\w\u0600-\u06FF]+', re.sub(r'<[^>]+>', ' ', body).lower())
        docs[u] = toks
    if not docs:
        return {}
    df = Counter()
    for toks in docs.values():
        for t in set(toks):
            df[t] += 1
    n = len(docs)
    tmpl = {t for t, c in df.items() if c > 0.8 * n}
    return {u: sum(1 for t in toks if t not in tmpl) for u, toks in docs.items()}


def _noindex_page(site, url):
    """صفحة منتج متعمّد إنها noindex (زي صفحات الشرح) متتعلنش في أي خريطة."""
    if '/p/' not in url:
        return False
    asin = url.rstrip('/').rsplit('/', 1)[-1]
    try:
        with open(os.path.join(site, 'p', asin + '.html'), encoding='utf-8') as fh:
            return 'noindex' in fh.read(20000)
    except OSError:
        return False


def _is_ended(site, url):
    """A product page that says the deal is over must never be declared in a sitemap."""
    slug = url.rstrip('/').rsplit('/', 1)[-1]
    path = os.path.join(site, 'p', slug + '.html')
    try:
        with open(path, encoding='utf-8') as fh:
            return 'ended-box' in fh.read()
    except OSError:
        return True


ART_CARD_RE = re.compile(r'data-asin="([A-Z0-9]{10})"')
THIN_MIN = 6
THIN_WORDS = 700


def _body_words(body):
    """كلمات المقال نفسه، من غير بلوك المنتجات ومن غير سكربتات."""
    cut = body.find('<!--ARTPRODUCTS:START-->')
    head = body[:cut] if cut > 0 else body
    head = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', head, flags=re.S)
    text = re.sub(r'<[^>]+>', ' ', head)
    return len([w for w in text.split() if w.strip()])


def _has_content(body):
    """محتوى حقيقي: كلمات كفاية أو جدول بيانات (جداول المقاسات)."""
    if _body_words(body) >= THIN_WORDS:
        return True
    cut = body.find('<!--ARTPRODUCTS:START-->')
    head = body[:cut] if cut > 0 else body
    return '<table' in head


def _article_asins(site, url):
    """كروت المنتجات في مقال، من الملف نفسه."""
    slug = url.rstrip('/').rsplit('/', 1)[-1]
    path = os.path.join(site, 'articles', slug + '.html')
    try:
        with open(path, encoding='utf-8') as fh:
            body = fh.read()
    except OSError:
        return []
    return ART_CARD_RE.findall(body)


def _thin_article(site, url):
    """مقال بمحتوى قليل وكروته الحية أقل من ٦ = متتعلنش. مقال بمحتوى حقيقي بيتعلن دايمًا."""
    if '/articles/' not in url:
        return False
    slug = url.rstrip('/').rsplit('/', 1)[-1]
    try:
        with open(os.path.join(site, 'articles', slug + '.html'), encoding='utf-8') as fh:
            body = fh.read()
    except OSError:
        return False
    asins = ART_CARD_RE.findall(body)
    # المحتوى الحقيقي بيكسب دايمًا: مقال فيه ≥٧٠٠ كلمة أو جدول داخل المقال يتعلن
    # حتى لو كل كروته ماتت — الصفحة نفسها مفيدة ومفهرسة.
    if _has_content(body):
        return False
    if not asins and 'href="/p/' not in body:
        return True
    live = sum(1 for a in asins if not _is_ended(site, '/p/' + a))
    # صفحات المقالات بتحط لينك منتج مضمّن بدل كارت: نحسبهم برضه.
    inline = set(re.findall(r'href="/p/([A-Z0-9]{10})"', body))
    live += sum(1 for a in inline if not _is_ended(site, '/p/' + a))
    return live < THIN_MIN


def pick_products(site, products, limit):
    """اختيار صفحات المنتج اللي تدخل الخريطة المقدَّمة — مع تثبيت.

    ١) اللي اتقدّم قبل كده بيفضل (تثبيت) إلا لو صفحته اختفت (٤٠٤) — الاهتزاز
       بين البنائين بيبطّأ الفهرسة بدل ما يسرّعها.
    ٢) الفراغات تتملي من الجديد بمعيار: مربوط من مقال مفهرس، وبعده الأكبر محتوى،
       بسقف ٦٠٪ للقسم الواحد.
    ٣) الإجمالي ما يزيدش عن limit.
    """
    if limit <= 0:
        return []
    by_url = {u: t for u, t in products}
    # pins stay only while the URL also survives the live-feed filter above,
    # otherwise a pinned page whose deal ended keeps re-entering the sitemap.
    pins = [u for u in _load_pins() if u in by_url]
    # المثبّت يفضل طول ما صفحته موجودة على الموقع — مش طول ما هو في قايمة الفيد.
    # الفيد بيدوّر العروض كل شوية، والصفحة الحية مش لازم تخرج من الخريطة عشان كده.
    scores = _unique_scores(site, [u for u, _ in products])
    kept, dropped, picked = [], [], []
    for u in pins:
        if len(picked) >= limit:
            break
        asin = u.rsplit('/', 1)[-1]
        page_path = os.path.join(site, 'p', asin + '.html')
        if not os.path.isfile(page_path) or scores.get(u, 0) < MIN_UNIQUE_TOKENS:
            dropped.append(u)
            continue
        kept.append(u)
        picked.append((u, by_url.get(u) or page_title(page_path) or asin))
    if len(picked) >= limit:
        _save_pins([u for u, _ in picked])
        print('sitemap: pinned=%d dropped=%d added=0' % (len(kept), len(dropped)))
        return picked
    chosen = set(kept)
    linked, cats = _product_signals(site, [u for u, _ in products])

    # منتج حي قسمه مالوش صفحة (أقل من ٣ منتجات) مش بيتلينك من أي صفحة قسم —
    # لازم يدخل الخريطة دايمًا، وإلا صفحته الحية تبقى غير قابلة للاكتشاف.
    catdir = os.path.join(site, 'c')
    cat_linked = set()
    if os.path.isdir(catdir):
        for f in os.listdir(catdir):
            if not f.endswith('.html'):
                continue
            try:
                cat_linked.update(re.findall(
                    r'href="/p/([A-Z0-9]{10})"',
                    open(os.path.join(catdir, f), encoding='utf-8').read()))
            except OSError:
                continue
    for u, t in products:
        if len(picked) >= limit:
            break
        if u in chosen:
            continue
        asin = u.rsplit('/', 1)[-1]
        # مش مربوط من أي صفحة قسم = غير قابل للاكتشاف، يدخل الخريطة دايمًا
        if asin not in cat_linked and os.path.isfile(
                os.path.join(site, 'p', asin + '.html')):
            picked.append((u, t))
            chosen.add(u)
    rest = [(u, t) for u, t in products if u not in chosen]
    ranked = sorted(rest, key=lambda row: (
        -scores.get(row[0], 0),
        0 if row[0].rsplit('/', 1)[-1] in linked else 1,
        row[0]))
    cap = max(1, int(limit * TOP_CAT_SHARE))
    per_cat = {}
    for u, _ in picked:
        c = cats.get(u.rsplit('/', 1)[-1], 'other')
        per_cat[c] = per_cat.get(c, 0) + 1
    added = 0
    for row in ranked:
        if len(picked) >= limit:
            break
        if scores.get(row[0], 0) < MIN_UNIQUE_TOKENS:
            continue
        cat = cats.get(row[0].rsplit('/', 1)[-1], 'other')
        if per_cat.get(cat, 0) >= cap:
            continue
        picked.append(row)
        per_cat[cat] = per_cat.get(cat, 0) + 1
        added += 1
    if len(picked) < limit:
        for row in ranked:
            if len(picked) >= limit:
                break
            if row in picked:
                continue
            if scores.get(row[0], 0) < MIN_UNIQUE_TOKENS:
                continue
            picked.append(row)
            added += 1
    _save_pins([u for u, _ in picked])
    print('sitemap: pinned=%d dropped=%d added=%d total=%d'
          % (len(kept), len(dropped), added, len(picked)))
    return picked



# ── lastmod حقيقي من مصدره (٣١/١٢) ───────────────────────────────────────────
# كان كل رابط في sitemap-products.xml بياخد نفس تاريخ البيلد، والقيمة دي مش
# إشارة، فهي بتعلّم جوجل إن السايت بيتغير كله كل يوم. المصدر بقى لكل صفحة
# حاجتها: المنتج من الفيد، والمقال والسؤال والقسم من آخر كوميت عدّل ملفهم.
TZ = ZoneInfo('Africa/Cairo')


def _iso(value):
    """lastmod بصيغة ISO 8601 كاملة بالتايم زون (مش تاريخ مجرد)."""
    if value is None:
        return None
    s = str(value).strip()
    if not s:
        return None
    if re.fullmatch(r'\d{9,11}', s):
        return datetime.datetime.fromtimestamp(int(s), TZ).replace(microsecond=0).isoformat()
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}', s):
        return s + 'T00:00:00+02:00'
    return s


def _git_dates(paths):
    """{مسار نسبي: ISO} — آخر كوميت عدّل كل ملف، من نداء git واحد."""
    out = {}
    try:
        r = subprocess.run(['git', 'log', '--since=2026-09-01', '--format=%cI', '--name-only', '--']
                           + list(paths), cwd=ROOT, capture_output=True, text=True)
    except OSError:
        return out
    cur = None
    for line in r.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}T[0-9:]{8}[+-][0-9]{2}:[0-9]{2}', line):
            cur = line
        elif cur:
            out.setdefault(line, cur)
    return out


def _feed_seen():
    """{ASIN: unix ts} — آخر مرة الفيد شاف المنتج ببياناته الحقيقية."""
    out = {}
    try:
        with open(os.path.join(SITE, 'data', 'deals.json'), encoding='utf-8') as fh:
            for row in (json.load(fh).get('deals') or []):
                a = (row.get('asin') or '').strip().upper()
                if a and row.get('seen'):
                    out[a] = row['seen']
    except (OSError, ValueError):
        return {}
    return out


_GITMAP = None


def real_lastmods(items):
    """lastmod من المصدر الحقيقي لكل صفحة، مش تاريخ البيلد.

    /p/<ASIN>          آخر مرة الفيد شاف المنتج (seen)، وإلا آخر كوميت عدّل صفحته.
    /articles و /q     آخر كوميت عدّل ملف الصفحة.
    /c/<slug>          آخر كوميت عدّل صفحة القسم (بيانات القسم بتتبني فيها).
    اللي مالوش مصدر بيفضل على قيمته من dated().
    """
    buckets = {'/articles/': [], '/q/': [], '/c/': [], '/p/': []}
    for url, _ in items:
        for prefix in buckets:
            if url.startswith(BASE + prefix):
                buckets[prefix].append(url)
                break
    if not any(buckets.values()):
        return {}
    global _GITMAP
    if _GITMAP is None:
        _GITMAP = _git_dates(['site/articles', 'site/q', 'site/c', 'site/p'])
    gitmap = _GITMAP
    seen = _feed_seen()
    out = {}
    for prefix, urls in buckets.items():
        for url in urls:
            rel = 'site/%s.html' % url[len(BASE) + 1:]
            val = None
            if prefix == '/p/':
                val = _iso(seen.get(url.rsplit('/', 1)[-1].upper())) or gitmap.get(rel)
            else:
                val = gitmap.get(rel)
            if val:
                out[url] = val
    return out


def main():
    # بوابة اللينكات أول حاجة: السكربت ده آخر سكربت في الريبو بيشتغل قبل خطوة
    # النشر في الوركفلو، فالفشل هنا بيمنع النشر. الوسيط (/go/) ممنوع في الأفلييت
    # (بند 2(e)) واللينك لازم يكون مباشر على amazon.eg بالتاج. بتتنفذ قبل أي
    # شرط تاني عشان ما تتخطّاش لو الـsitemap كان مقسوم بالفعل.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import link_gate
    gate = link_gate.main_root(os.path.dirname(SITEMAP) or 'site')
    if gate != 0:
        print('sitemap-split: link gate failed - refusing to finish the build before the deploy')
        return gate

    if not os.path.isfile(SITEMAP):
        print('sitemap-split: no sitemap at %s' % SITEMAP)
        return 1
    urls = read_urls(SITEMAP)
    if not urls:
        print('sitemap-split: could not parse %s, leaving it alone' % SITEMAP)
        return 1

    # liveness must come from the same feed the middleware renders from: a static
    # site/p/*.html can be a stale snapshot of a deal that already ended, and a live
    # page can exist with no static file at all.
    feed_asins = set()
    try:
        with open(os.path.join(SITE, 'data', 'deals.json'), encoding='utf-8') as fh:
            for _row in (json.load(fh).get('deals') or []):
                _a = (_row.get('asin') or '').strip().upper()
                if _a:
                    feed_asins.add(_a)
    except (OSError, ValueError):
        feed_asins = set()
    if feed_asins:
        print('sitemap-split: feed asins=%d' % len(feed_asins))
    # صفحات الأسئلة والمواسم ملكها ملف sitemap-questions، فمش بتتكتب في
    # الملف الأساسي كمان (كانت بتطلع في الاتنين).
    # 2026-12-31 (main): المواسم خطط شراء مش أسئلة — مكانها core مش sitemap-questions.
    # وكانت في ملف الأسئلة بس، فلو اتشالت من غير نقل كانت هتختفي من كل السايت مابات.
    def _is_question(u):
        return u.startswith(BASE + '/q/') or u == BASE + '/q'

    q_source = [(u, d) for u, d in urls if _is_question(u)]
    # 2026-12-31 (main): كان فيه شرط إن المنتج لازم يكون في `site/data/deals.json` —
    # وده سناپشوت البيلد، وكان فيه ٨٦٠ منتج بينما الفيد الحي فيه ١٠٠٠. النتيجة: ١٤٠ منتج
    # حي، صفحته موجودة وبترجع 200 وindex,follow، ومش معلن في أي سايت ماب.
    # الحقيقة عن الصفحة نفسها كفاية: الصفحة موجودة، ولسه مش «العرض خلص»، ومش noindex.
    def _page_live(u):
        slug = u.rstrip('/').rsplit('/', 1)[-1]
        return os.path.isfile(os.path.join(SITE, 'p', slug + '.html'))

    def _apply_floor(rows):
        """يرجّع (rows, prev_count, collapsed) ويحفظ snapshot لو الحالة سليمة."""
        prev = 0
        try:
            with open(COUNT_STATE, encoding='utf-8') as _f:
                prev = int(json.load(_f).get('products') or 0)
        except (OSError, ValueError):
            prev = 0
        n = len(rows)
        if prev and n < prev * FLOOR_RATIO:
            snap = []
            try:
                with open(SNAP_PRODUCTS, encoding='utf-8') as _f:
                    snap = [(r['u'], r.get('d') or TODAY) for r in json.load(_f).get('rows', []) if r.get('u')]
            except (OSError, ValueError, KeyError, TypeError):
                snap = []
            print('sitemap: FLOOR live=%d prev=%d floor=%d snapshot=%d'
                  % (n, prev, int(prev * FLOOR_RATIO), len(snap)))
            if snap:
                return snap, prev, True, n
        try:
            os.makedirs(os.path.dirname(SNAP_PRODUCTS), exist_ok=True)
            with open(SNAP_PRODUCTS, 'w', encoding='utf-8') as _f:
                json.dump({'at': TODAY, 'count': n,
                           'rows': [{'u': u, 'd': d} for u, d in rows]}, _f, ensure_ascii=False)
            with open(COUNT_STATE, 'w', encoding='utf-8') as _f:
                json.dump({'products': n, 'at': TODAY}, _f)
        except OSError:
            pass
        return rows, prev, False, n

    products = [(u, d) for u, d in urls
                if '/p/' in u
                and not _is_ended(SITE, u)
                and not _noindex_page(SITE, u)
                and (_page_live(u) or not feed_asins
                     or u.rstrip('/').rsplit('/', 1)[-1] in feed_asins)]
    products, _prev_products, _collapsed, _live_products = _apply_floor(products)
    if _collapsed:
        print('sitemap: WARNING feed/build returned only %d live product pages vs %d last healthy — declared the %d-row snapshot instead'
              % (_live_products, _prev_products, len(products)))
    core = [(u, d) for u, d in urls
            if '/p/' not in u and not _is_question(u) and not _thin_article(SITE, u)]
    extra = [(u, d) for u, d in extra_pages({u for u, _ in core})
             if not _thin_article(SITE, u)]
    core += extra
    # 2026-12-31 (main): صفحات المواسم خطط شراء — مكانها core. مش في `urls` فبتتضاف هنا
    # من القرص مباشرة، وإلا كانت هتختفي من كل السايت مابات لما تخرج من ملف الأسئلة.
    try:
        _season_dir = os.path.join(SITE, 'seasons')
        _have_core = {u for u, _ in core}
        if os.path.isdir(_season_dir):
            for _n in sorted(os.listdir(_season_dir)):
                if not _n.endswith('.html') or _n == 'index.html':
                    continue
                _u = BASE + '/seasons/' + _n[:-5]
                if _u not in _have_core:
                    core.append((_u, TODAY))
    except OSError:
        pass
    thin = [u for u, _ in urls if _thin_article(SITE, u)]
    print('sitemap: %d article page(s) under %d live cards kept out of the core file'
          % (len(thin), THIN_MIN))

    # No product page goes in the core file (TOP_PRODUCTS = 0). The core file is
    # the list Google should crawl first, and it now holds only pages with real
    # content of their own: the fixed pages, the categories and the articles.
    # 2027-01-02 (main): التقسيم مثبّت. قبل كده معيار CORE_MIN كان بيحرّك ~٥٤ صفحة منتج
    # بين core وproducts كل يوم، فجوجل كان بيشوف نفس الصفحة في ملفين وأرقام الملفين
    # بتتأرجح (١٧٦↔١٣٤). دلوقتي: كل /p/ في ملف المنتجات بس، وcore مالهاش صفحات منتج.
    top = []
    print('sitemap: pinned split — %d product page(s) in the products file, 0 in core'
          % len(products))
    top_urls = {u for u, _ in top}
    core += top
    rest = [(u, d) for u, d in products if u not in top_urls]
    # صفحات أرشيف الأسابيع: مربوطة من الفوتر، فإشارة واحدة واضحة إنها معلنة.
    _arch = []
    for _n in sorted(os.listdir(SITE)):
        if not re.fullmatch(r'archive-[0-9]{4}-w[0-9]{2}(?:-page-[0-9]+)?\.html', _n):
            continue
        _u = '%s/%s' % (BASE, _n[:-5])
        if _u in top_urls or _u in {x for x, _ in core}:
            continue
        _arch.append((_u, TODAY))
    # 2026-12-31 (main): صفحات الأرشيف الأسبوعي (82) كانت بتتعلن في ملف المنتجات وهي صفحات
    # قوائم رقيقة — البريف طلب شيلها من السايت ماب. الصفحة الأم /archive لسه معلنة في الملف
    # الأساسي، والملفات نفسها لسه شغالة ومربوطة من الفوتر.
    if _arch:
        print('sitemap: %d weekly archive page(s) kept out of the products file' % len(_arch))

    map_url = BASE + '/sitemap'
    if build_html_map() and not any(u == map_url for u, _ in core):
        newest = max((d for _, d in core), default='')
        core.append((map_url, newest))

    # سطر واحد لكل رابط: القايمة الموروثة من update.py ومولّد الترقيم كانوا
    # بيضيفوا /page/N مرتين، و/seasons كان في الملفين. الفلترة هنا على مستوى
    # الخريطة كلها قبل الكتابة.
    seen = set()
    core = dedupe(core, seen)
    rest = dedupe(rest, seen)
    core.sort(key=lambda row: row[0])
    state = load_state()
    core = dated(core, state)
    rest = dated(rest, state)
    save_state(state)
    # آخر خطوة قبل الكتابة: القيمة من مصدرها الحقيقي بدل تاريخ البيلد.
    _real = real_lastmods(core + rest)
    # 2027-01-02 (main): البناء بيعيد كتابة كل الصفحات كل يوم، فتاريخ الكوميت بيبقى
    # النهاردة لكل الصفحات (٨٠ من ١٠٩ كانوا نفس الثانية) — وجوجل بيتعلم يتجاهل lastmod
    # لما يبقى كده. القاعدة: خُد الأقدم بين تاريخ تغيّر المحتوى (هاش title+main من
    # dated()) وتاريخ المصدر (الفيد/الكوميت). صفحة اتغيرت فعلًا = النهاردة؛ صفحة
    # ما اتغيرتش = تاريخها القديم حتى لو الملف اتعاد بناؤه.
    def _older(a, b):
        if not a:
            return b
        if not b:
            return a
        return a if str(a) <= str(b) else b

    core = [(u, _older(d, _real.get(u))) for u, d in core]
    rest = [(u, _older(d, _real.get(u))) for u, d in rest]
    print('sitemap: real lastmod %d/%d core, %d/%d products, %d distinct product dates'
          % (sum(1 for u, _ in core if u in _real), len(core),
             sum(1 for u, _ in rest if u in _real), len(rest),
             len({d for _, d in rest})))
    # 2027-01-01 (main): /c/index كان بيتعلن في الخريطة ويرد 308 لـ/c/ — جوجل بيدخل
    # من لينك معلن ويطلع ريديركت. /c/ نفسه 200 وسليم، فبنعلن الرابط النهائي.
    core = [(u.replace('/c/index', '/c/') if u.endswith('/c/index') else u, d) for (u, d) in core]
    write(CORE, urlset(core))
    # ملف المنتجات اتشال: قاعدة واحدة وملف واحد. أي صفحة عدّت CORE_MIN بتدخل
    # sitemap-core، والباقي بيفضل حي ومترابط من الموقع من غير إعلان.
    write(PRODUCTS, urlset(rest))
    write(SITEMAP, '<?xml version="1.0" encoding="UTF-8"?>\n'
                   '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                   + ''.join('<sitemap><loc>%s/%s</loc><lastmod>%s</lastmod></sitemap>\n'
                             % (BASE, name, datetime.datetime.now(TZ).replace(microsecond=0).isoformat())
                             for name in ('sitemap-core.xml', 'sitemap-products.xml',
                                          'sitemap-questions.xml'))
                   + '</sitemapindex>\n')
    qualified = []

    # ملف الأسئلة = اللي فيه + أي صفحة سؤال/موسم ظهرت في المصدر ولسه مش فيه.
    # 2026-12-31 (main): الملف كان بيقرا نفسه ويضيف بس — أي صفحة اتشالت (٣٠١) كانت تفضل
    # معلنة للأبد. ٧ صفحات /q/ اتحولت ٣٠١ وفضلوا في السايت ماب. الفلتر: الرابط يفضل بس لو
    # ملفه لسه موجود على القرص.
    def _page_on_disk(u):
        if not u.startswith(BASE + '/'):
            return True
        rel = u[len(BASE) + 1:].strip('/')
        if not rel:
            return True
        return os.path.isfile(os.path.join(SITE, rel + '.html')) or os.path.isfile(os.path.join(SITE, rel, 'index.html'))
    # 2026-12-31 (main): الملف ده تراكمي — بيقرا نفسه وبيضيف. فلما المواسم خرجت من
    # _is_question فضلت جواه للأبد. الفلتر بقى بيمنع أي حاجة مش سؤال من البقاء.
    _q_rows = [(u, d) for u, d in read_urls(QUESTIONS) if _page_on_disk(u) and _is_question(u)]
    _have = {u for u, _ in _q_rows}
    _q_rows += [(u, d) for u, d in q_source if u not in _have]
    questions = dedupe(_q_rows, seen)
    # 2027-01-02 (main): الأسئلة كانت بتاخد lastmod من الملف القديم نفسه (وقت البناء
    # اللي كتبه)، ففضلت محتفظة بطابع وقت ثابت. نفس قاعدة core: هاش المحتوى أولًا.
    _qstate = load_state()
    questions = dated(questions, _qstate)
    save_state(_qstate)
    _qreal = real_lastmods(questions)
    questions = [(u, _older(d, _qreal.get(u))) for u, d in questions]
    print('sitemap: real lastmod %d/%d questions, %d distinct'
          % (sum(1 for u, _ in questions if u in _qreal), len(questions),
             len({d for _, d in questions})))
    write(QUESTIONS, urlset(questions))

    write(ROBOTS, '# split-build v9\n'
                  'User-agent: *\n'
                  'Allow: /\n'
                  'Disallow: /admin\n'
                  'Disallow: /go/\n'
                  '\n'
                  'Sitemap: %s/sitemap.xml\n'
                  'Sitemap: %s/sitemap-questions.xml\n'
                  'Sitemap: %s/sitemap-products.xml\n'
                  'Sitemap: %s/sitemap-core.xml\n' % (BASE, BASE, BASE, BASE))

    # /sitemap.xml is now an index over the three files, so a crawler that
    # reads only that one URL still reaches every part. robots.txt keeps
    # naming each part as well.
    newest = max((d for _, d in core), default=TODAY)
    parts = ('sitemap-core.xml', 'sitemap-products.xml', 'sitemap-questions.xml')
    write(SITEMAP, '<?xml version="1.0" encoding="UTF-8"?>\n'
                    '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                    + ''.join('<sitemap><loc>%s/%s</loc><lastmod>%s</lastmod></sitemap>\n' % (BASE, name, newest)
                              for name in parts)
                    + '</sitemapindex>\n')

    # Cloudflare Pages reads _headers next to the deploy root: keep the sitemap
    # files and robots.txt short-lived in the CDN, so a crawler never reads a
    # copy from an older build.
    # no-transform: Cloudflare compresses .xml at the edge (br/gzip) and the
    # response carries no Vary, so a crawler that mishandles brotli can end up
    # with a body it cannot parse. A sitemap is a few kilobytes: send it as it
    # is, every time, to every client.
    write(HEADERS, '/sitemap.xml\n  Cache-Control: public, max-age=600, no-transform\n\n'
                   '/sitemap-core.xml\n  Cache-Control: public, max-age=600, no-transform\n\n'
                   '/sitemap-products.xml\n  Cache-Control: public, max-age=600, no-transform\n\n'
                   '/sitemap-questions.xml\n  Cache-Control: public, max-age=600, no-transform\n\n'
                   '/robots.txt\n  Cache-Control: public, max-age=600, no-transform\n')
    print('sitemap-split: index over %d parts, _headers written' % len(parts))

    print('sitemap-split: core %d urls (%d products), products file removed, questions %d urls'
          % (len(core), len(top), len(questions)))
    return 0


if __name__ == '__main__':
    sys.exit(main())

