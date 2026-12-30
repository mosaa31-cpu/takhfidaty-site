"""منتج واحد = كارت واحد.

الفيد بيجيب نفس المنتج بأكتر من ASIN (مقاسات/ألوان) بنفس العنوان بالحرف،
فالقسم كان بيعرض نفس الحذاء ٣ مرات. الموديول ده بيلمّ الصفوف دي في كارت واحد.

قواعد:
- التطبيع بيشيل التشكيل والعلامات والأرقام (المقاسات) من العنوان.
- الكارت اللي بيفضل هو اللي عليه أكبر نزول في السعر خلال آخر ٧ أيام (من
  data/prices.json). النسبة دي داخلية بس — مفيش سعر أو نسبة خصم بتتعرض على الموقع.
- مفيش صفوف بتتشال من الفيد ولا صفحات منتجات بتتشال: ده فلتر للكروت بس.
"""
import json
import os
import re
import unicodedata

_AR_DIACRITICS = re.compile(r'[\u064b-\u0652\u0640]')
_NON_WORD = re.compile(r'[^\w\u0600-\u06ff]+')
_DIGITS = re.compile(r'\d+')


def key(title):
    """مفتاح التجميع: عنوان مطبَّع من غير تشكيل ولا علامات ولا أرقام."""
    t = unicodedata.normalize('NFKC', title or '')
    t = _AR_DIACRITICS.sub('', t).lower()
    t = _NON_WORD.sub(' ', t)
    t = _DIGITS.sub(' ', t)
    return re.sub(r'\s+', ' ', t).strip()


def _drop_ratios(path, window=7):
    """أكبر نزول سعري لكل ASIN في آخر أيام، نسبة من 0 لـ1 (داخلية، مش بتتعرض)."""
    try:
        with open(path, encoding='utf-8') as fh:
            days = (json.load(fh) or {}).get('days') or {}
    except (OSError, ValueError):
        return {}
    dates = sorted(days)[-window:]
    out = {}
    for a in {asin for d in dates for asin in days[d]}:
        vals = [days[d][a] for d in dates if a in days[d] and days[d][a]]
        if len(vals) < 2:
            continue
        hi, lo = max(vals), min(vals)
        if hi > 0:
            out[a] = (hi - lo) / hi
    return out


def unique(deals, prices_path=None):
    """يرجّع (الصفوف بعد التجميع، عدد الصفوف اللي اتشالت)."""
    ratios = _drop_ratios(prices_path) if prices_path else {}
    best = {}
    order = []
    for d in deals or []:
        k = key(d.get('title'))
        a = (d.get('asin') or '').strip().upper()
        if not k or not a:
            order.append((None, d))
            continue
        cur = best.get(k)
        if cur is None:
            best[k] = d
            order.append((k, d))
            continue
        if ratios.get(a, 0) > ratios.get((cur.get('asin') or '').upper(), 0):
            best[k] = d
            order = [(kk, d if kk == k else dd) for kk, dd in order]
    kept = [d for k, d in order if k is None or best.get(k) is d]
    dropped = len(deals or []) - len(kept)
    return kept, dropped
