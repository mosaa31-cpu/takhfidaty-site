#!/usr/bin/env python3
"""ربط المقالات بصفحات المنتجات + schema + عناوين تستهدف استعلامات شراء.


بيتنفذ من scripts/update.py بعد توليد صفحات المنتجات، فبلوك المنتجات في كل مقال
بيفضل متزامن مع العروض الحية.
"""


import html
import os
import re


SITE_BASE = 'https://takhfidaty.com'
N_PRODUCTS = 10


# مقال -> قسم
ART_CAT = {
    'ac-guide': 'home',
    'adidas-shoes-guide': 'fashion',
    'airfryer-guide': 'home',
    'amazon-best-sellers': 'electronics',
    'amazon-cash-on-delivery': 'electronics',
    'amazon-coupon-how': 'electronics',
    'amazon-coupons-guide': 'electronics',
    'amazon-disadvantages': 'electronics',
    'amazon-egypt-guide': 'electronics',
    'amazon-installments': 'electronics',
    'amazon-sale-months': 'electronics',
    'amazon-shipping-fees': 'electronics',
    'baby-essentials-guide': 'kids',
    'bags-guide': 'fashion',
    'best-time-to-buy': 'electronics',
    'blender-guide': 'home',
    'bluetooth-cutting': 'electronics',
    'bulk-household': 'grocery',
    'charger-guide': 'electronics',
    'clothing-size-guide': 'fashion',
    'coffee-guide': 'home',
    'cookware-granite': 'home',
    'cookware-set-size': 'home',
    'delivery-tracking': 'electronics',
    'dough-kneading-guide': 'home',
    'earbuds-guide': 'electronics',
    'energy-label': 'home',
    'fake-reviews': 'electronics',
    'first-amazon-order': 'electronics',
    'food-processor-guide': 'home',
    'fridge-guide': 'home',
    'gas-cooker-guide': 'home',
    'grocery-online': 'grocery',
    'hair-care-guide': 'beauty',
    'hand-care-guide': 'care',
    'home-gym-guide': 'sports',
    'how-to-use-amazon-deals': 'electronics',
    'kids-shoes-guide': 'kids',
    'kitchen-machine-guide': 'home',
    'kitchen-small-appliances': 'home',
    'laptop-for-university': 'electronics',
    'latest-amazon-discounts': 'electronics',
    'men-sneakers-guide': 'fashion',
    'microwave-guide': 'home',
    'online-returns': 'fashion',
    'original-vs-fake': 'electronics',
    'phone-budget-guide': 'electronics',
    'phone-online-buying': 'electronics',
    'powerbank-flight': 'electronics',
    'powerbank-guide': 'electronics',
    'real-discount': 'home',
    'redmi-accessories-guide': 'electronics',
    'renewed-mobiles': 'electronics',
    'school-bag-guide': 'kids',
    'seller-trust': 'electronics',
    'shoe-size-conversion': 'fashion',
    'skincare-guide': 'beauty',
    'towels-guide': 'home',
    'travel-gear-guide': 'sports',
    'tshirts-guide': 'fashion',
    'tv-size-guide': 'electronics',
    'vacuum-guide': 'home',
    'warranty-guide': 'electronics',
    'watches-guide': 'fashion',
    'water-heater': 'home',
    'women-sneakers-guide': 'fashion',
    'xiaomi-phones-guide': 'electronics',
}


# عناوين وأوصاف تستهدف اللي بيتكتب في جوجل فعلًا قبل الشراء
ART_SEO = {
    'airfryer-guide': ('قلاية هوائية: مقاس كام لتر يناسبك؟ دليل الشراء',
                       'إزاي تختار مقاس القلاية الهوائية على عدد الأفراد، وإيه اللي تراجعه في القدرة والسلة والضمان قبل ما تشتري من أمازون مصر.'),
    'best-time-to-buy': ('إمتى تشتري أونلاين في مصر؟ خريطة مواسم العروض',
                         'المواسم اللي الأسعار بتنزل فيها فعلًا في مصر، وإزاي تعرف إن الخصم حقيقي قبل ما تدفع.'),
    'bluetooth-cutting': ('سماعة بلوتوث بتقطع الصوت؟ الأسباب والحل',
                          'التقطيع مش دايمًا عيب في السماعة. أسباب من الموبايل ومن السماعة نفسها، وإزاي تعرف إيه السبب في دقيقتين.'),
    'charger-guide': ('شاحن سريع للموبايل: إزاي تختار الشاحن المناسب',
                      'القدرة والمنفذ والكابل اللي بيفرقوا في سرعة الشحن، وإزاي تتأكد إن الشاحن متوافق مع موبايلك قبل الشراء.'),
    'clothing-size-guide': ('مقاسات اللبس أونلاين: إزاي تختار المقاس',
                            'إزاي تختار مقاس اللبس أونلاين صح: تقيس إيه، تقرا إيه في جدول المقاسات، وفرق القصات والخامات بين الماركات قبل ما تدفع.'),
    'cookware-granite': ('حلل الجرانيت: إيه اللي بيعيش وإيه اللي بيتقشر',
                         'الفرق بين الطقم اللي بيعيش سنين واللي بيتقشر بعد شهور، وإيه اللي تراجعه في الطبقة والقاعدة قبل ما تشتري.'),
    'dough-kneading-guide': ('محضرة طعام للعجين: إيه اللي تحتاجه فعلًا؟',
                             'قوة الموتور وحجم الوعاء والملحقات اللي بتفرق في العجين، وإمتى الكبة تكفي بدل محضرة كاملة.'),
    'earbuds-guide': ('سماعات بلوتوث اقتصادية: إزاي تختار',
                      'عزل الضوضاء الحقيقي والتأخير وعمر البطارية هي الفرق في الفئة الاقتصادية، وإزاي تفرق بينهم قبل الشراء.'),
    'energy-label': ('بطاقة كفاءة الطاقة: اقراها قبل ما تشتري',
                     'الاستهلاك السنوي ومعنى الحروف على البطاقة، وإزاي تحسب فرق الكهرباء بين جهازين قبل ما تختار.'),
    'fake-reviews': ('تقييمات المنتجات: إزاي تعرف المزيف من الحقيقي',
                     'علامات التقييمات المفبركة والتقييمات المدفوعة، وإزاي تقرا التقييمات السلبية عشان تعرف العيب الحقيقي.'),
    'food-processor-guide': ('محضرة طعام ولا كبة؟ إمتى تحتاج كل واحدة',
                             'الفرق في الاستخدام والملحقات والقوة، وإزاي تختار اللي يناسب مطبخك بدل ما تدفع في حاجة مش هتستخدمها.'),
    'grocery-online': ('توصيل بقالة أونلاين في مصر: إمتى يوفر فعلًا؟',
                       'مقارنة سعر الوحدة والشحن والصلاحية، وإمتى الطلب أونلاين بيوفر فعلًا بدل ما تنزل السوق.'),
    'online-returns': ('إرجاع منتج أونلاين في مصر: الخطوات والحقوق',
                       'إزاي ترجع أو تستبدل منتج اشتريته أونلاين، وإيه اللي تتأكد منه قبل الدفع عشان الإرجاع يبقى سهل.'),
    'phone-online-buying': ('شراء موبايل أونلاين: 7 حاجات قبل الدفع',
                            'الضمان المحلي والنسخة والسعة والبائع، وحاجات لازم تتأكد منها قبل ما تدفع تمن موبايل أونلاين.'),
    'powerbank-flight': ('باور بانك في الطيارة: المسموح والممنوع',
                         'شروط مصر للطيران وغيرها في حمل الباور بانك، والسعة المسموحة، وإيه اللي ممنوع في الشنطة أو الكابينة.'),
    'powerbank-guide': ('باور بانك: السعة الحقيقية وإزاي تحسبها',
                        'الفرق بين السعة المكتوبة واللي بيوصل للموبايل فعلًا، وإزاي تحسب عدد الشحنات قبل ما تشتري باور بانك.'),
    'real-discount': ('السعر قبل الخصم: إزاي تعرف إنه حقيقي؟',
                      'إزاي تتأكد إن الخصم حقيقي مش سعر مرفوع قبل العرض، وإزاي تعرف إن السعر ده كويس قبل ما تشتري.'),
    # 2027-01-02 (main): العنوان القديم كان فيه رقم («٢٢٠٠ واط»)، والرقم في العنوان
    # بيتعارض مع قاعدة «صفر أرقام» في المحتوى التحريري.
    'vacuum-guide': ('مكنسة كهربائية: إزاي تختار اللي تناسب بيتك',
                     'إزاي تختار مكنسة تناسب بيتك: الشفط والوزن وحجم التنك ونوع الأرضية، وإيه اللي تراجعه قبل ما تدفع.'),
    'warranty-guide': ('ضمان الأجهزة الكهربائية في مصر: إزاي تتأكد منه',
                       'الضمان المحلي والدولي، وإيه اللي بيلغي الضمان، وإزاي تتأكد من الوكيل قبل ما تشتري جهاز.'),
    'water-heater': ('سخان غاز ولا كهرباء؟ إيه اللي يناسب بيتك',
                     'السعة والقدرة وتكلفة التشغيل ومتطلبات التركيب، وإزاي تختار سخان بعدد أفراد البيت صح.'),
    'renewed-mobiles': ('موبايل مجدد من أمازون مصر: إزاي تشتريه من غير ما تندم',
                       'يعني إيه موبايل مجدد، وإيه الفرق بينه وبين المستعمل، وإيه اللي تراجعه قبل ما تدفع وحقك في الإرجاع.'),
    'seller-trust': ('إزاي تعرف إن البائع على أمازون مصر موثوق؟',
                       'الفرق بين البيع من أمازون والبيع من تاجر خارجي، واللي بتقراه في صفحة البائع، وإشارات الخطر قبل الدفع.'),
    'original-vs-fake': ('أصلي ولا تقليد؟ إزاي تتأكد قبل ما تشتري',
                       'العلامات اللي بتتقلد أكتر، واللي بيفرق في الوصف والسعر، وإيه اللي تعمله لو المنتج طلع مش أصلي.'),
    'delivery-tracking': ('التوصيل في أمازون مصر: إمتى يوصل وإزاي تتابعه',
                       'مين بيوصل الطلب، ومواعيد التوصيل بتتحسب إزاي، وإيه اللي تعمله لو الطلب اتأخر أو العنوان غلط.'),
    'laptop-for-university': ('لابتوب للجامعة: المواصفات اللي تفرق فعلًا',
                       'إزاي تختار لابتوب للجامعة على حسب الكلية والاستخدام، وإيه اللي مهم فعلًا وإيه اللي بيتقال كتير ومش بيفرق.'),
    'ac-btu-guide': ('تكييف سبليت: مقاس كام BTU لغرفتك؟',
                       'إزاي تحسب قدرة التكييف المناسبة لمساحة الغرفة، وإيه اللي بيغير الحساب، والفرق بين الإنفرتر والعادي قبل الشراء.'),
    'school-bag-guide': ('شنطة مدرسية: إزاي تختارها وتفرق إيه عن الرخيصة؟',
                       'الوزن والحمالات والمقاس والخامة: الحاجات اللي بتفرق في شنطة المدرسة، وإيه اللي تراجعه في وصف المنتج.'),
    'kitchen-small-appliances': ('أجهزة مطبخ صغيرة: إيه اللي بيستاهل مكانه؟',
                       'قاعدة بسيطة تعرف بيها الجهاز اللي هتستخدمه فعلًا من اللي هيتشال في الدولاب، وأسئلة تسألها قبل الشراء.'),
    'tv-size-guide': ('شاشة تلفزيون: مقاس كام لغرفتك؟',
                       'إزاي تختار مقاس الشاشة على مسافة الجلوس، وإيه اللي يفرق في الدقة والصوت قبل الشراء.'),
    'bulk-household': ('حفاضات ومناديل بالجملة: إمتى بتوفر فعلًا؟',
                       'إزاي تقارن سعر الحبة مش سعر العلبة، وإمتى الشراء بالجملة بيوفر فعلًا وإمتى بيخسرك.'),
}


# 2027-01-02 (main): بلوكات بمحتوى محدد — ASINs مثبتة بدل السحب من القسم.
# سبب وجودها: المقالة عن عائلة منتج معينة، والكروت كانت بتتجيب من القسم كله فبتقع
# على منتجات مالهاش علاقة بالعنوان. التثبيت بيخلي البلوك مطابق للموضوع.
ART_BLOCK = {
    'vacuum-guide': {
        'title': 'مكنسات من العروض الحالية',
        'asins': ['B0H5F3LZ76', 'B07CB9CM1V', 'B0H6N7958H', 'B098Q3KTX6', 'B0D15GDCMY'],
    },
}

# 2027-01-02 (main): مقالات معلوماتية — مفيش كروت ومفيش ItemList. الكروت كانت
# بتتجيب من القسم، فصفحة عن الخصم الحقيقي كانت بتعلن صانع ساندويتش وشريط ليد.
ART_NO_BLOCK = {
    'real-discount', 'delivery-tracking', 'seller-trust', 'original-vs-fake',
    'best-time-to-buy', 'fake-reviews', 'online-returns', 'energy-label',
    'warranty-guide', 'tshirts-guide',
}

# 2027-01-02 (main): مقالات ليها عائلة مناسبة فعلًا — الكروت من العائلة مش من القسم.
# لو العائلة أقل من ٣ منتجات حية، المقال بيفضل من غير كروت (ومش بنعلن ItemList).
ART_FAMILY = {
    'grocery-online': 'grocery',
    'bulk-household': 'grocery',
}
ART_FAMILY_MIN = 3
ART_FAMILY_MAX = 6

BLOCK_START = '<!--ARTPRODUCTS:START-->'
BLOCK_END = '<!--ARTPRODUCTS:END-->'
LIST_START = '<!--ARTLIST:START-->'
LIST_END = '<!--ARTLIST:END-->'




def _card(d):
    title = html.escape((d.get('title') or '').strip())
    img = html.escape(d.get('img') or '')
    asin = (d.get('asin') or '').strip().upper()
    short = title if len(title) <= 90 else (title[:88].rsplit(' ', 1)[0].rstrip() + '…')
    return f'''<article class="deal" data-asin="{asin}">
  <div class="deal-media"><img src="{img}" alt="{title}" width="300" height="300" loading="lazy" decoding="async"></div>
  <div class="deal-body">
    <h2 class="deal-title live-title">{short}</h2>
    <a class="btn btn-deal" href="/p/{asin}">شوف التفاصيل</a>
  </div>
</article>'''




def _block(cat_label, cat_slug, items, title=None):
    cards = '\n'.join(_card(d) for d in items)
    # A category with no published /c/ page (the 'other' bucket) must not be linked:
    # the crawler followed it to a 404.
    if cat_slug:
        lede = ('عروض حية من <a href="/c/%s">قسم %s</a>. السعر والحالة على أمازون وبيتغيروا في أي وقت.'
                % (cat_slug, html.escape(cat_label)))
        more = '<p style="margin-top:14px"><a href="/c/%s">شوف كل عروض قسم %s</a></p>' % (cat_slug, html.escape(cat_label))
    else:
        lede = 'عروض حية اخترناها على أمازون. السعر والحالة على أمازون وبيتغيروا في أي وقت.'
        more = '<p style="margin-top:14px"><a href="/">شوف كل العروض الحية</a></p>'
    block_title = html.escape(title or 'عروض من القسم ده على أمازون')
    return (BLOCK_START + f'''
<div class="art-products" style="margin-top:30px">
  <h2 style="font-size:20px;margin-bottom:6px">{block_title}</h2>
  <p style="color:#6b655c;font-size:14px;margin-bottom:16px">{lede}</p>
  <div class="deals-grid">
{cards}
  </div>
  {more}
</div>
''' + BLOCK_END)




def _itemlist(items):
    ld = ('{"@context":"https://schema.org","@type":"ItemList","itemListElement":[%s]}' % ','.join(
        '{"@type":"ListItem","position":%d,"url":"%s/p/%s","name":"%s"}'
        % (i + 1, SITE_BASE, (d.get('asin') or '').upper(), html.escape((d.get('title') or '')[:120]))
        for i, d in enumerate(items)))
    return LIST_START + '<script type="application/ld+json">' + ld + '</script>' + LIST_END




def apply(site, deals, cats, avail=None):
    """Update every article: SEO title/description, product block, ItemList schema."""
    by = {}
    for d in deals:
        a = (d.get('asin') or '').strip().upper()
        if re.fullmatch(r'[A-Z0-9]{10}', a):
            by.setdefault(d.get('cat') or 'other', []).append(d)


    changed = 0
    for slug, cat in ART_CAT.items():
        p = os.path.join(site, 'articles', slug + '.html')
        if not os.path.exists(p):
            continue
        h = open(p, encoding='utf-8').read()
        orig = h
        items = by.get(cat) or []
        if avail is not None and cat not in avail and slug not in ART_BLOCK:
            continue
        label = cats.CATS[cat][0]
        pin = ART_BLOCK.get(slug)
        if pin:
            order = {a: i for i, a in enumerate(pin['asins'])}
            items = sorted([d for d in deals if (d.get('asin') or '').strip().upper() in order],
                           key=lambda d: order[(d.get('asin') or '').strip().upper()])
            items = items[:len(pin['asins'])]
            block = _block(label, cat if cat in cats.CATS and cat != 'other' else None, items, pin.get('title'))
            listing = _itemlist(items)
        elif slug in ART_FAMILY:
            fam = ART_FAMILY[slug]
            fam_items = [d for d in deals
                         if (d.get('cat') or '') == fam and (d.get('asin') or '').strip()]
            if len(fam_items) >= ART_FAMILY_MIN:
                items = fam_items[:ART_FAMILY_MAX]
                block = _block(label, None, items, 'من عروض %s الحالية' % cats.CATS.get(fam, ('القسم',))[0])
                listing = _itemlist(items)
            else:
                block = BLOCK_START + BLOCK_END
                listing = LIST_START + LIST_END
        elif slug in ART_NO_BLOCK:
            block = BLOCK_START + BLOCK_END
            listing = LIST_START + LIST_END
        else:
            block = _block(label, cat if cat in cats.CATS and cat != 'other' else None, items[:N_PRODUCTS])
            listing = _itemlist(items[:N_PRODUCTS])


        # 1. product block (before the related-articles closing div)
        if BLOCK_START in h:
            h = re.sub(re.escape(BLOCK_START) + '.*?' + re.escape(BLOCK_END), lambda m: block, h, flags=re.S)
        else:
            h = h.replace('    </div>\n  </div>\n</section>\n</main>',
                          '    </div>\n' + block + '\n  </div>\n</section>\n</main>', 1)


        # 2. ItemList schema in <head>
        if LIST_START in h:
            h = re.sub(re.escape(LIST_START) + '.*?' + re.escape(LIST_END), lambda m: listing, h, flags=re.S)
        else:
            h = h.replace('</head>', listing + '\n</head>', 1)


        # 3. deals.css (cards + grid live there)
        if '/assets/deals.css' not in h:
            h = h.replace('<link rel="stylesheet" href="/assets/site.css">',
                          '<link rel="stylesheet" href="/assets/site.css">\n<link rel="stylesheet" href="/assets/deals.css">', 1)


        # 4. title / description / og / twitter
        if slug in ART_SEO:
            title, desc = ART_SEO[slug]
            full = title + ' — تخفيضاتي'
            old_title = re.search(r'<title>([^<]*)</title>', h).group(1)
            h = h.replace('<title>%s</title>' % old_title, '<title>%s</title>' % html.escape(full), 1)
            old_desc = re.search(r'<meta name="description" content="([^"]*)"', h).group(1)
            h = h.replace('content="%s"' % old_desc, 'content="%s"' % html.escape(desc))
            h = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + html.escape(full) + m.group(2), h, count=1)
            h = re.sub(r'(<meta name="twitter:title" content=")[^"]*(")', lambda m: m.group(1) + html.escape(full) + m.group(2), h, count=1)
            h = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + html.escape(desc) + m.group(2), h, count=1)
            h = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")', lambda m: m.group(1) + html.escape(desc) + m.group(2), h, count=1)
            # headline in the BlogPosting schema
            h = re.sub(r'("@type":\s*"BlogPosting",\s*"headline":\s*")[^"]*(")',
                       lambda m: m.group(1) + html.escape(title) + m.group(2), h, count=1)


        # 5. internal links: /articles/<slug>.html is a 308 hop to the canonical
        #    path, so every hand-written related-post link gets rewritten here.
        h = re.sub(r'(href=")/articles/([a-z0-9-]+)\.html(")', r'\1/articles/\2\3', h)
        h = re.sub(r'(href="https://takhfidaty\.pages\.dev)/articles/([a-z0-9-]+)\.html(")',
                   r'\1/articles/\2\3', h)


        if h != orig:
            open(p, 'w', encoding='utf-8').write(h)
            changed += 1
    return changed


