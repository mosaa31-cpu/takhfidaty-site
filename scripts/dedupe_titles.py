#!/usr/bin/env python3
"""عنوان واحد لكل صفحة — فحص أخير على الناتج النهائي، مش على النية.

الصفحات بتتكتب من أكتر من سكربت (update.py للعروض الحية، published_union.py
لصفحات «العرض خلص»)، وكل واحد بيحسب عنوانه لوحده، فالتكرار بيظهر بعد الكتابة
مش قبلها. السكربت ده بيمشي على `site/**/*.html` بعد ما كل حاجة تتكتب، وبيزوّد
لكل صفحة مكررة حاجة تفرّقها: الموديل اللاتيني لو موجود في الاسم، وإلا أول كلمة
بتفرّق المنتج عن اللي زيه، وإلا رقم الصفحة. الفاصل « · » قبل لاحقة الموقع.

كل عنوان لازم يبقى فريد: COUNT(*) == COUNT(DISTINCT title) في الآخر.
"""
import html
import os
import re
import sys

SITE_SUFFIX = ' | تخفيضاتي'
# خطوة التطبيع في الوركفلو بتحوّل الأرقام الهندية بعدنا، فبنطبع الأرقام الغربية هنا
# عشان المقارنة تحصل على نفس الشكل اللي المستخدم هيشوفه.
DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', '01234567890123456789')
TITLE_RE = re.compile(r'<title[^>]*>(.*?)</title>', re.S)
H1_RE = re.compile(r'<h1[^>]*>(.*?)</h1>', re.S)
TAGS = re.compile(r'<[^>]+>')


def _text(s):
    return ' '.join(html.unescape(TAGS.sub(' ', s or '')).split())


def _base(title):
    """العنوان من غير لاحقة الموقع."""
    return title[:-len(SITE_SUFFIX)] if title.endswith(SITE_SUFFIX) else title


def _disambiguator(name, taken):
    """أول حاجة تفرّق الصفحة: موديل لاتيني، وبعده أول كلمة مشتركة مش موجودة في الباقي."""
    m = re.search(r'[A-Za-z]{0,6}\d[A-Za-z0-9\-]{1,14}', name or '')
    if m and re.search(r'[A-Za-z]', m.group(0)) and m.group(0) not in taken:
        return m.group(0)
    for w in (name or '').split():
        w = w.strip('،,.·')
        if len(w) >= 3 and not re.fullmatch(r'[\d.,]+', w) and w not in taken:
            return w
    return ''


def run(site_dir='site'):
    pages = {}
    for root, _dirs, files in os.walk(site_dir):
        for fn in files:
            if not fn.endswith('.html'):
                continue
            p = os.path.join(root, fn)
            try:
                with open(p, encoding='utf-8') as fh:
                    head = fh.read()
            except (OSError, UnicodeDecodeError):
                continue
            m = TITLE_RE.search(head)
            if m:
                pages[p] = (m.group(1).strip(), head)
    before_total = len(pages)
    before_distinct = len({t for t, _ in pages.values()})
    groups = {}
    for p, (t, _h) in pages.items():
        groups.setdefault(t, []).append(p)
    dups = {t: ps for t, ps in groups.items() if len(ps) > 1}
    # العنوان النهائي بيتحسب لكل الصفحات الأول في مجموعة واحدة، عشان ما نكتبش عنوان
    # بيصطدم بعنوان صفحة تانية في نفس اللحظة.
    used = {t for t, ps in groups.items() if len(ps) == 1}
    fixed = 0
    for t, paths in sorted(dups.items()):
        for idx, p in enumerate(paths):
            m = H1_RE.search(pages[p][1])
            name = _text(m.group(1)) if m else _base(t)
            base = _base(t)
            suffix = SITE_SUFFIX if t.endswith(SITE_SUFFIX) else ''
            options = []
            mt = re.search(r'[A-Za-z]{0,6}\d[A-Za-z0-9\-]{1,14}', name or '')
            if mt and re.search(r'[A-Za-z]', mt.group(0)):
                options.append(mt.group(0))
            for w in (name or '').split():
                w = w.strip('،,.·')
                if len(w) >= 3 and not re.fullmatch(r'[\d.,]+', w) and w not in options:
                    options.append(w)
            base = base.translate(DIGITS)
            new = ''
            for opt in options:
                cand = base + ' · ' + opt.translate(DIGITS) + suffix
                if cand not in used:
                    new = cand
                    break
            if not new:
                n = idx + 1
                while base + ' · ' + str(n) + suffix in used:
                    n += 1
                new = base + ' · ' + str(n) + suffix
            used.add(new)
            if new == t:
                continue
            body = TITLE_RE.sub(lambda mm: '<title>%s</title>' % html.escape(new, quote=False),
                                pages[p][1], count=1)
            with open(p, 'w', encoding='utf-8') as fh:
                fh.write(body)
            pages[p] = (new, body)
            fixed += 1
    after_total = len(pages)
    after_distinct = len({t for t, _ in pages.values()})
    print('titles: pages=%d distinct_before=%d dup_groups=%d fixed=%d distinct_after=%d'
          % (before_total, before_distinct, len(dups), fixed, after_distinct))
    if after_total != after_distinct:
        print('::error::still %d duplicate titles' % (after_total - after_distinct))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(run(sys.argv[1] if len(sys.argv) > 1 else 'site'))
