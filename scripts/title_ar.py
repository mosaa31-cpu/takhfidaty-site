#!/usr/bin/env python3
"""تخفيضاتي — أسماء المنتجات بالعربي.

Three sources, in order, and every one of them is fail-safe:
  1. the bot API (real Arabic for products that went through Telegram),
  2. the repo cache in data/title_ar.json, so a title is translated once,
  3. a keyless machine translation (Google gtx, MyMemory as a backup),
     capped at MAX_PER_BUILD requests per build.

Nothing in here may stop a build: any failure returns the original title.
"""

import atexit
import datetime
import json
import os
import re
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CACHE = os.path.join(ROOT, 'data', 'title_ar.json')
CACHE_ASIN = os.path.join(ROOT, 'data', 'title_ar_asin.json')
SITE_MAP = os.path.join(ROOT, os.environ.get('TK_SITE', 'site'), 'assets', 'title_ar.json')

TRACKER = 'https://amazon-eg-price-tracker.mosaa31.workers.dev/api/product?asin='
GTX = 'https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=ar&dt=t&q='
MYMEMORY = 'https://api.mymemory.translated.net/get?langpair=en%7Car&q='
UA = {'user-agent': 'takhfidaty-build'}

MAX_PER_BUILD = 60          # the free services must never see a flood
MAX_FAILS = 6               # consecutive misses and we stop calling out this build
MAX_LEN = 110               # machine output is clipped at a whole word, never mid-word
AR = re.compile(r'[\u0600-\u06FF]')
LATIN = re.compile(r'[A-Za-z]{3,}')
TAGS = re.compile(r'<[^>]+>')

MANUAL = {
    # Amazon titles that carry a stray token after the Arabic name; the shopper
    # does not need "5SHOES" or a warehouse code. Brand and model names stay.
    'حذاء الجري جالكسي 8 للنساء من اديداس، أبيض، 5SHOES':
        'حذاء الجري جالكسي 8 للنساء من اديداس، أبيض',
    'ديجافو بوت بطول الكاحل للنساء GER-DVTS-015':
        'ديجافو بوت بطول الكاحل للنساء',
}

JUNK = re.compile(r'[\u0400-\u04FF\u0590-\u05FF\u3000-\u9FFF\uAC00-\uD7AF\uFFFD]')


_cache = None
_budget = MAX_PER_BUILD
_fails = 0
_dirty = False


def _load():
    global _cache
    if _cache is not None:
        return _cache
    try:
        with open(CACHE, encoding='utf-8') as f:
            data = json.load(f)
        data = data if isinstance(data, dict) else {}
        # a character from another script means corruption, not a name
        _cache = dict((k, v) for k, v in data.items()
                      if isinstance(v, dict) and not JUNK.search(str(v.get('ar') or '')))
    except Exception:
        _cache = {}
    return _cache


def _get(url, timeout=8):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode('utf-8', 'replace'))


def _gtx(text):
    j = _get(GTX + urllib.parse.quote(text))
    return ''.join(p[0] for p in (j[0] or []) if p and p[0]).strip()


def _mymemory(text):
    j = _get(MYMEMORY + urllib.parse.quote(text))
    return str((j.get('responseData') or {}).get('translatedText') or '').strip()


def _clip(text, limit=MAX_LEN):
    text = ' '.join(text.split())
    if len(text) <= limit:
        return text
    cut = text[:limit]
    if ' ' in cut:
        cut = cut[:cut.rfind(' ')]
    return cut.rstrip(' -،,.;:') + '…'


def _good(out):
    """A translation worth shipping: real Arabic, not a half-translated line."""
    out = TAGS.sub(' ', str(out or '')).strip()
    if not out or not AR.search(out) or JUNK.search(out):
        return ''
    letters = [c for c in out if c.isalpha()]
    if not letters:
        return ''
    share = sum(1 for c in letters if AR.match(c)) / float(len(letters))
    if share < 0.6:            # brand names in Latin are fine; an English line is not
        return ''
    return _clip(out)


def _store(title, ar, src):
    global _dirty
    _load()[title] = {'ar': ar, 'en': title, 'src': src,
                      'at': datetime.date.today().isoformat()}
    _dirty = True
    return ar


_LATIN_RUN = re.compile(r"[A-Za-z0-9][A-Za-z0-9&+./'\u2019-]*(?:[ ][A-Za-z0-9][A-Za-z0-9&+./'\u2019-]*)*")


def bidi(text):
    """Isolate every Latin/number run so an Arabic name keeps its word order.

    Without the isolates a brand inside an Arabic name gets reordered by the
    browser's bidi algorithm and the words come out scrambled.
    """
    # idempotent: العلامات القديمة بتتشال قبل اللف، وإلا كل بيلد بيلفّ اللفة
    # اللي قبلها تاني (⁦X⁩ -> ⁦⁦X⁩⁩) والنص بيتغيّر كل يوم من غير سبب.
    plain = re.sub(r'[\u2066\u2069]', '', str(text or ''))
    return _LATIN_RUN.sub(lambda m: '\u2066' + m.group(0) + '\u2069', plain)


BY_ASIN = {
    'B0H1CVG5N6': 'جارنييه سكين أكتيف، كريم مرطب انتعاش و اشراقة',
    'B0DTHHVBQ6': 'جزمة كاوبوي للنساء من اي يو في، جزمة راعية البقر الغربية بكعب مكتنز',
    'B0DTHJ64WG': 'حذاء كاوبوي للنساء من اي يو في، جزمة راعية البقر الغربية مع كعب مكتنز',
    'B0DX18PPZM': 'حذاء كاوبوي للنساء من اي يو في، حذاء راعي البقر الغربي مع كعب مكتنز',
}


_asin_cache = None


def _load_asin():
    """اسم عربي لكل ASIN — عشان العنوان يفضل ثابت لو عنوان الفيد اتغيّر (لون/نسخة)."""
    global _asin_cache
    if _asin_cache is not None:
        return _asin_cache
    try:
        with open(CACHE_ASIN, encoding='utf-8') as fh:
            d = json.load(fh)
        _asin_cache = d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        _asin_cache = {}
    return _asin_cache


def _store_asin(asin, ar):
    key = str(asin or '').strip().upper()
    if not key or not ar:
        return
    m = _load_asin()
    if m.get(key) != ar:
        m[key] = ar
        try:
            with open(CACHE_ASIN, 'w', encoding='utf-8') as fh:
                json.dump(m, fh, ensure_ascii=False, indent=1, sort_keys=True)
        except OSError:
            pass


# 2026-12-31 (main): 57 صفحة كانت بعنوان «عرض من قسم … — تفاصيل ومواصفات» — عنوان مكرر
# لا يقول أي منتج. جوجل بيشوفه صفحة رقيقة. البديل بلا ترجمة ولا AI: براند + موديل من العنوان
# الإنجليزي نفسه + نوع المنتج من القسم. لو مفيش براند ولا موديل، بيرجع للعنوان العام زي الأول.
_NOISE = re.compile(r'\b(pack of|with|for|and|the|set|pcs|piece|color|colour)\b', re.I)
_JUNK = {'no', 'other', 'generic', 'new', 'item', 'pieces', 'unbranded', 'various', 'assorted', 'multi', 'combo', 'style', 'model', 'series'}
_UNIT = re.compile(r'^\d+(\.\d+)?(gb|tb|mb|ml|l|kg|g|w|v|mah|cm|mm|inch|in|ft|hz|mp|k)$', re.I)


def _brand_model(title):
    """أول كلمة براند + أول موديل (فيه حروف وأرقام) من عنوان إنجليزي."""
    words = [w for w in re.findall(r"[A-Za-z0-9][A-Za-z0-9+\-\.']*", str(title or '')) if len(w) >= 2]
    clean = []
    for w in words:
        if _NOISE.match(w) or _UNIT.match(w) or w.strip('.').lower() in _JUNK:
            continue
        clean.append(w)
    if not clean:
        return '', ''
    # لو أول كلمة فيها رقم فهي موديل مش براند (DD1001EG / JQ358) — البراند هو أول كلمة حروف بعدها
    if re.search(r'\d', clean[0]):
        brand = ''
        for w in clean[1:4]:
            if re.search(r'[A-Za-z]', w) and len(w) >= 3:
                brand = w
                break
        return brand, clean[0]
    brand = clean[0] if len(clean[0]) >= 3 else ''
    rest = clean[1:] if brand else clean
    # الموديل: أول كلمة فيها رقم (A15 / Dpa241 / 4L)، وإلا أول كلمة حروف (Redmi / Air)
    model = ''
    for w in rest[:3]:
        if re.search(r'\d', w) and len(w) >= 2:
            model = w
            break
    if not model:
        for w in rest[:2]:
            if re.search(r'[A-Za-z]', w) and len(w) >= 3:
                model = w
                break
    return brand, model


def _fallback_ar(cat_label='', title=''):
    """مفيش ترجمة: عنوان يقول المنتج (براند + موديل + نوع) بدل عنوان عام مكرر."""
    label = (cat_label or '').strip()
    brand, model = _brand_model(title)
    parts = ' '.join(x for x in (brand, model) if x).strip()[:40].strip()
    if parts and label:
        return '%s — %s' % (parts, label)
    if parts:
        return parts
    if label:
        return 'عرض من قسم %s — تفاصيل ومواصفات' % label
    return 'عرض على تخفيضاتي — تفاصيل ومواصفات'


def title_ar(asin, title, cat_label=''):
    ar = _title_ar_inner(asin, title, cat_label)
    _store_asin(asin, ar)
    return ar


def _title_ar_inner(asin, title, cat_label=''):
    """Short Arabic name for a product title, or the title itself."""
    global _budget, _fails
    title = ' '.join(TAGS.sub(' ', str(title or '')).split())
    key0 = str(asin or '').strip().upper()
    if key0 in BY_ASIN:
        return BY_ASIN[key0]
    # mostly Arabic -> keep the feed title, even if a generated one is already cached
    if title and len(AR.findall(title)) > len(re.findall(r'[A-Za-z]', title)):
        return title
    hit_asin = _load_asin().get(key0)
    if hit_asin:
        return hit_asin
    if not title:
        return ''
    if title in MANUAL:
        return MANUAL[title]
    if AR.search(title):
        return title                       # already Arabic (brand words aside), leave it alone
    hit = _load().get(title)
    if hit and hit.get('ar'):
        return hit['ar']
    if _fails >= MAX_FAILS:
        return _fallback_ar(cat_label, title)
    key = str(asin or '').strip().upper()
    if key:
        try:
            j = _get(TRACKER + key)
            got = ' '.join(TAGS.sub(' ', str(j.get('title') or '')).split())
            if got and AR.search(got) and not LATIN.search(got):
                return _store(title, _clip(got), 'bot')
        except Exception:
            pass
    for fn, name in ((_gtx, 'gtx'), (_mymemory, 'mymemory')):
        if _budget <= 0:
            break
        _budget -= 1
        try:
            out = _good(fn(title))
        except Exception:
            out = ''
        if out:
            _fails = 0
            return _store(title, out, name)
        _fails += 1
    return _fallback_ar(cat_label, title)


def warm(deals):
    """Translate the Latin titles that still need it, starting somewhere new each build.

    Only uncached titles are queued, so a build spends its budget on real work.
    The start point rotates with the date: if a free service runs out of quota
    halfway, the next build begins where this one stopped instead of retrying
    the same names forever.
    """
    todo = []
    seen = set()
    for d in deals or []:
        if not isinstance(d, dict):
            continue
        t = ' '.join(TAGS.sub(' ', str(d.get('title') or '')).split())
        if not t or t in seen or not LATIN.search(t):
            continue
        if _load().get(t, {}).get('ar'):
            continue
        seen.add(t)
        todo.append((d.get('asin'), t))
    if not todo:
        return
    start = datetime.date.today().toordinal() % len(todo)
    todo = todo[start:] + todo[:start]
    for asin, t in todo:
        try:
            title_ar(asin, t)
        except Exception:
            pass
        if _fails >= MAX_FAILS or _budget <= 0:
            break


def save():
    """Write the repo cache, plus the flat map the deals grid reads."""
    if not _dirty:
        return
    c = _load()
    try:
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        with open(CACHE, 'w', encoding='utf-8') as f:
            json.dump(c, f, ensure_ascii=False, indent=1, sort_keys=True)
            f.write('\n')
    except Exception:
        pass
    try:
        os.makedirs(os.path.dirname(SITE_MAP), exist_ok=True)
        flat = dict((k, v['ar']) for k, v in c.items() if v.get('ar'))
        with open(SITE_MAP, 'w', encoding='utf-8') as f:
            json.dump(flat, f, ensure_ascii=False, separators=(',', ':'))
            f.write('\n')
    except Exception:
        pass


atexit.register(save)
