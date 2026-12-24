#!/usr/bin/env python3
"""يبني فهرس المقالات في site/articles.html من ملفات site/articles/*.html.

الفهرس مكانه بين MARK_START و MARK_END، والعدّاد في <div class="kicker">N مقال</div>.
بيتنفذ من scripts/update.py، فأي صفحة جديدة بتدخل الفهرس تلقائيًا في نفس النشر.
وبينضّف كمان نسخ احتياطية معروفة من الريبو (قائمة صريحة + نمطين محدودين).

الأمان: لو العلامات مش موجودة أو حصل أي خطأ، السكربت مابيعملش حاجة.
"""

import html
import os
import re

MARK_START = '<!--ARTINDEX:START-->'
MARK_END = '<!--ARTINDEX:END-->'

CARD = ('<a class="post" href="/articles/{slug}">\n'
        '  <div class="post-meta"><span class="chip">{chip}</span><span class="sep"></span>'
        '<span>{rt}</span><span class="sep"></span><span>{date}</span></div>\n'
        '  <h2>{title}</h2>\n'
        '  <p>{desc}</p>\n'
        '</a>')

DEFAULT_CHIP = 'دليل شراء'
DEFAULT_RT = '5 دقائق قراءة'

# نسخ احتياطية معروفة بالاسم (بتتولد لما ملف موجود يتسمى قبل استبداله)
LEGACY = (
    'site/articles-old.html.txt',
    'site/articles/men-sneakers-guide-old.html.txt',
    'site/articles/men-mixed.html.txt',
    'site/articles/backups',
    'scripts/articles-old.py.txt',
    'scripts/index-old.py.txt',
    'scripts/update-old.py.txt',
    'scripts/split-old.py.txt',
    'scripts/split-old2.py.txt',
    'scripts/index-old2.py.txt',
    'scripts/articles (2).py',
)

# نمطين محدودين لأي نسخة احتياطية جديدة من نفس النوع
LEGACY_PATTERNS = (
    re.compile('^(scripts|site)/(?:.*/)?[A-Za-z0-9._() -]*-old[0-9]*[.](py|html)[.]txt$'),
    re.compile('^(scripts|site)/(?:.*/)?articles [(][0-9]+[)][.]py$'),
)


def _clean(s):
    s = re.sub(r'<[^>]+>', '', s or '')
    return html.unescape(re.sub(r'\s+', ' ', s)).strip()


def meta(path, slug):
    try:
        h = open(path, encoding='utf-8').read()
    except OSError:
        return None
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    if not h1:
        return None
    desc = re.search(r'<meta name="description" content="([^"]*)"', h)
    block = re.search(r'<div class="article-meta">(.*?)</div>', h, re.S)
    chip = rt = None
    if block:
        c = re.search(r'<span class="chip">(.*?)</span>', block.group(1), re.S)
        chip = _clean(c.group(1)) if c else None
        r = re.search(r'<span>([^<]*قراءة[^<]*)</span>', block.group(1))
        rt = _clean(r.group(1)) if r else None
    tm = re.search(r'<time datetime="([0-9]{4}-[0-9]{2}-[0-9]{2})">([^<]*)</time>', h)
    date_iso = tm.group(1) if tm else ''
    date_txt = _clean(tm.group(2)) if tm else ''
    return {
        'slug': slug,
        'title': _clean(h1.group(1)),
        'desc': _clean(desc.group(1)) if desc else '',
        'chip': chip or DEFAULT_CHIP,
        'rt': rt or DEFAULT_RT,
        'date_iso': date_iso,
        'date': date_txt,
    }


def collect(site):
    d = os.path.join(site, 'articles')
    if not os.path.isdir(d):
        return []
    out = []
    for f in sorted(os.listdir(d)):
        if not f.endswith('.html'):
            continue
        slug = f[:-5]
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', slug):
            continue
        m = meta(os.path.join(d, f), slug)
        if m:
            out.append(m)
    out.sort(key=lambda x: (x['date_iso'], x['slug']), reverse=True)
    return out


def cleanup(site):
    """يحذف النسخ الاحتياطية المعروفة. بيرجع عدد اللي اتحذف."""
    root = os.path.dirname(os.path.abspath(site))
    n = 0
    for rel in LEGACY:
        p = os.path.join(root, rel)
        if os.path.isdir(p):
            import shutil
            shutil.rmtree(p, ignore_errors=True)
            n += 1
        elif os.path.isfile(p):
            try:
                os.remove(p)
                n += 1
            except OSError:
                pass
    for base in ('scripts', 'site'):
        top = os.path.join(root, base)
        if not os.path.isdir(top):
            continue
        for dirpath, _dirs, files in os.walk(top):
            for name in files:
                rel = os.path.relpath(os.path.join(dirpath, name), root).replace(os.sep, '/')
                if not any(pat.match(rel) for pat in LEGACY_PATTERNS):
                    continue
                try:
                    os.remove(os.path.join(dirpath, name))
                    n += 1
                except OSError:
                    pass
    return n


def apply(site):
    path = os.path.join(site, 'articles.html')
    if not os.path.isfile(path):
        return False
    page = open(path, encoding='utf-8').read()
    if MARK_START not in page or MARK_END not in page:
        return False
    try:
        cleanup(site)
    except Exception:
        pass
    arts = collect(site)
    if not arts:
        return False
    cards = '\n'.join(CARD.format(slug=a['slug'],
                                  chip=html.escape(a['chip']),
                                  rt=html.escape(a['rt']),
                                  date=html.escape(a['date']),
                                  title=html.escape(a['title']),
                                  desc=html.escape(a['desc'])) for a in arts)
    new = re.sub(re.escape(MARK_START) + '.*?' + re.escape(MARK_END),
                 lambda m: MARK_START + '\n' + cards + '\n' + MARK_END, page, count=1, flags=re.S)
    new = re.sub(r'(<div class="kicker">)\d+ مقال(</div>)',
                 lambda m: m.group(1) + str(len(arts)) + ' مقال' + m.group(2), new, count=1)
    if new != page:
        open(path, 'w', encoding='utf-8').write(new)
        return True
    return False
