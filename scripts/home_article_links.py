#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضيف روابط المقالات الموسّعة في السطر اللي تحت الهيدر في الرئيسية.

السبب (main، ١/١): الرئيسية بترتب #١ و#٢ على «عروض امازون مصر»، بس كان فيها لينك
مقال واحد. المقالات اللي وسّعناها مش بتاخد أي سلطة من أقوى صفحة عندنا.

نفس الستايل الموجود: فقرة فيها <a> مفصولة بـ · — مفيش كلاس جديد ومفيش تصميم.
idempotent: لو اللينك موجود، مش بيتضاف تاني.
"""

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'site', 'index.html')

# (slug, نص اللينك) — الترتيب زي ما هيظهر
LINKS = (
    ('first-amazon-order', 'أول طلب من أمازون مصر'),
    ('amazon-cash-on-delivery', 'الدفع عند الاستلام'),
    ('amazon-installments', 'التقسيط على أمازون'),
    ('amazon-shipping-fees', 'مصاريف الشحن'),
    ('amazon-coupon-how', 'الكوبونات'),
    ('latest-amazon-discounts', 'إزاي تعرف الخصم الحقيقي'),
    ('how-to-use-amazon-deals', 'إزاي تستخدم صفحة العروض'),
    ('amazon-best-sellers', 'الأكثر مبيعًا'),
    ('amazon-disadvantages', 'عيوب الشراء من أمازون'),
    ('amazon-sale-months', 'مواسم العروض'),
)

MARK = 'style="margin:10px 0 14px;font-size:15px"'


def apply(verbose=False):
    if not os.path.exists(INDEX):
        return 0
    with open(INDEX, encoding='utf-8') as fh:
        h = fh.read()
    m = re.search(r'<p ' + re.escape(MARK) + r'>(.*?)</p>', h, re.S)
    if not m:
        if verbose:
            print('home_article_links: paragraph not found, skipped')
        return 0
    inner = m.group(1)
    added = []
    for slug, label in LINKS:
        if '/articles/%s"' % slug in inner:
            continue
        added.append('<a href="/articles/%s">%s</a>' % (slug, label))
    if not added:
        if verbose:
            print('home_article_links: nothing to add')
        return 0
    inner = inner.rstrip()
    if not inner.endswith('</a>'):
        inner += ' '
    inner = inner + ' · ' + ' · '.join(added)
    h = h[:m.start(1)] + inner + h[m.end(1):]
    with open(INDEX, 'w', encoding='utf-8') as fh:
        fh.write(h)
    if verbose:
        print('home_article_links: added %d links' % len(added))
    return len(added)


if __name__ == '__main__':
    apply(verbose=True)
