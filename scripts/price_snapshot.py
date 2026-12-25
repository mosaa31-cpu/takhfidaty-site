#!/usr/bin/env python3
"""تخفيضاتي — سجل أسعار يومي (داخلي فقط، مش منشور).

بيقرأ نفس فيد العروض اللي الموقع بيقراه، ويسجّل سعر كل ASIN حي مرة واحدة في اليوم
في data/prices.json — عشان بعد ٣٠ يوم يبقى عندنا خط سعر حقيقي في الريل التعليمي.

قواعد ثابتة:
- مفيش سعر بيظهر على الموقع ولا في القناة ولا في أي صفحة. الملف داخلي للتحليل بس.
- مفيش أي طلب زيادة على أمازون: السعر بييجي من الفيد نفسه، لو الفيد مش فيه سعر
  السكربت بيقف بأمان (exit 0) ومش بيلمس الملف.
- الفيد الحالي (٢٥ ديسمبر ٢٠٢٦) فيه: asin, title, img, cat, src, seen, first, flash
  و**مفيش `price`**. يعني أول ما البوت يضيف `price` للفيد، التسجيل يبدأ لوحده.

Usage: python3 scripts/price_snapshot.py [feed_url] [--dry-run]
"""

import json
import os
import sys
import time
import urllib.request

FEED_DEFAULT = "https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json"
OUT_PATH = os.path.join("data", "prices.json")
KEEP_DAYS = 60
# القاهرة = UTC+2 طول السنة (مصر رجعت للتوقيت الصيفي ٢٠٢٣، بنستخدم +2 كأساس للتجميع اليومي)
CAIRO_OFFSET = 2 * 3600


def today_key(now=None):
    return time.strftime("%Y-%m-%d", time.gmtime((now or time.time()) + CAIRO_OFFSET))


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "takhfidaty-price-snapshot/1"})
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

    feed = fetch(url)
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
            "Nothing written. Snapshot starts by itself once the bot adds `price`." % len(deals)
        )
        return 0

    data = {"note": "internal only — never shown on the site, the channel or any page", "days": {}}
    if os.path.exists(OUT_PATH):
        try:
            data = json.load(open(OUT_PATH, encoding="utf-8"))
        except Exception:
            pass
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
        print("[dry-run] %s: %d prices, %d days kept" % (day, len(snapshot), len(days)))
        return 0

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    json.dump(data, open(OUT_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    print("%s: recorded %d prices, %d days in %s" % (day, len(snapshot), len(days), OUT_PATH))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
