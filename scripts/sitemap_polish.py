#!/usr/bin/env python3
"""Polish site/sitemap.xml after scripts/update.py has rebuilt it.

Two problems with the generated sitemap:

  * lastmod is not honest. The static pages keep the date they were first added
    (the homepage has said 2026-12-09 since launch even though it was rebuilt on
    2026-12-12), while every /c/ page and every /p/ page gets stamped with
    today's date on each run. Google ignores a lastmod that never moves and
    discounts one that moves every day.
  * it lists all ~490 product pages, none of which Google has discovered, which
    buries the ~40 pages that matter.

So: lastmod becomes the date of the last commit that touched the page's own
file (that is exactly when its content really changed), and the product list is
trimmed to the products the homepage currently features. Everything else stays
in the sitemap, and every product page keeps its place on the site and its links
from the category pages.

Usage: python scripts/sitemap_polish.py [site]
"""
import os
import re
import subprocess
import sys

BASE = 'https://takhfidaty.pages.dev'
MAX_PRODUCTS = 40
SITE = sys.argv[1] if len(sys.argv) > 1 else 'site'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITEMAP = os.path.join(SITE, 'sitemap.xml')

URL_RE = re.compile(
    r'<url>\s*<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>(.*?)</url>', re.S)


def local_file(url):
    """The file on disk that a sitemap URL is served from, or None."""
    path = url[len(BASE):].split('?')[0].split('#')[0].strip('/')
    if not path:
        return os.path.join(SITE, 'index.html')
    for cand in (os.path.join(SITE, path + '.html'),
                 os.path.join(SITE, path, 'index.html')):
        if os.path.isfile(cand):
            return cand
    return None


def git_date(path):
    """Date (YYYY-MM-DD) of the last commit touching path, or None."""
    if not path:
        return None
    try:
        out = subprocess.run(
            ['git', 'log', '-1', '--format=%cs', '--', path],
            cwd=ROOT, capture_output=True, text=True, timeout=60)
        stamp = out.stdout.strip()
    except Exception:  # noqa: BLE001 - no git, or a shallow clone
        return None
    return stamp if re.fullmatch(r'\d{4}-\d{2}-\d{2}', stamp) else None


def featured_products():
    """Product ASINs in the order the homepage links them."""
    try:
        with open(os.path.join(SITE, 'index.html'), encoding='utf-8') as fh:
            home = fh.read()
    except OSError:
        return []
    seen = []
    for asin in re.findall(r'href="/p/([A-Z0-9]{10})"', home):
        if asin not in seen:
            seen.append(asin)
    return seen


def main():
    if not os.path.isfile(SITEMAP):
        print('sitemap-polish: no sitemap at %s' % SITEMAP)
        return 0
    with open(SITEMAP, encoding='utf-8') as fh:
        xml = fh.read()
    blocks = URL_RE.findall(xml)
    if not blocks:
        print('sitemap-polish: could not parse %s, leaving it alone' % SITEMAP)
        return 1

    featured = featured_products()
    rank = {BASE + '/p/' + a: i for i, a in enumerate(featured)}
    products = [u for u, _lm, _rest in blocks if '/p/' in u]
    keep = sorted(products, key=lambda u: (rank.get(u, 10 ** 6), u))[:MAX_PRODUCTS]
    keep = set(keep)

    out = []
    moved = 0
    for url, old_lm, rest in blocks:
        if '/p/' in url and url not in keep:
            continue
        lm = git_date(local_file(url)) or old_lm
        if lm != old_lm:
            moved += 1
        out.append('<url><loc>%s</loc><lastmod>%s</lastmod>%s</url>' % (url, lm, rest))

    head, _, tail = xml.partition('<urlset')
    open_tag = '<urlset' + tail.split('>', 1)[0] + '>'
    with open(SITEMAP, 'w', encoding='utf-8') as fh:
        fh.write(head + open_tag + '\n' + '\n'.join(out) + '\n</urlset>\n')

    print('sitemap-polish: %d urls (%d of %d products kept), %d lastmod changed'
          % (len(out), len(keep), len(products), moved))
    return 0


if __name__ == '__main__':
    sys.exit(main())
