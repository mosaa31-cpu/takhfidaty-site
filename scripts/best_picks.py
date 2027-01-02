#!/usr/bin/env python3
"""طبقة /best التحريرية: أفضل ١٠ اختيارات من داتا البوت، بأرقام ثابتة طول اليوم.

الترتيب بيتحسب من أسعار البوت المرصودة (data/prices.json): خصم متحقق = السعر
النهاردة أقل من أعلى سعر رصدناه للمنتج، والمنتج لازم يكون مقروء في أكتر من يوم.
مفيش سعر ولا نسبة بتتكتب في الصفحة — الترتيب بس.
"""
import json, os, re, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
PRICES = os.path.join(ROOT, 'data', 'prices.json')
PICKS = os.path.join(ROOT, 'data', 'best-picks.json')
TARGET = os.path.join(SITE, 'best.html')
FEED = os.path.join(SITE, 'data', 'deals.json')
TITLES_AR = os.path.join(ROOT, 'data', 'title_ar_asin.json')

START, END = '<!--BESTLAYER:START-->', '<!--BESTLAYER:END-->'
PER_CAT = 3
# 2026-12-31 (main): عتبة الانخفاض غير المعقول — نسبة أكبر من 70% والفرق في 3 قراءات أو أقل.
IMPLAUSIBLE_DROP = 0.70
IMPLAUSIBLE_GAP = 3

TOP = 10

AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def ar(n):
    return str(n).translate(AR)


BIDI = re.compile('[\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]')
MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
          'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


def arabic_titles():
    try:
        return json.load(open(TITLES_AR, encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def clean_name(asin, deal, ar_titles):
    """عنوان عربي قصير لو موجود، وإلا عنوان أمازون من غير علامات الاتجاه."""
    name = ar_titles.get(asin) or deal.get('title') or asin
    name = BIDI.sub('', str(name))
    name = re.sub(r'\s+', ' ', name).strip()
    return name.rstrip('…').rstrip()


def arabic_when(generated_at):
    if not generated_at:
        return ''
    try:
        ts = int(generated_at)
    except (TypeError, ValueError):
        return ''
    cairo = datetime.datetime.utcfromtimestamp(ts) + datetime.timedelta(hours=2)
    hour = cairo.hour % 12 or 12
    part = 'ص' if cairo.hour < 12 else 'م'
    return '%s %s %s — %s:%s %s' % (ar(cairo.day), MONTHS[cairo.month - 1], ar(cairo.year),
                                    ar(hour), ar('%02d' % cairo.minute), part)


def load_prices():
    try:
        return json.load(open(PRICES, encoding='utf-8')).get('days') or {}
    except (OSError, ValueError):
        return {}


def live_deals():
    try:
        feed = json.load(open(FEED, encoding='utf-8'))
    except (OSError, ValueError):
        return {}, None
    out = {}
    for d in (feed.get('deals') or []):
        a = (d.get('asin') or '').strip().upper()
        if a:
            out[a] = d
    # 2026-12-31 (main): `generated_at` في الفيد = وقت الطلب مش وقت المسح، فالسطر على /best
    # كان بيقول «آخر تحديث» بوقت البيلد ويبقى كذب بعد ساعات. `data_as_of` هو وقت آخر مسح
    # حقيقي للعروض، ولو مش موجود السطر بيتشال خالص بدل ما نكتب رقم ثابت.
    return out, feed.get('data_as_of')


def rank(days, deals):
    if not days:
        return []
    dates = sorted(days)
    today = dates[-1]
    cur = days[today]
    scored = []
    for asin, price in cur.items():
        asin = asin.strip().upper()
        if asin not in deals or not isinstance(price, (int, float)) or price <= 0:
            continue
        hist = [days[d][asin] for d in dates if isinstance(days[d].get(asin), (int, float))]
        if len(hist) < 2:
            continue
        peak = max(hist)
        if peak <= price:
            continue
        disc = (peak - price) / peak
        # 2026-12-31 (main): حاجز الانخفاض غير المعقول. قفزة > 70% خلال 3 قراءات أو أقل
        # مش تخفيض — دي على الأغلب نسخة أو بائع تاني تحت نفس الـASIN. الرقم لو ظهر في
        # الرئيسية أو القناة يبقى رقم كذّاب. بنستبعدها من الترتيب ونسجّلها في اللوج.
        # آخر ظهور للقمة، مش أول ظهور: القمة ممكن تتكرر قراءتين ورا بعض، و`index()`
        # بيرجّع أول واحدة — وده كان بيحسب الفارق أكبر من الحقيقة ويعدّي المنتج.
        peak_at = max(i for i, v in enumerate(hist) if v == peak)
        if disc > IMPLAUSIBLE_DROP and (len(hist) - 1 - peak_at) <= IMPLAUSIBLE_GAP:
            print('implausible drop skipped: %s %.1f%% in %d reads (%.0f -> %.0f)'
                  % (asin, disc * 100, len(hist) - 1 - peak_at, peak, price), flush=True)
            continue
        scored.append((disc, len(hist), asin))
    scored.sort(key=lambda r: (-r[0], -r[1], r[2]))
    picked, per = [], {}
    for disc, reads, asin in scored:
        cat = deals[asin].get('cat') or 'other'
        if per.get(cat, 0) >= PER_CAT:
            continue
        picked.append(asin)
        per[cat] = per.get(cat, 0) + 1
        if len(picked) >= TOP:
            break
    return picked


def keep_today(picked, today):
    """نفس قايمة النهاردة تفضل بنفس الأرقام لو البيلد اشتغل تاني في نفس اليوم."""
    try:
        saved = json.load(open(PICKS, encoding='utf-8'))
    except (OSError, ValueError):
        saved = {}
    if saved.get('date') == today and saved.get('asins'):
        kept = [a for a in saved['asins'] if a in picked]
        kept += [a for a in picked if a not in kept]
        return kept[:TOP]
    return picked


CATS = {
    'electronics': 'إلكترونيات', 'home': 'المنزل', 'beauty': 'تجميل وعناية',
    'care': 'عناية شخصية', 'fashion': 'أزياء', 'grocery': 'بقالة',
    'health': 'صحة', 'kids': 'أطفال', 'sports': 'رياضة', 'tools': 'أدوات',
    'toys': 'ألعاب',
}


def block(picked, deals, generated_at):
    if not picked:
        return ''
    when = arabic_when(generated_at)
    ar_titles = arabic_titles()
    items = []
    for i, asin in enumerate(picked, 1):
        d = deals[asin]
        name = clean_name(asin, d, ar_titles)
        cat = CATS.get(d.get('cat') or '', d.get('cat') or '')
        items.append(
            '<li><span class="rank">%s</span><a href="/p/%s">%s</a>'
            '<span class="cat">%s</span></li>' % (ar(i), asin, name, cat))
    updated = ('<p class="best-updated">آخر تحديث: %s — الاختيارات بتتغير لوحدها، '
               'ورقم كل اختيار بيفضل ثابت طول اليوم.</p>' % when) if when else ''
    return '''%s
<style>
.best-editorial{margin:0 0 18px}
.best-editorial h1,.best-editorial h2{font-size:27px;margin:0 0 10px;font-weight:700;line-height:1.35}
.best-editorial .best-updated{font-size:14px;color:#4a4a4a;margin:14px 0 18px;padding:8px 12px;background:#fff7e2;border:1px solid #eadfc4;border-radius:10px;display:inline-block}
.best-ten{list-style:none;padding:0;margin:0 0 22px;display:grid;gap:8px}
.best-ten li{display:flex;align-items:baseline;gap:10px;background:#fffdf6;border:1px solid #eadfc4;border-radius:12px;padding:10px 12px}
.best-ten .rank{flex:0 0 26px;height:26px;border-radius:50%%;background:#0a0a0e;color:#fff;font-size:13px;font-weight:800;display:flex;align-items:center;justify-content:center}
.best-ten a{flex:1 1 auto;font-weight:700;font-size:14.5px;line-height:1.6;color:inherit;text-decoration:none;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;overflow-wrap:anywhere}
.best-ten .cat{flex:0 0 auto;font-size:12px;color:#7a5200;background:#fff1cf;border-radius:999px;padding:2px 9px}
.best-editorial h2{font-size:18px;margin:20px 0 8px}
.best-editorial ol,.best-editorial ul{padding-inline-start:20px;margin:0 0 6px}
.best-editorial li{margin:0 0 6px;line-height:1.8;font-size:14.5px}
</style>
<section class="best-editorial">
<h2>أفضل ١٠ عروض على أمازون مصر النهاردة</h2>
<p>بنختار عروض أمازون مصر على مدار اليوم، والصفحة دي بتعرض عشر اختيارات بس: الأقوى في اللحظة دي، موزّعة على الأقسام، ومحدّثة أول ما البوت يرصد عرض أحسن. مفيش سعر محفوظ هنا — السعر والحالة على أمازون، واللينك بيوديك لصفحة المنتج عندنا الأول.</p>
%s
<ol class="best-ten">
%s
</ol>
<h2>بنختار إزاي</h2>
<ol>
<li>العرض لازم يكون <b>خصم متحقق</b> — السعر أقل من أعلى سعر رصدناه للمنتج، مش أقل من سعر «قبل الخصم» المكتوب.</li>
<li>السعر لازم يكون <b>مقروء أكتر من مرة</b>، عشان نستبعد التقلبات اللحظية والأخطاء.</li>
<li><b>تقييم المنتج وعدد التقييمات</b> — منتج مش معروف بتقييم قليل مايدخلش القايمة حتى لو الخصم كبير.</li>
<li><b>توزيع على الأقسام</b> — مش عشر منتجات من نفس القسم.</li>
<li><b>البائع</b> — بنستبعد البائع اللي تقييمه ضعيف أو سياسته مش واضحة.</li>
</ol>
<h2>اللي مش بنعمله</h2>
<ul>
<li>مفيش ترتيب مدفوع، ولا بائع بيدفع عشان يظهر.</li>
<li>مفيش سعر ولا نسبة خصم على الصفحة — الاتنين بيتحددوا على أمازون.</li>
<li>مفيش «جربنا المنتج» — إحنا بنقرا السعر والتقييمات، مش بنشتري المنتجات.</li>
<li>مفيش عرض بيخلص بيفضل في القايمة.</li>
</ul>
<h2>إزاي تستخدم القايمة</h2>
<p>اختار اللي محتاجه فعلًا، افتح صفحة المنتج عندنا واقرا «قبل ما تشتري»، وبعدها اتأكد من السعر والحالة على أمازون. لو العرض خلص قبل ما تلحق، القايمة بتتحدث لوحدها.</p>
</section>
%s''' % (START, updated, '\n'.join(items), END)


def main():
    site = sys.argv[1] if len(sys.argv) > 1 else SITE
    target = os.path.join(site, 'best.html')
    if not os.path.isfile(target):
        print('best-picks: no best.html'); return 1
    days = load_prices()
    deals, generated_at = live_deals()
    if not days or not deals:
        print('best-picks: no data'); return 1
    today = sorted(days)[-1]
    picked = keep_today(rank(days, deals), today)
    if not picked:
        print('best-picks: nothing passed the filter'); return 1
    html = open(target, encoding='utf-8').read()
    body = block(picked, deals, generated_at)
    if START in html and END in html:
        html = re.sub(re.escape(START) + r'.*?' + re.escape(END), body, html, flags=re.S)
    else:
        html = html.replace('<main class="best-wrap">', '<main class="best-wrap">\n' + body, 1)
    open(target, 'w', encoding='utf-8').write(html)
    json.dump({'date': today, 'asins': picked}, open(PICKS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('best-picks: %d picks for %s (%d priced asins today)' % (len(picked), today, len(days[today])))
    return 0


if __name__ == '__main__':
    sys.exit(main())
