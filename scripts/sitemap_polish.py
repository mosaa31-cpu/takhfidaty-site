#!/usr/bin/env python3
"""Check and polish site/sitemap.xml after scripts/update.py has rebuilt it.




What this does now (17 Dec 2026):




  * lastmod changes only when the page's normalized content changes. The first
    run bootstraps dates from Git for unchanged files; future runs keep hashes
    and dates by canonical URL in data/sitemap-state.json.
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
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
from zoneinfo import ZoneInfo




BASE = 'https://takhfidaty.com'
SITE = next((a for a in sys.argv[1:] if not a.startswith('-')), 'site')
CHECK = '--check' in sys.argv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITEMAP = os.path.join(SITE, 'sitemap.xml')
STATE = os.path.join(ROOT, 'data', 'sitemap-state.json')
TODAY = datetime.datetime.now(ZoneInfo('Africa/Cairo')).date().isoformat()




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








def content_hash(data):
    """Ignore the display-only clock and version suffixes, keep real changes.


    Three things change on every build without the page itself changing, so
    they are dropped before hashing:


      * the ?v= asset stamp, rewritten whenever any CSS or JS byte changes;
      * the "آخر رصد" clock, which moves every time the feed is re-read;
      * the "عروض تانية في نفس القسم" block, which is navigation drawn from
        whatever else is in the category at that moment.


    What stays is the page's own content: title, image, category, the advice
    block, the buy box and the meta line. lastmod moves only when one of those
    does, so Google sees a date it can trust.
    """
    text = data.decode('utf-8', 'replace')
    text = re.sub(r'(/assets/[\w./-]+\.(?:css|js))\?v=[0-9A-Za-z]+', r'\1', text)
    text = re.sub(r'<div class="pdp-related">.*?</div>', '', text, flags=re.S)
    text = re.sub(r'<span data-last-seen="\d+">آخر (?:رصد|تحديث):[^<]*</span>', '', text)
    text = re.sub(r'data-last-seen="\d+"', 'data-last-seen=""', text)
    text = re.sub(r'(<b id="stat-updated">)[^<]*(</b>)', r'\1\2', text)
    return hashlib.sha256(text.encode('utf-8')).hexdigest()




def head_hash(path):
    """Bootstrap from Git on the first use of the normalized state file."""
    rel = os.path.relpath(os.path.abspath(path), ROOT)
    try:
        out = subprocess.run(['git','show', f'HEAD:{rel}'], cwd=ROOT,
                             capture_output=True, timeout=15)
    except (OSError, subprocess.SubprocessError):
        return None
    return content_hash(out.stdout) if out.returncode == 0 else None




def load_state():
    try:
        with open(STATE, encoding='utf-8') as f:
            val = json.load(f)
        return val if isinstance(val, dict) else {}
    except (OSError, ValueError):
        return {}




def main():
    if not os.path.isfile(SITEMAP):
        print('sitemap-polish: no sitemap at %s' % SITEMAP)
        return 1
    with open(SITEMAP, encoding='utf-8') as fh:
        xml = fh.read()
    blocks = URL_RE.findall(xml)
    if not blocks:
        # sitemap.xml بقى sitemapindex بعد scripts/sitemap_split.py: مفيش <url>
        # جوه الفهرس نفسه، فبنتحقق من أجزائه بدل ما نفشل.
        if '<sitemapindex' in xml:
            kids = re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', xml)
            missing = [u for u in kids
                       if not os.path.isfile(os.path.join(SITE, u.rsplit('/', 1)[-1]))]
            if missing:
                print('sitemap-polish: index points at missing files: %s' % ', '.join(missing))
                return 1
            print('sitemap-polish: %s is a sitemap index over %d files, nothing to polish'
                  % (SITEMAP, len(kids)))
            return 0
        print('sitemap-polish: could not parse %s, leaving it alone' % SITEMAP)
        return 1




    out, dropped, moved = [], [], 0
    old_state, new_state = load_state(), {}
    for url, old_lm, rest in blocks:
        if not page_exists(url):
            dropped.append(url)
            continue
        path = local_file(url)
        lm = old_lm
        if path and not CHECK:
            with open(path, 'rb') as f:
                digest = content_hash(f.read())
            old = old_state.get(url)
            if isinstance(old, list) and len(old) == 2:
                lm = old[1] if old[0] == digest else TODAY
            elif head_hash(path) == digest:
                lm = git_date(path) or old_lm
            else:
                lm = TODAY
            new_state[url] = [digest, lm]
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
    rebuilt = head + open_tag + '\n' + '\n'.join(out) + '\n</urlset>\n'
    # Leave the file alone when nothing changed: same bytes means the same
    # ETag, so the edge keeps serving the copy it already has instead of
    # revalidating a file that only looks new.
    if rebuilt != xml:
        with open(SITEMAP, 'w', encoding='utf-8') as fh:
            fh.write(rebuilt)
        print('sitemap-polish: rewrote %s' % SITEMAP)
    else:
        print('sitemap-polish: no change, left %s untouched' % SITEMAP)
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE + '.tmp', 'w', encoding='utf-8') as fh:
        json.dump(new_state, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write('\n')
    os.replace(STATE + '.tmp', STATE)
    return 0








if __name__ == '__main__':
    sys.exit(main())
