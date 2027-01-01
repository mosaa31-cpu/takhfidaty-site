#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بند امتثال (main، ١/١): ممنوع أي وعد بتنبيه سعري على صفحات الموقع.

اتفاقية Amazon Associates بتمنع مواقع تتبع الأسعار والتنبيهات السعرية من غير
موافقة مكتوبة. الصفحة `how-to-use-amazon-deals` كانت بتقول للمستخدم:
«فعّل راقب السعر على الموقع عندنا، وهنبعتلك أول ما السعر ينزل».

البديل بيوصف اللي بنعمله فعلًا: بنعرض العروض الحالية، والمستخدم بيقارن السعر.

اللي مش بيتلمس: نصح للمستخدم إنه يراقب السعر بنفسه («راقب السعر أسبوعين قبل
الموسم»)، وسطر النفي في `about` («مفيش تنبيهات أسعار»)، وإشعارات قناة تليجرام.

بتتنفذ من scripts/update.py في آخر main() — idempotent.
"""

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')

# (نمط، بديل) — بيتطبق على كل صفحات الموقع
RULES = (
    # الجدول: خلية «راقب السعر» + خلية الوعد
    (r'<td>\s*فعّل «راقب السعر» على الموقع عندنا\s*</td><td>\s*وهنبعتلك أول ما السعر ينزل\.?\s*</td>',
     '<td>شوف العروض الحالية على الموقع</td><td>وقارن السعر قبل ما تشتري.</td>'),
    # نفس الجملة في قايمة
    (r'فعّل «راقب السعر» على الموقع عندنا،?\s*وهنبعتلك أول ما السعر ينزل\.?',
     'شوف العروض الحالية على الموقع، وقارن السعر قبل ما تشتري.'),
    # أي صيغة تانية بنفس المعنى
    (r'هنبعتلك أول ما السعر ينزل\.?', 'وقارن السعر قبل ما تشتري.'),
    (r'هنبعتلك أول ما سعره ينزل\.?', 'وقارن السعر قبل ما تشتري.'),
    (r'هنبلغك أول ما السعر ينزل\.?', 'وقارن السعر قبل ما تشتري.'),
    (r'هتوصلك رسالة أول ما السعر ينزل\.?', 'قارن السعر قبل ما تشتري.'),
)

# ملفات مش بتتلمس أصلًا
SKIP = ('about.html',)


def scrub(verbose=False):
    changed = 0
    total_hits = 0
    touched = []
    for root, _dirs, files in os.walk(SITE):
        for name in files:
            if not name.endswith(('.html', '.json', '.txt')):
                continue
            if name in SKIP:
                continue
            path = os.path.join(root, name)
            try:
                text = open(path, encoding='utf-8').read()
            except (OSError, UnicodeDecodeError):
                continue
            before = text
            hits = 0
            for pat, rep in RULES:
                text, n = re.subn(pat, rep, text)
                hits += n
            if text != before:
                open(path, 'w', encoding='utf-8').write(text)
                changed += 1
                total_hits += hits
                touched.append((os.path.relpath(path, SITE), hits))
    if verbose:
        for p, n in touched:
            print('scrubbed', p, n)
        print('files=%d replacements=%d' % (changed, total_hits))
    return changed, total_hits


if __name__ == '__main__':
    scrub(verbose=True)
