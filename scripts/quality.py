#!/usr/bin/env python3
"""قاعدة عرض واحدة للمنتجات على الموقع.

منتج ميتعرضش في أي كارت ولا ياخد صفحة لو:
- عنوانه أقل من ٣ كلمات (يعني اسم براند بس، زي "Yabely")
- قسمه "تاني/other" (يعني التصنيف مش معروف)
- مفيش له صورة
"""

import re


def words(title):
    return len([w for w in re.split(r'\s+', (title or '').strip()) if w])


def ok(d):
    title = (d.get('title') or '').strip()
    if words(title) < 3:
        return False
    if (d.get('cat') or 'other') == 'other':
        return False
    if not (d.get('img') or '').strip():
        return False
    return bool(re.fullmatch(r'[A-Z0-9]{10}', (d.get('asin') or '').strip().upper()))


def split(deals):
    """Return (displayable, dropped)."""
    good, bad = [], []
    for d in deals:
        (good if ok(d) else bad).append(d)
    return good, bad
