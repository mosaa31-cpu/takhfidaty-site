#!/usr/bin/env python3
"""يبني صفحة /q/ وقسم الأسئلة في llms.txt من مصدر واحد: data/questions.json.

2026-12-31 (main): صفحة /q/ كانت بتعرض عناوين كلينكات بس (٢٦٥ كلمة) وFAQPage بسؤال واحد.
القسمين الاتنين بيتولّدوا من نفس الملف، فأي تعديل في سؤال أو إجابة بيظهر في الاتنين مع بعض.
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
SRC = os.path.join(ROOT, 'data', 'questions.json')
BASE = 'https://takhfidaty.com'

LIST_RE = re.compile(r'(<ul class="q-list">)(.*?)(</ul>)', re.S)
FAQ_RE = re.compile(r'<script type="application/ld\+json">\s*(\{.*?"@type":\s*"FAQPage".*?\})\s*</script>', re.S)
LLMS_START = '## أسئلة وأجوبة'


def load():
    with open(SRC, encoding='utf-8') as fh:
        rows = json.load(fh)
    return [r for r in rows if r.get('slug') and r.get('q') and r.get('a')]


def render_index(rows):
    path = os.path.join(SITE, 'q', 'index.html')
    with open(path, encoding='utf-8') as fh:
        doc = fh.read()
    items = ''.join(
        '<li><a href="/q/%s">%s</a><span class="q-a">%s</span></li>\n'
        % (html.escape(r['slug']), html.escape(r['q']), html.escape(r['a']))
        for r in rows)
    doc, n = LIST_RE.subn(lambda m: m.group(1) + '\n        ' + items + '      ' + m.group(3), doc, count=1)
    if not n:
        raise SystemExit('q_index: q-list not found in site/q/index.html')
    faq = {"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": r['q'],
                           "acceptedAnswer": {"@type": "Answer", "text": r['a']}} for r in rows]}
    doc, n2 = FAQ_RE.subn(lambda m: '<script type="application/ld+json">%s</script>'
                          % json.dumps(faq, ensure_ascii=False), doc, count=1)
    if not n2:
        raise SystemExit('q_index: FAQPage block not found in site/q/index.html')
    # ستايل صغير محلي لسطر الإجابة (مش بنلمس site.css)
    if '.q-list .q-a' not in doc:
        doc = doc.replace('</head>',
                          '<style>.q-list li{margin:0 0 10px}.q-list .q-a{display:block;'
                          'font-size:14px;line-height:1.7;color:#4a4a52;margin-top:2px}</style>\n</head>', 1)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(doc)
    return len(rows)


def render_llms(rows):
    path = os.path.join(SITE, 'llms.txt')
    with open(path, encoding='utf-8') as fh:
        doc = fh.read()
    block = [LLMS_START, '']
    for r in rows:
        block.append('- **%s** %s (/q/%s)' % (r['q'], r['a'], r['slug']))
    block = '\n'.join(block) + '\n'
    if LLMS_START in doc:
        head = doc.split(LLMS_START, 1)[0]
        tail = doc.split(LLMS_START, 1)[1]
        nxt = re.search(r'\n## ', tail)
        rest = tail[nxt.start() + 1:] if nxt else ''
        doc = head + block + ('\n' + rest if rest else '')
    else:
        doc = doc.rstrip('\n') + '\n\n' + block
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(doc)
    return len(rows)


def run():
    rows = load()
    n1 = render_index(rows)
    n2 = render_llms(rows)
    print('q_index: %d questions -> /q/ (%d) · llms.txt (%d)' % (len(rows), n1, n2))
    return len(rows)


if __name__ == '__main__':
    run()
