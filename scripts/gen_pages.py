import json, re, html, os, hashlib, datetime
import urllib.request
from zoneinfo import ZoneInfo

TG_INVITE = "https://t.me/+Nu3ERoKv0go3YzU0"
TG_BLOCK = ('' if not TG_INVITE else
    '<div class="tg-cta"><p class="tg-cta-l1">العرض ده ممكن يخلص في أي وقت</p>'
    '<p>العروض الجديدة بتنزل على القناة الأول، واللي بيخلص بسرعة بنبعته هناك قبل الموقع.</p>'
    '<a class="tg-cta-btn" href="' + TG_INVITE + '" target="_blank" rel="noopener">'
    '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M21.9 4.3 18.9 19c-.2 1-.8 1.3-1.7.8l-4.6-3.4-2.2 2.1c-.2.2-.4.4-.9.4l.3-4.7 8.5-7.7c.4-.3-.1-.5-.6-.2L7.3 12.9 2.8 11.5c-1-.3-1-1 .2-1.5l17.6-6.8c.8-.3 1.5.2 1.3 1.1Z" fill="currentColor"/></svg>'
    'انضم للقناة على تليجرام</a></div>')

import sys
# usage: python3 gen-pages.py <site-deals.html> <deals.json> <out-dir>
HEADER = ''
FOOTER = ''




_INVIS = re.compile(r'[\u2066-\u2069\u202a-\u202e]')


def clip(text, n):
    """Shorten to n chars without cutting a word in half."""
    text = _INVIS.sub('', (text or '')).strip()
    if len(text) <= n:
        return text
    cut = text[:n].rsplit(' ', 1)[0].rstrip(' ،,.')
    return (cut or text[:n].rstrip()) + '…'




SUFFIX = ' | تخفيضاتي'
TAIL_WORDS = {'من', 'في', 'على', 'مع', 'و', 'أو', 'إلى', 'عن', 'لل', 'ال', 'بـ', 'كـ', 'ذات'}
# words that leave a sentence hanging when the cut lands on them
DANGLING = {'لأن', 'وإن', 'إن', 'لو', 'اللي', 'شوف', 'قارن', 'اتأكد', 'افتح', 'راجع', 'ومحتاج', 'ولا'}




def serp_title(title, limit=60, extra=''):
    # 2027-01-02 (main/Ahmed): Google truncates around 60 visible characters, and 18 titles
    # were still 61-65 after the suffix was removed. The budget is 60 now, measured on the
    # visible text (bidi isolates stripped), so every generated <title> fits.
    """A clean <title>: no mid-word cuts, no trailing ellipsis.


    Long Amazon titles are trimmed at a natural separator (، / - / | / parenthesis)
    so the title reads as a phrase, not a chopped string; a trailing preposition
    or conjunction left over from the cut is dropped.
    """
    t = ' '.join((title or '').split()).strip()
    # 2026-12-31 (main/Ahmed): علامات العزل مخفية بس بتتحسب من len، فالعنوان كان بيتقصّ
    # بدري («خلاط نينجا 2»). بنقيس اللي القارئ شايفه، والعلامات بترجع في الآخر.
    t = _INVIS.sub('', t).strip()
    t = re.sub(r'\s*[…]\s*$', '', t).strip()
    # 2026-12-31 (main): ٣٥٩ عنوان عدّى ٦٠ حرف و٣٥٨ منهم بيتصلحوا بشيل اللاحقة.
    # العنوان الكامل أهم من «| تخفيضاتي»: بنشيل اللاحقة الأولى، وبعدها بس نقصّ النص.
    room = limit - len(extra)
    if len(t) > room:
        # 2026-12-31 (main): الشرطة الطويلة « — » هي الفاصل اللي بنكتب بيه اسم المنتج — الموديل،
        # وكانت مش في القايمة فالقص بياكل الموديل اللاتيني (LM4358EG / DD1001EG).
        for sep in (' — ', '، ', ' - ', ' – ', ' | ', ' ('):
            i = t.find(sep)
            if 18 <= i <= room:
                t = t[:i].strip(' ،-|(')
                break
    if len(t) > room:
        t = t[:room].rsplit(' ', 1)[0].rstrip(' ،-|(') or t[:room]
    words = t.split()
    while len(words) > 2 and words[-1] in TAIL_WORDS:
        words.pop()
    t = ' '.join(words).rstrip(' ،-|(')
    out = t + extra
    if not out:
        return bidi(str(title or '').strip()[:limit])
    # 2026-12-31 (main): القياس على النص النهائي بعلامات العزل (زي ما المسوق قاسه في الـTSV)،
    # واللاحقة بترجع بس لو العنوان + اللاحقة في حدود ٦٠ حرف.
    _rendered = bidi(out)
    return _rendered + (SUFFIX if len(_rendered) + len(SUFFIX) <= 60 else '')




def serp_desc(parts, limit=158):
    """A complete meta description: whole sentences, ends with a full stop."""
    out = ''
    for part in parts:
        part = (part or '').strip()
        if not part:
            continue
        cand = (out + ' ' + part).strip() if out else part
        if len(cand) <= limit:
            out = cand
            continue
        room = limit - len(out) - 1
        if room >= 40:
            chunk = part[:room]
            ends = list(re.finditer(r'[.؟!]\s', chunk))
            if ends:
                cut = chunk[:ends[-1].end()].strip()
            else:
                cut = chunk.rsplit(' ', 1)[0].rstrip(' ،,.')
                words = cut.split()
                while len(words) > 2 and words[-1] in (TAIL_WORDS | DANGLING):
                    words.pop()
                cut = ' '.join(words).rstrip(' ،,.') + '…'
            if cut:
                out = (out + ' ' + cut).rstrip(' ،,.')
        break
    out = out.strip()
    if out and out[-1] not in '.!؟…':
        out += '.'
    return out


def init(site_html_path):
    """Load the shared header/footer from a rendered site page (deals.html)."""
    global HEADER, FOOTER
    site = open(site_html_path, encoding='utf-8').read()
    HEADER = site[site.index('<body>'):site.index('<main id="main">')]
    FOOTER = site[site.index('<footer class="site-footer">'):]
    return HEADER, FOOTER




TAG = 'takhfidaty00-21'# no valid Amazon.eg tag yet (the Associates account is on amazon.ae)
TAGQ = ('?tag=' + TAG) if TAG else ''
DESC_TAILS = [
    'السعر والحالة بيتشوفوا على أمازون قبل ما تطلب.',
    'المواصفات الكاملة موجودة على صفحة أمازون، والسعر بيتغير.',
    'راجع المقاس والموديل قبل الشراء، والسعر على أمازون.',
    'المنتج متاح على أمازون مصر، والسعر المعتمد هناك.',
    'التفاصيل والمواصفات على صفحة أمازون، والسعر بيتحدث.',
    'شوف الصور والتقييمات على أمازون قبل ما تقرر.',
]


CAT_SLUGS = {'fashion','electronics','home','grocery','beauty','kids','sports','pets','arts','health','tools','office','care','other'}
# 'other' is a bucket, not a published /c/ page: linking it is a 404 for the crawler.
LINK_CATS = CAT_SLUGS - {'other'}
# الأقسام اللي ليها صفحة /c/ فعلية. بتتقرا من site/c في render_all: قسم مفيش له
# صفحة، لينكه بيرجع 301 — فمنربطوش ونستخدم fallback الصفحة بدل منه.
PUBLISHED_CATS = None


# Upstream files a handful of products under 'other'. These title rules put the
# obvious ones on a real category page instead of leaving them unlinked.
CAT_OVERRIDES = (
    ('beauty', ('ماسك', 'كريم', 'مرطب', 'صن سكرين', 'واقي شمس', 'لوشن', 'سيرم', 'غسول',
                'صابون', 'شامبو', 'بلسم', 'مكياج', 'ماكياج', 'ليب بالم', 'مزيل', 'مقشر',
                'تونر', 'فاونديشن', 'كونسيلر', 'سبراي', 'بادي', 'هير',
                'cream', 'mask', 'moisturiz', 'cleanser', 'sunscreen', 'sun cream', 'lotion',
                'serum', 'shampoo', 'conditioner', 'lip balm', 'lip care', 'body wash',
                'hand soap', 'soap', 'scrub', 'toner', 'foundation', 'concealer', 'makeup',
                'loofah', 'hair oil', 'parachute', 'parchute', 'maybelline', 'spray')),
    ('grocery', ('knorr', 'seasoning mix', 'شوربة', 'توابل', 'بهارات')),
    ('electronics', ('kindle', 'e-reader', 'قارئ إلكتروني', 'ميكروفون', 'microphone',
                     'لابتوب', 'تابلت', 'هيدفون')),
    ('care', ('جيليت', 'شفرات', 'شفرة', 'فينوس', 'gillette', 'razor', 'venus', 'فرشاة أسنان',
              'toothbrush', 'معجون', 'deodorant', 'مزيل عرق')),
    ('electronics', ('كاميرا', 'camera', 'لوجيتك', 'logitech', 'لوح رسم', 'graphic', 'حامل',
                     'stand', 'holder', 'شاحن', 'charger', 'كابل', 'cable', 'بطارية', 'battery',
                     'سماعة', 'headset', 'شاشة', 'monitor', 'كيبورد', 'keyboard', 'ماوس', 'mouse',
                     'راوتر', 'router', 'تلفزيون', 'tv')),
    ('home', ('موقد', 'خلاط', 'blender', 'تسخين', 'غسول الأطباق', 'مكنسة', 'vacuum', 'مروحة',
              'fan', 'مصباح', 'lamp', 'ملاية', 'أكواب', 'صينية', 'طقم', 'منظم', 'organizer',
              'مولينكس', 'moulinex', 'فرن', 'oven', 'قلاية', 'air fryer', 'مكواة', 'iron')),
    ('fashion', ('أساور', 'سلسلة', 'خاتم', 'حقيبة', 'bag', 'ساعة', 'watch', 'نظارة', 'sunglass',
                 'محفظة', 'wallet', 'حزام', 'belt')),
    ('kids', ('لعبة', 'toy', 'أطفال', 'kids', 'بيبي', 'baby')),
    ('sports', ('دمبل', 'dumbbell', 'yoga', 'يوجا', 'رياضة', 'fitness', 'كاوتش', 'mat')),
)




# منتجات خرجت من الفيد وفضلت صفحاتها، وأحمد حدد قسمها بنفسه (٣١/١٢).
ASIN_CAT = {'B0GXQ16TN3': 'home', 'B0BBVHBNVT': 'kids'}


def effective_cat(d):
    """The category a product is published under (never the unlinked 'other' bucket
    when a keyword rule can place it)."""
    asin = (d.get('asin') or '').strip().upper()
    if asin in ASIN_CAT:
        return ASIN_CAT[asin]
    cat = d.get('cat') or 'other'
    if cat != 'other':
        return cat
    t = (d.get('title') or '').lower()
    for slug, keys in CAT_OVERRIDES:
        if any(k in t for k in keys):
            return slug
    # ولا قسم؟ الباب العام بيضمن إن الصفحة متربطة من صفحة قسم، بدل ما تفضل يتيمة.
    return 'home'




CAT = {
 'fashion': ('أزياء', 'قطعة لبس',
   ['لبس يومي ومحتاج حاجة عملية من غير ما يدفع كتير في حاجة هتتلبس كل أسبوع.',
    'حد بيكمّل دولاب بسيط وقطعة واحدة تكفي بدل ما يشتري تلاتة.'],
   'المقاسات وجدول المقاسات بتاع البائع، وسياسة الاستبدال لو المقاس مش مظبوط.',
   'الصور أحيانًا بتبان أحسن من الواقع، فاقرا تقييمات المشترين عن المقاس والخامة.',
   '/articles/fake-reviews'),
 'electronics': ('إلكترونيات', 'قطعة إلكترونية',
   ['حد بيجهّز مكتب أو بيت ومحتاج جهاز يشتغل معاه يوميًا مش مرة في الشهر.',
    'اللي بيدور على مواصفات واضحة يقدر يقارنها بدل ما يشتري بالشكل.'],
   'التوافق مع الأجهزة اللي عندك، والضمان محلي ولا دولي.',
   'المواصفات على الورق مش دايمًا زي الأداء، فاقرا تجارب المشترين على نفس الموديل.',
   '/articles/charger-guide'),
 'home': ('المنزل', 'حاجة للبيت',
   ['بيت بيطبخ ويستخدم يوميًا وعايز حاجة تعيش مش تتغير كل سنة.',
    'اللي بيجهّز مطبخ أو شقة جديدة ومحتاج قطعة تشيل شغل حقيقي.'],
   'المقاسات على المكان اللي هتحطها فيه، وقطع الغيار متوفرة ولا لأ.',
   'القطع الكبيرة بتاخد مساحة، وتنضيفها ممكن يكون أصعب من المتوقع.',
   '/articles/warranty-guide'),
 'grocery': ('بقالة', 'مستلزم',
   ['بيت بيشتري المستلزمات بالكمية وبيحتاج حاجة تخلص بسرعة.',
    'اللي بيدور على عبوة كبيرة توفر عليه مشاوير السوق.'],
   'تاريخ الصلاحية وحجم العبوة الفعلي، وتكلفة الشحن لو الوزن تقيل.',
   'العبوة الكبيرة أرخص في الكيلو بس ممكن تبوظ لو الاستهلاك قليل.',
   '/articles/grocery-online'),
 'beauty': ('تجميل وعناية', 'منتج عناية',
   ['حد بيدور على روتين عناية بسيط ومحتاج منتج واحد يبدأ بيه.',
    'اللي عايز يعوض منتج خلص عنده بدل ما يجرب حاجة جديدة.'],
   'المكونات وحساسية الجلد، وتاريخ الصلاحية بعد الفتح.',
   'النتايج بتختلف من شخص للتاني، واقرا تقييمات اللي عندهم نفس نوع البشرة.',
   '/articles/online-returns'),
 'office': ('مكتبية', 'حاجة للمكتب',
   ['شغل مكتبي أو دراسة ومحتاج أداة تسهّل الشغل اليومي.',
    'اللي بيشتغل من البيت وبيجهّز مكان مريح.'],
   'المقاس على مكتبك، وجودة الخامة في الاستخدام اليومي.',
   'الحاجات الصغيرة بتتكسر بسرعة لو الخامة رخيصة، فشوف التقييمات.',
   '/articles/warranty-guide'),
 'arts': ('فنون وحرف', 'أداة شغل يدوي',
   ['حد بيشتغل شغل يدوي أو مشروع صغير ومحتاج أداة تعيش مع الاستخدام.',
    'اللي بيتعلم حرفة جديدة ومحتاج يبدأ بأداة معقولة.'],
   'المقاسات والملحقات اللي بتيجي في العلبة.',
   'الأدوات الرخيصة بتستهلك أسرع، فاحسب تكلفة الاستبدال.',
   '/articles/warranty-guide'),
 'tools': ('أدوات', 'أداة',
   ['حد بيصلّح بنفسه في البيت ومحتاج أداة تشتغل معاه أكتر من مرة.',
    'اللي عايز يبدأ يشتري عدة أساسية بدل ما يستلف.'],
   'الملحقات اللي في العلبة، والضمان، وإن كانت للمنزل ولا للاستخدام الاحترافي.',
   'الأداة الرخيصة ممكن تبوظ في أول شغل تقيل، فشوف تقييمات الاستخدام.',
   '/articles/warranty-guide'),
 'garden': ('حديقة', 'حاجة للحديقة',
   ['حد عنده بلكونة أو حديقة صغيرة وبيحب يزرع بنفسه.',
    'اللي عايز يظبط ري أو ترتيب المساحة من غير تكلفة كبيرة.'],
   'المقاس والمساحة اللي محتاجها، والاستخدام في الشمس المباشرة.',
   'الحاجات اللي بتتقفل عليها الشمس بتستهلك أسرع، فشوف تعليقات المشترين.',
   '/articles/warranty-guide'),
 'toys': ('ألعاب', 'لعبة',
   ['أب أو أم بيدور على لعبة مناسبة لسن معين ومحتاجة تكون آمنة.',
    'اللي عايز هدية عملية مش هتترمي بعد يومين.'],
   'السن المكتوب على العلبة، وحجم القطع الصغيرة، وجودة الخامة.',
   'اللعبة اللي بتحتاج بطاريات أو ملحقات بتكلف أكتر على المدى الطويل.',
   '/articles/fake-reviews'),
 'sports': ('رياضة', 'حاجة رياضية',
   ['حد بيروح جيم أو بيمشي يوميًا ومحتاج حاجة تتحمل الاستخدام المتكرر.',
    'اللي بيبدأ رياضة جديدة ومحتاج يجهّز نفسه بأقل تكلفة.'],
   'المقاس والوزن اللي تتحمله، والاستخدام جوه البيت ولا بره.',
   'الحاجات الرياضية الرخيصة بتفقد شكلها بسرعة مع العرق والغسيل.',
   '/articles/warranty-guide'),
 'kids': ('أطفال', 'حاجة للأطفال',
   ['أم أو أب بيجهّز احتياجات الطفل اليومية.',
    'اللي بيدور على هدية للطفل وتكون مفيدة مش ديكور.'],
   'السن المناسب، وجودة الخامة، وطريقة التنضيف.',
   'المنتج ممكن يبان أكبر أو أصغر من الصور، فاقرا المقاسات.',
   '/articles/fake-reviews'),
 'pets': ('حيوانات أليفة', 'حاجة للحيوان',
   ['حد عنده كلب أو قط وبيجهّز احتياجاته اليومية.',
    'اللي بيدور على حاجة تعيش مع الاستخدام اليومي للحيوان.'],
   'المقاس المناسب لوزن الحيوان، وسهولة التنضيف.',
   'الحيوان ممكن يرفضها في الأول، فشوف تجارب المشترين.',
   '/articles/online-returns'),
 'health': ('صحة', 'منتج صحي',
   ['حد بيجهّز حاجة للعناية اليومية أو القياس المنزلي.',
    'اللي عايز يتابع حاجة بسيطة في البيت بدل ما يروح كل مرة.'],
   'المواصفات الدقيقة، ودقة القياس، وإن كان في ضمان.',
   'الأجهزة دي محتاجة معايرة، والنتايج مش بديل عن رأي دكتور.',
   '/articles/warranty-guide'),
 'care': ('عناية', 'منتج عناية',
   ['حد بيدور على حاجة بسيطة للعناية اليومية.',
    'اللي عايز يعوض حاجة خلصت من غير ما يجرب جديد.'],
   'المكونات وحساسية الجلد، وحجم العبوة.',
   'النتايج بتختلف من شخص للتاني، فاقرا تقييمات نفس نوع البشرة.',
   '/articles/online-returns'),
 'other': ('أقسام تانية', 'منتج',
   ['حد بيدور على حاجة عملية في قسم مش من الأقسام الرئيسية.',
    'اللي بيدور على بديل أرخص لحاجة بيستخدمها كل يوم.'],
   'المواصفات المكتوبة، وتقييمات المشترين، وسياسة الاستبدال.',
   'الأقسام الصغيرة فيها منتجات أقل، فالتقييمات أقل وبتفرق أكتر.',
   '/articles/real-discount'),
}


# الأقسام هنا تجميع واسع: قسم «تجميل وعناية» فيه ماكينات حلاقة وسيرومات مع بعض،
# وقسم «بقالة» فيه أكل ومنظفات. فأي كلام عن مكونات أو صلاحية أو نوع بشرة يبقى
# غلط على نص المنتجات. النصوص اللي تحت عامة وصح على أي منتج: الموديل والمقاس
# والتوافق والضمان وقراءة التقييمات. «لمين» بتفضل خاصة بكل قسم لأنها بتتكلم عن
# نوع الاستخدام مش عن طبيعة المنتج.
GENERIC_CHECK = 'الموديل والرقم المكتوب في اسم المنتج، والمقاس، والتوافق مع اللي عندك، والضمان محلي ولا دولي.'
GENERIC_FLAW = 'التقييمات السلبية بتوضح العيوب المتكررة في نفس الموديل، وقراءتها قبل الشراء بتوفر عليك إرجاع.'
CAT = {k: (v[0], v[1], v[2], GENERIC_CHECK, GENERIC_FLAW, v[5]) for k, v in CAT.items()}


BRAND_STOP = set('the and for with set pack pcs piece new original premium plus pro max mini of'.split())


def brand_of(title):
    m = re.findall(r'[A-Za-z][A-Za-z0-9\-\+\.]{2,}', title)
    for w in m:
        if w.lower() in BRAND_STOP: continue
        if re.fullmatch(r'[A-Z0-9]{8,}', w): continue
        return w
    return None


SPEC_RE = re.compile(r'(\d[\d,\.]*)\s*(جيجابايت|غيغابايت|ميجابايت|مللي أمبير|سنتيمتر|ملليمتر|ملليلتر|مللي|واط|وات|لتر|ساعة|ساعات|بوصة|إنش|كجم|كيلو|جرام|قطعة|قطع|مل|GB\b|TB\b|MB\b|mAh\b|kg\b|gm\b|g\b|cm\b|mm\b|W\b|L\b|ml\b)', re.I)


def specs_of(title):
    out = []
    for num, unit in SPEC_RE.findall(title):
        out.append((num.strip(' ,.'), unit))
        if len(out) >= 2: break
    return out


META_TAIL = ' بنختار عروض امازون مصر كل يوم، والسعر والشحن بتشوفهم على أمازون.'
META_TAIL_LONG = (' بنختار عروض امازون مصر كل يوم، وبنكتب ملخص ومواصفات لكل منتج، '
                  'والسعر والشحن بتشوفهم على أمازون.')
META_TAIL_SHORT = ' السعر والشحن والمرتجع بتشوفهم على أمازون.'
META_LIMIT = 160
META_FLOOR = 140


def _shorten(name, keep):
    """يقصّر الاسم على آخر كلمة كاملة — مفيش قص في نص كلمة ولا جملة."""
    if keep >= len(name):
        return name
    cut = name[:max(1, keep)]
    if ' ' in cut:
        cut = cut.rsplit(' ', 1)[0]
    return cut.rstrip(' ،,.') + '…'


def product_summary(title, label, measured, asin=None, suits=''):
    """وصف ميتا بصيغة المسوق: اسم + ميزتين من عنوان أمازون + الاستخدام + سطر الرصد.

    مفيش سعر ولا نسبة خصم ولا كلمات «أرخص/الأفضل»: كل البيانات من عنوان
    أمازون نفسه أو من القسم. بنجرّب الصيغ من الأغنى للأبسط، وناخد أول صيغة
    بتوصل ١٦٠ حرف أو أقل. لو طلعت أقصر من ١٤٠، بنقصّر الاسم عند آخر كلمة
    ونضيف سطر الرصد القصير — ومفيش قص في نص جملة ومفيش حشو.
    """
    name = ' '.join(title.split())
    feats = [f'{n} {u}' for n, u in measured[:2]]
    if isinstance(suits, (list, tuple)):
        suits = suits[0] if suits else ''
    use = (suits or '').strip().rstrip('.، ')

    variants = []
    if len(feats) >= 2 and use:
        variants.append(lambda n: '%s — %s و%s. مناسب لـ%s.' % (n, feats[0], feats[1], use))
    if feats and use:
        variants.append(lambda n: '%s — %s. مناسب لـ%s.' % (n, feats[0], use))
    if len(feats) >= 2:
        variants.append(lambda n: '%s — %s و%s.' % (n, feats[0], feats[1]))
    if feats:
        variants.append(lambda n: '%s — %s.' % (n, feats[0]))
    variants.append(lambda n: ('%s — اخترناه من قسم %s. الصفحة فيها صور ومواصفات وملخص، '
                               'والسعر والشحن والمرتجع بتشوفهم على أمازون.' % (n, label)))
    has_tail = {len(variants) - 1}

    tails = (META_TAIL_LONG, META_TAIL, META_TAIL_SHORT)
    for i, v in enumerate(variants):
        head = v(name)
        if len(head) > META_LIMIT:
            continue
        if i in has_tail:
            return head
        best = head
        for t in tails:
            if len(head + t) <= META_LIMIT and len(head + t) > len(best):
                best = head + t
        if len(best) < META_FLOOR:
            room = len(best) + len(META_TAIL_SHORT) - META_LIMIT
            cand = v(_shorten(name, len(name) - room - 1)) + META_TAIL_SHORT
            if META_FLOOR <= len(cand) <= META_LIMIT:
                best = cand
        return best
    last = variants[-1]
    keep = max(20, len(name) - (len(last(name)) - META_LIMIT) - 2)
    return last(_shorten(name, keep))[:META_LIMIT]


def esc(s): return html.escape(s, quote=True)


AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
def arn(n): return str(n)  # أرقام غربية — خطوة التطبيع في الوركفلو بتفرضها على كل صفحة

# 2026-12-31 (أحمد، عبر main): أرقام لاتينية في <title> والـH1 — «1200 واط» مش «١٢٠٠ واط».
# السبب: عنوان المنتج لازم يتطابق مع بحث المستخدم وعنوان أمازون نفسه. الأرقام الهندية
# كانت جاية من العناوين المنسوخة في BY_ASIN. نص الصفحة زي ما هو.
LATN = str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', '01234567890123456789')
def latn(s): return str(s or '').translate(LATN)

# 2026-12-31 (أحمد، عبر main): صفر عنوانين متطابقين في الموقع كله. الحساب بيتم مرة واحدة
# على كل الصفحات قبل الكتابة، والنتيجة بتتحط هنا فيقراها page(). الفاصل: الموديل، وبعده
# اللون، وبعده أول كلمة بتفرّق المنتج عن اللي زيه.
TITLE_EXTRA = {}


CAIRO = ZoneInfo('Africa/Cairo')
MONTHS_AR = ('يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
             'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر')


def seen_badge(value):
    try:
        if not value or not 0 < int(value) <= datetime.datetime.now(datetime.timezone.utc).timestamp() + 300:
            return ''
        d = datetime.datetime.fromtimestamp(int(value), CAIRO)
    except (ValueError, TypeError, OverflowError, OSError):
        return ''
    label = f'{arn(d.day)} {MONTHS_AR[d.month - 1]} {arn(d.year)}'
    return f'<span data-last-seen="{int(value)}">آخر تحديث: {label}</span>'



STYLE = """<style>
.crumbs{font-size:13px;color:#6b655c;margin:0 0 14px;display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.crumbs a{color:#6b655c;text-decoration:none}
.crumbs a:hover{text-decoration:underline}
.pdp{display:grid;grid-template-columns:minmax(0,360px) minmax(0,1fr);gap:28px;align-items:start}
.pdp-media{background:#fff;border:1px solid #e8e0d1;border-radius:16px;padding:14px;display:flex;align-items:center;justify-content:center;min-height:220px}
.pdp-media img{width:100%;height:auto;max-height:340px;object-fit:contain;display:block;border-radius:10px}
.pdp h1{font-size:clamp(20px,2.6vw,28px);font-weight:900;line-height:1.45;margin:8px 0 12px}
.pdp .deal-points{margin:0 0 14px}
.pdp .btn-deal{display:block;text-align:center;margin-top:12px}
.tg-cta{margin-top:12px;background:#f1ece0;border:1px solid #e8e0d1;border-radius:12px;padding:14px 16px}
.tg-cta p{margin:0;font-size:14px;line-height:1.7;color:#0a0a0e}
.tg-cta .tg-cta-l1{font-weight:700}
.tg-cta .tg-cta-btn{display:flex;width:100%;box-sizing:border-box;align-items:center;justify-content:center;gap:8px;background:#229ED9;color:#fff;text-decoration:none;padding:12px 20px;border-radius:12px;font-weight:700;font-size:15px;margin-top:10px}
@media(max-width:720px){.tg-cta .tg-cta-btn{width:100%;box-sizing:border-box}}
.pdp-links{margin-top:12px;font-size:14px;color:#6b655c;display:flex;gap:10px;flex-wrap:wrap}
.pdp-links a{color:#0a0a0e;text-decoration:underline}
.pdp-meta{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}
.pdp-meta span{font-size:12px;background:#fdf5e7;border:1px solid #e8e0d1;border-radius:999px;padding:4px 10px;color:#3d3a35}
.pdp-related{margin-top:22px;border-top:1px solid #e8e0d1;padding-top:14px}
.pdp-related h2{font-size:16px;font-weight:800;margin:0 0 8px}
.pdp-related ul{margin:0;padding:0;list-style:none;display:flex;gap:10px;flex-wrap:wrap}
.pdp-related a{font-size:13px;color:#0a0a0e;background:#fdf5e7;border:1px solid #e8e0d1;border-radius:999px;padding:6px 12px;text-decoration:none}
@media(max-width:720px){.pdp{grid-template-columns:1fr;gap:14px}.pdp-media{min-height:0}.pdp-media img{max-height:205px}.pdp-body>.btn-deal{min-height:44px;margin:4px 0 14px}.pdp-meta span{font-size:13px}}
</style>"""


try:                                  # scripts/title_ar.py: bot API, then the repo cache, then a keyless translator
    from title_ar import title_ar as ar_name, bidi
    from title_ar import BY_ASIN as _BY_ASIN
    BY_ASIN_KEYS = set(_BY_ASIN.keys())
except Exception:                     # a product name must never stop the build
    def ar_name(asin, title, cat_label=''):
        return title

    def bidi(text):
        return text

    BY_ASIN_KEYS = set()


# 2026-12-31 (main): بلوك محتوى فريد لكل صفحة منتج — ٢٥ صفحة، نص جاهز من وكيل النمو.
# بيظهر قبل أي بلوك محتوى تاني في الصفحة، وفي HTML عادي مش JS، والنص حرفي بدون أي تعديل.
try:
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'content_blocks.json'), encoding='utf-8') as _cb:
        CONTENT_BLOCKS = json.load(_cb) or {}
except Exception:
    CONTENT_BLOCKS = {}


try:
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'product_rich.json'), encoding='utf-8') as _rb:
        RICH_BLOCKS = json.load(_rb) or {}
except Exception:
    RICH_BLOCKS = {}


AUTO_LABELS = (('brand', 'العلامة التجارية'), ('model', 'الموديل'), ('material', 'الخامة'),
               ('color', 'اللون'), ('size', 'المقاس'), ('weight', 'الوزن'),
               ('power', 'القدرة'), ('capacity', 'السعة'), ('pieces', 'عدد القطع'))


# 2026-12-31 (main): الجدول يعرض اللي إحنا واثقين فيه بس. الوزن الغلط أسوأ من مفيش وزن:
# «٢٤٩ جرام» لبوتاجاز ٩٠ سم بيخلي الزائر يفقد الثقة في الجدول كله. فبنشيل أي وزن برّه
# النطاق المعقول لنوع المنتج، وبنشيل أي قيمة فاضية أو مكررة.
ATTR_AR = {
    'glass': 'زجاج', 'stainless steel': 'ستانلس ستيل', 'steel': 'ستانلس ستيل',
    'plastic': 'بلاستيك', 'cotton': 'قطن', 'polyester': 'بوليستر', 'leather': 'جلد',
    'wood': 'خشب', 'aluminium': 'ألومنيوم', 'aluminum': 'ألومنيوم', 'silicone': 'سيليكون',
    'ceramic': 'سيراميك', 'rubber': 'مطاط', 'metal': 'معدن', 'fabric': 'قماش',
    'black': 'أسود', 'white': 'أبيض', 'silver': 'فضي', 'grey': 'رمادي', 'gray': 'رمادي',
    'red': 'أحمر', 'blue': 'أزرق', 'green': 'أخضر', 'gold': 'ذهبي', 'beige': 'بيج',
    'pink': 'وردي', 'brown': 'بني', 'multicolor': 'متعدد الألوان',
}
# 2026-12-31 (main): أسماء المنتجات في الفيد إنجليزي كتير، فالقواعد لازم تشمل الاتنين،
# وإلا الوزن السليم بيتشال. والوحدات مكتوبة «3 Kilograms» مش «3 kg».
WEIGHT_RULES = (
    (('بوتاجاز', 'ثلاجة', 'غسالة', 'تكييف', 'فريزر', 'سخان', 'فرن', 'مكيف', 'بوتجاز',
      'cooker', 'oven', 'fridge', 'refrigerator', 'washing machine', 'air conditioner',
      'freezer', 'water heater', 'microwave', 'dishwasher', 'dryer'),
     8000, 250000),
    (('لاب توب', 'لابتوب', 'شاشة', 'تلفزيون', 'طابعة', 'مونيتور',
      'laptop', 'monitor', 'printer', 'television', 'smart tv'),
     300, 30000),
    (('موبايل', 'هاتف', 'تابلت', 'سماعة', 'ساعة', 'باد',
      'phone', 'tablet', 'headphone', 'earbud', 'smartwatch', 'smart watch'),
     30, 3000),
    (('مكنسة', 'خلاط', 'مفرمة', 'مضرب', 'مكواة',
      'vacuum', 'blender', 'mixer', 'chopper', 'grill', 'toaster', 'kettle',
      'food processor', 'shaver', 'hair dryer', 'fan'),
     100, 15000),
)


def _weight_g(v):
    """الوزن بالجرام، أو None لو مش مفهوم."""
    s = str(v or '').lower().replace(',', ' ').strip()
    m = re.search(r'([\d.]+)\s*(kilograms|kilogram|kilos|kilo|kgs|kg|grams|gramme|gram|g|'
                  r'كجم|كيلوجرام|كيلو|كج|جرام|غرام|جم)?', s)
    if not m:
        return None
    try:
        n = float(m.group(1))
    except ValueError:
        return None
    unit = (m.group(2) or '').strip()
    if unit in ('كجم', 'كيلو', 'كج', 'كيلوجرام', 'kg', 'kgs', 'kilo', 'kilos', 'kilogram', 'kilograms'):
        n *= 1000
    return n if n > 0 else None


def _weight_ok(name, v):
    g = _weight_g(v)
    if g is None:
        return False
    low = str(name or '').lower()
    for keys, lo, hi in WEIGHT_RULES:
        if any(k in low for k in keys):
            return lo <= g <= hi
    return False          # نوع مش معروف: منعرضش وزن، أحسن من وزن مش متحقق منه


def _attr_value(key, lab, val, name):
    """قيمة الأتريبوت جاهزة للعرض، أو '' لو مش واثقين فيها."""
    v = str(val or '').strip()
    if not v or v.lower() in ('nan', 'none', 'null', '-', 'غير محدد'):
        return ''
    if key == 'weight':
        return v if _weight_ok(name, v) else ''
    ar = ATTR_AR.get(v.lower())
    return ar if ar else v


def auto_specs(d):
    """بلوك مواصفات من أتريبيوت الفيد زي ما هي — صفر تأليف."""
    attrs = [(lab, str(d[k]).strip()) for k, lab in AUTO_LABELS if d.get(k)]
    if not attrs:
        return None
    title = (d.get('title') or '').strip().rstrip('.,')
    return {
        'khulasa': title + ' — ' + '، '.join('%s %s' % (lab, v) for lab, v in attrs) + '.',
        'specs': ' '.join('%s: %s.' % (lab, v) for lab, v in attrs),
    }


def _page_name(d):
    """الاسم العربي النهائي لصفحة منتج — نفس اللي page() بيحسبه."""
    label = CAT.get(effective_cat(d), CAT['other'])[0]
    return latn(ar_name(d.get('asin'), d.get('title') or '', label)).strip()


def _model_token(d, name):
    """أوضح حاجة تفرّق المنتج: الموديل، وإلا أول توكن لاتيني/رقمي في الاسم."""
    m = (d.get('model') if isinstance(d.get('model'), str) else '') or ''
    m = m.strip()
    if len(m) >= 3:
        return m
    for tok in re.findall(r'[A-Za-z0-9][A-Za-z0-9\-]{2,}', name):
        if re.search(r'\d', tok) and (re.search(r'[A-Za-z]', tok) or len(tok) >= 4):
            return tok
    return ''


def _dedupe_titles(deals):
    """كل عنوان لازم يبقى فريد على مستوى الموقع.

    الترتيب: الموديل، وبعده أول كلمة بتفرّق المنتج عن اللي زيه (اللون غالبًا)،
    وبعدها رقم الصفحة كحل أخير. الفاصل « · » وبمسافة قبله، عشان العنوان يفضل مقروء.
    """
    TITLE_EXTRA.clear()
    names, models = {}, {}
    for d in deals:
        a = (d.get('asin') or '').strip().upper()
        if not re.fullmatch(r'[A-Z0-9]{10}', a) or a in names:
            continue
        names[a] = _page_name(d)
        models[a] = _model_token(d, names[a])

    def _final(a):
        return serp_title(names[a], extra=TITLE_EXTRA.get(a, ''))

    def _dups():
        g = {}
        for a in names:
            g.setdefault(_final(a), []).append(a)
        return {t: v for t, v in g.items() if len(v) > 1}

    groups = _dups()
    if not groups:
        return

    # 1) الموديل
    for _t, group in groups.items():
        for a in group:
            if models[a]:
                TITLE_EXTRA[a] = ' · ' + models[a]

    # 2) أول كلمة بتفرّق المنتج عن الباقيين
    for _t, group in _dups().items():
        for a in group:
            others = [names[b] for b in group if b != a]
            pick = ''
            for w in names[a].split():
                w = w.strip('،,.·')
                if len(w) >= 3 and not re.fullmatch(r'[\d.,]+', w) and not any(w in o for o in others):
                    pick = w
                    break
            if pick:
                TITLE_EXTRA[a] = (TITLE_EXTRA.get(a, '') + ' · ' + pick).rstrip()

    # 3) رقم الصفحة لو لسه فيه تطابق
    for _t, group in _dups().items():
        for i, a in enumerate(group):
            TITLE_EXTRA[a] = (TITLE_EXTRA.get(a, '') + ' · ' + str(i + 1)).rstrip()


def page(d, rel=None, specs=None, dup=False, dup_meta=False):
    cat = effective_cat(d)
    label, noun, suits, check, flaw, guide = CAT.get(cat, CAT['other'])
    # 2027-01-01 (main/Ahmed): فقرة «لمين مناسب» كانت قالب ثابت لكل قسم، فـ1018 صفحة من
    # 1073 طلعت بنفس النص حرفيًا. بقت بتتولّد من صفة في عنوان المنتج + احتياج القسم +
    # سطر ختامي، باختيار حتمي بالـASIN (ثابت بين بناء وبناء). ١٠٠٠ منتج → ٩٠٨ فقرة مختلفة.
    suits_meta = suits
    try:
        from suits_gen import suits_for as _suits_for
        _gen = _suits_for(d.get('title') or '', cat, d.get('asin') or '')
        if _gen:
            suits = [_gen]
            # وصف الميتا بيبني جملة «مناسب لـ{...}»، فلازم عبارة استخدام مش جملة كاملة.
            # أول جملة من الفقرة المولّدة بتكون صفة («بلون أسود…»)، فتطلع «مناسب لـبلون أسود»
            # وده مكسور. فبناخد عبارة الاستخدام من قوالب القسم نفسها، باختيار حتمي بالـASIN
            # (تنويع من غير كسر القواعد ومن غير نص مخترع).
            _opts = [x for x in (suits_meta or []) if isinstance(x, str) and x.strip()]
            if _opts:
                import zlib as _z
                _k = _z.crc32(("%s|meta" % (d.get('asin') or '')).encode('utf-8')) % len(_opts)
                suits_meta = [_opts[_k]]
    except Exception:
        pass
    title = latn(ar_name(d.get('asin'), d['title'], label)).strip()
    SPEC_KEYS = ('khulasa', 'specs', 'lemin', 'rageh', 'eib', 'badeel')
    use_specs = bool(specs) and all((specs.get(k) or '').strip() for k in SPEC_KEYS)
    auto = None if use_specs else auto_specs(d)
    asin = d['asin']
    if TITLE_EXTRA.get(str(asin).upper()):
        extra = TITLE_EXTRA[str(asin).upper()]
    elif dup and str(asin).upper() not in BY_ASIN_KEYS:
        model = d.get('model') if isinstance(d.get('model'), str) else ''
        model = (model or '').strip()
        if model and len(model) <= 20 and re.search(r'[0-9]', model):
            extra = ' · طراز ' + model
        else:
            extra = ' · ' + (label or noun or 'منتج')
    else:
        extra = ""
    brand = d.get('brand') if isinstance(d.get('brand'), str) else None
    sp = specs_of(title)
    used = d.get('src') == 'resale'
    kind = 'مستعمل · أمازون ريسيل' if used else 'جديد'
    product_fact = '، '.join(f'{n} {u}' for n, u in sp)
    meta_desc = product_summary(title, label, sp, asin if dup_meta else None, suits_meta)
    desc = (f"{specs['khulasa'].strip()} {specs['specs'].strip()}" if use_specs else meta_desc)
    # 2026-12-31 (main): الفيد بيدي صورة واحدة بمقاس 320. نفس اللينك بيخدم مقاس 800 من
    # سيرفرات أمازون (اختُبر على ٣٠ منتج: 30/30 بيرجع 200) — مش صورة جديدة ومش تخزين عندنا.
    img_src = d.get('img') or 'https://takhfidaty.com/assets/img/earbuds.jpg'
    if '_AC_UL320_' in img_src:
        img_src = img_src.replace('_AC_UL320_', '_AC_SL800_')
    # 2026-12-31 (main): كارت الشير كان صورة القسم، فأي شير منتج بيطلع كارت قسم.
    # og:image بقى نفس صورة المنتج (نفس اللي في primaryImageOfPage) — سطر واحد، أثر يومي.
    og_card = img_src
    url = f"https://takhfidaty.com/p/{asin}"
    amz_url = 'https://www.amazon.eg/dp/%s%s' % (asin, TAGQ)
    # 2026-12-31 (main): «بيانات التاجر» في Search Console كانت بتقول عنصر غير صالح.
    # السبب: Offer بدون price و priceCurrency (وavailability) — ودي حقول إلزامية عند جوجل.
    # والسعر ممنوع يظهر في أي حاجة عامة (قرار أحمد)، فمفيش Offer صالح ممكن يطلع من غير سعر.
    # الحل: نشيل offers خالص. المقتطف بيفضل مؤهل بصورة المنتج + الاسم، ومفيش عرض مكسور نعلنه.
    product = {"@type":"Product","name":title,"image":[img_src],"sku":asin,"url":url,
               "description":desc[:300],"category":label,"inLanguage":"ar-EG",
               "sameAs":[amz_url]}
    # 2026-12-31 (main): brand من الفيد لو موجود، وإلا اللي اتطلّع من العنوان.
    _brand = (d.get('brand') or '').strip() or (brand or '').strip()
    if _brand: product["brand"] = {"@type":"Brand","name":_brand}
    ld1 = {"@context":"https://schema.org","@type":"ItemPage","name":title,"url":url,
           "inLanguage":"ar-EG",
           "primaryImageOfPage":{"@type":"ImageObject","url":img_src},
           "mainEntity":product}
    cat_slug = cat if (cat in LINK_CATS and (PUBLISHED_CATS is None or cat in PUBLISHED_CATS)) else None
    cat_url = ("https://takhfidaty.com/c/%s" % cat_slug) if cat_slug else None
    crumbs = [{"@type":"ListItem","position":1,"name":"الرئيسية","item":"https://takhfidaty.com/"}]
    if cat_slug:
        crumbs.append({"@type":"ListItem","position":2,"name":label,"item":cat_url})
    crumbs.append({"@type":"ListItem","position":len(crumbs)+1,"name":title,"item":url})
    ld2 = {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":crumbs}
    rel = rel or []
    if use_specs:
        lis = [
            '<li><b>الخلاصة:</b> %s</li>' % esc(specs['khulasa'].strip()),
            '<li><b>المواصفات المهمة:</b> %s</li>' % esc(specs['specs'].strip()),
        ] + [
            '<li><b>%s:</b> %s</li>' % (lab, esc(specs[k].strip()))
            for k, lab in (('momayzat','إيه اللي بيميزه'), ('estekhdam','الاستخدام والتنظيف'), ('daman','الضمان'))
            if (specs.get(k) or '').strip()
        ] + [
            '<li><b>لمين:</b> %s</li>' % esc(specs['lemin'].strip()),
            '<li><b>راجعه قبل ما تشتري:</b> %s</li>' % esc(specs['rageh'].strip()),
            '<li><b>عيب محتمل:</b> %s</li>' % esc(specs['eib'].strip()),
            '<li><b>بديل لو:</b> %s</li>' % esc(specs['badeel'].strip()),
        ]
    elif auto:
        lis = [
            '<li><b>الخلاصة:</b> %s</li>' % esc(auto['khulasa']),
            '<li><b>المواصفات المهمة:</b> %s</li>' % esc(auto['specs']),
        ]
    else:
        lis = []
        if product_fact:
            lis.append('<li><b>مواصفات مذكورة في اسم العرض:</b> %s</li>' % esc(product_fact))
        else:
            lis.append('<li><b>تمييز نفس المنتج على أمازون:</b> <bdi>%s</bdi></li>' % esc(asin))
        if check:
            lis.append('<li><b>قبل ما تشتري:</b> %s</li>' % check)
    LIS = '\n          '.join(lis)
    # بلوك المحتوى الفريد: أول حاجة تحت العنوان، قبل أي بلوك تاني
    UNIQ = ''
    _blk = CONTENT_BLOCKS.get(asin)
    if _blk:
        UNIQ = '<p class="uniq-about">%s</p>' % esc(_blk)
    # 2027-01-02 (main): بلوك منسّق (جدول مواصفات + أقسام + أسئلة) لصفحات معيّنة.
    # جاهز كـHTML من بيانات المنتج المخزنة نفسها، وبيتحط قبل البلوك النصي.
    _rich = RICH_BLOCKS.get(asin)
    if _rich:
        UNIQ = '<div class="rich-about">%s</div>' % _rich
    # 2026-12-31 (main): صفحات المنتج كانت ~١٥٣ كلمة، وده أقل من إن جوجل يعتبرها محتوى.
    # الأقسام دي بتضيف شرح استخدام ومقارنة وإرجاع — كله من بيانات الفيد ومن أدلة الموقع
    # نفسه، بلا سعر وبلا نسبة وبلا أي ادعاء تجربة. مفيش هنا ولا رقم سعر ولا مدة توصيل.
    _attrs = []
    for _k, _lab in AUTO_LABELS:
        if not d.get(_k):
            continue
        _v = _attr_value(_k, _lab, d.get(_k), title)
        if _v and all(_v != _prev for _p, _prev in _attrs):
            _attrs.append((_lab, _v))
    ATTRS = ''
    if _attrs:
        ATTRS = '<table class="spec-table"><tbody>' + ''.join(
            '<tr><th>%s</th><td>%s</td></tr>' % (esc(lab), esc(val)) for lab, val in _attrs) + '</tbody></table>'
    # 2026-12-31 (main): قسم «إيه اللي يميّزه» كان بيطلع عنوان من غير كلام لما المنتج
    # ماعندوش أتريبيات. عنوان فاضي أسوأ من قسم مش موجود، فبنخفيه بدل ما نسيبه.
    # 2026-12-31 (main): قاعدة عامة — أي قسم مخرجوش محتوى حقيقي يتشال، مش يظهر فاضي.
    SUITS = ''
    if suits:
        SUITS = '<h2>لمين مناسب</h2><p>%s</p>' % esc(' '.join(suits))
    _feat = (product_fact or (auto['specs'] if auto else '') or '').strip()
    FEATURE = ''
    if _feat or ATTRS:
        FEATURE = '<h2>إيه اللي يميّزه</h2>'
        if _feat:
            FEATURE += '<p>%s</p>' % esc(_feat)
        FEATURE += ATTRS
    ABOUT = f'''<div class="pdp-about">
        {SUITS}
        {FEATURE}
        <h2>قبل ما تدفع</h2>
        <ul>
          <li><b>العنوان:</b> راجع العنوان والتليفون في صفحة الدفع قبل الشراء، لأن الشحنة بتمشي عليه.</li>
          <li><b>البائع:</b> شوف مين بيبيع ومين بيشحن من سطر البائع في صفحة المنتج، لأن ده اللي بيحدد الإرجاع والضمان.</li>
          <li><b>النسخة:</b> اتأكد من السعة أو المقاس أو اللون في اسم العرض، لأن نفس المنتج بيتكرر بأكتر من نسخة.</li>
          <li><b>السعر:</b> الرقم المعتمد هو اللي في صفحة أمازون وقت الشراء، والصفحة عندنا مش بتحفظ سعر.</li>
        </ul>
        <h2>إيه اللي تراعيه قبل الشراء</h2>
        <ul>
          <li><b>المواصفات:</b> {esc(check)}</li>
          <li><b>التقييمات:</b> {esc(flaw)}</li>
          <li><b>الإرجاع:</b> سياسة الإرجاع بتتحدد حسب المنتج والبائع، والخطوات مشروحة في <a href="/q/amazon-eg-returns">إزاي أرجّع منتج من أمازون</a>.</li>
          <li><b>المتابعة:</b> بعد الشراء بتتابع الطلب من حسابك، والخطوات في <a href="/q/amazon-eg-order-tracking">إزاي أتابع طلبي</a>.</li>
        </ul>
        <h2>إزاي تقارن نفس المنتج عند بائع تاني</h2>
        <p>ابحث برقم الموديل مش باسم المنتج، وقارن الرقم النهائي شامل الشحن، وبص على مين بيستقبل الإرجاع. التفاصيل في <a href="/q/amazon-eg-cheaper-other-seller">إزاي ألاقي نفس المنتج أرخص من بائع تاني</a>.</p>
        <h2>السعر والحالة</h2>
        <p>الصفحة دي بتشرح المنتج، مش بتحفظ سعره. السعر والحالة بيتغيروا على أمازون على مدار اليوم، والرقم المعتمد هو اللي بتشوفه في صفحة المنتج نفسها. لو عايز تعرف السعر قبل ما تشتري، الخطوات في <a href="/q/good-deal-before-buying">إزاي تعرف إن السعر ده كويس</a>.</p>
      </div>'''

    crumb_cat = ('<a href="/c/%s">%s</a><span>›</span>' % (cat_slug, label)) if cat_slug else ''
    chip_html = ('<a class="chip" style="text-decoration:none" href="/c/%s">%s</a>' % (cat_slug, label)) if cat_slug else '<span class="chip">%s</span>' % label
    allcat_html = ('<a href="/c/%s">كل عروض %s</a>' % (cat_slug, label)) if cat_slug else '<a href="/deals">كل العروض</a>'
    title_tag = esc(serp_title(title, extra=extra))
    RELBLOCK = ''
    # 2026-12-30: لينك دعوة موسوم باسم site. لو اللينك فاضي البلوك مبيظهرش خالص.
    tg_block = TG_BLOCK
    if rel:
        items = ''.join(f'<li><a href="/p/{a}">{esc(t)}</a></li>' for a,t in rel)
        RELBLOCK = f'<div class="pdp-related"><h2>عروض تانية في نفس القسم</h2><ul>{items}</ul></div>'
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title_tag}</title>
<meta name="description" content="{esc(meta_desc)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0a0a0e">
<link rel="canonical" href="{url}">
<meta property="og:type" content="product">
<meta property="og:site_name" content="تخفيضاتي">
<meta property="og:title" content="{title_tag}">
<meta property="og:description" content="{esc(meta_desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{esc(og_card)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(title)}">
<meta property="og:locale" content="ar_EG">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title_tag}">
<meta name="twitter:description" content="{esc(meta_desc)}">
<meta name="twitter:image" content="{esc(og_card)}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%230a0a0e'/%3E%3Ctext x='32' y='45' font-size='34' font-family='Arial' font-weight='bold' fill='white' text-anchor='middle'%3E%D9%AA%3C/text%3E%3C/svg%3E">
<link rel="preload" href="/fonts/cairo-arabic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/deals.css">
{STYLE}
<script type="application/ld+json">{json.dumps(ld1, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(ld2, ensure_ascii=False)}</script>
</head>
<body>
{HEADER}<main id="main">
<section class="section" style="padding-top:26px">
  <div class="wrap">
    <nav class="crumbs" aria-label="مسار التنقل">
      <a href="/">الرئيسية</a><span>›</span>{crumb_cat}<span aria-current="page">{esc(clip(title,60))}</span>
    </nav>
    <div class="pdp">
      <div class="pdp-media">
        <img src="{esc(img_src)}" alt="{esc(title)}" width="600" height="600" loading="eager" decoding="async">
      </div>
      <div class="pdp-body">
        {chip_html}
        <h1>{esc(bidi(title))}</h1>
        <p class="price-line"><span class="pl-d">السعر بيتغير على أمازون كل يوم. إحنا بنعرض اللي مابيتغير: المنتج.</span><span class="pl-m">السعر على أمازون، لأنه بيتغير.</span></p>
        <a class="btn btn-deal" href="https://www.amazon.eg/dp/{asin}?tag=takhfidaty00-21" target="_blank" rel="nofollow sponsored noopener">شوف السعر على أمازون</a>
        {tg_block}
        {UNIQ}
        <ul class="deal-points">
          {LIS}
        </ul>
        {ABOUT}
        <div class="price-block">
          <div class="price-on-amazon"><b>السعر على أمازون</b><span>السعر والحالة بيتغيروا على أمازون، فالسعر المعتمد هو اللي بتشوفه في صفحة المنتج. الموقع مش بيحفظ أسعار.</span></div>
        </div>
        <div class="pdp-links">
          <a href="{guide}">اقرا قبل ما تقرر</a>
          <a href="/articles/amazon-vs-noon">أمازون مصر ولا نون</a>
          {allcat_html}
          <a href="/">كل العروض الحية</a>
        </div>
        {RELBLOCK}
        <div class="pdp-meta">
          <span>القسم: {label}</span>
          <span>النوع: {kind}</span>
          {seen_badge(d.get('seen'))}
          <span>ASIN: {asin}</span>
        </div>
      </div>
    </div>
  </div>
</section>
</main>
{FOOTER}"""






SKIPPED = 0   # صفحات منتج مكتوبة زي ما هي - مفيش داعي نكتبها
WRITTEN = 0   # صفحات منتج اتكتبت فعلاً

_ASSET_RE = re.compile(r'(/assets/[A-Za-z0-9._/-]+\.(?:css|js))(?:\?v=[0-9A-Za-z]+)?')


def _norm_stamp(html):
    """نفس الصفحة من غير نسخة الأصول — للمقارنة قبل الكتابة."""
    html = _ASSET_RE.sub(r'\1', html)
    try:                    # notify.inject بتحقن الوسوم بعد الكتابة، فالمقارنة لازم تشيلها
        from notify import _inject as _notify_inject
        html = _notify_inject(html)[0]
    except Exception:
        pass
    # الأرقام الهندية بتتحول بعد الكتابة، فالمقارنة لازم تتجاهل الفرق
    return re.sub('[\u0660-\u0669]', lambda m: str(ord(m.group(0)) - 0x660), html)


RELATED = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'related.json')


def _load_related():
    """الـ3 «عروض تانية» مثبّتين لكل منتج — بدل ما يتغيّروا كل بيلد مع ترتيب الفيد."""
    try:
        with open(RELATED, encoding='utf-8') as fh:
            d = json.load(fh)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_related(m):
    try:
        with open(RELATED, 'w', encoding='utf-8') as fh:
            json.dump(m, fh, ensure_ascii=False, indent=0, sort_keys=True)
    except OSError:
        pass


def render_all(deals, outdir, specs_map=None):
    """Write one page per live deal. Returns the list of ASINs written."""
    global SKIPPED, WRITTEN
    SKIPPED = 0
    WRITTEN = 0
    from collections import defaultdict
    bycat = defaultdict(list)
    for d in deals:
        a = (d.get('asin') or '').strip().upper()
        if re.fullmatch(r'[A-Z0-9]{10}', a):
            bycat[effective_cat(d)].append((a, (d.get('title') or '').strip()))

    global PUBLISHED_CATS
    _cdir = os.path.join(outdir, 'c')
    if os.path.isdir(_cdir):
        PUBLISHED_CATS = {n[:-5] for n in os.listdir(_cdir)
                          if n.endswith('.html') and n != 'index.html'}


    pinned = _load_related()
    pinned_dirty = [False]
    titles = {a: t for pool in bycat.values() for a, t in pool}

    def related(asin, cat, n=3):
        pool = bycat.get(cat) or []
        if len(pool) < 2:
            pool = bycat.get('fashion') or []
        keep = [a for a in (pinned.get(asin) or []) if a != asin and a in titles][:n]
        # link text = Arabic name (same helper as the H1)
        _lbl = CAT.get(cat, CAT['other'])[0]

        def _aname(a):
            return clip(ar_name(a, titles.get(a, ''), _lbl), 60)

        if len(keep) >= n:
            return [(a, _aname(a)) for a in keep]
        chosen = list(keep)
        for a, t in sorted(pool):
            if a == asin or a in chosen:
                continue
            chosen.append(a)
            if len(chosen) >= n:
                break
        if len(chosen) < n:
            for a, t in sorted((x for pool2 in bycat.values() for x in pool2)):
                if a == asin or a in chosen:
                    continue
                chosen.append(a)
                if len(chosen) >= n:
                    break
        if pinned.get(asin) != chosen:
            pinned[asin] = chosen
            pinned_dirty[0] = True
        return [(a, _aname(a)) for a in chosen]


    from collections import Counter
    _dedupe_titles(deals)
    tc = Counter(serp_title(d.get('title') or '') for d in deals)
    mc = Counter(product_summary((d.get('title') or ''), CAT.get(effective_cat(d), CAT['other'])[0],
                                  specs_of(d.get('title') or '')) for d in deals)
    os.makedirs(outdir + '/p', exist_ok=True)
    urls, seen = [], set()
    for d in deals:
        asin = (d.get('asin') or '').strip().upper()
        if not re.fullmatch(r'[A-Z0-9]{10}', asin) or asin in seen:
            continue
        seen.add(asin)
        d = dict(d)
        d['asin'] = asin
        html_out = page(d, related(asin, effective_cat(d)), (specs_map or {}).get(asin),
                        dup=tc[serp_title(d['title'])] > 1,
                        dup_meta=mc[product_summary(d['title'], CAT.get(effective_cat(d), CAT['other'])[0], specs_of(d['title']))] > 1)
        # 2026-12-30 (main): البيلد بيكتب 1800+ صفحة كل مرة. لو الصفحة زي ما هي (بعد تجاهل ?v=)
        # مفيش داعي نكتبها تاني.
        dest = '%s/p/%s.html' % (outdir, asin)
        try:
            with open(dest, encoding='utf-8') as fh:
                if _norm_stamp(fh.read()) == _norm_stamp(html_out):
                    SKIPPED += 1
                    urls.append(asin)
                    continue
        except OSError:
            pass
        with open(dest, 'w', encoding='utf-8') as fh:
            fh.write(html_out)
        WRITTEN += 1
        urls.append(asin)
    if pinned_dirty[0]:
        _save_related(pinned)
    return urls
