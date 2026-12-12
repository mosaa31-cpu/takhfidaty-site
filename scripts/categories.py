#!/usr/bin/env python3
"""صفحات الأقسام (/c/<slug>) + ربطها في فوتر الموقع.

الصفحة بتتولّد من نفس العروض الحية اللي بتغذي /deals و/p، وبتستخدم نفس كلاسات
الموقع (deals.css) عشان الشكل يفضل زي ما هو. كل قسم ليه نص مكتوب مخصوص ليه،
ومفيش أي أسعار.

بتتنفذ من scripts/update.py بعد توليد صفحات المنتجات.
"""

import html
import os
import re

SITE_BASE = 'https://takhfidaty.pages.dev'

# label, h1, intro paragraphs, related article slugs
CATS = {
    'electronics': (
        'إلكترونيات',
        'عروض إلكترونيات على أمازون مصر',
        ['الموبايل والسماعة والشاحن واللابتوب من أكتر الحاجات اللي بتتقرر بالسعر والمواصفات مع بعض. '
         'قبل ما تشتري، اتأكد من الموديل بالكود بالظبط: نفس الاسم ممكن يتكرر بأكثر من نسخة، والفرق بينهم في الذاكرة أو المنفذ أو الضمان.',
         'راجع برضه التوافق مع اللي عندك: الشاحن والكابل والسماعة لازم يشتغلوا مع الأجهزة اللي في إيدك، '
         'ومهم تعرف الضمان محلي ولا دولي لأن ده اللي بيحدد حاجتك لخدمة الصيانة بعد كده.'],
        ['charger-guide', 'earbuds-guide', 'powerbank-guide', 'phone-online-buying'],
    ),
    'home': (
        'المنزل',
        'عروض أدوات المنزل على أمازون مصر',
        ['أدوات المطبخ والأجهزة المنزلية بتتشرى عشان تفضل سنين، فالمقاس والاستهلاك وقطع الغيار أهم من الشكل. '
         'قبل ما تختار، شوف المساحة اللي عندك بالظبط، ومحتاج الحاجة تشتغل بكهربا عادية ولا خط مباشر.',
         'واقرا التقييمات السلبية الأول: هي اللي بتوضح العيوب اللي بتتكرر مع الاستخدام اليومي، زي الصوت أو التنضيف أو قوة الشفط.'],
        ['cookware-granite', 'airfryer-guide', 'vacuum-guide', 'water-heater'],
    ),
    'fashion': (
        'أزياء',
        'عروض أزياء على أمازون مصر',
        ['اللبس أونلاين بيعتمد على المقاس أكتر من أي حاجة. افتح جدول المقاسات في صفحة المنتج وقارنه بمقاسك '
         'في قطعة عندك بتقيس كويس، لأن نفس المقاس ممكن يفرق بين ماركة والتانية.',
         'وشوف سياسة الاستبدال قبل الدفع: بعض القطع بترجع مجانًا وبعضها لأ، والمقاس الغلط هو أشهر سبب للإرجاع.'],
        ['fake-reviews', 'online-returns', 'real-discount'],
    ),
    'grocery': (
        'بقالة',
        'عروض بقالة ومستلزمات على أمازون مصر',
        ['البقالة أونلاين بتوفر لما تشتري كميات وتاريخ الصلاحية طويل. قارن سعر الوحدة مش سعر العبوة: '
         'العبوة الكبيرة أرخص في الكيلو بس ممكن تبوظ لو الاستهلاك بطيء.',
         'واتأكد من تكلفة الشحن لو الوزن تقيل، ومن تاريخ الصلاحية في الصور أو الوصف قبل ما تطلب.'],
        ['grocery-online', 'real-discount'],
    ),
    'beauty': (
        'تجميل وعناية',
        'عروض تجميل وعناية على أمازون مصر',
        ['القسم ده فيه حاجتين مختلفين: أجهزة (ماكينات حلاقة وسشوار وفرشاة) ومستحضرات. لكل واحدة طريقة اختيار مختلفة، '
         'فابدأ من مواصفات المنتج نفسه: الموديل والاستخدام والحجم.',
         'واقرا التقييمات من مشترين استخدموا المنتج فترة مش مرة واحدة، لأن الانطباع الأول بيفرق عن النتيجة بعد شهر.'],
        ['online-returns', 'fake-reviews'],
    ),
    'sports': (
        'رياضة',
        'عروض رياضة على أمازون مصر',
        ['الحاجات الرياضية بتتحدد بالمقاس والاستخدام: حاجة للجيم غير حاجة للمشي اليومي، والمقاس بيفرق كتير في الأداء. '
         'شوف الوزن اللي الحاجة بتتحمله والمقاس المناسب لطولك أو وزنك.',
         'وراجع تجارب المشترين بعد فترة استخدام، لأن الثبات والخامة بيتضحوا مع الوقت مش من الصور.'],
        ['warranty-guide', 'fake-reviews'],
    ),
    'kids': (
        'أطفال',
        'عروض أطفال على أمازون مصر',
        ['لما تشتري حاجة لطفل، السن المكتوب على العلبة وحجم القطع الصغيرة أهم من الصورة. '
         'اتأكد إن السن مناسب، وإن الخامة سهلة التنضيف وبتستحمل الغسيل.',
         'وقارن المقاسات بالصور: الحاجات الصغيرة بتبان أكبر على الشاشة.'],
        ['fake-reviews', 'online-returns'],
    ),
    'office': (
        'مكتبية',
        'عروض مستلزمات مكتبية على أمازون مصر',
        ['مستلزمات المكتب بتتشرى عشان تتستخدم كل يوم، فالمقاس على المكتب وجودة الخامة هما الفرق. '
         'قيس المساحة المتاحة عندك قبل ما تختار، خصوصًا لو الحاجة بتتقفل أو بتتفتح.',
         'وشوف التقييمات عن المتانة بعد شهور استخدام، مش عن الشكل أول ما توصل.'],
        ['warranty-guide', 'fake-reviews'],
    ),
    'tools': (
        'أدوات',
        'عروض أدوات على أمازون مصر',
        ['الأداة بتتحدد بالملحقات اللي جاية في العلبة وبالاستخدام: شغل منزلي خفيف ولا شغل تقيل. '
         'اقرا قايمة المحتويات كاملة، وقارن الضمان، لأن الأداة الرخيصة اللي بتتكسر بسرعة بتكلف أكتر على المدى الطويل.',
         'ولاحظ إن بعض الأدوات محتاجة ملحقات بتتشرى لوحدها.'],
        ['warranty-guide', 'real-discount'],
    ),
    'arts': (
        'فنون وحرف',
        'عروض أدوات الفنون والحرف على أمازون مصر',
        ['لو بتشتغل شغل يدوي أو بتتعلم حرفة، الأداة لازم تعيش مع الاستخدام المتكرر. شوف الملحقات اللي جاية معاها، '
         'وإن كانت مناسبة للخامة اللي بتشتغل عليها.',
         'وراجع تقييمات اللي بيستخدموها كل يوم، لأنهم بيكتبوا عن الاستهلاك مش عن الشكل.'],
        ['warranty-guide', 'fake-reviews'],
    ),
    'health': (
        'صحة',
        'عروض أجهزة ومستلزمات صحية على أمازون مصر',
        ['الأجهزة الصحية المنزلية محتاجة مواصفات دقيقة ومعايرة، والنتيجة منها مش بديل عن رأي دكتور. '
         'شوف المواصفات والضمان، واقرا التقييمات عن دقة القياس.',
         'ولو المنتج مستلزم أو جهاز طبي، اتأكد من بلد المنشأ والصلاحية والضمان المحلي.'],
        ['warranty-guide', 'online-returns'],
    ),
    'pets': (
        'حيوانات أليفة',
        'عروض مستلزمات الحيوانات الأليفة على أمازون مصر',
        ['مستلزمات الحيوان بتتحدد بالمقاس والوزن. قارن مقاس المنتج بوزن الحيوان عندك، '
         'وشوف سهولة التنضيف لو الحاجة بتتستخدم يوميًا.',
         'وساعات الحيوان بيرفض الحاجة في الأول، فاقرا تجارب المشترين مع نفس النوع.'],
        ['online-returns', 'fake-reviews'],
    ),
    'toys': (
        'ألعاب',
        'عروض ألعاب على أمازون مصر',
        ['اللعبة لازم تكون مناسبة للسن ومفيهاش قطع صغيرة على طفل صغير. شوف السن المكتوب على العلبة، '
         'وحجم القطع، وجودة الخامة.',
         'ولو اللعبة محتاجة بطاريات أو ملحقات، احسب تكلفتها مع الوقت قبل ما تختار.'],
        ['fake-reviews', 'online-returns'],
    ),
    'garden': (
        'حديقة',
        'عروض مستلزمات الحديقة على أمازون مصر',
        ['مستلزمات الحديقة والزرع بتتحدد بالمساحة والاستخدام: بلكونة صغيرة غير حديقة. '
         'قيس المساحة المتاحة، وشوف المقاس والوزن.',
         'والحاجات اللي بتفضل في الشمس بتحتاج خامة تتحمل، فاقرا تعليقات المشترين بعد فترة.'],
        ['warranty-guide', 'real-discount'],
    ),
    'care': (
        'عناية',
        'عروض العناية اليومية على أمازون مصر',
        ['في العناية اليومية، الحجم والاستخدام المتكرر هما اللي بيفرقوا. شوف حجم العبوة أو المقاس، '
         'وقارن سعر الوحدة مش سعر العبوة.',
         'واقرا التقييمات من ناس استخدموا المنتج لفترة، لأن النتيجة بتختلف من شخص للتاني.'],
        ['online-returns', 'fake-reviews'],
    ),
    'other': (
        'أقسام تانية',
        'عروض من أقسام تانية على أمازون مصر',
        ['أقسام صغيرة زي الألعاب والأدوات والحرف بتقل فيها التقييمات، فالأفضل تتأكد من الوصف والمواصفات بنفسك '
         'وتقارن أكتر من منتج قبل ما تختار.',
         'ولو المنتج مالوش تقييمات كتير، شوف البائع والضمان وسياسة الإرجاع قبل الدفع.'],
        ['real-discount', 'fake-reviews'],
    ),
}

CAT_ORDER = ['electronics', 'home', 'fashion', 'grocery', 'beauty', 'sports', 'kids',
             'office', 'tools', 'arts', 'health', 'pets', 'toys', 'garden', 'care', 'other']

STRIP_START = '<!--CATSTRIP:START-->'
STRIP_END = '<!--CATSTRIP:END-->'


def cat_url(slug):
    return '%s/c/%s' % (SITE_BASE, slug)


def card(d):
    title = html.escape((d.get('title') or '').strip())
    img = html.escape(d.get('img') or '')
    asin = (d.get('asin') or '').strip().upper()
    short = title if len(title) <= 90 else title[:88].rstrip() + '…'
    return f'''<article class="deal" data-asin="{asin}">
  <div class="deal-media"><img src="{img}" alt="{title}" width="300" height="300" loading="lazy" decoding="async"></div>
  <div class="deal-body">
    <h3 class="deal-title live-title">{short}</h3>
    <p class="live-note">السعر والحالة على أمازون، وبيتغيروا في أي وقت.</p>
    <a class="btn btn-deal" href="/p/{asin}">شوف التفاصيل</a>
  </div>
</article>'''


def available(deals):
    """Category slugs that actually have at least one valid product."""
    seen = set()
    for d in deals:
        if re.fullmatch(r'[A-Z0-9]{10}', (d.get('asin') or '').strip().upper()):
            seen.add(d.get('cat') or 'other')
    return [s for s in CAT_ORDER if s in seen]


def build(site, deals, header, footer):
    """Write /c/<slug> pages for every category that has products. Returns slugs written."""
    by = {}
    for d in deals:
        a = (d.get('asin') or '').strip().upper()
        if not re.fullmatch(r'[A-Z0-9]{10}', a):
            continue
        by.setdefault(d.get('cat') or 'other', []).append(d)

    os.makedirs(os.path.join(site, 'c'), exist_ok=True)
    written = []
    avail = set(available(deals))
    for slug in CAT_ORDER:
        label, h1, paras, arts = CATS[slug]
        items = by.get(slug) or []
        if slug not in avail:
            # empty category: no page at all (no thin pages in the sitemap), drop any stale copy
            stale = os.path.join(site, 'c', slug + '.html')
            if os.path.exists(stale):
                os.remove(stale)
            continue
        cards = '\n'.join(card(d) for d in items[:60])
        more = ''
        if len(items) > 60:
            more = ('<p style="margin-top:20px"><a class="btn btn-primary" '
                    'href="/deals?cat=%s">شوف كل عروض %s (%d)</a></p>'
                    % (slug, html.escape(label), len(items)))
        intro = ''.join('<p>%s</p>' % p for p in paras)
        art_links = ''.join(
            '<li><a href="/articles/%s">%s</a></li>' % (a, html.escape(article_title(site, a)))
            for a in arts if os.path.exists(os.path.join(site, 'articles', a + '.html'))
        )
        others = ''.join(
            '<a class="chip" style="text-decoration:none" href="/c/%s">%s</a>' % (s, CATS[s][0])
            for s in CAT_ORDER if s != slug and s in avail
        )
        url = cat_url(slug)
        ld = ('{"@context":"https://schema.org","@type":"CollectionPage","name":"%s","url":"%s",'
              '"inLanguage":"ar-EG","isPartOf":{"@id":"https://takhfidaty.pages.dev/#site"}}'
              % (html.escape(h1), url))
        ld_list = ('{"@context":"https://schema.org","@type":"ItemList","name":"%s","numberOfItems":%d,'
                   '"itemListElement":[%s]}' % (
                       html.escape(h1), len(items[:60]),
                       ','.join('{"@type":"ListItem","position":%d,"url":"%s/p/%s","name":"%s"}'
                                % (i + 1, SITE_BASE, (d.get('asin') or '').upper(),
                                   html.escape((d.get('title') or '')[:120]))
                                for i, d in enumerate(items[:60]))))
        ld_crumb = ('{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":['
                    '{"@type":"ListItem","position":1,"name":"الرئيسية","item":"%s/"},'
                    '{"@type":"ListItem","position":2,"name":"%s","item":"%s"}]}'
                    % (SITE_BASE, html.escape(label), url))
        page = f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(h1)} — تخفيضاتي</title>
<meta name="description" content="{html.escape(label)}: {html.escape(paras[0])[:150]}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#12161c">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="تخفيضاتي">
<meta property="og:title" content="{html.escape(h1)} — تخفيضاتي">
<meta property="og:description" content="{html.escape(paras[0])[:200]}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_BASE}/assets/img/og/cat-{slug}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{html.escape(h1)}">
<meta property="og:locale" content="ar_EG">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(h1)} — تخفيضاتي">
<meta name="twitter:description" content="{html.escape(paras[0])[:200]}">
<meta name="twitter:image" content="{SITE_BASE}/assets/img/og/cat-{slug}.png">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%2312161c'/%3E%3Ctext x='32' y='45' font-size='34' font-family='Arial' font-weight='bold' fill='white' text-anchor='middle'%3E%D9%AA%3C/text%3E%3C/svg%3E">
<link rel="preload" href="/fonts/cairo-arabic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/deals.css">
<script type="application/ld+json">{ld}</script>
<script type="application/ld+json">{ld_list}</script>
<script type="application/ld+json">{ld_crumb}</script>
</head>
<body>
{header}<main id="main">
<section class="section" style="padding-top:26px">
  <div class="wrap">
    <nav class="crumbs" aria-label="مسار التنقل"><a href="/">الرئيسية</a><span>›</span><span aria-current="page">{html.escape(label)}</span></nav>
    <div class="section-head">
      <div>
        <div class="kicker">قسم {html.escape(label)}</div>
        <h1>{html.escape(h1)}</h1>
      </div>
    </div>
    <div class="prose" style="max-width:760px">{intro}</div>
    <p style="margin:18px 0 6px;color:#5c6572;font-size:14px">{len(items)} عرض في القسم ده دلوقتي، وبيتحدّثوا تلقائيًا.</p>
    <div class="deals-grid" style="margin-top:14px">
{cards}
    </div>
    {more}
  </div>
</section>
<section class="section" style="padding-top:0">
  <div class="wrap">
    <h2 style="font-size:20px;margin-bottom:10px">اقرا قبل ما تشتري</h2>
    <ul class="posts" style="list-style:none;padding:0">{art_links}</ul>
    <h2 style="font-size:20px;margin:22px 0 10px">أقسام تانية</h2>
    <div style="display:flex;flex-wrap:wrap;gap:8px">{others}</div>
  </div>
</section>
</main>
{footer}'''
        open(os.path.join(site, 'c', slug + '.html'), 'w', encoding='utf-8').write(page)
        written.append(slug)
    return written


def article_title(site, slug):
    p = os.path.join(site, 'articles', slug + '.html')
    if not os.path.exists(p):
        return slug
    h = open(p, encoding='utf-8').read()
    m = re.search(r'<title>([^<]*)</title>', h)
    return (m.group(1).split(' — ')[0] if m else slug).strip()


def footer_strip(slugs):
    links = ''.join('<a href="/c/%s">%s</a>' % (s, CATS[s][0]) for s in slugs)
    return (STRIP_START +
            '\n    <div class="wrap" style="padding-top:16px">'
            '<div style="display:flex;flex-wrap:wrap;gap:8px 14px;font-size:13px;line-height:1.9">'
            '<span style="font-weight:800">الأقسام:</span>' + links +
            '</div></div>\n    ' + STRIP_END)


def inject_footer_strip(site, slugs):
    """Put the category strip in every page's footer (idempotent)."""
    strip = footer_strip(slugs)
    changed = 0
    for root, _dirs, files in os.walk(site):
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(root, f)
            h = open(p, encoding='utf-8').read()
            if STRIP_START in h:
                new = re.sub(re.escape(STRIP_START) + '.*?' + re.escape(STRIP_END), lambda m: strip, h, flags=re.S)
            elif '<div class="footer-bottom">' in h:
                new = h.replace('<div class="footer-bottom">', strip + '\n    <div class="footer-bottom">', 1)
            else:
                continue
            if new != h:
                open(p, 'w', encoding='utf-8').write(new)
                changed += 1
    return changed
