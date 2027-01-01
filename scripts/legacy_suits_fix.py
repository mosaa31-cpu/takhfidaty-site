# -*- coding: utf-8 -*-
"""2027-01-01 (main/Ahmed): آخر ٣٢ صفحة كانت لسه شايلة قالب «لمين مناسب» القديم
(سطري احتياج القسم ملزوقين)، لأنها صفحات soft-hidden مش بتتولّد من جديد في كل بناء.
السكربت ده بيستبدل النص القديم بفقرة مولّدة بنفس دالة suits_for، وبيعتمد على
الـASIN في اسم الملف + العنوان من <title> + القسم من أول لينك /c/.
Idempotent: مبيلمسش أي فقرة مش من القوالب القديمة بالظبط.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import gen_pages as G  # noqa: E402

PARA = re.compile(r'(<h2>لمين مناسب</h2><p>)(.*?)(</p>)', re.S)
TITLE = re.compile(r'<title>(.*?)\s*\|\s*تخفيضاتي</title>', re.S)
CATLINK = re.compile(r'href="/c/([a-z0-9-]+)"')


def legacy_set():
    out = set()
    for _cat, v in G.CAT.items():
        suits = v[2]
        if isinstance(suits, list) and suits:
            out.add(re.sub(r'\s+', ' ', ' '.join(s.strip() for s in suits)).strip())
    return out


def run():
    legacy = legacy_set()
    fixed = 0
    scanned = 0
    for path in glob.glob('site/p/*.html'):
        asin = os.path.basename(path)[:-5]
        try:
            html = open(path, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        m = PARA.search(html)
        if not m:
            continue
        scanned += 1
        cur = re.sub(r'\s+', ' ', m.group(2)).strip()
        if cur not in legacy:
            continue
        tm = TITLE.search(html)
        title = tm.group(1).strip() if tm else ''
        cm = CATLINK.search(html)
        cat = cm.group(1) if cm and cm.group(1) in G.CAT else 'other'
        try:
            from suits_gen import suits_for
            new = suits_for(title, cat, asin)
        except Exception:
            new = ''
        if not new or new.strip() == cur:
            continue
        html = html[:m.start(2)] + new + html[m.end(2):]
        open(path, 'w', encoding='utf-8').write(html)
        fixed += 1
    print('legacy-suits: scanned %d, fixed %d' % (scanned, fixed))
    return fixed


if __name__ == '__main__':
    run()
