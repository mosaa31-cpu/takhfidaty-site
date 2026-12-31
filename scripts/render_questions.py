#!/usr/bin/env python3
"""Render the 23 supplied AEO questions into site/q/<slug>.html.

The first answer (40-60 words) is what a search engine or an assistant quotes, so it goes
first, under the H1, in its own paragraph. Everything after it is the detail list. Each page
carries FAQPage schema with the same question and the short answer.
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
# 2026-12-31 (main): القالب كان مربوط بصفحة حقيقية (/q/real-discount-check) — وهي نفسها
# صفحة المفروض تتحول 301 في بند التكرار. فصلت القالب في scripts/templates/q.html (بره site/
# فمش بيتنشر) عشان أي تغيير في المولّد ميقدرش يكسر ٢٢ صفحة.
TPL = os.path.join(ROOT, 'scripts', 'templates', 'q.html')
BASE = 'https://takhfidaty.com'

FILES = ['/downloads/aeo-15-8576ea98.md', '/downloads/aeo-8-more-9e28d7f7.md']

# slug per question, in the order the files present them (1..23)
SLUGS = [
    'amazon-eg-real-discount',          # 1  (already covered by /q/real-discount-check)
    'best-time-to-buy-online-egypt',    # 2
    'amazon-eg-returns',                # 3
    'amazon-eg-cash-on-delivery',       # 4
    'amazon-eg-order-tracking',         # 5
    'amazon-eg-seller-trust',           # 6
    'amazon-eg-original-vs-fake',       # 7
    'clothing-size-online',             # 8
    'why-amazon-prices-change',         # 9
    'online-vs-store-cheaper',          # 10
    'online-shopping-scams-egypt',      # 11
    'phone-budget-guide',               # 12
    'amazon-eg-coupon-code',            # 13 (already covered by /q/amazon-eg-coupons)
    'amazon-eg-delivery-governorates',  # 14
    'amazon-eg-buy-unsure',             # 15
    'amazon-account-required',          # 16
    'amazon-eg-vs-uae-saudi',           # 17
    'amazon-eg-change-address-after-shipping',  # 18
    'amazon-eg-installments',           # 19
    'amazon-eg-cheaper-other-seller',   # 20
    'amazon-eg-third-party-seller',     # 21
    'amazon-eg-damaged-item',           # 22
    'track-price-before-buying',        # 23
]
# pages that already exist under another slug - do not create a second page for one question
SKIP = {'amazon-eg-real-discount', 'amazon-eg-coupon-code'}

# المرحلة ٢أ: الأسئلة اللي ليها صفحة أقوى (المقالة) ومسجّلة هنا، لكن التوليد لسه شغال زي ما هو.
# المرحلة ٢ب (رفعة لوحدها) هي اللي بتتخطى التوليد وتضيف الـ301 وتحذف الملفات.
REDIRECTED = {
    'real-discount-check': '/articles/real-discount',
    'best-time-to-buy-online-egypt': '/articles/best-time-to-buy',
    'clothing-size-online': '/articles/clothing-size-guide',
    'phone-budget-guide': '/articles/phone-budget-guide',
    'amazon-eg-seller-trust': '/articles/seller-trust',
    'amazon-eg-original-vs-fake': '/articles/original-vs-fake',
    'amazon-eg-cash-on-delivery': '/articles/amazon-cash-on-delivery',
}

esc = lambda s: html.escape(str(s or ''), quote=True)
AR_NUM = re.compile(r'^[\u0660-\u0669\d]+\.\s*')


def parse():
    out = []
    for p in FILES:
        t = open(p, encoding='utf-8').read()
        blocks = re.split(r'^## ', t, flags=re.M)[1:]
        for b in blocks:
            title = b.split('\n', 1)[0].strip()
            if title.startswith('ملاحظة'):
                continue
            title = AR_NUM.sub('', title).strip()
            ans = ''
            m = re.search(r'\*\*الجواب:\*\*\s*(.+?)(?:\n\n|\*\*تفاصيل)', b, re.S)
            if m:
                ans = ' '.join(m.group(1).split())
            details = []
            d = re.search(r'\*\*تفاصيل:\*\*\s*(.+?)(?:\n---|\n## |\Z)', b, re.S)
            if d:
                for line in d.group(1).split('\n'):
                    line = line.strip()
                    if line.startswith('- '):
                        details.append(line[2:].strip())
            # 2026-12-31 (main): الصفحات الرقيقة محتاجة أكتر من لستة نقط. بنقرا هنا أقسام
            # اختيارية: كل «### عنوان» بعده فقرات و/أو نقط، وسطر مصدر اختياري.
            sections = []
            sec = re.search(r'\*\*أقسام:\*\*(.+?)(?:\n\*\*المصدر|\n---|\n## |\Z)', b, re.S)
            if sec:
                for chunk in re.split(r'^### ', sec.group(1), flags=re.M)[1:]:
                    lines = chunk.split('\n')
                    head = lines[0].strip()
                    paras, bullets = [], []
                    buf = []
                    for line in lines[1:]:
                        t = line.strip()
                        if not t:
                            if buf:
                                paras.append(' '.join(buf)); buf = []
                            continue
                        if t.startswith('- '):
                            if buf:
                                paras.append(' '.join(buf)); buf = []
                            bullets.append(t[2:].strip())
                        else:
                            buf.append(t)
                    if buf:
                        paras.append(' '.join(buf))
                    if head:
                        sections.append({'h': head, 'p': paras, 'ul': bullets})
            src = ''
            sm = re.search(r'\*\*المصدر:\*\*\s*(.+?)(?:\n---|\n## |\Z)', b, re.S)
            if sm:
                src = ' '.join(sm.group(1).split())
            out.append({'q': title, 'a': ans, 'details': details, 'sections': sections, 'src': src})
    return out


def build(item, slug, tpl):
    q, a, details = item['q'], item['a'], item['details']
    sections = item.get('sections') or []
    src = item.get('src') or ''
    url = '%s/q/%s' % (BASE, slug)
    title = q if q.endswith(('؟', '?')) else q + '؟'
    desc = a[:155] if a else title

    head, rest = tpl.split('</head>', 1)
    head = re.sub(r'<title>[^<]*</title>', '<title>%s — تخفيضاتي</title>' % esc(title), head, count=1)
    head = re.sub(r'(<meta name="description" content=")[^"]*(")',
                  lambda m: m.group(1) + esc(desc) + m.group(2), head, count=1)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*(")',
                  lambda m: m.group(1) + url + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*(")',
                  lambda m: m.group(1) + esc(title) + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*(")',
                  lambda m: m.group(1) + esc(desc) + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*(")',
                  lambda m: m.group(1) + url + m.group(2), head, count=1)
    # 2026-12-31 (main): القالب كان بيجيب معاه الـFAQPage والـBreadcrumbList بتاعه هو
    # (سؤال «إزاي تعرف إن الخصم على أمازون حقيقي؟» ورابط /q/real-discount-check)، فكل صفحة
    # كانت بتعلن سؤالين: سؤالها وسؤال القالب. structured data مضلّل على ٢٢ صفحة.
    # بنشيل سطور الـJSON-LD بتاعة القالب ونكتب سؤال الصفحة والـbreadcrumb بتاعها بس.
    head = "\n".join(
        l for l in head.splitlines()
        if not (l.lstrip().startswith('<script type="application/ld+json">')
                and ('"@type": "FAQPage"' in l or '"@type": "BreadcrumbList"' in l))
    )
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": title,
         "acceptedAnswer": {"@type": "Answer", "text": a}}]}
    head += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n'
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": "أسئلة عن العروض", "item": BASE + "/q/"},
        {"@type": "ListItem", "position": 3, "name": title, "item": url}]}
    head += '<script type="application/ld+json">' + json.dumps(bc, ensure_ascii=False) + '</script>\n</head>'

    # body: keep the shell up to <main>, then our own head block + prose, then the rest
    i = rest.index('<main id="main">') + len('<main id="main">')
    j = rest.index('</main>')
    shell_top = rest[:i]
    shell_bottom = rest[j:]

    body = []
    body.append('''
<section class="article-head">
  <div class="wrap">
    <div class="crumbs"><a href="/">الرئيسية</a><span>/</span><a href="/q/">أسئلة عن العروض</a><span>/</span><span>%s</span></div>
    <h1>%s</h1>
  </div>
</section>
<section class="section" style="padding-top:18px">
  <div class="wrap">
    <div class="prose">
      <p><strong>%s</strong></p>
''' % (esc(title[:40]), esc(title), esc(a)))
    if details:
        body.append('      <h2>تفاصيل</h2>\n      <ul>\n')
        for d in details:
            body.append('        <li>%s</li>\n' % esc(d))
        body.append('      </ul>\n')
    for sec in sections:
        body.append('      <h2>%s</h2>\n' % esc(sec['h']))
        for para in sec['p']:
            body.append('      <p>%s</p>\n' % esc(para))
        if sec['ul']:
            body.append('      <ul>\n')
            for it in sec['ul']:
                body.append('        <li>%s</li>\n' % esc(it))
            body.append('      </ul>\n')
    if src:
        body.append('      <p class="src"><small>%s</small></p>\n' % esc(src))
    body.append('''      <p><a class="btn btn-deal" style="color:#fff" href="/">شوف العروض الحالية</a></p>
    </div>
  </div>
</section>
''')
    return head + shell_top + ''.join(body) + shell_bottom


def main():
    tpl = open(TPL, encoding='utf-8').read()
    items = parse()
    print('questions parsed:', len(items))
    if len(items) != len(SLUGS):
        print('!! count mismatch: %d questions vs %d slugs' % (len(items), len(SLUGS)))
    made = []
    for item, slug in zip(items, SLUGS):
        if slug in REDIRECTED:
            print('  skip (301 in _redirects): %s -> %s' % (slug, REDIRECTED[slug]))
            continue
        if slug in SKIP:
            print('  skip (page exists): %s  <- %s' % (slug, item['q'][:50]))
            continue
        out = build(item, slug, tpl)
        p = os.path.join(SITE, 'q', slug + '.html')
        open(p, 'w', encoding='utf-8').write(out)
        made.append({'slug': slug, 'q': item['q'], 'bytes': len(out)})
    for m in made:
        print('  wrote %-42s %6d  %s' % (m['slug'], m['bytes'], m['q'][:40]))
    json.dump(made, open('/tmp/new-questions.json', 'w'), ensure_ascii=False, indent=1)
    print('created', len(made))


if __name__ == '__main__':
    main()
