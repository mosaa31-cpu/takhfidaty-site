# CLAUDE.md — قواعد العمل على موقع تخفيضاتي

اقرا الملف ده قبل أي تعديل. التفاصيل الكاملة عن البنية والنشر في `docs/DEPLOY.md`.

## ١. ممنوع على أي صفحة
- **مفيش سعر ولا نسبة خصم** على الموقع. `SHOW_PRICES = false` في `functions/p/[asin].js` وسايبه كده. صفحة مراقبة السعر `/w/` مش منشورة وممنوع تتنشر.
- **سطر الإفصاح الإنجليزي في الفوتر ثابت**: `As an Amazon Associate I earn from qualifying purchases.` موجود في `functions/_middleware.js` (بيتضاف لكل صفحة) وفي `/disclosure`. متشيلهوش ومتغيّرش صيغته.
- مفيش كلام «عرض لفترة محدودة» يفضل ظاهر بعد ما العرض يخلص على أمازون.

## ٢. النشر
- **ممنوع أي نشر إنتاج من غير موافقة صريحة** من صاحب المشروع على التغيير نفسه.
- **أي معاينة على فرع منفصل**: `preview.yml` مع اسم الفرع في الـinput. متبعتش `main` كـbranch — الـworkflow بينشر على نفس مشروع Pages، فـ`main` معناها إنتاج.
- **اقرا `docs/DEPLOY.md` قبل أي نشر** واتبع خطواته.
- **`git push` لوحده مش بينشر.** النشر بيحصل جوه `daily-pages.yml` بـ`wrangler pages deploy`. أي تعديل سايت = push على `main` + تشغيل الوركفلو ده يدوي (`workflow_dispatch`)، وبعد ما ينجح التحقق على الدومين نفسه (`takhfidaty.com`) مش على `workers.dev`.

## ٣. الأمان
- `/admin` مقفول: الـmiddleware بيرجّع **410** لـ`/admin` و`/admin.html`. متضيفش صفحة إدارة ولا أي مسار بيكشف بيانات.
- **CSP وباقي الهيدرز** بتتضاف لكل رد HTML من `functions/_middleware.js`. متشيلهاش، ومتعملش صفحة بتتجاوزها.
- مفيش أي سر في الكود ولا في `site/` — الأسرار في GitHub Secrets أو في Cloudflare.

## ٤. التخطيط والهوية
- متغيّرش التخطيط أو المنطقة الآمنة أو الألوان من غير سبب مكتوب.
- **أي تغيير شكلي: ابعت صورة قبل النشر.**

## ٥. كل صفحة جديدة
- `canonical` صح، و**H1 واحد** بس، و`title` و`description` فريدين، والصفحة مضافة للـsitemap.
- صفحات الأسئلة في `sitemap-questions.xml`، والباقي في `sitemap.xml`.
- متعملش لينك لقسم مالوش صفحة (زي `/c/other`): بيطلع 404 للزاحف.

## ٦. الملفات المولّدة
- متعدّلش بالإيد: `site/p/*.html`، `site/c/*.html`، `site/archive.html`، `sitemap.xml`، `feed.xml`. دي بتتولد من `scripts/` (`update.py`، `gen_pages.py`، `categories.py`، `articles.py`). **عدّل السكربت، مش الناتج.**

## ٧. وركرات Cloudflare
- **أي تعديل على وركر يبدأ بتنزيل الكود الشغال فعلًا** (مثال: `wrangler deployments` / `wrangler download` أو نسخة الـdashboard) ومقارنته بالنسخة اللي في `workers/`. اللي شغال على Cloudflare هو المرجع، مش الريبو.

## ٨. بعد كل نشر — التحقق
1. الصفحات الأساسية **200**: `/`، `/q/`، `/articles`، `/seasons`، `/about`، `/contact`، `/disclosure`، `/privacy`، و`sitemap.xml` و`sitemap-questions.xml`.
2. `/admin` لسه **410**، وصفحة عادية عليها `content-security-policy`.
3. الروابط الداخلية: مفيش 404، ومفيش `/c/other`، ولينكات المقالات من غير `.html`.
4. العناوين: افتح الصفحة نفسها واتأكد — نجاح الـworkflow مش دليل إن التغيير وصل (الكاش على الحافة بيأخر الظهور ثواني).
