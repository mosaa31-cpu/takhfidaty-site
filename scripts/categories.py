#!/usr/bin/env python3
"""صفحات الأقسام (/c/<slug>) + ربطها في فوتر الموقع.




الصفحة بتتولّد من نفس العروض الحية اللي بتغذي /deals و/p، وبتستخدم نفس كلاسات
الموقع (deals.css) عشان الشكل يفضل زي ما هو. كل قسم ليه نص مكتوب مخصوص ليه،
ومفيش أي أسعار.




بتتنفذ من scripts/update.py بعد توليد صفحات المنتجات.
"""




import html
import json
import os
import re




SITE_BASE = 'https://takhfidaty.com'
PAGE_SIZE = 48
EVERGREEN = frozenset(('kids', 'pets'))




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
    ('pets', ('قطة', 'قطط', 'كلب', 'كلاب', 'طعام جاف', 'طعام مجفف', 'royal canin',
              'pedigree', 'whiskas', 'cat food', 'dog food', 'litter', 'رمل قطط',
              'حيوان', 'pet ')),
    ('tools', ('منشار', 'مثقاب', 'شاكوش', 'مفك', 'صاروخ', 'ماكينة لحام', 'ضاغط هواء',
               'طقم عدة', 'عدة يدوية', 'total tools', 'saw', 'drill', 'compressor',
               'wrench', 'screwdriver', 'tool kit')),
    ('home', ('فرن', 'ميكروويف', 'خلاط', 'غلاية', 'مكواة', 'شفاط', 'سخان', 'مروحة',
              'oven', 'microwave', 'blender', 'kettle', 'iron', 'heater', 'fan ')),
    ('electronics', ('redmi', 'smartphone', 'هاتف', 'موبايل', 'لابتوب', 'تابلت', 'شاحن',
                     'سماعة', 'باور بانك', 'charger', 'headphone', 'earbuds',
                     'power bank', 'tablet', 'laptop', 'monitor', 'شاشة')),
    ('fashion', ('تيشرت', 'قميص', 'بنطلون', 'جاكيت', 'فستان', 'حذاء', 'حزام', 'جوارب',
                 't-shirt', 'shirt', 'pants', 'jacket', 'dress', 'shoes', 'belt',
                 'socks', 'هودي')),
    ('garden', ('نبات', 'أصيص', 'شجرة', 'خرطوم', 'plant', 'garden', 'pot ')),
    ('toys', ('لعبة', 'ألعاب', 'toy', 'puzzle', 'بازل')),
    ('office', ('كرسي مكتب', 'مكتب', 'قلم', 'دفتر', 'desk', 'chair', 'notebook', 'pen ')),
)








SUBLABEL_TO_CAT = {
    'hairmask': 'beauty', 'cam': 'electronics', 'cookware': 'home',
    'vacuum': 'home', 'kitchen': 'home',
}


def effective_cat(d):
    """The category a product is published under (never the unlinked 'other' bucket
    when a keyword rule can place it)."""
    cat = d.get('cat') or 'other'
    cat = SUBLABEL_TO_CAT.get(cat, cat)
    if cat != 'other':
        return cat
    t = (d.get('title') or '').lower()
    for slug, keys in CAT_OVERRIDES:
        if any(k in t for k in keys):
            return slug
    return 'other'








# label, h1, intro paragraphs, related article slugs
CATS = {
    'electronics': (
        'إلكترونيات',
        'عروض إلكترونيات على امازون مصر',
        ['الموبايل والسماعة والشاحن واللابتوب من أكتر الحاجات اللي بتتقرر بالسعر والمواصفات مع بعض. '
         'قبل ما تشتري، اتأكد من الموديل بالكود بالظبط: نفس الاسم ممكن يتكرر بأكثر من نسخة، والفرق بينهم في الذاكرة أو المنفذ أو الضمان.',
         'راجع برضه التوافق مع اللي عندك: الشاحن والكابل والسماعة لازم يشتغلوا مع الأجهزة اللي في إيدك، '
         'ومهم تعرف الضمان محلي ولا دولي لأن ده اللي بيحدد حاجتك لخدمة الصيانة بعد كده.'],
        ['amazon-best-sellers', 'amazon-cash-on-delivery', 'amazon-coupon-how', 'amazon-coupons-guide', 'amazon-disadvantages', 'amazon-egypt-guide', 'amazon-installments', 'amazon-sale-months', 'amazon-shipping-fees', 'best-time-to-buy', 'bluetooth-cutting', 'charger-guide', 'delivery-tracking', 'earbuds-guide', 'fake-reviews', 'first-amazon-order', 'how-to-use-amazon-deals', 'laptop-for-university', 'latest-amazon-discounts', 'original-vs-fake', 'phone-budget-guide', 'phone-online-buying', 'powerbank-flight', 'powerbank-guide', 'redmi-accessories-guide', 'renewed-mobiles', 'seller-trust', 'tv-size-guide', 'warranty-guide', 'xiaomi-phones-guide'],
    ),
    'home': (
        'المنزل',
        'عروض أدوات المنزل على امازون مصر',
        ['أدوات المطبخ والأجهزة المنزلية بتتشرى عشان تفضل سنين، فالمقاس والاستهلاك وقطع الغيار أهم من الشكل. '
         'قبل ما تختار، شوف المساحة اللي عندك بالظبط، ومحتاج الحاجة تشتغل بكهربا عادية ولا خط مباشر.',
         'واقرا التقييمات السلبية الأول: هي اللي بتوضح العيوب اللي بتتكرر مع الاستخدام اليومي، زي الصوت أو التنضيف أو قوة الشفط.'],
        ['ac-guide', 'airfryer-guide', 'blender-guide', 'coffee-guide', 'cookware-granite', 'cookware-set-size', 'dough-kneading-guide', 'energy-label', 'food-processor-guide', 'fridge-guide', 'gas-cooker-guide', 'kitchen-machine-guide', 'kitchen-small-appliances', 'microwave-guide', 'real-discount', 'towels-guide', 'vacuum-guide', 'water-heater'],
    ),
    'fashion': (
        'أزياء',
        'عروض أزياء على امازون مصر',
        ['اللبس أونلاين بيعتمد على المقاس أكتر من أي حاجة. افتح جدول المقاسات في صفحة المنتج وقارنه بمقاسك '
         'في قطعة عندك بتقيس كويس، لأن نفس المقاس ممكن يفرق بين ماركة والتانية.',
         'وشوف سياسة الاستبدال قبل الدفع: بعض القطع بترجع مجانًا وبعضها لأ، والمقاس الغلط هو أشهر سبب للإرجاع.'],
        ['adidas-shoes-guide', 'bags-guide', 'clothing-size-guide', 'men-sneakers-guide', 'online-returns', 'shoe-size-conversion', 'tshirts-guide', 'watches-guide', 'women-sneakers-guide'],
    ),
    'grocery': (
        'بقالة',
        'عروض بقالة ومستلزمات على امازون مصر',
        ['البقالة أونلاين بتوفر لما تشتري كميات وتاريخ الصلاحية طويل. قارن سعر الوحدة مش سعر العبوة: '
         'العبوة الكبيرة أرخص في الكيلو بس ممكن تبوظ لو الاستهلاك بطيء.',
         'واتأكد من تكلفة الشحن لو الوزن تقيل، ومن تاريخ الصلاحية في الصور أو الوصف قبل ما تطلب.'],
        ['bulk-household', 'grocery-online'],
    ),
    'beauty': (
        'تجميل وعناية',
        'عروض تجميل وعناية على امازون مصر',
        ['القسم ده فيه حاجتين مختلفين: أجهزة (ماكينات حلاقة وسشوار وفرشاة) ومستحضرات. لكل واحدة طريقة اختيار مختلفة، '
         'فابدأ من مواصفات المنتج نفسه: الموديل والاستخدام والحجم.',
         'واقرا التقييمات من مشترين استخدموا المنتج فترة مش مرة واحدة، لأن الانطباع الأول بيفرق عن النتيجة بعد شهر.'],
        ['hair-care-guide', 'skincare-guide'],
    ),
    'sports': (
        'رياضة',
        'عروض رياضة على امازون مصر',
        ['الحاجات الرياضية بتتحدد بالمقاس والاستخدام: حاجة للجيم غير حاجة للمشي اليومي، والمقاس بيفرق كتير في الأداء. '
         'شوف الوزن اللي الحاجة بتتحمله والمقاس المناسب لطولك أو وزنك.',
         'وراجع تجارب المشترين بعد فترة استخدام، لأن الثبات والخامة بيتضحوا مع الوقت مش من الصور.'],
        ['home-gym-guide', 'travel-gear-guide'],
    ),
    'kids': (
        'أطفال',
        'عروض أطفال على امازون مصر',
        ['لما تشتري حاجة لطفل، السن المكتوب على العلبة وحجم القطع الصغيرة أهم من الصورة. '
         'اتأكد إن السن مناسب، وإن الخامة سهلة التنضيف وبتستحمل الغسيل.',
         'وقارن المقاسات بالصور: الحاجات الصغيرة بتبان أكبر على الشاشة.'],
        ['baby-essentials-guide', 'kids-shoes-guide', 'school-bag-guide'],
    ),
    'office': (
        'مكتبية',
        'عروض مستلزمات مكتبية على امازون مصر',
        ['مستلزمات المكتب بتتشرى عشان تتستخدم كل يوم، فالمقاس على المكتب وجودة الخامة هما الفرق. '
         'قيس المساحة المتاحة عندك قبل ما تختار، خصوصًا لو الحاجة بتتقفل أو بتتفتح.',
         'وشوف التقييمات عن المتانة بعد شهور استخدام، مش عن الشكل أول ما توصل.'],
        ['warranty-guide', 'fake-reviews'],
    ),
    'tools': (
        'أدوات',
        'عروض أدوات على امازون مصر',
        [
         'عروض أدوات على امازون مصر بتبان كلها شبه بعض في الصورة، والفرق الحقيقي بيبان بعد أول استخدام. عشان كده قبل ما تختار أداة، ابدأ من سؤال واحد: الشغل اللي عندك منزلي خفيف ولا متكرر وتقيل؟ الأداة المكتوب عليها «للاستخدام المنزلي» مش مصممة تشتغل كل يوم ٨ ساعات، ولو حاولت هتسخن وتقف.',
         'تاني حاجة: إيه اللي جوه العلبة فعلًا؟ كتير من الأدوات بتتصور بالملحقات كاملة — بطارية، شاحن، ريش، شنطة — والعلبة اللي بتوصل فيها الأداة بس. اقرا قايمة المحتويات سطر بسطر، وقارنها بالصورة، لأن الفرق ده هو اللي بيحدد لو هتصرف تاني من أول يوم.',
         'الملحقات نفسها بتتشرى لوحدها في الغالب، وده بيفرق في التكلفة النهائية. لو الأداة محتاجة لقمة معينة أو ريشة معينة، شوف سعرها ومتاحتها قبل ما تقرر — مش بعد.',
         'الضمان كمان مش تفصيلة. الأدوات اللي ليها ضمان محلي في مصر أسهل في الإصلاح من اللي ضمانها دولي وبتحتاج شحن بره. اسأل نفسك: لو وقفت بعد شهر، هعمل إيه؟',
         'في القسم ده بنجمع أدوات كهربائية وأدوات يدوية من امازون مصر — أطقم مفكات، أدوات شغل منزلي، حاجات التركيب والصيانة — بشرط إن المخزون نضيف وإن فيه عرض فعلي مش سعر واقف. وفيه حاجة بتفرق مع الوقت: قطع الغيار. الريشة اللي بتخلص بعد شهور، واللقمة اللي بتتكسر — لو مش موجودة في مصر، الأداة كلها بتبقى بلا فايدة. شوف إن فيه قطع غيار متاحة قبل ما تختار ماركة مش مشهورة.',
         'القسم بيتحدّث تلقائيًا واللي بيخلص بيتشال.'],
        ['warranty-guide', 'real-discount'],
    ),
    'arts': (
        'فنون وحرف',
        'عروض أدوات الفنون والحرف على امازون مصر',
        ['لو بتشتغل شغل يدوي أو بتتعلم حرفة، الأداة لازم تعيش مع الاستخدام المتكرر. شوف الملحقات اللي جاية معاها، '
         'وإن كانت مناسبة للخامة اللي بتشتغل عليها.',
         'وراجع تقييمات اللي بيستخدموها كل يوم، لأنهم بيكتبوا عن الاستهلاك مش عن الشكل.'],
        ['warranty-guide', 'fake-reviews'],
    ),
    'health': (
        'صحة',
        'عروض أجهزة ومستلزمات صحية على امازون مصر',
        ['الأجهزة الصحية المنزلية محتاجة مواصفات دقيقة ومعايرة، والنتيجة منها مش بديل عن رأي دكتور. '
         'شوف المواصفات والضمان، واقرا التقييمات عن دقة القياس.',
         'ولو المنتج مستلزم أو جهاز طبي، اتأكد من بلد المنشأ والصلاحية والضمان المحلي.'],
        ['warranty-guide', 'online-returns'],
    ),
    'pets': (
        'حيوانات أليفة',
        'عروض مستلزمات الحيوانات الأليفة على امازون مصر',
        ['مستلزمات الحيوان بتتحدد بالمقاس والوزن. قارن مقاس المنتج بوزن الحيوان عندك، '
         'وشوف سهولة التنضيف لو الحاجة بتتستخدم يوميًا.',
         'وساعات الحيوان بيرفض الحاجة في الأول، فاقرا تجارب المشترين مع نفس النوع.'],
        ['online-returns', 'fake-reviews'],
    ),
    'toys': (
        'ألعاب',
        'عروض ألعاب على امازون مصر',
        [
         'لو بتدور على ألعاب أطفال على امازون مصر، أنسب حاجة تعملها إنك تبدأ من سن الطفل مش من شكل اللعبة. الصورة بتبان أحلى من الواقع، واللي بيفرق فعلًا هو الرقم المكتوب على العلبة: «من ٣ سنين» أو «٦+» أو «٨+». الرقم ده مش توصية، ده حد أمان — تحتيه اللعبة ممكن تبقى خطر.',
         'بعد السن، بص على حجم القطع. الألعاب اللي فيها قطع صغيرة أو مغناطيس أو بطاريات صغيرة محتاجة طفل كبير ومتابعة من حد. ولو عندك طفل صغير في البيت، حتى لو اللعبة لكبير، القطع دي هتوصل لإيده.',
         'الخامة كمان بتفرق. البلاستيك اللي بيطلع ريحة، أو اللي حوافه حادة، أو اللي بيتكسر من أول مرة — كلها حاجات بتظهر في التقييمات بعد فترة استخدام، مش في أول يوم. عشان كده التقييمات اللي بعد شهرين أنفع من اللي بعد يومين.',
         'وحاجة الناس بتنساها: البطاريات والملحقات. لعبة من غير بطاريات هتفضل واقفة لحد ما تشتريها، ولعبة محتاجة شاحن معين مش هتشتغل بأي شاحن. احسب الحاجات دي مع بعض قبل ما تختار.',
         'في القسم ده بنجمع ألعاب أطفال من امازون مصر مخزونها نضيف وسعرها مش واقف مكانه من زمان — ألعاب تعليمية، ألعاب تركيب، عربيات، وحاجات مناسبة كهدية عيد ميلاد. وحاجة أخيرة عن الهدايا: لو بتشتري لعيد ميلاد، اشتري بدري. اللعبة اللي بتعجبك النهاردة ممكن تكون خلصت بكرة، ومش كل لعبة ليها بديل بنفس الجودة. واللعبة اللي عليها طلب في الموسم بتخلص أسرع من غيرها.',
         'القسم بيتحدّث تلقائيًا، واللي بيخلص بيتشال.'],
        ['fake-reviews', 'online-returns'],
    ),
    'garden': (
        'حديقة',
        'عروض مستلزمات الحديقة على امازون مصر',
        ['مستلزمات الحديقة والزرع بتتحدد بالمساحة والاستخدام: بلكونة صغيرة غير حديقة. '
         'قيس المساحة المتاحة، وشوف المقاس والوزن.',
         'والحاجات اللي بتفضل في الشمس بتحتاج خامة تتحمل، فاقرا تعليقات المشترين بعد فترة.'],
        ['warranty-guide', 'real-discount'],
    ),
    'care': (
        'عناية',
        'عروض العناية اليومية على امازون مصر',
        ['في العناية اليومية، الحجم والاستخدام المتكرر هما اللي بيفرقوا. شوف حجم العبوة أو المقاس، '
         'وقارن سعر الوحدة مش سعر العبوة.',
         'واقرا التقييمات من ناس استخدموا المنتج لفترة، لأن النتيجة بتختلف من شخص للتاني.'],
        ['hand-care-guide'],
    ),
    'other': (
        'أقسام تانية',
        'عروض من أقسام تانية على امازون مصر',
        ['أقسام صغيرة زي الألعاب والأدوات والحرف بتقل فيها التقييمات، فالأفضل تتأكد من الوصف والمواصفات بنفسك '
         'وتقارن أكتر من منتج قبل ما تختار.',
         'ولو المنتج مالوش تقييمات كتير، شوف البائع والضمان وسياسة الإرجاع قبل الدفع.'],
        ['real-discount', 'fake-reviews'],
    ),
}




CAT_ORDER = ['electronics', 'home', 'fashion', 'grocery', 'beauty', 'sports', 'kids',
             'office', 'tools', 'arts', 'health', 'pets', 'toys', 'garden', 'care', 'other']




# أسئلة شائعة لكل قسم — نص مكتوب مخصوص لكل قسم، وبيستخدم كمان في FAQPage schema.
FAQS = {'electronics': [['إزاي أتأكد إن الموديل هو اللي محتاجه؟', 'الاسم على أمازون بيشيل أكتر من نسخة، والكود اللي في اسم المنتج (زي A15 أو Pro) هو اللي بيفرق في الذاكرة والمنافذ. قارن الكود اللي في العنوان بالكود اللي في صفحة الشركة المصنعة قبل ما تطلب.'], ['الضمان المحلي بيفرق في إيه؟', 'الضمان المحلي بيتصلح في مصر عن طريق وكيل، والدولي غالبًا بيحتاج تبعته بره على حسابك. راجع خانة الضمان في صفحة المنتج وشوف مين الوكيل قبل الدفع.'], ['فين السعر؟', 'الموقع مش بيحفظ أسعار. السعر والحالة بيتشوفوا على أمازون وقت ما تفتح صفحة المنتج، واللينك في كل عرض بيوديك للسعر الحالي.']], 'home': [['أقيس إيه قبل ما أشتري جهاز للبيت؟', 'المساحة المتاحة بالظبط (العرض والعمق والارتفاع) والكهربا اللي الجهاز محتاجها. جهاز أكبر من المكان أو محتاج خط مباشر صعب ترجعه بعد التركيب.'], ['قطع الغيار متوفرة؟', 'اقرا تقييمات اللي اشتروا الجهاز من سنة. الشكاوى من قطع غيار مش موجودة أو مركز خدمة بعيد بتقولك حاجة أهم من أي مواصفة على الورق.'], ['الاستهلاك بيوفر فعلًا؟', 'المقارنة الصح هي الاستهلاك السنوي المكتوب على بطاقة كفاءة الطاقة، مش القدرة بالواط. الفرق بين جهازين بيبان في فاتورة الكهرباء بعد شهور.']], 'fashion': [['أختار المقاس إزاي من غير ما أقيس؟', 'قيس قطعة عندك بتقيس كويس (الصدر والوسط والطول) وقارن الأرقام بجدول المقاسات في صفحة المنتج، مش بالمقاس اللي بتلبسه عادةً، لأن الجداول بتختلف بين ماركة والتانية.'], ['لو المقاس جه غلط؟', 'شوف سياسة الاستبدال في صفحة المنتج قبل الدفع: بعض القطع استبدالها مجاني وبعضها المشتري بيتحمل شحن الإرجاع. اقراها الأول عشان تعرف حقك.'], ['الصور بتبان أحسن من الواقع؟', 'اقرا التقييمات اللي بتتكلم عن الخامة والمقاس تحديدًا، وصور المشترين لو موجودة، لأن إضاءة صور المتجر بتخلي اللون مختلف عن اللي هيوصلك.']], 'grocery': [['إمتى الطلب أونلاين يوفر فعلًا؟', 'لما تشتري كمية، والصلاحية طويلة، والشحن مش بيقلب الفرق. احسب سعر الوحدة (الكيلو أو اللتر) مش سعر العبوة.'], ['أتأكد من الصلاحية إزاي؟', 'تاريخ الصلاحية مكتوب في الصور أو الوصف. لو مش مكتوب، اسأل البائع من صفحة المنتج قبل الطلب، خصوصًا في المعلبات والأغذية الجافة.'], ['العبوة الكبيرة أرخص دائمًا؟', 'في سعر الوحدة غالبًا، بس لو الاستهلاك بطيء المنتج بيبوظ والفرق بيروح. خد الكمية اللي هتخلص في مدة الصلاحية.']], 'beauty': [['أعرف إن المنتج مناسب لبشرتي؟', 'المكونات مكتوبة في الوصف. لو عندك حساسية من مكوّن معروف استبعده من الأول، وتجربة صغيرة على منطقة محدودة أوفر من الإرجاع.'], ['أجهزة العناية أختارها إزاي؟', 'بالقدرة والاستخدام: استخدام يومي خفيف مش زي تصفيف أسبوعي. وراجع التقييمات بعد فترة استخدام، لأن الحرارة والبطارية بيبانوا بعد شهر مش أول يوم.'], ['أعرف إنه أصلي؟', 'شوف البائع (أمازون نفسها ولا بائع خارجي)، والضمان، والتقييمات اللي بتفرق بين الأصلي والتقليد. لو السعر أقل بكتير من السوق، اقرا التقييمات السلبية الأول.']], 'sports': [['المقاس في اللبس الرياضي؟', 'أغلب الماركات بتكتب جدول مقاسات بالسنتيمتر، فقيس الصدر أو الوسط وقارن. اللبس الضيق مش دايمًا أحسن في الأداء.'], ['أجهزة الرياضة المنزلية تستاهل؟', 'لو هتستخدمها ٣ مرات في الأسبوع على الأقل. الأجهزة الكبيرة محتاجة مساحة وأرضية ثابتة، والرخيصة بتبقى أقل ثباتًا.'], ['الاستخدام جوه البيت ولا بره بيفرق؟', 'بيفرق في الخامة والمقاومة للماء. حاجة مكتوب عليها للاستخدام الداخلي مش هتستحمل الشمس والمطر.']], 'kids': [['السن المناسب إزاي أتأكد منه؟', 'السن المكتوب على العلبة والوصف. الحاجة الأكبر من سن الطفل بتتبوظ بسرعة، والأصغر بتبقى خطر لو فيها قطع صغيرة.'], ['الخامة والتنضيف؟', 'شوف تعليقات المشترين عن الغسيل والتنضيف، لأن اللي بيتفك أو بيتغير لونه بعد أول غسلة بيبان في التقييمات.'], ['هدية لطفل مش عارف مقاسه؟', 'اختار حاجة السن فيها واضح زي الألعاب والمستلزمات، مش اللبس. ولو لبس، شوف سياسة الاستبدال قبل الشراء.']], 'office': [['المقاس على المكتب؟', 'قيس المساحة الفاضية عندك بالسنتيمتر، وشوف الأبعاد في الوصف. الحاجة اللي بتتفتح أو بتتمدد محتاجة مساحة زيادة.'], ['الكرسي المكتبي أختاره إزاي؟', 'بارتفاع قابل للتعديل ومسند ظهر يظبط، مش بالشكل. التقييمات عن ظهر المستخدم بعد شهور استخدام هي المفيدة.'], ['المستلزمات اللي بتخلص بسرعة؟', 'قارن سعر الوحدة في العبوة الكبيرة، وخد بالك من الصلاحية للحاجات اللي فيها ورق أو لاصق.']], 'tools': [['شغل منزلي ولا احترافي؟', 'الأداة المكتوب عليها استخدام منزلي مش مصممة لشغل متواصل. لو هتستخدمها كل يوم في شغل، اختار الفئة الاحترافية.'], ['إيه اللي جوه العلبة فعلًا؟', 'اقرا قايمة المحتويات كاملة: بطارية، شاحن، ريش، شنطة. كتير من الأدوات بتيجي بدون الملحقات اللي في الصورة.'], ['الضمان على الأدوات؟', 'شوف مدة الضمان ومين الوكيل في مصر. الأداة اللي بتتكسر بسرعة بتكلف أكتر على المدى الطويل حتى لو سعرها أقل.']], 'arts': [['الأداة تناسب الخامة اللي بشتغل عليها؟', 'كل خامة ليها أدواتها: الورق غير الجلد غير الخشب. اتأكد من الاستخدام المكتوب في الوصف قبل الشراء.'], ['مبتدئ ولا محترف؟', 'ابدأ بطقم أساسي بملحقاته بدل أدوات فردية غالية. التقييمات من ناس بيشتغلوا كل يوم بتقولك إن كانت بتستحمل.'], ['الاستهلاك مع الوقت؟', 'الملحقات اللي بتخلص (ريش، ألوان، شفرات) احسب تكلفتها مع الوقت، مش سعر الأداة بس.']], 'health': [['الجهاز دقيق؟', 'شوف المواصفات والضمان وتقييمات دقة القياس. الأجهزة دي محتاجة معايرة، والنتيجة مش بديل عن رأي دكتور.'], ['مستلزم طبي ولا جهاز؟', 'المستلزمات ليها صلاحية وبلد منشأ، والأجهزة ليها ضمان ومراكز خدمة. الاتنين محتاجين تتأكد من البائع.'], ['ينفع أرجعه؟', 'المستلزمات الطبية المفتوحة غالبًا مش بترجع لأسباب صحية. اتأكد من سياسة الإرجاع قبل الطلب.']], 'pets': [['المقاس لحيواني إزاي؟', 'بالوزن ومقاس الجسم بالسنتيمتر، مش بالسن. قيس طول الظهر ومحيط الصدر لو الحاجة لبس أو حزام.'], ['الأكل والصلاحية؟', 'شوف تاريخ الصلاحية وحجم العبوة وتكلفة الشحن لو الوزن تقيل. العبوة الكبيرة أوفر في الكيلو بس لازم تخلص في المدة.'], ['الحيوان رفض المنتج؟', 'ده بيحصل كتير في الأكل والأدوات. اقرا تجارب المشترين مع نفس النوع، وابدأ بكمية صغيرة.']], 'toys': [['اللعبة آمنة للسن ده؟', 'شوف السن على العلبة وحجم القطع الصغيرة. الألعاب اللي فيها بطاريات أو مغناطيس محتاجة متابعة من الكبير.'], ['بتتكسر بسرعة؟', 'التقييمات بعد فترة استخدام هي اللي بتوضح، مش انطباع أول يوم.'], ['البطاريات والملحقات؟', 'احسب تكلفة البطاريات والملحقات مع الوقت. كتير من الألعاب بتيجي بدونها.']], 'garden': [['بلكونة ولا حديقة؟', 'قيس المساحة والوزن اللي الأرضية بتتحمله. الأحواض الكبيرة على بلكونة محتاجة تثبيت.'], ['الشمس والمطر؟', 'الخامات اللي مش مقاومة للشمس بتتقصف بعد صيف. اقرا تعليقات المشترين بعد شهور استخدام.'], ['الاستخدام موسمي؟', 'لو الحاجة بتتستخدم موسم واحد في السنة، اختار الأبسط والأخف عشان التخزين.']], 'care': [['الحجم والاستخدام المتكرر؟', 'قارن سعر الوحدة وحجم العبوة. الاستخدام اليومي بيخلي العبوة الكبيرة أوفر لو هتخلص في الصلاحية.'], ['النتيجة بتبان إمتى؟', 'منتج العناية نتيجته بتختلف من شخص للتاني. التقييمات من ناس استخدموه فترة أصدق من أول انطباع.'], ['ينفع أرجعه؟', 'المنتجات المفتوحة غالبًا مش بترجع لأسباب صحية. اتأكد من سياسة الإرجاع قبل الطلب.']], 'other': [['المنتج مالوش تقييمات كتير؟', 'شوف البائع والضمان وسياسة الإرجاع، وقارن أكتر من منتج في نفس الفئة قبل ما تختار.'], ['السعر أقل بكتير من السوق؟', 'اقرا التقييمات السلبية ووصف المنتج بالكامل، وتأكد إنه نفس الموديل مش نسخة قريبة منه.'], ['أشتري من بائع خارجي على أمازون؟', 'شوف تقييمات البائع وسياسة الإرجاع، لأن الشحن والضمان ممكن يكونوا مختلفين عن أمازون نفسها.']]}




STRIP_START = '<!--CATSTRIP:START-->'
STRIP_END = '<!--CATSTRIP:END-->'








META_TAIL = ' كل العروض مرصودة من صفحات أمازون، والسعر المعتمد هو اللي في صفحة المنتج.'


def meta_text(text, limit=155, floor=120):
    text = shorten(text, limit) if len(' '.join(text.split())) > limit else ' '.join(text.split())
    if len(text) < floor:
        extra = text + META_TAIL
        text = shorten(extra, limit) if len(extra) > limit else extra
    return text


DANGLING = {'لأن', 'وإن', 'إن', 'لو', 'اللي', 'شوف', 'قارن', 'اتأكد', 'افتح', 'راجع', 'ومحتاج', 'ولا'}


def shorten(text, n):
    """Cut at a full sentence when one fits, else at a word boundary with an ellipsis."""
    text = ' '.join((text or '').split())
    if len(text) <= n:
        return text
    chunk = text[:n]
    ends = list(re.finditer(r'[.؟!]\s', chunk))
    if ends:
        return chunk[:ends[-1].end()].strip()
    cut = chunk.rsplit(' ', 1)[0].rstrip(' ،,.')
    words = cut.split()
    while len(words) > 2 and words[-1] in DANGLING:
        words.pop()
    return ' '.join(words).rstrip(' ،,.') + '…'








def cat_url(slug):
    return '%s/c/%s' % (SITE_BASE, slug)








try:                                  # scripts/title_ar.py: same Arabic names the grid and /p/ pages use
    from title_ar import title_ar as _ar_name, bidi as _bidi
except Exception:                     # a product name must never stop the build
    def _ar_name(asin, title):
        return title

    def _bidi(text):
        return text


def shorten_title(text, n=90):
    """Cut at the last whole word; never leave half a word behind."""
    text = ' '.join((text or '').split())
    if len(text) <= n:
        return text
    cut = text[:n]
    if ' ' in cut:
        cut = cut[:cut.rfind(' ')]
    return cut.rstrip(' -،,.;:') + '…'


def card(d):
    asin = (d.get('asin') or '').strip().upper()
    full = _ar_name(asin, (d.get('title') or '').strip())
    title = html.escape(_bidi(full))
    img = html.escape(d.get('img') or '')
    short = html.escape(_bidi(shorten_title(full)))
    return f'''<article class="deal" data-asin="{asin}">
  <div class="deal-media"><img src="{img}" alt="{title}" width="300" height="300" loading="lazy" decoding="async"></div>
  <div class="deal-body">
    <h2 class="deal-title live-title">{short}</h2>
    <p class="live-note">السعر والحالة على أمازون، وبيتغيروا في أي وقت.</p>
    <a class="btn btn-deal" href="/p/{asin}">شوف التفاصيل</a>
  </div>
</article>'''








MIN_LIVE_PRODUCTS = 3  # قاعدة: مفيش صفحة قسم/عائلة من غير ٣ منتجات حية على الأقل


# أقرب قسم موضوعيًا لكل قسم بيتشال — لو مفيش، يروح للرئيسية
NO_REDIRECT = {'other', 'toys', 'arts'}
REDIRECT_TO = {'kids': 'toys', 'arts': 'toys', 'office': 'home', 'tools': 'home', 'garden': 'home'}


def ensure_redirects(site, removed, avail=()):
    """قاعدة: أي صفحة قسم حية تتشال، لازم يبقى معاها 301 — مش 404.

    والعكس كمان: أي قسم رجع بقى له صفحة حقيقية، بنشيل سطر التحويل القديم بتاعه،
    عشان التحويل مايفضلش يغطي على صفحة حية (حصل مع kids و tools).
    """
    path = os.path.join(site, '_redirects')
    cur = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
    avail = set(avail or ())
    kept, dropped = [], 0
    for line in cur.splitlines():
        m = re.match(r'^/c/([a-z0-9-]+)\*\s+\S+\s+301\s*$', line.strip())
        if m and m.group(1) in NO_REDIRECT:
            dropped += 1
            continue
        if m and m.group(1) in avail:
            dropped += 1
            continue
        kept.append(line)
    cur = '\n'.join(kept)
    add = []
    for slug in removed:
        # أقسام اتقرر إنها تبقى 404 صريح بدل تحويل للرئيسية: إشارة واحدة واضحة
        # لجوجل إن الصفحة مش موجودة، مش تحويل دائم بيلمّ إشارتها للرئيسية.
        if slug in NO_REDIRECT:
            continue
        if '/c/%s*' % slug in cur:
            continue
        tgt = REDIRECT_TO.get(slug)
        dst = '/c/%s' % tgt if tgt in CATS else '/'
        add.append('/c/%s*  %s  301' % (slug, dst))
    if dropped or add:
        out = cur.rstrip('\n') + '\n'
        if add:
            out += '\n# auto: أقسام اتشالت — 301 (قاعدة ٣ منتجات حية)\n' + '\n'.join(add) + '\n'
        with open(path, 'w', encoding='utf-8') as f:
            f.write(out)
    return len(add)


def available(deals):
    """Category slugs with at least MIN_LIVE_PRODUCTS live products.

    الصفحة الفاضية أضر من مفيش صفحة: القسم/العائلة مش بيتكتب غير لما يبقى فيه
    ٣ منتجات حية على الأقل.
    """
    counts = {}
    for d in deals:
        if re.fullmatch(r'[A-Z0-9]{10}', (d.get('asin') or '').strip().upper()):
            slug = effective_cat(d)
            counts[slug] = counts.get(slug, 0) + 1
    # 2026-12-30 (main): 'other' is exempt from the 3-product floor. A paid product with no
    # page is worse than a small bucket page, so it shows with a single product.
    return [s for s in CAT_ORDER
            if counts.get(s, 0) >= MIN_LIVE_PRODUCTS or (s == 'other' and counts.get(s, 0) >= 1)]








def build(site, deals, header, footer):
    """Write /c/<slug> pages for every category that has products. Returns slugs written."""
    by = {}
    for d in deals:
        a = (d.get('asin') or '').strip().upper()
        if not re.fullmatch(r'[A-Z0-9]{10}', a):
            continue
        by.setdefault(effective_cat(d), []).append(d)




    os.makedirs(os.path.join(site, 'c'), exist_ok=True)
    written = []
    removed = []
    cat_dir = os.path.join(site, 'c')
    avail = set(available(deals))
    for slug in CAT_ORDER:
        label, h1, paras, arts = CATS[slug]
        items = by.get(slug) or []
        total = max(1, (len(items) + PAGE_SIZE - 1) // PAGE_SIZE)
        for name in os.listdir(cat_dir):
            m = re.fullmatch(re.escape(slug) + r'-page-([0-9]+)\.html', name)
            if m and (slug not in avail or not 2 <= int(m[1]) <= total):
                os.remove(os.path.join(cat_dir, name))
        if slug not in avail:
            stale = os.path.join(cat_dir, slug + '.html')
            if os.path.exists(stale):
                os.remove(stale)
                removed.append(slug)
            continue
        root_h1 = h1
        def path_for(n):
            return '/c/' + (slug if n == 1 else f'{slug}-page-{n}')
        for number in range(1, total + 1):
            rows = items[(number - 1) * PAGE_SIZE:number * PAGE_SIZE]
            h1 = root_h1 if number == 1 else f'{root_h1}، صفحة {number}'
            cards = '\n'.join(card(d) for d in rows)
            count_html = (f'{len(items)} عرض في القسم ده دلوقتي، وبيتحدّثوا تلقائيًا.' if items else
                          'مفيش عروض حية في القسم ده دلوقتي. <a href="/">شوف العروض الحالية</a>.')
            prev_link = path_for(number - 1) if number > 1 else ''
            next_link = path_for(number + 1) if number < total else ''
            head_nav = ''.join(f'<link rel="{rel}" href="{SITE_BASE}{p}">\n'
                               for rel, p in [('prev', prev_link), ('next', next_link)] if p)
            chip_style = 'display:inline-flex;min-width:44px;min-height:44px;align-items:center;justify-content:center;text-decoration:none;font-size:13px'
            digits = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
            nav = []
            if prev_link:
                nav.append(f'<a class="chip" style="{chip_style}" rel="prev" href="{prev_link}">السابق</a>')
            nums = sorted({1, total, *range(max(1, number - 1), min(total, number + 1) + 1)})
            last = 0
            for n in nums:
                if n > last + 1:
                    nav.append('<span aria-hidden="true" style="align-self:center">…</span>')
                show = str(n).translate(digits)
                nav.append(f'<span class="chip" style="{chip_style};background:#0a0a0e;color:#fff" aria-current="page">{show}</span>' if n == number else
                           f'<a class="chip" style="{chip_style}" aria-label="صفحة {show}" href="{path_for(n)}">{show}</a>')
                last = n
            if next_link:
                nav.append(f'<a class="chip" style="{chip_style}" rel="next" href="{next_link}">التالي</a>')
            more = ('<nav aria-label="صفحات العروض" style="display:flex;flex-wrap:wrap;gap:6px;margin-top:20px">'
                    + ''.join(nav) + '</nav>') if total > 1 else ''
            intro = ''.join('<p>%s</p>' % p for p in paras)
            art_links = ''.join(
                '<li><a href="/articles/%s">%s</a></li>' % (a, html.escape(article_title(site, a)))
                for a in arts if os.path.exists(os.path.join(site, 'articles', a + '.html'))
            )
            others = ''.join(
                '<a class="chip" style="text-decoration:none" href="/c/%s">%s</a>' % (s, CATS[s][0])
                for s in CAT_ORDER if s != slug and s in avail
            )
            faqs = FAQS.get(slug) or FAQS['other']
            faq_html = ''.join(
                '<h3 style="font-size:16px;font-weight:800;margin:16px 0 4px">%s</h3><p style="margin:0 0 6px">%s</p>'
                % (html.escape(q), html.escape(a)) for q, a in faqs)
            ld_faq = json.dumps({
                '@context': 'https://schema.org', '@type': 'FAQPage',
                'inLanguage': 'ar-EG',
                'mainEntity': [{'@type': 'Question', 'name': q,
                                'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faqs],
            }, ensure_ascii=False)
            url = SITE_BASE + path_for(number)
            ld = ('{"@context":"https://schema.org","@type":"CollectionPage","name":"%s","url":"%s",'
                  '"inLanguage":"ar-EG","isPartOf":{"@id":"https://takhfidaty.com/#site"}}'
                  % (html.escape(h1), url))
            ld_list = ('{"@context":"https://schema.org","@type":"ItemList","name":"%s","numberOfItems":%d,'
                       '"itemListElement":[%s]}' % (
                           html.escape(h1), len(rows),
                           ','.join('{"@type":"ListItem","position":%d,"url":"%s/p/%s","name":"%s"}'
                                    % (i + 1, SITE_BASE, (d.get('asin') or '').upper(),
                                       html.escape((d.get('title') or '')[:120]))
                                    for i, d in enumerate(rows))))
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
<meta name="description" content="{html.escape(meta_text(h1 + ': ' + paras[0]))}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0a0a0e">
<link rel="canonical" href="{url}">
{head_nav}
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
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%230a0a0e'/%3E%3Ctext x='32' y='45' font-size='34' font-family='Arial' font-weight='bold' fill='white' text-anchor='middle'%3E%D9%AA%3C/text%3E%3C/svg%3E">
<link rel="preload" href="/fonts/cairo-arabic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/deals.css">
<script type="application/ld+json">{ld}</script>
<script type="application/ld+json">{ld_list}</script>
<script type="application/ld+json">{ld_crumb}</script>
<script type="application/ld+json">{ld_faq}</script>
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
    <p style="margin:18px 0 6px;color:#6b655c;font-size:14px">{count_html}</p>
    <div class="deals-grid" style="margin-top:14px">
{cards}
    </div>
    {more}
  </div>
</section>
<section class="section" style="padding-top:0">
  <div class="wrap">
    <div class="prose" style="max-width:760px">
      <h2 style="font-size:20px;margin:0 0 6px">أسئلة شائعة عن {html.escape(label)}</h2>
      {faq_html}
    </div>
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
            open(os.path.join(site, 'c', path_for(number).rsplit('/', 1)[-1] + '.html'), 'w', encoding='utf-8').write(page)
            written.append(path_for(number).rsplit('/', 1)[-1])
    ensure_redirects(site, removed, avail)
    # 2026-12-30: the index must be rebuilt from the same snapshot as the pages, or it keeps
    # linking a category the daily run just removed (that happened to /c/other at 11:38).
    try:
        build_index(site, deals, header, footer)
    except Exception:
        pass
    return written








def build_index(site, deals, header, footer):
    """Write /c/ — the page that lists every category that has live products."""
    counts = {}
    for d in deals:
        if re.fullmatch(r'[A-Z0-9]{10}', (d.get('asin') or '').strip().upper()):
            slug = effective_cat(d)
            counts[slug] = counts.get(slug, 0) + 1
    slugs = [s for s in CAT_ORDER if counts.get(s, 0) >= MIN_LIVE_PRODUCTS]
    cards = []
    for s in slugs:
        label = CATS[s][0]
        n = counts[s]
        cards.append(
            '<a class="chip" style="text-decoration:none;display:flex;flex-direction:column;'
            'align-items:flex-start;gap:2px;padding:12px 16px;min-width:150px" href="/c/%s">'
            '<span style="font-weight:800;font-size:15px">%s</span>'
            '<span style="font-size:12px;opacity:.75">%d عرض</span></a>' % (s, html.escape(label), n))
    total = sum(counts.get(s, 0) for s in slugs)
    url = SITE_BASE + '/c/'
    ld = json.dumps({
        '@context': 'https://schema.org', '@type': 'CollectionPage',
        'name': 'كل الأقسام', 'url': url, 'inLanguage': 'ar-EG',
        'isPartOf': {'@id': 'https://takhfidaty.com/#site'},
    }, ensure_ascii=False)
    index_intro = ''.join('<p>%s</p>' % p for p in [
        'عروض امازون مصر بتتغير كل يوم، والقسم ده هو المدخل اللي بيوصلك لكل حاجة اخترناها من غير ما تدور في مية صفحة. هنا بتلاقي الأقسام كلها في مكان واحد: إلكترونيات، موبايلات وإكسسوارات، البيت والمطبخ، أجهزة كهربائية، أزياء ولبس، بقالة، تجميل وعناية، رياضة، أطفال، أدوات، صحة، وألعاب.',
        'الاختيار عندنا مش على السعر لوحده. بنبص على حاجتين قبل أي حاجة: إن المنتج مخزونه نضيف مش قرب يخلص، وإن اللي مكتوب على صفحته حقيقي مش وعد. بعد كده بنشوف هل فيه عرض فعلي ولا السعر واقف مكانه من زمان. المنتج اللي عدّى التلاتة بيدخل القسم، واللي ماعدّاش بيتشال.',
        'لو بتدور على عروض امازون مصر النهاردة، أو بتجهز قايمة شراء للبيت، أو بتبحث عن هدية في حدود اللي في دماغك — ابدأ من القسم اللي يناسبك، وهتلاقي جواه المنتجات اللي لسه موجودة، وفي آخر كل قسم نصائح بتساعدك تختار صح.',
        'القسم بيتحدّث تلقائيًا، والمنتج اللي خلص بيتشال من غير ما حد يدوس. الأسعار والحالة المعتمدة دايمًا على صفحة المنتج في أمازون، لأنها بتتغير في أي وقت — إحنا بنعرض المنتج، مش بنخزّن رقم.',
        'ولو مش عارف تبدأ منين، فيه سؤال واحد بيحل النص: بتدور على حاجة للبيت ولا للاستخدام الشخصي؟ لو للبيت، ابدأ من البيت والمطبخ والأجهزة. لو شخصي، ابدأ من العناية والأزياء والإلكترونيات الشخصية. القسم اللي بتختاره بيضيّق الاختيارات من مئات لعشرات، وساعتها المقارنة بتبقى ممكنة.',
        'حاجة كمان: الأقسام بتختلف في سرعة التحديث. أقسام البيت والإلكترونيات بيتغير فيها منتجات كتير أسبوعيًا، وأقسام زي الأدوات والألعاب أبطأ. لو بتتابع حاجة معينة، ارجع لنفس القسم مش للصفحة الرئيسية.',
        'بناخد عمولة على مشتريات أمازون المؤهلة من غير ما يتغير السعر عليك.'])
    page = f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>كل الأقسام — تخفيضاتي</title>
<meta name="description" content="{html.escape(meta_text('كل أقسام العروض على تخفيضاتي: %s. اختار القسم اللي يهمك وشوف العروض الحية.' % '، '.join(CATS[s][0] for s in slugs)))}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0a0a0e">
<link rel="canonical" href="{url}">
<link rel="stylesheet" href="/deals.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
{header}<main id="main">
<section class="article-head"><div class="wrap">
<h1>كل الأقسام</h1>
<p style="color:#6b655c">{total} عرض حي موزّعين على {len(slugs)} قسم. كل قسم بيتحدّث تلقائيًا، والسعر المعتمد هو اللي في صفحة المنتج على أمازون.</p>
</div></section>
<section class="section" style="padding-top:12px"><div class="wrap">
<div style="display:flex;flex-wrap:wrap;gap:10px">{''.join(cards)}</div>
<div class="prose" style="max-width:760px;margin-top:24px">{index_intro}</div>
<p style="margin-top:24px"><a class="btn btn-deal" style="color:#fff" href="/">شوف كل العروض</a></p>
</div></section>
</main>
{footer}'''
    os.makedirs(os.path.join(site, 'c'), exist_ok=True)
    path = os.path.join(site, 'c', 'index.html')
    old = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
    if old != page:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(page)
    return len(slugs), total


def article_title(site, slug):
    p = os.path.join(site, 'articles', slug + '.html')
    if not os.path.exists(p):
        return slug
    h = open(p, encoding='utf-8').read()
    m = re.search(r'<title>([^<]*)</title>', h)
    return (m.group(1).split(' — ')[0] if m else slug).strip()








def footer_strip(slugs):
    links = ''.join('<a href="/c/%s">%s</a>' % (s, CATS[s][0]) for s in slugs)
    links += '<a href="/c/" style="font-weight:700">كل الأقسام</a>'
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
