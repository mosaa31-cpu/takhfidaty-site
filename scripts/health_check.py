#!/usr/bin/env python3
"""Health check for takhfidaty: feed freshness, key pages, sitemap and robots.

Read-only. Any problem is printed and the process exits 1, so the scheduled
GitHub Actions run goes red - that failing run is the alert.
"""
import json
import re
import sys
import time
import urllib.request

SITE = "https://takhfidaty.pages.dev"
FEED = "https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json"
UA = "takhfidaty-health/1.0"
MAX_FEED_AGE_H = 6
MIN_DEALS = 100
MIN_SITEMAP = 60


def get(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, resp.read().decode("utf-8", "replace")


problems = []

try:
    status, body = get(FEED)
    data = json.loads(body)
    deals = data.get("deals") or []
    # 2027-01-01 (main): الـfeed بيرجّع data_as_of/served_at مش generated_at، فالإنذار كان كاذب كل ساعة.
    generated = int(data.get("data_as_of") or data.get("served_at") or data.get("generated_at") or 0)
    age_h = (time.time() - generated) / 3600 if generated else 999
    if len(deals) < MIN_DEALS:
        problems.append("feed: only %d deals (expected >= %d)" % (len(deals), MIN_DEALS))
    if age_h > MAX_FEED_AGE_H:
        problems.append("feed: last generated %.1f h ago (limit %d h)" % (age_h, MAX_FEED_AGE_H))
    print("feed: %d deals, generated %.1f h ago" % (len(deals), age_h))
except Exception as exc:  # noqa: BLE001
    problems.append("feed: %s" % exc)

for path, marker in (("/", "live-grid"), ("/best", "best-grid"), ("/about", "Amazon")):
    try:
        status, body = get(SITE + path)
        if status != 200:
            problems.append("%s: status %s" % (path, status))
        elif marker not in body:
            problems.append("%s: marker %r missing" % (path, marker))
        else:
            print("%s: ok (%d bytes)" % (path, len(body)))
    except Exception as exc:  # noqa: BLE001
        problems.append("%s: %s" % (path, exc))

try:
    status, body = get(SITE + "/sitemap.xml")
    if "<sitemapindex" in body:
        # The sitemap is an index of child sitemaps now: count the URLs inside
        # the children, not the number of child files.
        locs = []
        for child in re.findall(r"<loc>([^<]+)</loc>", body):
            try:
                _, child_body = get(child)
                locs.extend(re.findall(r"<loc>([^<]+)</loc>", child_body))
            except Exception as exc:  # noqa: BLE001
                problems.append("sitemap child %s: %s" % (child, exc))
    else:
        locs = re.findall(r"<loc>([^<]+)</loc>", body)
    if len(locs) < MIN_SITEMAP:
        problems.append("sitemap: %d urls (expected >= %d)" % (len(locs), MIN_SITEMAP))
    # 2026-12-30: the site moved to its own domain, so the sitemap now lists
    # https://takhfidaty.com while this check still asked on the pages.dev host.
    # Every URL looked like it was on another host and the check failed for hours.
    # Both hosts are ours; accept either and keep flagging anything else.
    ok_hosts = (SITE, "https://takhfidaty.com", "https://www.takhfidaty.com")
    off_host = [u for u in locs if not u.startswith(ok_hosts)]
    if off_host:
        problems.append("sitemap: %d urls on another host, first: %s" % (len(off_host), off_host[0]))
    print("sitemap: %d urls" % len(locs))
except Exception as exc:  # noqa: BLE001
    problems.append("sitemap: %s" % exc)

try:
    status, body = get(SITE + "/robots.txt")
    if "Sitemap:" not in body:
        problems.append("robots.txt: no Sitemap line")
    else:
        print("robots.txt: ok")
except Exception as exc:  # noqa: BLE001
    problems.append("robots.txt: %s" % exc)

if problems:
    print("\nPROBLEMS:")
    for item in problems:
        print(" - " + item)
    sys.exit(1)

print("\nall checks passed")
