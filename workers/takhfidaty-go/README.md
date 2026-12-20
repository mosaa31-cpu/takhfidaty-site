# takhfidaty-go — عدّاد الكليكات والمصادر

Worker مستقل بيشتغل على `https://takhfidaty-go.mosaa31.workers.dev` ومربوط بقاعدة D1 اسمها `takhfidaty-clicks`.

## إيه اللي بيعمله
- `GET /go/<ASIN أو slug>?src=<المصدر>` — بيسجل الكليك (الوقت، اليوم بتوقيت القاهرة، ASIN، المصدر، إن التحويل اتنفذ) وبعدها بيعمل 302 على أمازون بالتاج اللي في `data/affiliate.json` (مصدر واحد للتاج في الريبو، بيتقرا وقت الـdeploy). لو الـslug مش معروف بيرجع لـ`https://takhfidaty.pages.dev/go/<slug>` (قواعد `_redirects`).
- `GET /v?p=/path&s=<المصدر>` — بيكسل 1×1 لتسجيل زيارة الصفحة.
- `GET /stats?k=<KEY>&days=7` — نفس بيانات التقرير JSON.
- `GET /report?k=<KEY>&days=7` — صفحة التقرير العربي.
- `GET /links` — قايمة اللينكات الوسومة الجاهزة للنشر.
- `GET /health`.

مفيش IP ولا كوكيز ولا user id ولا user agent محفوظ. بس: التوقيت، اليوم، الصفحة، ASIN/slug، المصدر، تصنيف موبايل/تابلت/كمبيوتر، وعلم بوت (البوتات مستبعدة من الأرقام).

## النشر
```bash
cd workers/takhfidaty-go
CLOUDFLARE_API_TOKEN=... CLOUDFLARE_ACCOUNT_ID=... npx wrangler deploy
npx wrangler secret put STATS_KEY   # مفتاح صفحة التقرير
```

## قاعدة البيانات
`npx wrangler d1 execute takhfidaty-clicks --remote --file=schema.sql`
