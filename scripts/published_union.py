#!/usr/bin/env python3
"""تخفيضاتي — keep every product page that was ever published alive.

update.py regenerates a page for every live deal and rewrites pages it can still
see into «العرض خلص» pages. What it cannot do is keep a page it never saw: the
feed rotates every day, so a page that only ever existed in one build's output
is missing from the next build's input and disappears from the deploy.

This script runs right after update.py and makes the page set cumulative:

  1. data/published.json is the registry of every ASIN that ever had a page
     (asin -> title / img / cat). The workflow commits it, so it survives
     between runs.
  2. Every page found in site/p/ is merged into the registry, so the registry
     heals itself from whatever the repo already has.
  3. Every registry ASIN with no page on disk gets one: an «العرض خلص» page with
     live alternatives, exactly like update.py writes for a stale deal.

Result: a URL that was ever published keeps returning 200. What changes between
builds is the state inside the page (live / ended), never the page set.

Usage: python3 scripts/published_union.py [site_dir]
"""

import glob
import json
import urllib.request
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import update  # noqa: E402  (also sets update.SITE from the same argv)
import gen_pages  # noqa: E402

SITE = update.SITE
PAGES = os.path.join(SITE, 'p')
ROOT = os.path.dirname(HERE)
REG = os.path.join(ROOT, 'data', 'published.json')
SEED = os.path.join(ROOT, 'data', 'published-seed.json')
OLD_SEED = os.path.join(ROOT, 'data', 'ended-seed.json')
POOL = 6


def log(msg):
    print(msg, flush=True)


def load_json(path):
    try:
        with open(path, encoding='utf-8') as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def save_registry(reg):
    os.makedirs(os.path.dirname(REG), exist_ok=True)
    tmp = REG + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(reg, f, ensure_ascii=False, indent=0, sort_keys=True)
        f.write('\n')
    os.replace(tmp, REG)


def is_ended(path):
    try:
        with open(path, encoding='utf-8') as f:
            return 'class="ended-box"' in f.read(20000)
    except OSError:
        return False


# أسماء الأقسام زي ما بتتكتب في القناة/البوستات -> نفس أقسام الموقع.
# (أقسام الموقع نفسها في gen_pages.CAT؛ دي بس الأسماء اللي بتختلف.)
CAT_ALIASES = {
    'جمال': 'beauty',
    'عناية': 'beauty',
    'عناية بالبشرة': 'beauty',
    'تجميل': 'beauty',
    'منزل': 'home',
    'المنزل': 'home',
    'أجهزة منزلية': 'home',
    'الكترونيات': 'electronics',
    'إلكترونيات': 'electronics',
    'بقالة': 'grocery',
    'سوبر ماركت': 'grocery',
    'أزياء': 'fashion',
    'ملابس': 'fashion',
    'مكتبية': 'office',
}


def slug_for(label):
    """Arabic category label as printed on the site -> category slug."""
    label = (label or '').strip()
    if not label:
        return 'other'
    for slug, v in gen_pages.CAT.items():
        if (v[0] or '').strip() == label:
            return slug
    slug = CAT_ALIASES.get(label)
    if slug and slug in gen_pages.CAT:
        return slug
    return 'other'


def entry(e):
    e = e or {}
    return {'title': (e.get('title') or '').strip(),
            'img': e.get('img') or '',
            'cat': e.get('cat') or slug_for(e.get('cat_ar'))}


def rename_nav_and_price_line(site):
    """2026-12-31 (main): «عروض الأسبوع» -> «عرض النهاردة» في كل صفحة، وسطر «فين السعر» على الرئيسية.

    الناف بار مكتوب بإيد في كل صفحة HTML، مش مولّد من مكان واحد، فالتغيير باس على الناتج.
    """
    nav_old = '<a href="/">عروض الأسبوع</a>'
    nav_new = '<a href="/">عرض النهاردة</a>'
    nav_old2 = '<a href="/deals">عروض الأسبوع</a>'
    nav_new2 = '<a href="/deals">عرض النهاردة</a>'
    line = ('<p class="price-line"><span class="pl-d">السعر بيتغير على أمازون كل يوم. '
            'إحنا بنعرض اللي مابيتغير: المنتج.</span>'
            '<span class="pl-m">السعر على أمازون، لأنه بيتغير.</span></p>')
    changed = 0
    for path in glob.glob(os.path.join(site, '**', '*.html'), recursive=True):
        try:
            with open(path, encoding='utf-8') as f:
                body = f.read()
        except OSError:
            continue
        new = body.replace(nav_old, nav_new).replace(nav_old2, nav_new2)
        # أي شكل تاني للناف بار (زي aria-current="page")
        new = re.sub(r'(<a [^>]*>)عروض الأسبوع(</a>)', r'\1عرض النهاردة\2', new)
        # الرئيسية: السطر بعد سطر الإفصاح، فوق شبكة المنتجات — مرة واحدة بس
        if os.path.basename(path) == 'index.html' and 'class="price-line"' not in new:
            m = re.search(r'(<span class="aff-ar">.*?</span>)', new, re.S)
            if m:
                new = new[:m.end()] + '\n' + line + new[m.end():]
        # 2026-12-31 (main): رابط سياسة الكوكيز في الفوتر — الموقع فيه GA4 فلازم إفصاح.
        if 'href="/cookies"' not in new and '<a href="/privacy">' in new:
            new = new.replace('<a href="/privacy">', '<a href="/cookies">سياسة الكوكيز</a><a href="/privacy">')
        if new != body:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new)
            changed += 1
    log('nav renamed / price line added on %d page(s)' % changed)

def externalize_inline_css(site):
    """2026-12-31 (main): الـCSS المكتوب جوه كل صفحة بيتحوّل لملف مشترك قابل للكاش.

    كل بلوك مختلف بياخد ملف باسم البصمة بتاعته، فالصفحات اللي بتشترك في نفس البلوك
    بتشترك في نفس الملف — والزائر بيحمّله مرة واحدة بدل ما يتكرر في كل HTML.
    """
    import hashlib
    assets = os.path.join(site, 'assets')
    os.makedirs(assets, exist_ok=True)
    moved = 0
    for path in glob.glob(os.path.join(site, '**', '*.html'), recursive=True):
        try:
            with open(path, encoding='utf-8') as f:
                body = f.read()
        except OSError:
            continue
        if '<style' not in body:
            continue
        changed = False

        def repl(m):
            nonlocal changed
            css = m.group(1)
            if not css.strip():
                return m.group(0)
            h = hashlib.sha256(css.encode('utf-8')).hexdigest()[:10]
            name = 'inline-%s.css' % h
            target = os.path.join(assets, name)
            if not os.path.exists(target):
                with open(target, 'w', encoding='utf-8') as f:
                    f.write(css)
            changed = True
            return '<link rel="stylesheet" href="/assets/%s">' % name

        new = re.sub(r'<style[^>]*>(.*?)</style>', repl, body, flags=re.S)
        if changed and new != body:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new)
            moved += 1
    log('inline css externalised on %d page(s)' % moved)

ART_BY_CAT = {
    'kids': [('kids-gear-1-to-3', 'مستلزمات الطفل من سنة لـ٣ سنين')],
    'beauty': [('sunscreen-guide', 'واقي الشمس: إزاي تختار وتستخدم صح'),
               ('body-care-routine', 'روتين العناية بالجسم')],
}


def link_articles_in_categories(site):
    """2026-12-31 (main): كل قسم عنده منتجات كتير ومحتوى قليل — لينك دليل من صفحة القسم."""
    touched = 0
    for cat, arts in ART_BY_CAT.items():
        path = os.path.join(site, 'c', cat + '.html')
        if not os.path.isfile(path):
            continue
        with open(path, encoding='utf-8') as f:
            body = f.read()
        links = ''.join('<li><a href="/articles/%s">%s</a></li>' % (slug, title) for slug, title in arts)
        block = '<div class="cat-guides"><h2>أدلة شراء في القسم ده</h2><ul>%s</ul></div>' % links
        if 'class="cat-guides"' in body:
            body = re.sub(r'<div class="cat-guides">.*?</div>', block, body, count=1, flags=re.S)
        else:
            m = re.search(r'</h1>', body)
            if not m:
                continue
            body = body[:m.end()] + '\n' + block + body[m.end():]
        with open(path, 'w', encoding='utf-8') as f:
            f.write(body)
        touched += 1
    log('category guides linked on %d page(s)' % touched)

def main():
    if not os.path.isdir(PAGES):
        raise SystemExit('ABORT: %s has no /p/ directory' % SITE)

    files = {f[:-5] for f in os.listdir(PAGES) if f.endswith('.html')}
    before = len(files)
    reg = load_json(REG)

    added = 0
    unusable = []
    for src in (load_json(SEED), load_json(OLD_SEED)):
        for a, e in src.items():
            k = str(a).strip().upper()
            if not update.ASIN_RE.match(k) or k in reg or not isinstance(e, dict):
                continue
            ent = entry(e)
            if not ent['title'] and ent['cat'] == 'other':
                unusable.append(k)
                continue
            reg[k] = ent
            added += 1
    log('registry: %d known, %d added from seed files' % (len(reg), added))
    if unusable:
        log('%d seed ASINs carry neither a title nor a category, so no page can be built for them: %s'
            % (len(unusable), ', '.join(sorted(unusable)[:12])))

    # 1. merge every page the repo already has (self-healing)
    merged = 0
    live_pool = {}
    for a in sorted(files):
        path = os.path.join(PAGES, a + '.html')
        try:
            e = update.existing_product(path)
        except Exception:
            e = None
        if a not in reg or (e and not (reg[a].get('title') or '').strip()):
            reg[a] = entry(e)
            merged += 1
        if not is_ended(path):
            t = (e or {}).get('title') or reg[a].get('title') or ''
            if t:
                live_pool[a] = {'title': t, 'cat': (e or {}).get('cat') or reg[a].get('cat')}
    log('registry: %d after merging %d pages from site/p/' % (len(reg), merged))

    # 2. restore every registered ASIN that has no page on disk
    gen_pages.init(os.path.join(SITE, 'deals.html'))
    restored = 0
    unnamed = []
    failed = []
    for a in sorted(reg):
        if a in files:
            continue
        e = dict(reg[a])
        cat = e.get('cat') or 'other'
        if not (e.get('title') or '').strip():
            # لا نخترع اسم منتج: لو القسم معروف بنسمّي الصفحة بقسمها، ولو مش معروف
            # منعملش صفحة بعنوان ملهوش معنى — بنسجّلها وبنبلّغ عنها.
            if cat == 'other':
                unnamed.append(a)
                continue
            e['title'] = 'منتج من قسم ' + gen_pages.CAT.get(cat, gen_pages.CAT['other'])[0]
        pool = [(x, v['title']) for x, v in sorted(live_pool.items())
                if x != a and v.get('cat') == cat][:POOL]
        if len(pool) < POOL:
            seen = {x for x, _ in pool}
            for x, v in sorted(live_pool.items()):
                if x != a and x not in seen:
                    pool.append((x, v['title']))
                    seen.add(x)
                if len(pool) >= POOL:
                    break
        try:
            update.write_ended_page(a, e, pool, SITE)
            restored += 1
        except Exception as ex:
            failed.append('%s (%s)' % (a, ex.__class__.__name__))
    log('restored %d published pages as "العرض خلص" (%d live pages used as alternatives)'
        % (restored, len(live_pool)))
    if failed:
        log('FAILED to restore %d pages (build continues, the rest is unaffected): %s'
            % (len(failed), ', '.join(failed[:12])))
    if unnamed:
        log('skipped %d registered ASINs with no title and no known category '
            '(a made-up name is worse than a missing page): %s'
            % (len(unnamed), ', '.join(unnamed[:12])))

    # أي صفحة منتهية لازم تبقى noindex,follow — حتى اللي كتبها مولّد تاني.
    # الصفحة تفضل شغالة للزائر وبتنقل اللينكات الداخلية، بس جوجل مايفهرسهاش.
    forced = 0
    for f in sorted(os.listdir(PAGES)):
        if not f.endswith('.html'):
            continue
        path = os.path.join(PAGES, f)
        try:
            html = open(path, encoding='utf-8').read()
        except OSError:
            continue
        if 'class="ended-box"' not in html or 'noindex,follow' in html:
            continue
        new = re.sub(r'<meta name="robots" content="[^"]*">',
                     '<meta name="robots" content="noindex,follow">', html, count=1)
        if new == html:
            new = html.replace('<meta name="viewport"',
                               '<meta name="robots" content="noindex,follow">\n<meta name="viewport"', 1)
        if new != html:
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(new)
            forced += 1
    if forced:
        log('ended pages forced to noindex,follow: %d' % forced)

    # لينك داخلي لصفحة بتحوّل = عرض حي بيتحوّل لصفحة قسم. أي تحويل /p/ لعرض
    # لسه حي في الفيد بيتشال، والصفحة بترجع تخدم نفسها بدل ما تتخطى.
    redirects = os.path.join(SITE, '_redirects')
    feed_path = os.path.join(SITE, 'data', 'deals.json')
    if os.path.isfile(redirects) and os.path.isfile(feed_path):
        live_asins = set()
        try:
            with open(feed_path, encoding='utf-8') as fh:
                for row in json.load(fh).get('deals', []):
                    if isinstance(row, dict) and row.get('asin'):
                        live_asins.add(str(row['asin']).upper())
        except (OSError, ValueError):
            live_asins = set()
        if live_asins:
            kept = []
            dropped = 0
            with open(redirects, encoding='utf-8') as fh:
                for line in fh:
                    m = re.match(r'^/p/([A-Z0-9]{10})\s', line)
                    if m and m.group(1) in live_asins:
                        dropped += 1
                        continue
                    kept.append(line)
            if dropped:
                with open(redirects, 'w', encoding='utf-8') as fh:
                    fh.writelines(kept)
                log('redirects dropped for live deals: %d' % dropped)

    # بلوكات المنتجات في المقالات — بعد ما الفيد والصفحات اتحدثوا.
    feed_rows = []
    feed_file = os.path.join(SITE, 'data', 'deals.json')
    if os.path.isfile(feed_file):
        try:
            with open(feed_file, encoding='utf-8') as fh:
                _fd = json.load(fh)
            for row in (_fd.get('deals') or []):
                if not isinstance(row, dict):
                    continue
                a_ = str(row.get('asin', '')).upper()
                t_ = re.sub(r'\s+', ' ', str(row.get('title', ''))).strip()
                i_ = str(row.get('img', ''))
                if len(a_) == 10 and t_ and i_:
                    feed_rows.append({'asin': a_, 'title': t_, 'img': i_,
                                      'cat': str(row.get('cat', ''))})
        except (OSError, ValueError):
            feed_rows = []
    refresh_article_blocks(SITE, feed_rows)
    add_amazon_cta(SITE)
    sync_article_indexability(SITE)
    fix_brand_suffix(SITE)
    backfill_ended_titles(SITE)

    save_registry(reg)
    after = len({f[:-5] for f in os.listdir(PAGES) if f.endswith('.html')})
    log('product pages: %d before, %d after; registry: %d ASINs'
        % (before, after, len(reg)))


# ---------------------------------------------------------------------------
# بلوكات المنتجات في المقالات: تتحدّث من الفيد الحي على قاعدة مضاعفات ٤.
# ١٢ كارت لو العائلة فيها ١٢ منتج حي أو أكتر، ٨ لو ٨+، ٤ لو ٤+. وممنوع أي مقال
# ينزل عدد لينكاته: لو العائلة مش كفاية البلوك بيتساب زي ما هو وبيتكتب استثناء.
# ---------------------------------------------------------------------------
ART_START = '<!--ARTPRODUCTS:START-->'
ART_END = '<!--ARTPRODUCTS:END-->'
ART_CARD_RE = re.compile(
    r'<article class="deal" data-asin="([A-Z0-9]{10})">.*?'
    r'<img[^>]*src="([^"]*)"[^>]*alt="([^"]*)"[^>]*>.*?'
    r'<h2 class="deal-title live-title">([^<]*)</h2>', re.S)

ART_FAMILIES = {
    'adidas-shoes-guide': (['اديداس', 'adidas'], [], {'fashion'}),
    'men-sneakers-guide': (['سنيكر', 'sneaker', 'كوتشي', 'شوز', 'حذاء رياضي'],
                           [['رجال', 'رجالي']], {'fashion'}),
    'women-sneakers-guide': (['سنيكر', 'sneaker', 'كوتشي', 'شوز', 'حذاء رياضي'],
                             [['نساء', 'نسائي', 'للنساء']], {'fashion'}),
    'clothing-size-guide': (['تيشيرت', 'قميص', 'بنطلون', 'هودي', 'جاكيت', 'سويت شيرت'],
                            [], {'fashion'}),
    'tshirts-guide': (['تيشيرت', 'تيشرت', 'تي شيرت', 't-shirt', 't shirt', 'بولو', 'polo'],
                      [], {'fashion'},
                      ('داخلي', 'بنطلون', 'قميص نوم', 'بيجاما', 'حمالة', 'بنات', 'اطفال', 'أطفال', 'ولادي')),
    'kids-shoes-guide': (['حذاء', 'shoe', 'sneaker', 'كوتشي'],
                         [['اطفال', 'أطفال', 'kids', 'طفل', 'رضع']], None),
    'watches-guide': (['ساعة', 'watch'], [], None,
                      ('ذكية', 'smart watch', 'watch band', 'watch strap', 'kids', 'اطفال', 'أطفال')),
    'blender-guide': (['blender', 'خلاط'], [], None,
                      ('food processor', 'محضر')),
}


def _art_card(d):
    # card text = Arabic name (same helper as the H1); never English
    _ar = gen_pages.ar_name(d['asin'], d['title'], '') or d['title']
    d = dict(d, title=_ar)
    return ('\n<article class="deal" data-asin="%s">\n'
            '  <div class="deal-media"><img crossorigin="anonymous" src="%s" alt="%s"'
            ' width="300" height="300" loading="lazy" decoding="async"></div>\n'
            '  <div class="deal-body">\n'
            '    <h2 class="deal-title live-title">%s</h2>\n'
            '    <a class="btn btn-deal" href="/p/%s">شوف التفاصيل</a>\n'
            '  </div>\n</article>'
            % (d['asin'], d['img'], d['title'], d['title'], d['asin']))


def _art_target(available):
    if available >= 12:
        return 12
    if available >= 8:
        return 8
    if available >= 4:
        return 4
    return 0


def _page_dead(site, asin):
    """الصفحة هي الحكم: /p/<asin>.html اللي فيه ended-box = المنتج ميت."""
    return is_ended(os.path.join(site, 'p', asin + '.html'))


def _redirected_asins(site):
    path = os.path.join(site, '_redirects')
    out = set()
    if not os.path.isfile(path):
        return out
    try:
        with open(path, encoding='utf-8') as fh:
            for line in fh:
                m = re.match(r'^/p/([A-Z0-9]{10})\s', line)
                if m:
                    out.add(m.group(1))
    except OSError:
        return out
    return out


FEED_DEAD = set()


def refresh_article_blocks(site, feed_rows):
    if not feed_rows:
        return
    redirected = _redirected_asins(site)
    by_asin = {d['asin']: d for d in feed_rows}
    for slug, conf in sorted(ART_FAMILIES.items()):
        base, groups, cats = conf[0], conf[1], conf[2]
        excl = conf[3] if len(conf) > 3 else ()
        path = os.path.join(site, 'articles', slug + '.html')
        if not os.path.isfile(path):
            continue
        with open(path, encoding='utf-8') as fh:
            html = fh.read()
        a, b = html.find(ART_START), html.find(ART_END)
        if a < 0 or b < 0 or b < a:
            continue
        block = html[a:b]
        current = ART_CARD_RE.findall(block)
        cur = [c[0] for c in current]
        pool = []
        seen_titles = set()
        for c0 in current:
            k0 = re.sub(r'[0-9٠-٩.,]+', ' ', (c0[3] or c0[2] or '').lower())
            seen_titles.add(re.sub(r'\s+', ' ', k0).strip())
        for d in feed_rows:
            if d['asin'] in cur:
                continue
            if _page_dead(site, d['asin']):
                FEED_DEAD.add(d['asin'])
                continue
            if cats and d['cat'] not in cats:
                continue
            t = d['title'].lower()
            if excl and any(k.lower() in t for k in excl):
                continue
            if base and not any(k.lower() in t for k in base):
                continue
            if any(not any(k.lower() in t for k in g) for g in groups):
                continue
            key = re.sub(r'[0-9٠-٩.,]+', ' ', t)
            key = re.sub(r'\s+', ' ', key).strip()
            if key in seen_titles:
                continue
            seen_titles.add(key)
            pool.append(d)
        live_cur = [c for c in current
                    if c[0] not in redirected and not _page_dead(site, c[0])]
        dropped = len(current) - len(live_cur)
        available = len({c[0] for c in live_cur}) + len({d['asin'] for d in pool})
        if available < len(current):
            log('article block %s: %d dead card(s), %d live available (< %d) - exception, left as is'
                % (slug, dropped, available, len(current)))
            continue
        target = max(len(current), _art_target(available))
        cards = []
        for asin, img, alt, title in live_cur:
            d = by_asin.get(asin) or {'asin': asin, 'img': img,
                                      'title': re.sub(r'\s+', ' ', alt or title).strip()}
            cards.append(_art_card(d))
        added = 0
        for d in pool:
            if len(cards) >= target:
                break
            cards.append(_art_card(d))
            added += 1
        head = block.split(ART_START, 1)[1].split('<div class="deals-grid">')[0]
        new_block = (ART_START + head + '<div class="deals-grid">' + ''.join(cards)
                     + '\n  </div>\n</div>\n')
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(html[:a] + new_block + html[b:])
        log('article block %s %d -> %d cards (+%d, -%d dead)'
            % (slug, len(cur), len(cards), added, dropped))
    dead_feed = sum(1 for d in feed_rows if _page_dead(site, d['asin']))
    log('feed rows whose /p/ page is ended: %d of %d' % (dead_feed, len(feed_rows)))


THIN_MIN = 6
THIN_WORDS = 700


def _body_words(html):
    """كلمات المقال نفسه، من غير بلوك المنتجات ومن غير سكربتات.

    علامة ARTLIST بتتحط في <head> كـplaceholder، فالقص عليها كان بيقيس الهيد
    مش المقال. الأولوية لمنطقة المقال، والقصة على العلامة تبقى fallback.
    """
    a = html.find('class="article-head"')
    b = html.find('class="art-products"')
    if b < 0:
        b = html.find('<footer')
    if a > 0 and b > a:
        seg = html[a:b]
    else:
        cut = html.find(ART_START)
        seg = html[:cut] if cut > 0 else html
    seg = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', seg, flags=re.S)
    text = re.sub(r'<[^>]+>', ' ', seg)
    return len([w for w in text.split() if w.strip()])


def _has_content(html):
    """محتوى حقيقي: كلمات كفاية أو جدول بيانات (جداول المقاسات) في المقال نفسه."""
    if _body_words(html) >= THIN_WORDS:
        return True
    a = html.find('class="article-head"')
    b = html.find('class="art-products"')
    if b < 0:
        b = html.find('<footer')
    seg = html[a:b] if a > 0 and b > a else html
    return '<table' in seg


TRACKER = 'https://amazon-eg-price-tracker.mosaa31.workers.dev/api/product?asin='


def _tracker_title(asin):
    try:
        req = urllib.request.Request(TRACKER + asin,
                                     headers={'User-Agent': 'takhfidaty-build'})
        with urllib.request.urlopen(req, timeout=10) as res:
            data = json.loads(res.read().decode('utf-8'))
        return (data.get('title') or '').strip()
    except Exception:
        return ''


def backfill_ended_titles(site):
    """صفحة عرض منتهي عنوانها اسم براند وبس: نجيب الاسم الحقيقي من ال-tracker.

    بيشتغل مرة واحدة فعليًا: بعد أول بيلد مفيش صفحات براند-بس، فمفيش أي نداءات.
    """
    pdir = os.path.join(site, 'p')
    if not os.path.isdir(pdir):
        return 0
    fixed = 0
    for name in sorted(os.listdir(pdir)):
        if not name.endswith('.html'):
            continue
        path = os.path.join(pdir, name)
        try:
            with open(path, encoding='utf-8') as fh:
                body = fh.read()
        except OSError:
            continue
        if 'العرض خلص' not in body:
            continue
        m = re.search(r'<title>([^<]*)</title>', body)
        if not m:
            continue
        head = m.group(1).split('·')[0].strip()
        if not head or len(head) > 22 or len(head.split()) > 2:
            continue
        if re.search(r'[0-9٠-٩]', head):
            continue
        new = _tracker_title(name[:-5])
        if len(new) < 20 or new == head:
            continue
        esc_new = new.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        body2 = body.replace(
            m.group(0),
            '<title>%s · العرض خلص | تخفيضاتي</title>' % esc_new[:65 - len(' · العرض خلص | تخفيضاتي')].rstrip())
        body2 = re.sub(r'(<h1[^>]*>)[^<]*(</h1>)',
                       lambda mm: mm.group(1) + esc_new + mm.group(2),
                       body2, count=1)
        if body2 == body:
            continue
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(body2)
        fixed += 1
        log('ended page %s: %s -> %s' % (name[:-5], head, new[:36]))
        if fixed >= 200:
            break
    log('ended-page titles backfilled: %d' % fixed)
    return fixed


def fix_brand_suffix(site):
    """لاحقة البراند كانت مكتوبة «تخفيداتي» بالدال في صفحات اتولدت قديم — تتصلّح مرة واحدة."""
    bad = 'تخفيداتي'
    good = 'تخفيضاتي'
    fixed = 0
    for root, dirs, files in os.walk(site):
        for name in files:
            if not name.endswith('.html'):
                continue
            path = os.path.join(root, name)
            try:
                with open(path, encoding='utf-8') as fh:
                    body = fh.read()
            except OSError:
                continue
            if bad not in body:
                continue
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(body.replace(bad, good))
            fixed += 1
    if fixed:
        log('brand suffix fixed on %d page(s)' % fixed)
    return fixed


GO_WORKER = 'https://takhfidaty-go.mosaa31.workers.dev/go/'
AMZ_DP = 'https://www.amazon.eg/dp/'
AFF_TAG = 'takhfidaty00-21'


def amz_link(asin):
    return '%s%s?tag=%s' % (AMZ_DP, asin, AFF_TAG)


def add_amazon_cta(site):
    """زر سعر مباشر في كارت المقال.

    الزائر كان بيدوس مرتين (كارت → صفحة منتج → زر أمازون). الزر المباشر بيروح
    على نفس لينك الـworker المسجّل، ولينك صفحة المنتج بيفضل للتفاصيل.
    """
    art = os.path.join(site, 'articles')
    if not os.path.isdir(art):
        return 0
    changed = 0
    for name in sorted(os.listdir(art)):
        if not name.endswith('.html'):
            continue
        path = os.path.join(art, name)
        try:
            html = open(path, encoding='utf-8').read()
        except OSError:
            continue
        if AMZ_DP in html:
            continue

        def card(m):
            blk = m.group(0)
            a = re.search(r'data-asin="([A-Z0-9]{10})"', blk)
            if not a:
                return blk
            asin = a.group(1)
            old = '<a class="btn btn-deal" href="/p/%s">' % asin
            if old not in blk:
                return blk
            new = ('<a class="btn btn-deal" href="%s" target="_blank" '
                   'rel="nofollow sponsored noopener">شوف السعر على أمازون</a>'
                   '<a class="btn btn-outline" href="/p/%s">التفاصيل</a>'
                   % (amz_link(asin), asin))
            return re.sub(re.escape(old) + r'[^<]*</a>', new, blk, count=1)

        new_html = re.sub(r'<article class="deal" data-asin="[A-Z0-9]{10}">.*?</article>',
                          card, html, flags=re.S)
        if new_html != html:
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(new_html)
            changed += 1
    if changed:
        log('amazon CTA added to %d article page(s)' % changed)
    return changed


def sync_article_indexability(site):
    """صفحة بأقل من ٦ كروت حيّة = noindex. أول ما توصل ٦ ترجع index لوحدها."""
    art = os.path.join(site, 'articles')
    if not os.path.isdir(art):
        return 0, 0
    thin = back = 0
    for name in sorted(os.listdir(art)):
        if not name.endswith('.html') or name == 'index.html':
            continue
        path = os.path.join(art, name)
        try:
            with open(path, encoding='utf-8') as fh:
                html = fh.read()
        except OSError:
            continue
        if ART_START not in html:
            continue
        a, b = html.find(ART_START), html.find(ART_END)
        block = html[a:b] if b > a else ''
        asins = ART_CARD_RE.findall(block)
        live = sum(1 for c in asins
                   if not is_ended(os.path.join(site, 'p', c[0] + '.html')))
        dead = len(asins) - live
        # مقال بمحتوى حقيقي بيتفهرس دايمًا؛ قاعدة «الحيّ < ٦» للحالات الضعيفة بس.
        weak = live < THIN_MIN and not _has_content(html)
        want = ('noindex,follow' if weak
                else 'index,follow,max-image-preview:large')
        new = re.sub(r'<meta name="robots" content="[^"]*">',
                     '<meta name="robots" content="%s">' % want, html, count=1)
        if new == html:
            continue
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(new)
        if weak:
            thin += 1
            log('article %s noindex: %d live, %d dead'
                % (name[:-5], live, dead))
        else:
            back += 1
            log('article %s index: %d live, %d dead' % (name[:-5], live, dead))
    log('indexability: %d page(s) noindex, %d page(s) index' % (thin, back))
    return thin, back


def collapse_isolates(site):
    """2026-12-31 (main): علامات العزل المخفية بتتراكم كل بيلد (⁦⁦X⁩⁩) وبتتحسب في الطول،
    فالعنوان بيتقصّ بدري («خلاط نينجا 2»). الباس ده بيخلي كل مقطع لاتيني ملفوف مرة واحدة،
    وبيمشي على الناتج النهائي بعد كل المولّدات — فالتراكم ميقدرش يرجع."""
    pdir = os.path.join(site, 'p')
    if not os.path.isdir(pdir):
        return 0
    fixed = 0
    for name in sorted(os.listdir(pdir)):
        if not name.endswith('.html'):
            continue
        path = os.path.join(pdir, name)
        try:
            with open(path, encoding='utf-8') as fh:
                body = fh.read()
        except OSError:
            continue
        if '\u2066' not in body and '\u2069' not in body:
            continue
        new = re.sub('\u2066+', '\u2066', body)
        new = re.sub('\u2069+', '\u2069', new)
        new = new.replace('\u2066\u2069', '')
        if new == body:
            continue
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(new)
        fixed += 1
    log('isolate marks collapsed on %d page(s)' % fixed)
    return fixed


def strip_invalid_offers(site):
    """2026-12-31 (main): Offer بدون price/priceCurrency/availability = عنصر غير صالح عند جوجل.
    الصفحات اللي مش في فيد النهاردة مابتتولدش، فبتفضل شايلة الـoffers القديم. الباس ده بيمشي
    على الناتج النهائي وبشيل أي offers ناقص السعر — ويسيب أي offers كامل زي ما هو."""
    import json as _json
    pdir = os.path.join(site, 'p')
    if not os.path.isdir(pdir):
        return 0
    fixed = 0
    for name in sorted(os.listdir(pdir)):
        if not name.endswith('.html'):
            continue
        path = os.path.join(pdir, name)
        try:
            with open(path, encoding='utf-8') as fh:
                body = fh.read()
        except OSError:
            continue
        if '"offers"' not in body:
            continue
        changed = False
        for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', body, re.S):
            raw = m.group(1)
            if '"offers"' not in raw:
                continue
            try:
                data = _json.loads(raw)
            except ValueError:
                continue
            prod = data.get('mainEntity') if isinstance(data, dict) else None
            if not isinstance(prod, dict) or 'offers' not in prod:
                continue
            off = prod.get('offers')
            offs = off if isinstance(off, list) else [off]
            if all(isinstance(o, dict) and o.get('price') and o.get('priceCurrency') for o in offs):
                continue
            prod.pop('offers', None)
            body = body.replace(raw, _json.dumps(data, ensure_ascii=False))
            changed = True
        if changed:
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(body)
            fixed += 1
    log('invalid offers removed on %d page(s)' % fixed)
    return fixed


if __name__ == '__main__':
    main()
    # 2026-12-31 (main): آخر حاجة بتتكتب هي صفحات «العرض خلص»، وعنوانها محسوب لوحده،
    # فالتكرار بيظهر بعد الكتابة. الفحص الأخير بيمشي على الناتج نفسه وبيضمن
    # COUNT(*) == COUNT(DISTINCT title) على مستوى الموقع كله.
    import dedupe_titles
    dedupe_titles.run(sys.argv[1] if len(sys.argv) > 1 else 'site')
    # 2026-12-31 (main): آخر باس — بعد كل المولّدات — يشيل تكرار علامات العزل.
    collapse_isolates(sys.argv[1] if len(sys.argv) > 1 else 'site')
    # 2026-12-31 (main): /q/ و llms.txt بيتولّدوا من data/questions.json — مصدر واحد.
    import q_index
    q_index.run()
    # 2026-12-31 (main): ١٩٦ صفحة قديمة لسه شايلة offers ناقص السعر — بتتشال من الناتج.
    strip_invalid_offers(sys.argv[1] if len(sys.argv) > 1 else 'site')
    rename_nav_and_price_line(sys.argv[1] if len(sys.argv) > 1 else 'site')
    externalize_inline_css(sys.argv[1] if len(sys.argv) > 1 else 'site')
    link_articles_in_categories(sys.argv[1] if len(sys.argv) > 1 else 'site')
