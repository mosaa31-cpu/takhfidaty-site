#!/usr/bin/env python3
"""Check and polish site/sitemap.xml after scripts/update.py has rebuilt it.

What this does now (17 Dec 2026):

  * lastmod becomes the date of the last commit that touched the page's own file,
    which is exactly when its content really changed. Google discounts a lastmod
    that never moves and ignores one that moves every day.
  * every <loc> is checked: it must be an absolute https URL on our own domain,
    and the page it points at must exist (a static file, or a /p/ page that the
    Pages Function renders on demand). A loc with no page behind it is a 404 for
    the crawler, so it is dropped and reported.
  * nothing else is removed. Every real page stays in the sitemap: discovery is
    the point of the file, and trimming healthy pages works against that.

Usage:
  python scripts/sitemap_polish.py [site]          # rewrite the sitemap
  python scripts/sitemap_polish.py [site] --check  # validate only, exit 1 on a broken loc
"""
import os
import re
import subprocess
import sys

BASE = 'https://takhfidaty.pages.dev'
SITE = next((a for a in sys.argv[1:] if not a.startswith('-')), 'site')
CHECK = '--check' in sys.argv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITEMAP = os.path.join(SITE, 'sitemap.xml')

URL_RE = re.compile(
    r'<url>\s*<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>(.*?)</url>', re.S)

# Pages that exist only as a Function: there is no file on disk, and the
# function answers 200 for every live ASIN (and 404 for a dead one).
DYNAMIC_PREFIXES = ('/p/',)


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


def page_exists(url):
    """Is there something behind this URL on the deployed site?"""
    if not url.startswith(BASE + '/') and url.rstrip('/') != BASE:
        return False
    path = url[len(BASE):] or '/'
    if any(path.startswith(p) for p in DYNAMIC_PREFIXES):
        return bool(re.fullmatch(r'/p/[A-Z0-9]{10}', path))
    return local_file(url) is not None


def main():
    if not os.path.isfile(SITEMAP):
        print('sitemap-polish: no sitemap at %s' % SITEMAP)
        return 1
    with open(SITEMAP, encoding='utf-8') as fh:
        xml = fh.read()
    blocks = URL_RE.findall(xml)
    if not blocks:
        print('sitemap-polish: could not parse %s, leaving it alone' % SITEMAP)
        return 1

    out, dropped, moved = [], [], 0
    for url, old_lm, rest in blocks:
        if not page_exists(url):
            dropped.append(url)
            continue
        lm = git_date(local_file(url)) or old_lm
        if lm != old_lm:
            moved += 1
        out.append('<url><loc>%s</loc><lastmod>%s</lastmod>%s</url>' % (url, lm, rest))

    for url in dropped:
        print('sitemap-polish: dropped %s (no page behind it)' % url)

    print('sitemap-polish: %d urls, %d lastmod changed, %d broken dropped'
          % (len(out), moved, len(dropped)))

    if CHECK:
        return 1 if dropped else 0

    head, _, tail = xml.partition('<urlset')
    open_tag = '<urlset' + tail.split('>', 1)[0] + '>'
    with open(SITEMAP, 'w', encoding='utf-8') as fh:
        fh.write(head + open_tag + '\n' + '\n'.join(out) + '\n</urlset>\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
