# إرجاع جدولة الوركر `amazon-eg-price-tracker`

**الملف ده مرجع تشغيلي.** الغرض منه إن إرجاع الجدولة ميعتمدش على ذاكرة وكيل أو على sandbox عايش.

## الحالة اللي الملف ده بيعالجها

الجدولة اتحوّلت مؤقتاً لـ`0 0 30 2 *` (٣٠ فبراير — تاريخ مش موجود، يعني الجدولة ميتة) عشان نوقف السكان وقت ما حد قراءة D1 كان مستهلك.

لو الجدولة فضلت كده، البوت مش هيعمل سكان ولا مرة، والقناة تفضل ساكتة.

## القيم الثابتة

| الحاجة | القيمة |
|---|---|
| account id | `508ac8497e03ddf1cb63123a0061a856` |
| script name | `amazon-eg-price-tracker` |
| endpoint | `PUT /accounts/{account}/workers/scripts/{script}/schedules` |
| body | `[{"cron":"*/5 * * * *"}]` — **مصفوفة عارية، مش `{"schedules":[...]}`** |
| الجدولة الأصلية | `*/5 * * * *` (كل ٥ دقايق) |
| الجدولة الميتة | `0 0 30 2 *` |

## التوكن

اسم الـvault item:

```
cloudflare-api-token-amazon-eg-tracker-deploy-9e0d75
```

مساره في الـsandbox اللي فيه الـvault:

```
/home/sandbox/.vault/cloudflare-api-token-amazon-eg-tracker-deploy-9e0d75/password
```

الملف فيه التوكن بس، سطر واحد، من غير أي تنسيق. **مفيش توكن في الريبو ولا في أي ملف هنا — وده مقصود.**

## الأمر

```bash
CF_TOKEN="$(cat /home/sandbox/.vault/cloudflare-api-token-amazon-eg-tracker-deploy-9e0d75/password)"

curl -sS -X PUT \
  -H "Authorization: Bearer $CF_TOKEN" \
  -H "Content-Type: application/json" \
  --data '[{"cron":"*/5 * * * *"}]' \
  "https://api.cloudflare.com/client/v4/accounts/508ac8497e03ddf1cb63123a0061a856/workers/scripts/amazon-eg-price-tracker/schedules"
```

## التحقق

```bash
curl -sS -H "Authorization: Bearer $CF_TOKEN" \
  "https://api.cloudflare.com/client/v4/accounts/508ac8497e03ddf1cb63123a0061a856/workers/scripts/amazon-eg-price-tracker/schedules"
```

**شرط النجاح:** الرد فيه `"success": true` والـGET بيرجّع `*/5 * * * *`. أي حاجة تانية = ما اترجعتش.

## تحذير التوقيت

بعد الـPUT، أول سكان ممكن يبدأ في أقل من ٥ دقايق. لو حد قراءة D1 لسه مستهلك، السكان هيفشل ويزوّد الاستهلاك. **الوقت الصح للإرجاع: بعد ٠٢:٠٠ القاهرة (٠٠:٠٠ UTC) لما الحد يرجع.**

## بعد الإرجاع — تحقق مش تقدير

1. `GET /health` لازم يبطّل يرجّع `deals: 0` القديم.
2. `cron_last_run` لازم يتحدّث.
3. القناة لازم تنشر بوست واحد على الأقل.
4. GraphQL `rowsRead` على الـdb `819757fd` — سجّل الرقم قبل وبعد.
