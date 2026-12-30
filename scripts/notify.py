#!/usr/bin/env python3
"""إشعارات الويب — بيحط وسوم المانيفست والسكربت في كل صفحة، وبيحط مكان الزر في /deals.

بيتشاف كل تشغيل، فالصفحات المولّدة الجديدة بتاخد الوسوم لوحدها.
"""

import os
import re

START = '<!--TKNOTIFY:START-->'
END = '<!--TKNOTIFY:END-->'

TAGS = (START + '\n'
        '<link rel="manifest" href="/manifest.webmanifest">\n'
        '<link rel="stylesheet" href="/assets/notify.css">\n'
        '<script src="/assets/notify.js" defer></script>\n'
        '<script async src="https://www.googletagmanager.com/gtag/js?id=G-ZSPQGPRZQC"></script>\n'
        '<script src="/assets/ga.js" defer></script>\n'
        + END)

THEME = '<meta name="theme-color" content="#0a0a0e">'
SLOT = ('<div class="wrap"><div id="tk-notify-slot"></div></div>\n'
        '<script src="/assets/reserve.js"></script>')
SLOT_MARK = '<!--TKNOTIFY-SLOT-->'


def _inject(page):
    changed = False
    if START in page:
        page2 = re.sub(re.escape(START) + '.*?' + re.escape(END), lambda m: TAGS, page, flags=re.S)
        if page2 != page:
            page, changed = page2, True
    elif '</head>' in page:
        page = page.replace('</head>', TAGS + '\n</head>', 1)
        changed = True
    if 'name="theme-color"' not in page and '</head>' in page:
        page = page.replace('</head>', THEME + '\n</head>', 1)
        changed = True
    return page, changed


def inject(site):
    """Every HTML page gets the tags; deals.html also gets the banner slot."""
    changed = 0
    for root, _dirs, files in os.walk(site):
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(root, f)
            page = open(p, encoding='utf-8').read()
            page, ch = _inject(page)
            if f == 'deals.html' and SLOT_MARK not in page and '<main id="main">' in page:
                page = page.replace('<main id="main">',
                                    '<main id="main">\n' + SLOT_MARK + SLOT, 1)
                ch = True
            if ch:
                open(p, 'w', encoding='utf-8').write(page)
                changed += 1
    return changed
