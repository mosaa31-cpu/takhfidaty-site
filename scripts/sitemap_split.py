#!/usr/bin/env python3
"""Split the sitemap into what Google should crawl first, and build the HTML sitemap.

Runs after scripts/sitemap_polish.py, which owns the honest lastmod values.

What it writes on every run:

  site/sitemap.xml           the strong pages: home, the fixed pages, /c/, /articles,
                             /q/, /seasons, plus the 50 most recently updated products
  site/sitemap-products.xml  every other /p/ page
  site/sitemap-questions.xml the question pages, cleaned the same way
  site/robots.txt            lists the three files above
  site/sitemap.html          one HTML page listing every category, article and
                             question page, so discovery does not depend on XML alone

Rules it enforces:

  * no <changefreq> and no <priority> - Google ignores both, and a file that says
    "everything changed today, everything is important" teaches it to ignore the
    file.
  * no archive-* pagination pages - thin listings that only spend crawl budget.
  * lastmod is whatever sitemap_polish.py decided; this script never invents a date.

Usage:
  python scripts/sitemap_split.py [site]
"""
import html
import os
import re
import sys

BASE = 'https://takhfidaty.pages.dev'
SITE = next((a for a in sys.argv[1:] if not a.startswith('-')), 'site')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SITEMAP = os.path.join(SITE, 'sitemap.xml')
PRODUCTS = os.path.join(SITE, 'sitemap-products.xml')
QUESTIONS = os.path.join(SITE, 'sitemap-questions.xml')
ROBOTS = os.path.join(SITE, 'robots.txt')
HTMLMAP = os.path.join(SITE, 'sitemap.html')

TOP_PRODUCTS = 50
ARCHIVE_RE = re.compile(r'/archive')
URL_RE = re.compile(r'<url>\s*<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>.*?</url>', re.S)

MAP_TITLE = 'خريطة موقع تخفيضاتي — كل الأقسام والمقالات'
MAP_DESC = ('كل صفحات موقع تخفيضاتي في مكان واحد: أقسام العروض، مقالات وأدلة الشراء، '
            'وصفحات الأسئلة اللي بتشرح إزاي تشتري من أمازون مصر.')


def read_urls(path):
    """[(url, lastmod)] from a urlset, archive pages already dropped."""
    if not os.path.isfile(path):
        return []
    with open(path, encoding='utf-8') as fh:
        xml = fh.read()
    out = []
    for match in URL_RE.finditer(xml):
        url, lastmod = match.group(1).strip(), match.group(2).strip()
        if ARCHIVE_RE.search(url):
            continue
        out.append((url, lastmod))
    return out


def urlset(items):
    body = ''.join('<url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % (u, d) for u, d in items)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + body + '</urlset>\n')


def write(path, text):
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)


def page_title(path):
    """The page's own <title>, or '' when it cannot be read."""
    try:
        with open(path, encoding='utf-8') as fh:
            head = fh.read(6000)
    except OSError:
        return ''
    match = re.search(r'<title>(.*?)</title>', head, re.S)
    if not match:
        return ''
    return re.sub(r'\s+', ' ', html.unescape(match.group(1))).strip()


def listing(subdir, prefix):
    """[(href, title)] for every page file in a directory, index files skipped."""
    folder = os.path.join(SITE, subdir)
    if not os.path.isdir(folder):
        return []
    rows = []
    for name in sorted(os.listdir(folder)):
        if not name.endswith('.html') or name == 'index.html':
            continue
        slug = name[:-5]
        title = page_title(os.path.join(folder, name)) or slug
        rows.append(('%s%s' % (prefix, slug), title))
    return rows


def block(heading, rows):
    if not rows:
        return ''
    items = ''.join('<li><a href="%s">%s</a></li>\n' % (href, html.escape(title))
                    for href, title in rows)
    return '<h2>%s</h2>\n<ul>\n%s</ul>\n' % (heading, items)


def build_html_map():
    """site/sitemap.html - the crawl path that does not depend on XML sitemaps."""
    index_path = os.path.join(SITE, 'index.html')
    if not os.path.isfile(index_path):
        print('sitemap-split: no %s, HTML sitemap skipped' % index_path)
        return False
    with open(index_path, encoding='utf-8') as fh:
        page = fh.read()
    try:
        head = page[page.index('<head>'):page.index('</head>') + len('</head>')]
        header = page[page.index('<body>'):page.index('<main id="main">')]
        footer = page[page.index('<footer class="site-footer">'):]
    except ValueError:
        print('sitemap-split: index.html has an unexpected shape, HTML sitemap skipped')
        return False

    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % MAP_TITLE, head, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  '<meta name="description" content="%s">' % MAP_DESC, head)
    head = re.sub(r'<meta name="robots" content="[^"]*">',
                  '<meta name="robots" content="index,follow">', head)
    head = re.sub(r'<link rel="canonical" href="[^"]*">',
                  '<link rel="canonical" href="%s/sitemap.html">' % BASE, head)
    head = re.sub(r'<meta property="og:type" content="[^"]*">',
                  '<meta property="og:type" content="website">', head)
    head = re.sub(r'<meta property="og:title" content="[^"]*">',
                  '<meta property="og:title" content="%s">' % MAP_TITLE, head)
    head = re.sub(r'<meta property="og:description" content="[^"]*">',
                  '<meta property="og:description" content="%s">' % MAP_DESC, head)
    head = re.sub(r'<meta property="og:url" content="[^"]*">',
                  '<meta property="og:url" content="%s/sitemap.html">' % BASE, head)

    fixed = []
    for href, label in (
            ('/', 'الرئيسية — أحدث العروض'),
            ('/articles', 'كل المقالات وأدلة الشراء'),
            ('/seasons', 'مواسم تخفيضات أمازون مصر'),
            ('/about', 'إزاي بنختار العروض'),
            ('/contact', 'اتصل بنا'),
            ('/disclosure', 'الإفصاح'),
            ('/privacy', 'الخصوصية')):
        rel = href.strip('/')
        cand = os.path.join(SITE, 'index.html') if not rel else os.path.join(SITE, rel + '.html')
        if not rel:
            fixed.append((href, label))
        elif os.path.isfile(cand) or os.path.isfile(os.path.join(SITE, rel, 'index.html')):
            fixed.append((href, label))

    body = ('<h1>خريطة الموقع</h1>\n'
            '<p>كل صفحات تخفيضاتي في مكان واحد. لو بتدور على حاجة معيّنة، '
            'ابدأ من القسم أو المقال اللي يخصك.</p>\n'
            + block('صفحات الموقع', fixed)
            + block('الأقسام', listing('c', '/c/'))
            + block('المقالات وأدلة الشراء', listing('articles', '/articles/'))
            + block('أسئلة عن الشراء من أمازون مصر', listing('q', '/q/')))

    doc = ('<!doctype html>\n<html lang="ar" dir="rtl">\n' + head + '\n' + header
           + '<main id="main">\n<section class="page wrap">\n' + body
           + '</section>\n</main>\n' + footer)
    write(HTMLMAP, doc)
    return True


def main():
    if not os.path.isfile(SITEMAP):
        print('sitemap-split: no sitemap at %s' % SITEMAP)
        return 1
    urls = read_urls(SITEMAP)
    if not urls:
        print('sitemap-split: could not parse %s, leaving it alone' % SITEMAP)
        return 1

    products = [(u, d) for u, d in urls if '/p/' in u]
    core = [(u, d) for u, d in urls if '/p/' not in u]

    # The 50 products most recently touched go in the core file: on this site the
    # freshest product pages are the live deals. Ties break on the URL so the
    # choice is stable from run to run.
    products.sort(key=lambda row: (row[1], row[0]), reverse=True)
    core += products[:TOP_PRODUCTS]
    rest = products[TOP_PRODUCTS:]

    map_url = BASE + '/sitemap.html'
    if build_html_map() and not any(u == map_url for u, _ in core):
        newest = max((d for _, d in core), default='')
        core.append((map_url, newest))

    core.sort(key=lambda row: row[0])
    write(SITEMAP, urlset(core))
    write(PRODUCTS, urlset(rest))

    questions = read_urls(QUESTIONS)
    if questions:
        write(QUESTIONS, urlset(questions))

    write(ROBOTS, 'User-agent: *\n'
                  'Allow: /\n'
                  'Disallow: /admin\n'
                  '\n'
                  'Sitemap: %s/sitemap.xml\n'
                  'Sitemap: %s/sitemap-products.xml\n'
                  'Sitemap: %s/sitemap-questions.xml\n' % (BASE, BASE, BASE))

    print('sitemap-split: core %d urls (%d products), products %d urls, questions %d urls'
          % (len(core), TOP_PRODUCTS, len(rest), len(questions)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
