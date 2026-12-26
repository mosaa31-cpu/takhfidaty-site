#!/usr/bin/env python3
"""تحديث بلوكات المنتجات جوه المقالات من الفيد الحي.

قاعدة العدد: مضاعفات ٤ — ١٢ لو العائلة فيها ١٢ منتج حي أو أكتر، ٨ لو ٨+، ٤ لو ٤+.
قاعدة صارمة: ممنوع أي مقال ينزل عدد لينكات المنتجات اللي فيه. لو العائلة مش كفاية،
البلوك بيتساب زي ما هو وبيتكتب في الاستثناءات.

الاستخدام: python scripts/article_products.py site
"""
import json
import os
import re
import sys

SITE = sys.argv[1] if len(sys.argv) > 1 else 'site'
ARTICLES = os.path.join(SITE, 'articles')
FEED = os.path.join(SITE, 'data', 'deals.json')

START = '<!--ARTPRODUCTS:START-->'
END = '<!--ARTPRODUCTS:END-->'

CARD_RE = re.compile(
    r'<article class="deal" data-asin="([A-Z0-9]{10})">.*?'
    r'<img[^>]*src="([^"]*)"[^>]*alt="([^"]*)"[^>]*>.*?'
    r'<h2 class="deal-title live-title">([^<]*)</h2>', re.S)


def norm(s):
    return re.sub(r'\s+', ' ', (s or '')).strip()


FAMILIES = {
    'adidas-shoes-guide': (['اديداس', 'adidas'], [], {'fashion'}),
    'men-sneakers-guide': (['سنيكر', 'sneaker', 'كوتشي', 'شوز', 'حذاء رياضي'],
                           [['رجال', 'رجالي']], {'fashion'}),
    'women-sneakers-guide': (['سنيكر', 'sneaker', 'كوتشي', 'شوز', 'حذاء رياضي'],
                             [['نساء', 'نسائي', 'للنساء']], {'fashion'}),
    'clothing-size-guide': (['تيشيرت', 'قميص', 'بنطلون', 'هودي', 'جاكيت', 'سويت شيرت'],
                            [], {'fashion'}),
}


def load_feed():
    with open(FEED, encoding='utf-8') as fh:
        data = json.load(fh)
    deals = data.get('deals', data if isinstance(data, list) else [])
    out = []
    for d in deals:
        if not isinstance(d, dict):
            continue
        asin = str(d.get('asin', '')).upper()
        title = norm(str(d.get('title', '')))
        img = str(d.get('img', ''))
        cat = str(d.get('cat', ''))
        if len(asin) == 10 and title and img:
            out.append({'asin': asin, 'title': title, 'img': img, 'cat': cat})
    return out


def matches(deal, base, groups, cats):
    if cats and deal['cat'] not in cats:
        return False
    t = deal['title'].lower()
    if base and not any(k.lower() in t for k in base):
        return False
    for group in groups:
        if not any(k.lower() in t for k in group):
            return False
    return True


def card_html(deal):
    return ('\n<article class="deal" data-asin="%s">\n'
            '  <div class="deal-media"><img crossorigin="anonymous" src="%s" alt="%s"'
            ' width="300" height="300" loading="lazy" decoding="async"></div>\n'
            '  <div class="deal-body">\n'
            '    <h2 class="deal-title live-title">%s</h2>\n'
            '    <a class="btn btn-deal" href="/p/%s">شوف التفاصيل</a>\n'
            '  </div>\n</article>'
            % (deal['asin'], deal['img'], deal['title'], deal['title'], deal['asin']))


def target_for(available):
    if available >= 12:
        return 12
    if available >= 8:
        return 8
    if available >= 4:
        return 4
    return 0


def main():
    if not os.path.isfile(FEED):
        print('article-products: no feed at %s' % FEED)
        return
    feed = load_feed()
    by_asin = {d['asin']: d for d in feed}
    changed = 0
    for slug, (base, groups, cats) in sorted(FAMILIES.items()):
        path = os.path.join(ARTICLES, slug + '.html')
        if not os.path.isfile(path):
            print('article-products: %s missing' % slug)
            continue
        with open(path, encoding='utf-8') as fh:
            html = fh.read()
        a = html.find(START)
        b = html.find(END)
        if a < 0 or b < 0 or b < a:
            print('article-products: %s has no block markers - left alone' % slug)
            continue
        block = html[a:b]
        current = CARD_RE.findall(block)
        cur_asins = [c[0] for c in current]
        pool = [d for d in feed if matches(d, base, groups, cats)
                and d['asin'] not in cur_asins]
        available = len(set(cur_asins)) + len({d['asin'] for d in pool})
        target = target_for(available)
        if target == 0 or target <= len(cur_asins):
            print('article-products: %s kept at %d cards (pool %d) - exception'
                  % (slug, len(cur_asins), available))
            continue
        cards = []
        for asin, img, alt, title in current:
            deal = by_asin.get(asin) or {'asin': asin, 'img': img,
                                         'title': norm(alt or title)}
            cards.append(card_html(deal))
        added = 0
        for deal in pool:
            if len(cards) >= target:
                break
            cards.append(card_html(deal))
            added += 1
        head = block.split(START, 1)[1].split('<div class="deals-grid">')[0]
        new_block = START + head + '<div class="deals-grid">' + ''.join(cards) + '\n  </div>\n</div>\n'
        html = html[:a] + new_block + html[b:]
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(html)
        changed += 1
        print('article-products: %s %d -> %d cards (+%d)'
              % (slug, len(cur_asins), len(cards), added))
    print('article-products: %d article(s) updated' % changed)


if __name__ == '__main__':
    main()
