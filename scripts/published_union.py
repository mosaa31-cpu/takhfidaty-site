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

import json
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

    save_registry(reg)
    after = len({f[:-5] for f in os.listdir(PAGES) if f.endswith('.html')})
    log('product pages: %d before, %d after; registry: %d ASINs'
        % (before, after, len(reg)))


if __name__ == '__main__':
    main()
