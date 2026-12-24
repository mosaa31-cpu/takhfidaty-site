#!/usr/bin/env python3
"""قاعدة عرض واحدة للمنتجات على الموقع.

منتج ميتعرضش في أي كارت ولا ياخد صفحة لو:
- عنوانه أقل من ٣ كلمات (يعني اسم براند بس، زي "Yabely")
- قسمه "تاني/other" (يعني التصنيف مش معروف)
- مفيش له صورة
"""

import concurrent.futures
import json
import os
import re
import time
import urllib.error
import urllib.request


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


def pageable(deals):
    """كل منتج له ASIN سليم وصورة — بيتولّد له صفحة حتى لو عنوانه قصير أو قسمه "تاني".

    قاعدة العرض (ok) بتفضل للكروت والصفحة الرئيسية. الصفحة نفسها بتتولّد لكل
    منتج حقيقي عشان أي لينك اتنشر قبل كده ما يديش 404.
    """
    out = []
    seen = set()
    for d in deals:
        a = (d.get('asin') or '').strip().upper()
        if not re.fullmatch(r'[A-Z0-9]{10}', a) or a in seen:
            continue
        if not (d.get('img') or '').strip():
            continue
        seen.add(a)
        out.append(d)
    return out


def split(deals):
    """Return (displayable, dropped)."""
    good, bad = [], []
    for d in deals:
        (good if ok(d) else bad).append(d)
    return good, bad


# ---------- صور المنتجات ----------

def _status(url, timeout=10):
    try:
        req = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0  # network problem, not a verdict


def check_images(deals, cache_path, ttl_days=7, workers=12):
    """ASINs whose image is gone (404/410). Results are cached for a week.

    Only a clear 404/410 counts as broken: timeouts, 403 and 5xx keep the product.
    """
    cache = {}
    try:
        cache = json.load(open(cache_path, encoding='utf-8'))
    except Exception:
        cache = {}
    now = int(time.time())
    todo = []
    for d in deals:
        a = (d.get('asin') or '').strip().upper()
        u = (d.get('img') or '').strip()
        if not u:
            continue
        c = cache.get(a)
        if c and c.get('url') == u and now - int(c.get('at') or 0) < ttl_days * 86400:
            continue
        todo.append((a, u))

    if todo:
        def one(pair):
            a, u = pair
            return a, u, _status(u)

        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
            for a, u, code in ex.map(one, todo):
                cache[a] = {'url': u, 'code': code, 'at': now}

        os.makedirs(os.path.dirname(cache_path), exist_ok=True)
        json.dump(cache, open(cache_path, 'w', encoding='utf-8'), ensure_ascii=False)

    broken = set()
    for d in deals:
        a = (d.get('asin') or '').strip().upper()
        c = cache.get(a)
        if c and c.get('code') in (404, 410):
            broken.add(a)
    return broken
