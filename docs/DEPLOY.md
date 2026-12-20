# تخفيضاتي — دليل التشغيل والنشر

آخر تحديث: ١٦ ديسمبر ٢٠٢٦. الملف ده مكتوب لشخص هيستلم الشغل من الأول: فيه خريطة الموقع، الأسرار المطلوبة بأسمائها بس، وإزاي تنشر من الصفر.

## ١. إيه اللي شغال فين

| الجزء | العنوان | المسؤول عنه |
|---|---|---|
| الموقع | https://takhfidaty.pages.dev | Cloudflare Pages، مشروع اسمه `takhfidaty` (رفع مباشر، مش مربوط بـGit) |
| كود الموقع | GitHub: `mosaa31-cpu/takhfidaty-site` (private) | الفرع `main` |
| فيد العروض اللي الموقع بيقرأ منه | https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json | وركر خارج الريبو ده |
| بيانات المنتج لصفحة `/p/<ASIN>` الديناميكية | https://amazon-eg-price-tracker.mosaa31.workers.dev/api/product?asin= | وركر البوت |
| عدّاد الزيارات والكليكات | وركر `takhfidaty-go` (D1: `takhfidaty-clicks`) | كوده في `workers/takhfidaty-go/` |
| إشعارات المتصفح | وركر `takhfidaty-notify` (KV: `takhfidaty-notify-subs`) | خارج الريبو |
| بوّابة الطلبات وعدّاد المحاولات | وركر `takhfidaty-site-rate-limit` | `workers/takhfidaty-rate-limit.js` |

## ٢. خريطة الريبو

```
site/                 الشجرة اللي بتترفع فعليًا على Pages (مش أي حاجة برّاها بتتنشر)
  index.html          الرئيسية (العروض الحيّة + البحث + الفلاتر)
  deals.html          نسخة كاملة من كل العروض مع الكتلة المولّدة ALLPRODUCTS
  p/<ASIN>.html       صفحات المنتج المولّدة (متلمسهاش بالإيد — scripts/update.py بيكتبها)
  c/<cat>.html        صفحات الأقسام المولّدة
  articles/           المقالات المكتوبة بالإيد
  archive.html        أرشيف الأسابيع المولّد
  about/contact/privacy/disclosure/best.html
  assets/             css + js (deals.js فيه البحث والفلاتر وخريطة KNOWN)
  _headers            هيدرات الأمان والكاش لكل مسار (CSP هنا للملفات الثابتة)
  _redirects          تحويلات /deals و/deal.html و/go/*
  sitemap.xml         مولّد — scripts/update.py ثم scripts/sitemap_polish.py
  feed.xml            مولّد — scripts/feed.py (سقف ١٠٠ عنصر)
  robots.txt
functions/
  _middleware.js      CSP + هيدرات الأمان لأي رد HTML + 410 على /admin + جملة الإفصاح
  p/[asin].js         صفحة المنتج عند الطلب لما مفيش ملف ثابت
scripts/              كل التوليد (Python 3.12، مكتبة قياسية بس، مفيش pip)
  update.py           التشغيل اليومي: فيد ← صفحات /p/ ← حذف الميت ← sitemap ← روابط
  gen_pages.py        قالب صفحة المنتج والقسم والأرشيف (HEADER/FOOTER هنا)
  quality.py          فلتر العرض: عنوان أقل من ٣ كلمات / قسم other / من غير صورة
  feed.py             feed.xml (LIMIT = 100)
  sitemap_polish.py   بيسقّف منتجات الخريطة عند 40 ويظبط lastmod
  categories.py, archive.py, articles.py, entity.py, prerender.py, notify.py
  health_check.py     فحص الفيد والصفحات والخريطة والروبوتس
  affiliate_apply.py, affiliate_cleanup.py
data/                 affiliate.json (التاج) · archive.json (العناوين القديمة) · images.json · page-hashes.json
workers/takhfidaty-go/  وركر العدّاد (src/index.js + schema.sql + wrangler.toml)
```

## ٣. الأسرار ومتغيرات البيئة (أسماء بس)

في GitHub → Settings → Secrets and variables → Actions:

- `CLOUDFLARE_API_TOKEN` — توكن بصلاحية النشر على Pages (Deploy) للمشروع `takhfidaty`.
- `CLOUDFLARE_ACCOUNT_ID` — حساب Cloudflare بتاع صاحب المشروع.
- `CLOUDFLARE_D1_TOKEN` — توكن بصلاحية D1:Read بس، بيستخدمه `d1-backup.yml` لتصدير قاعدة الكليكات يوميًا. منفصل عن توكن النشر عشان كل توكن يفضل بأقل صلاحية ممكنة.

مفيش أي سر في الكود ولا في `site/`. الوركرات التانية (`takhfidaty-go`, `takhfidaty-notify`, `takhfidaty-deals-api`, `amazon-eg-price-tracker`) ليها أسرارها في Cloudflare نفسها (D1 bindings وKV وTelegram token) ومش جزء من نشر الموقع.

## ٤. النشر من الصفر

1. اعمل مشروع Pages اسمه `takhfidaty` (Direct Upload).
2. ضيف السرّين فوق في الريبو.
3. من Actions → **Daily product pages** → Run workflow. الـworkflow بيعمل:
   `python scripts/update.py site` ← commit ← `wrangler pages deploy site --project-name=takhfidaty --branch=main`.
4. تأكد إن `https://takhfidaty.pages.dev/` رجع 200، و`/admin` رجع **410**، و`/p/<ASIN>` عليه `content-security-policy`.

مفيش نشر تلقائي على كل push: النشر بيحصل من التشغيل اليومي أو تشغيل يدوي.

## ٥. الـworkflows

| الملف | إمتى | بيعمل إيه |
|---|---|---|
| `daily-pages.yml` | كل يوم 02:17 UTC (04:17 القاهرة) + يدوي | يولّد الصفحات والخريطة ويـcommit ثم ينشر |
| `sitemap-polish.yml` | كل يوم 02:45 UTC | يسقّف منتجات الخريطة عند 40 ويظبط lastmod ثم ينشر |
| `health.yml` | كل ساعة عند :23 | `scripts/health_check.py` — فحص الفيد والصفحات |
| `affiliate-preview.yml` | يدوي | يطبّق تاج الأفلييت من `data/affiliate.json` ثم يعيد التوليد |
| `preview.yml` | يدوي (بفرع) | نشر معاينة لفرع |

## ٦. قواعد لازم تفضل ثابتة (شروط أمازون أسوشيتس)

- **مفيش أسعار على الموقع.** `SHOW_PRICES = false` في `functions/p/[asin].js` ولازم يفضل كده: الاتفاقية بتسمح بالسعر بس من لينك أمازون نفسه أو من الـAPI الرسمي، وإحنا مش في الحالتين.
- **مفيش تتبع أسعار ولا تنبيهات أسعار على الموقع.** صفحة `/w/` (مراقبة السعر) مش منشورة وممنوع تتنشر.
- **الإفصاح**: «As an Amazon Associate I earn from qualifying purchases.» موجود في `functions/_middleware.js` (بيتضاف لكل صفحة) وفي `/disclosure`.
- مفيش إشارة لعرض محدود المدة تفضل بعد ما العرض يخلص على أمازون.

## ٧. الأرقام — من فين تيجي

| الرقم | مصدره |
|---|---|
| العروض الحية | `deals.json` (الفيد) |
| صفحات المنتج | `site/p/*.html` بعد التشغيل اليومي (الفيد ناقص اللي `quality.py` بيرميه) |
| العدد اللي على الرئيسية | نفس عدد صفحات `/p/` وقت آخر بناء |
| روابط الخريطة | كل صفحات `/p/` بعد `update.py`، وبعد `sitemap_polish.py` بيسيب 40 منتج بس |
| عناصر `feed.xml` | سقف ١٠٠ في `scripts/feed.py` |

لو رقمين اختلفوا، اسأل: أنهي لحظة؟ الفيد بيتغير كل دقيقة، والتشغيل اليومي بيلقط لحظة واحدة منه.
