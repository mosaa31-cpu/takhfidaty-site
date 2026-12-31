#!/usr/bin/env python3
"""عرض اليوم على الرئيسية: بلوك بيتولّد في البيلد، مش مكتوب بإيد.

قبل كده `<section id="deal-of-day">` كان مكتوب يدوي في site/index.html ومفيش أي حاجة
بتحدّثه، فبعد يوم واحد بقى بيعرض منتج مبيعاته خلصت. الملف ده بيبنيه من أعلى عرض
**متحقق** (نفس ترتيب /best: السعر النهاردة أقل من أعلى سعر رصدناه)، ولو مفيش عرض
صالح **بيشيله** بدل ما يعرض حاجة قديمة.

الفيد العام مافيهوش سعر ولا نسبة (بقرار: مفيش سعر ولا نسبة في أي حاجة عامة)، فالاختيار
بياخد ترتيبه من data/prices.json اللي البوت بيرصده، والبلوك نفسه بيتكتب بلا سعر وبلا نسبة.
"""
import hashlib
import html
import json
import os
import re

SECTION_ID = 'deal-of-day'


def _bp():
    import best_picks
    return best_picks


def pick():
    """أعلى عرض متحقق. يرجّع (asin, deals_map) أو (None, {})."""
    try:
        bp = _bp()
        days = bp.load_prices()
        deals, _ = bp.live_deals()
        if not days or not deals:
            return None, {}
        picked = bp.rank(days, deals)
        if not picked:
            return None, {}
        # 2026-12-31 (main): «عرض اليوم» لازم يتغير. الترتيب ثابت (أعلى نسبة مؤكدة)، فلو
        # خدنا الأول كل يوم الصفحة بتتجمّد على نفس المنتج. بنختار من أعلى 3 ببذرة من تاريخ
        # آخر قراءة — نفس اليوم = نفس المنتج لكل الزوار، ويوم جديد = منتج تاني.
        top = picked[:3]
        seed = int(hashlib.sha256(str(sorted(days)[-1]).encode()).hexdigest()[:8], 16)
        return top[seed % len(top)], deals
    except Exception:
        return None, {}


def _name(asin, deal):
    try:
        return _bp().clean_name(asin, deal, _bp().arabic_titles())
    except Exception:
        return str(deal.get('title') or asin).strip()


def _short(name, n=64):
    """اسم قصير للبلوك: أول مقطع قبل الفاصلة، وبحد أقصى ٦٤ حرف على كلمة كاملة."""
    name = re.sub(r'\s+', ' ', str(name or '')).strip()
    head = name.split('،')[0].strip()
    if len(head) >= 12:
        name = head
    if len(name) > n:
        cut = name[:n].rsplit(' ', 1)[0].strip()
        name = (cut or name[:n]).rstrip('،.') + '…'
    return name


def _img(deal):
    for k in ('img', 'image'):
        v = str(deal.get(k) or '')
        if v.startswith('http'):
            return v
    return ''


def build(asin, deal):
    name = _short(_name(asin, deal))
    try:
        cat = _bp().CATS.get(deal.get('cat') or '', '')
    except Exception:
        cat = ''
    cat_line = ('من قسم %s. ' % html.escape(cat)) if cat else ''
    img = _img(deal)
    img_tag = ('  <img src="%s" alt="%s" width="96" height="96" loading="eager" decoding="async">\n'
               % (html.escape(img), html.escape(name))) if img else ''
    return (
        '<section id="%s" aria-label="عرض اليوم">\n'
        '%s'
        '  <div class="dod-body">\n'
        '    <h2>عرض اليوم: %s</h2>\n'
        '    <p>%sالتفاصيل والسعر على صفحة المنتج، والسعر بيتغير على أمازون. '
        '<a href="/p/%s">تفاصيل المنتج</a></p>\n'
        '    <div class="dod-actions"><a class="btn btn-primary" href="/p/%s">شوف العرض</a></div>\n'
        '  </div>\n'
        '</section>'
    ) % (SECTION_ID, img_tag, html.escape(name), cat_line, asin, asin)


def inject(site):
    """يحط البلوك في site/index.html، أو يشيله لو مفيش عرض صالح. يرجّع (حالة, asin)."""
    p = os.path.join(site, 'index.html')
    if not os.path.exists(p):
        return 'no_index', None
    h = open(p, encoding='utf-8').read()
    m = re.search(r'<section id="%s".*?</section>' % SECTION_ID, h, re.S)
    asin, deals = pick()
    if not asin:
        if m:
            open(p, 'w', encoding='utf-8').write(h[:m.start()] + h[m.end():])
            return 'removed', None
        return 'empty', None
    block = build(asin, deals.get(asin) or {})
    if m:
        if h[m.start():m.end()] == block:
            return 'same', asin
        h = h[:m.start()] + block + h[m.end():]
    else:
        k = h.find('<main')
        if k < 0:
            return 'no_main', None
        k = h.find('>', k) + 1
        h = h[:k] + '\n' + block + h[k:]
    open(p, 'w', encoding='utf-8').write(h)
    return 'written', asin


if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print(inject(os.path.join(root, 'site')))
