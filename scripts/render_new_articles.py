#!/usr/bin/env python3
"""Render the ten supplied articles into the site's article template.

Input:  /downloads/articles-1-*.json, /downloads/articles-2-*.json
Template: site/articles/fake-reviews.html (same head, header, footer, product block)
Output: site/articles/<slug>.html

Nothing here invents content: every h2, paragraph, bullet, FAQ and internal link comes
from the JSON. The template supplies the shell only.
"""
import glob
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
TEMPLATE = os.path.join(SITE, 'articles', 'fake-reviews.html')
BASE = 'https://takhfidaty.com'
PUBLISHED = '2026-12-30'

CAT_LABEL = {
    'electronics': 'إلكترونيات', 'home': 'المنزل والمطبخ', 'fashion': 'أزياء',
    'grocery': 'بقالة', 'beauty': 'جمال وعناية', 'sports': 'رياضة',
    'kids': 'أطفال', 'tools': 'عدد وأدوات', 'health': 'صحة', 'toys': 'ألعاب',
    'care': 'عناية شخصية', 'other': 'عروض',
}

esc = lambda s: html.escape(str(s or ''), quote=True)


# 2026-12-30 (main): ac-btu-guide اتدمجت في ac-guide واتحذفت من site/articles.
# الحماية لازم تبقى في المصدر: لو الـJSON اللي في /downloads لسه فيه السجل ده،
# السكربت كان هيرجّع الصفحة وتتنافس مع ac-guide من جديد. السطور دي بتتخطاه.
SKIP_SLUGS = {'ac-btu-guide'}


def load_articles():
    out = []
    for p in sorted(glob.glob('/downloads/articles-*.json')):
        d = json.load(open(p, encoding='utf-8'))
        items = d if isinstance(d, list) else (d.get('articles') or d.get('items') or [])
        out.extend(i for i in items if str(i.get('slug') or '').strip() not in SKIP_SLUGS)
    return out


def faq_schema(a, url):
    qa = [{
        "@type": "Question",
        "name": str(f.get('q') or '').strip(),
        "acceptedAnswer": {"@type": "Answer", "text": str(f.get('a') or '').strip()},
    } for f in (a.get('faq') or []) if (f.get('q') and f.get('a'))]
    if not qa:
        return ''
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": qa}
    return ('<script type="application/ld+json">' +
            json.dumps(ld, ensure_ascii=False) + '</script>\n')


def render_prose(a):
    parts = []
    intro = str(a.get('intro') or '').strip()
    if intro:
        parts.append('<p>%s</p>' % esc(intro))
    for s in (a.get('sections') or []):
        h2 = str(s.get('h2') or '').strip()
        if h2:
            parts.append('<h2>%s</h2>' % esc(h2))
        for p in (s.get('paragraphs') or []):
            p = str(p).strip()
            if p:
                parts.append('<p>%s</p>' % esc(p))
        bullets = s.get('bullets') or []
        if bullets:
            parts.append('<ul>')
            for b in bullets:
                b = str(b).strip()
                if b:
                    parts.append('<li>%s</li>' % esc(b))
            parts.append('</ul>')
    faq = a.get('faq') or []
    if faq:
        parts.append('<h2>أسئلة شائعة</h2>')
        for f in faq:
            q, ans = str(f.get('q') or '').strip(), str(f.get('a') or '').strip()
            if q and ans:
                parts.append('<h3>%s</h3>' % esc(q))
                parts.append('<p>%s</p>' % esc(ans))
    links = [l for l in (a.get('internal_links') or []) if l]
    if links:
        parts.append('<h2>اقرأ كمان</h2>')
        parts.append('<ul>')
        for l in links:
            label = l
            if l.startswith('/articles/'):
                label = l.replace('/articles/', '').replace('-', ' ')
            elif l.startswith('/c/'):
                label = 'قسم ' + CAT_LABEL.get(l[3:], l[3:])
            parts.append('<li><a href="%s">%s</a></li>' % (esc(l), esc(label)))
        parts.append('</ul>')
    return '\n'.join(parts)


def build(a, tpl):
    slug = a['slug']
    cat = a.get('category') or 'other'
    title = str(a.get('title') or slug).strip()
    desc = str(a.get('description') or '').strip()
    url = '%s/articles/%s' % (BASE, slug)
    full = title + ' — تخفيضاتي'

    # head
    head, rest = tpl.split('</head>', 1)
    head = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % esc(full), head, count=1)
    head = re.sub(r'(<meta name="description" content=")[^"]*(")',
                  lambda m: m.group(1) + esc(desc) + m.group(2), head, count=1)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*(")',
                  lambda m: m.group(1) + url + m.group(2), head, count=1)
    for prop in ('og:title', 'twitter:title'):
        head = re.sub(r'(<meta property="%s" content=")[^"]*(")' % prop,
                      lambda m: m.group(1) + esc(full) + m.group(2), head, count=1)
        head = re.sub(r'(<meta name="%s" content=")[^"]*(")' % prop,
                      lambda m: m.group(1) + esc(full) + m.group(2), head, count=1)
    for prop in ('og:description', 'twitter:description'):
        head = re.sub(r'(<meta property="%s" content=")[^"]*(")' % prop,
                      lambda m: m.group(1) + esc(desc) + m.group(2), head, count=1)
        head = re.sub(r'(<meta name="%s" content=")[^"]*(")' % prop,
                      lambda m: m.group(1) + esc(desc) + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*(")',
                  lambda m: m.group(1) + url + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="article:published_time" content=")[^"]*(")',
                  lambda m: m.group(1) + PUBLISHED + m.group(2), head, count=1)
    head = head.replace('</head>', '')
    head += faq_schema(a, url) + '</head>'

    # body: keep the shell, replace h1 -> product block
    i = rest.find('<h1>')
    j = rest.find('<!--ARTPRODUCTS:START-->')
    if i < 0 or j < 0:
        raise SystemExit('template markers missing')
    shell_top = rest[:i]
    shell_bottom = rest[j:]

    words = len(re.findall(r'\S+', ' '.join(
        [str(a.get('intro') or '')] +
        [str(s.get('h2') or '') + ' ' + ' '.join(str(x) for x in (s.get('paragraphs') or [])) for s in (a.get('sections') or [])])))
    mins = max(2, round(words / 180))

    body = []
    body.append('<h1>%s</h1>' % esc(title))
    body.append('''    <div class="article-meta">
      <span class="chip">%s</span>
      <span>%d دقائق قراءة</span>
      <span>بقلم فريق تحرير تخفيضاتي</span>
      <span>نُشر <time datetime="%s">%s</time></span>
    </div>
  </div>
</section>
<section class="section" style="padding-top:18px">
  <div class="wrap">
    <div class="prose">
%s
    </div>
''' % (esc(CAT_LABEL.get(cat, 'عروض')), mins, PUBLISHED, '30 ديسمبر 2026', render_prose(a)))
    return head + shell_top + '\n'.join(body) + shell_bottom


def main():
    tpl = open(TEMPLATE, encoding='utf-8').read()
    arts = load_articles()
    print('articles loaded:', len(arts))
    written = []
    for a in arts:
        out = build(a, tpl)
        p = os.path.join(SITE, 'articles', a['slug'] + '.html')
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8').write(out)
        written.append((a['slug'], a['category'], len(out)))
    for s, c, n in written:
        print('  wrote %-28s %-12s %6d bytes' % (s, c, n))
    json.dump([{'slug': a['slug'], 'category': a['category']} for a in arts],
              open('/tmp/new-articles.json', 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
