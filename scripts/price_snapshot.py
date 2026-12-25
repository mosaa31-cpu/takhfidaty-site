#!/usr/bin/env python3
"""تخفيضاتي — سجل أسعار يومي (داخلي فقط، مش منشور).

بيقرأ **الفيد الداخلي** للبوت (اللي فيه السعر) ويسجّل سعر كل ASIN حي مرة واحدة في
اليوم في data/prices.json — عشان بعد ٧ أيام يبقى فيه خط سعر حقيقي، وبعد ٣٠ يوم
الرقم «٣٠ يوم» يبقى صادق.

قواعد ثابتة:
- مفيش سعر بيظهر على الموقع ولا في القناة ولا في أي صفحة. الملف داخلي للتحليل بس.
- المفتاح بييجي من متغير بيئة (DEALS_ADMIN_KEY) — **مش مكتوب في الكود ولا في أي
  ملف بيتنشر**. لو المتغير مش موجود السكربت بيقف بأمان من غير ما يلمس أي ملف.
- الوحدة جنيه مصري (EGP) زي ما البوت بيبعتها — مش قروش. الوحدة متسجلة في الملف
  نفسه (unit) عشان أي حد يقراه ما يفترضش وحدة تانية.
- مفيش أي طلب زيادة على أمازون: السعر بييجي من فيد البوت.

الفيدان:
  عام   https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json        (بدون سعر — 401 مش هنا)
  داخلي https://takhfidaty-deals-api.mosaa31.workers.dev/admin/deals.json  (بمفتاح key=…، فيه price)

Usage:
  DEALS_ADMIN_KEY=… python3 scripts/price_snapshot.py [--dry-run] [url]
"""

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

FEED_DEFAULT = "https://takhfidaty-deals-api.mosaa31.workers.dev/admin/deals.json"
OUT_PATH = os.path.join("data", "prices.json")
KEEP_DAYS = 60
UNIT = "EGP"
# القاهرة = UTC+2 (بنجمّع اليوم على توقيت القاهرة)
CAIRO_OFFSET = 2 * 3600


def today_key(now=None):
    return time.strftime("%Y-%m-%d", time.gmtime((now or time.time()) + CAIRO_OFFSET))


def key_from_env():
    for name in ("DEALS_ADMIN_KEY", "CAT_KEY"):
        v = (os.environ.get(name) or "").strip()
        if v:
            return v
    return ""


def fetch(url, key):
    sep = "&" if "?" in url else "?"
    full = url if "key=" in url else "%s%skey=%s" % (url, sep, urllib.parse.quote(key, safe=""))
    req = urllib.request.Request(full, headers={"User-Agent": "takhfidaty-price-snapshot/2"})
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.loads(r.read().decode("utf-8"))


def as_price(v):
    """سعر رقمي صالح أو None. بيقبل رقم أو نص فيه أرقام وفواصل."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v) if v > 0 else None
    if isinstance(v, str):
        cleaned = v.replace(",", "").replace("٫", ".").strip()
        digits = "".join(ch for ch in cleaned if ch.isdigit() or ch == ".")
        try:
            f = float(digits)
            return f if f > 0 else None
        except ValueError:
            return None
    return None


def main(argv):
    dry = "--dry-run" in argv
    url = next((a for a in argv if a.startswith("http")), FEED_DEFAULT)

    key = key_from_env()
    if not key:
        print("DEALS_ADMIN_KEY is not set — skipped, nothing written.")
        return 0

    try:
        feed = fetch(url, key)
    except urllib.error.HTTPError as e:
        print("feed returned HTTP %s — skipped, nothing written." % e.code)
        return 0

    deals = feed.get("deals") or []
    if not deals:
        print("feed has no deals — nothing recorded")
        return 0

    day = today_key()
    snapshot = {}
    for d in deals:
        asin = (d.get("asin") or "").strip()
        if not asin:
            continue
        p = as_price(d.get("price", d.get("current_price")))
        if p is not None:
            snapshot[asin] = round(p, 2)

    if not snapshot:
        print(
            "no price field in the feed — skipped (0 of %d deals had a price). "
            "Nothing written." % len(deals)
        )
        return 0

    data = {
        "note": "internal only — never shown on the site, the channel or any page",
        "unit": UNIT,
        "days": {},
    }
    if os.path.exists(OUT_PATH):
        try:
            data = json.load(open(OUT_PATH, encoding="utf-8"))
        except Exception:
            pass
    data["unit"] = UNIT
    days = data.setdefault("days", {})
    days[day] = snapshot

    cutoff = time.time() - KEEP_DAYS * 86400
    for k in list(days):
        try:
            if time.mktime(time.strptime(k, "%Y-%m-%d")) < cutoff:
                del days[k]
        except ValueError:
            del days[k]

    if dry:
        print("[dry-run] %s: %d prices (%s), %d days kept" % (day, len(snapshot), UNIT, len(days)))
        return 0

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    json.dump(data, open(OUT_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    print("%s: recorded %d prices in %s, %d days in %s" % (day, len(snapshot), UNIT, len(days), OUT_PATH))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
