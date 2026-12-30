#!/usr/bin/env python3
"""Render the two seasonal pages from the supplied brief into site/seasons/<slug>.html."""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
TPL = os.path.join(SITE, 'seasons.html')
BASE = 'https://takhfidaty.com'
SRC = '/downloads/seasonal-and-report-d8acb0cb.md'

esc = lambda s: html.escape(str(s or ''), quote=True)


def parse():
    t = open(SRC, encoding='utf-8').read()
    chunks = re.split(r'^# صفحة موسمية ', t, flags=re.M)[1:]
    out = []
    for c in chunks:
        slug = re.search(r'\*\*Slug:\*\*\s*`([^`]+)`', c)
        title = re.search(r'\*\*العنوان:\*\*\s*(.+)', c)
        desc = re.search(r'\*\*الوصف:\*\*\s*(.+)', c)
        intro = re.search(r'\*\*المقدمة[^:]*:\*\*\s*(.+?)(?:\n\n|\*\*الأقسام)', c, re.S)
        secs_raw = re.search(r'\*\*الأقسام:\*\*\s*(.+?)(?:\n\n\*\*|\Z)', c, re.S)
        faq_raw = re.search(r'\*\*أسئلة[^:]*:\*\*\s*(.+?)(?:\n\n\*\*|\Z)', c, re.S)
        links = re.search(r'\*\*لينكات داخلية:\*\*\s*(.+)', c)
        secs = []
        if secs_raw:
            for line in secs_raw.group(1).split('\n'):
                m = re.match(r'\s*\d+\.\s*\*\*(.+?)\*\*\s*(.*)', line)
                if m:
                    secs.append((m.group(1).strip(), m.group(2).strip()))
        faq = []
        if faq_raw:
            for line in faq_raw.group(1).split('\n'):
                line = line.strip()
                if line.startswith('- ') and '—' in line:
                    q, a = line[2:].split('—', 1)
                    faq.append((q.strip(), a.strip()))
        out.append({
            'slug': slug.group(1).strip().strip('/') if slug else '',
            'title': title.group(1).strip() if title else '',
            'desc': desc.group(1).strip() if desc else '',
            'intro': ' '.join(intro.group(1).split()) if intro else '',
            'sections': secs, 'faq': faq,
            'links': re.findall(r'`([^`]+)`', links.group(1)) if links else [],
        })
    return out


def build(a, tpl):
    url = BASE + '/' + a['slug']
    title = a['title']
    head, rest = tpl.split('</head>', 1)
    head = re.sub(r'<title>[^<]*</title>', '<title>%s — تخفيضاتي</title>' % esc(title), head, count=1)
    head = re.sub(r'(<meta name="description" content=")[^"]*(")',
                  lambda m: m.group(1) + esc(a['desc']) + m.group(2), head, count=1)
    if '<link rel="canonical"' in head:
        head = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + url + m.group(2), head, count=1)
    else:
        head = head.replace('</head>', '') + '<link rel="canonical" href="%s">\n</head>' % url
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": an}} for q, an in a['faq']]}
    if a['faq']:
        head = head.replace('</head>', '<script type="application/ld+json">' +
                            json.dumps(ld, ensure_ascii=False) + '</script>\n</head>')

    i = rest.index('<main id="main">') + len('<main id="main">')
    j = rest.index('</main>')
    body = ['''
<section class="article-head">
  <div class="wrap">
    <div class="crumbs"><a href="/">الرئيسية</a><span>/</span><a href="/seasons">المواسم</a><span>/</span><span>%s</span></div>
    <h1>%s</h1>
    <p style="color:#6b655c;max-width:70ch">%s</p>
  </div>
</section>
<section class="section" style="padding-top:18px">
  <div class="wrap">
    <div class="prose">
      <p>%s</p>
''' % (esc(title[:30]), esc(title), esc(a['desc']), esc(a['intro']))]
    if a['sections']:
        body.append('      <h2>خطة الشراء</h2>\n')
        for h, txt in a['sections']:
            body.append('      <h3>%s</h3>\n' % esc(h))
            if txt:
                body.append('      <p>%s</p>\n' % esc(txt))
    if a['faq']:
        body.append('      <h2>أسئلة شائعة</h2>\n')
        for q, an in a['faq']:
            body.append('      <h3>%s</h3>\n      <p>%s</p>\n' % (esc(q), esc(an)))
    if a['links']:
        body.append('      <h2>اقرأ كمان</h2>\n      <ul>\n')
        for l in a['links']:
            body.append('        <li><a href="%s">%s</a></li>\n' % (esc(l), esc(l)))
        body.append('      </ul>\n')
    body.append('      <p><a class="btn btn-deal" style="color:#fff" href="/">شوف العروض الحالية</a></p>\n    </div>\n  </div>\n</section>\n')
    return head + rest[:i] + ''.join(body) + rest[j:]


def main():
    tpl = open(TPL, encoding='utf-8').read()
    pages = parse()
    print('seasonal pages parsed:', len(pages))
    made = []
    for a in pages:
        out = build(a, tpl)
        p = os.path.join(SITE, a['slug'] + '.html')
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8').write(out)
        made.append({'slug': a['slug'], 'title': a['title'], 'bytes': len(out)})
        print('  wrote %-34s %6d bytes  %s' % (a['slug'], len(out), a['title'][:40]))
    json.dump(made, open('/tmp/new-seasons.json', 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
