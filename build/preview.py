#!/usr/bin/env python3
"""Build a local preview tree that mirrors what Cloudflare Pages serves.

Pages Functions do not run here, so this applies the same three injections the
middleware applies to every HTML response (consent tag, consent bar, business
line in the footer). Nothing else is touched: the HTML is the deployable file.
"""
import os
import re
import shutil

SRC = "/tmp/site/site/"
DST = "/tmp/preview/"
PAGES = ["index.html", "privacy.html", "cookies.html", "terms.html", "refund.html",
         "accessibility.html", "contact.html", "best.html", "disclosure.html", "404.html"]

CONSENT_TAG = ('<link rel="stylesheet" href="/assets/consent.css?v=1">'
               '<script src="/assets/consent.js?v=1" defer></script>')
CONSENT_BAR = (
    '<div id="tk-consent" class="tk-consent" role="dialog" aria-modal="false" '
    'aria-labelledby="tk-consent-t" aria-describedby="tk-consent-d" tabindex="-1" hidden>'
    '<div class="tk-consent-inner">'
    '<div class="tk-consent-txt"><strong id="tk-consent-t">كوكيز التحليلات</strong>'
    '<p id="tk-consent-d">بنستخدم جوجل أناليتكس نفهم إيه اللي بيتقرا وإيه اللي بيتحوّل لشراء. '
    'مفيش تحليلات بتشتغل قبل موافقتك، ومفيش إعلانات ولا بيع بيانات. '
    '<a href="/cookies">تفاصيل الكوكيز</a></p></div>'
    '<div class="tk-consent-btns">'
    '<button type="button" class="tk-btn tk-yes" data-tk-consent="granted">موافق على التحليلات</button>'
    '<button type="button" class="tk-btn tk-no" data-tk-consent="denied">مش موافق</button>'
    '</div></div></div>')
BUSINESS = ('<span>تخفيضاتي — موقع مستقل يديره أحمد محمد (فرد)، مصر · '
            '<a href="mailto:mosaa31@gmail.com">mosaa31@gmail.com</a></span>')


def main():
    if os.path.isdir(DST):
        shutil.rmtree(DST)
    os.makedirs(DST)
    for d in ("assets", "fonts", "data"):
        if os.path.isdir(SRC + d):
            shutil.copytree(SRC + d, DST + d)
    for name in PAGES:
        html = open(SRC + name, encoding="utf-8").read()
        if 'id="tk-consent"' not in html:
            html = html.replace("</head>", CONSENT_TAG + "\n</head>", 1)
            html = html.replace("</body>", CONSENT_BAR + "\n</body>", 1)
        if "موقع مستقل يديره" not in html:
            i = html.rfind('class="footer-bottom"')
            close = html.find(">", i)
            html = html[:close + 1] + BUSINESS + html[close + 1:]
        open(DST + name, "w", encoding="utf-8").write(html)
    # absolute links like /assets/... need the server root; nothing else to do
    print("preview built:", DST, sorted(os.listdir(DST)))


if __name__ == "__main__":
    main()
