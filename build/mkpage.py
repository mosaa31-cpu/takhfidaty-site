#!/usr/bin/env python3
"""Wrap a content fragment into the site shell (head + header + footer).

usage: mkpage.py <slug> <title> <description> <crumb> <content.html>

Head, header and footer are taken verbatim from _shell.html (a copy of the
hand-written privacy page before this pass), so the new pages cannot drift
from the site's identity or its canonical/OG/JSON-LD shape.
"""
import re
import sys

SHELL = "/tmp/site/_shell.html"
OUT = "/tmp/site/site/"


def main():
    slug, title, desc, crumb, content_path = sys.argv[1:6]
    shell = open(SHELL, encoding="utf-8").read()
    body = open(content_path, encoding="utf-8").read()
    url = "https://takhfidaty.com/" + slug

    def sub1(pattern, repl, s):
        out, n = re.subn(pattern, repl, s, count=1)
        if n != 1:
            raise SystemExit("no match for %r" % pattern)
        return out

    h = shell
    h = sub1(r"<title>.*?</title>", "<title>%s</title>" % title, h)
    h = sub1(r'<meta name="description" content="[^"]*">',
             '<meta name="description" content="%s">' % desc, h)
    h = sub1(r'<link rel="canonical" href="[^"]*">',
             '<link rel="canonical" href="%s">' % url, h)
    h = sub1(r'<meta property="og:title" content="[^"]*">',
             '<meta property="og:title" content="%s">' % title, h)
    h = sub1(r'<meta property="og:description" content="[^"]*">',
             '<meta property="og:description" content="%s">' % desc, h)
    h = sub1(r'<meta property="og:url" content="[^"]*">',
             '<meta property="og:url" content="%s">' % url, h)
    h = sub1(r'<meta property="og:image:alt" content="[^"]*">',
             '<meta property="og:image:alt" content="%s">' % title, h)
    h = sub1(r'<meta name="twitter:title" content="[^"]*">',
             '<meta name="twitter:title" content="%s">' % title, h)
    h = sub1(r'<meta name="twitter:description" content="[^"]*">',
             '<meta name="twitter:description" content="%s">' % desc, h)
    # breadcrumb: second item name + url
    h = sub1(r'\{"@type": "ListItem", "position": 2, "name": "[^"]*", "item": "[^"]*"\}',
             '{"@type": "ListItem", "position": 2, "name": "%s", "item": "%s.html"}' % (crumb, slug), h)
    # main content
    h = sub1(r"(?s)<main id=\"main\">.*?</main>", "<main id=\"main\">\n\n" + body.strip() + "\n\n</main>", h)

    open(OUT + slug + ".html", "w", encoding="utf-8").write(h)
    print("wrote site/%s.html (%d bytes)" % (slug, len(h)))


if __name__ == "__main__":
    main()
