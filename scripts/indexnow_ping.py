#!/usr/bin/env python3
"""Submit every URL in the site sitemaps to IndexNow (Bing, Yandex, Seznam, Naver).

The key file has to be live at https://takhfidaty.pages.dev/<KEY>.txt before the
first submission; IndexNow answers 403 SiteVerificationNotCompleted until it can
read it.
"""
import json
import re
import sys
import urllib.error
import urllib.request

BASE = "https://takhfidaty.pages.dev"
KEY = "ad31a77beb45a69d90198e519fdcaa79"
SITEMAPS = ("sitemap-core.xml", "sitemap-products.xml", "sitemap-questions.xml")
ENDPOINT = "https://api.indexnow.org/indexnow"
UA = "Mozilla/5.0 (compatible; takhfidaty-indexnow/1.0; +https://takhfidaty.pages.dev)"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def main():
    urls = []
    for sm in SITEMAPS:
        urls += re.findall(r"<loc>([^<]+)</loc>", fetch("%s/%s" % (BASE, sm)))
    unique = list(dict.fromkeys(urls))
    if not unique:
        print("no URLs found in the sitemaps", file=sys.stderr)
        return 1
    payload = {
        "host": "takhfidaty.pages.dev",
        "key": KEY,
        "keyLocation": "%s/%s.txt" % (BASE, KEY),
        "urlList": unique[:10000],
    }
    body = json.dumps(payload).encode()
    req = urllib.request.Request(
        ENDPOINT, data=body, headers={"Content-Type": "application/json; charset=utf-8"}
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            print("IndexNow %s for %d URLs" % (r.status, len(payload["urlList"])))
    except urllib.error.HTTPError as e:
        print("IndexNow failed %s: %r" % (e.code, e.read()[:200]), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
