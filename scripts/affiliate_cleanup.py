#!/usr/bin/env python3
"""Remove the Amazon Associates claim and the affiliate tag from the site.

The site still says, on every page, that it takes part in Amazon Associates and
that its Amazon links carry the tag takhfidaty-21, while there is no working
Amazon.eg account behind that tag. This script makes the site say only what is
true today: the Amazon links go to the product page, carry no tag, and no
commission is taken.

What it changes:
  * site/assets/deals.js  - the client-side card renderer stops adding ?tag=
  * every site/**/*.html  - the disclosure banner drops the membership claim and
                            the "As an Amazon Associate" line; the footer and the
                            article disclosure note become neutral; any
                            ?tag=takhfidaty-21 left in a URL is removed
  * site/disclosure.html  - the programme claim is replaced by a plain statement
                            plus a conditional note about the future
  * the /go/<slug> buttons in 7 articles - they 404 today; they become direct
                            Amazon product links (no tag)

It is idempotent: a second run changes nothing, and it exits non-zero if any old
claim survives, so a workflow never deploys a half-cleaned site.

Usage: python scripts/affiliate_cleanup.py [site]
"""
import os
import re
import sys

SITE = sys.argv[1] if len(sys.argv) > 1 else 'site'

TAG = 'takhfidaty-21'

# --- the strings we are retiring -------------------------------------------
OLD_EN = 'As an Amazon Associate I earn from qualifying purchases.'
OLD_BANNER_AR = 'بنشارك في برنامج أمازون أسوشيتس'
NEW_BANNER_AR = 'لينكات الشراء بتودي على متجر أمازون'
OLD_ARIA = 'aria-label="إفصاح اللينكات التابعة"'
NEW_ARIA = 'aria-label="ملاحظة عن لينكات الشراء"'

OLD_FOOTER = ('الموقع بيشارك في برنامج أمازون أسوشيتس (Amazon Associates)، واللينكات '
              'لأمازون في الموقع لينكات تابعة موسومة بتاج ' + TAG + '. بناخد عمولة على '
              'المشتريات المؤهلة، والسعر اللي بتدفعه مش بيتغير.')
NEW_FOOTER = ('لينكات أمازون في الموقع بتوصل لصفحة المنتج على أمازون مصر، والسعر '
              'المعتمد هو اللي في صفحة المنتج. مفيش عمولة بتتاخد على اللينكات دلوقتي.')

NOTE_RE = re.compile(r'<p class="disclosure-note">.*?</p>', re.S)
NEW_NOTE = ('<p class="disclosure-note">المقال ده مش إعلان. اللينكات اللي بتودي على '
            'أمازون في الصفحة دي بتوصل لصفحة المنتج على أمازون مصر، ومفيش عليها تاج '
            'أفلييت، ومفيش عمولة بتتاخد منها دلوقتي. '
            '<a href="/disclosure">تفاصيل الإفصاح</a>.</p>')

OLD_P1 = ('تخفيضاتي موقع مستقل، وبيشارك في برنامج أمازون أسوشيتس (Amazon Associates) '
          'لمصر. اللينكات اللي بتودي على أمازون في الموقع لينكات تابعة موسومة بتاج '
          '<bdi dir="ltr">' + TAG + '</bdi>، وبناخد عمولة من أمازون على المشتريات '
          'المؤهلة اللي بتيجي من خلالها.')
NEW_P1 = ('تخفيضاتي موقع مستقل للعروض والمقالات. اللينكات اللي بتودي على أمازون في '
          'الموقع بتوصل لصفحة المنتج على أمازون مصر، ومفيش عليها تاج أفلييت، ومفيش '
          'عمولة بتتاخد منها دلوقتي.')

NEW_P2 = ('لو انضم الموقع لبرنامج أمازون أسوشيتس في المستقبل، هنحدّث الصفحة دي '
          'وهنوضح إن اللينكات بقت تابعة وموسومة، وإننا بناخد عمولة على المشتريات '
          'المؤهلة. السعر اللي بتدفعه مش بيتأثر بأي حال.')

OLD_ITEM = 'العمولة مش بتأثر على اختيارنا:'
NEW_ITEM = ('مفيش عمولة بتتاخد على اللينكات دلوقتي، ولو بقى فيه عمولة مستقبلاً مش هتأثر '
            'على اختيارنا:')

OLD_LINK_LINE = 'اللينك التابع بيوديك'
NEW_LINK_LINE = 'لينك المنتج بيوديك'

# --- /go/<slug> buttons that 404 today -> the real product page -------------
GO_TO_ASIN = {
    'airfryer': 'B0C8NV1365',
    'cookware': 'B09DL769W9',
    'bosch': 'B0BBD5F8QX',
    'earbuds': 'B08N5WP9NP',
    'braun': 'B08V11HCW8',
    'powerbank': 'B0F93H2B53',
    'anker45': 'B0DSZKKJTK',
    'heater': 'B0DWT49H2Z',
}

# --- code patch -------------------------------------------------------------
OLD_TAG_LINE = "var TAG = 'takhfidaty-21';"
NEW_TAG_LINE = "var TAG = '';  // no valid Amazon.eg tag yet"
OLD_HREF_LINE = "a.href = AMZ + d.asin + '?tag=' + TAG;"
NEW_HREF_LINE = "a.href = AMZ + d.asin + (TAG ? '?tag=' + TAG : '');"

changed_files = 0
changed_spots = 0


def save(path, text):
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)


def patch_text(path, pairs):
    """Apply (old, new) replacements to path. Returns number of replacements."""
    global changed_files, changed_spots
    with open(path, encoding='utf-8') as fh:
        text = fh.read()
    hits = 0
    for old, new in pairs:
        if old and old in text:
            hits += text.count(old)
            text = text.replace(old, new)
    if hits:
        save(path, text)
        changed_files += 1
        changed_spots += hits
    return hits


def main():
    global changed_files, changed_spots

    js = os.path.join(SITE, 'assets', 'deals.js')
    if os.path.isfile(js):
        patch_text(js, [(OLD_TAG_LINE, NEW_TAG_LINE), (OLD_HREF_LINE, NEW_HREF_LINE)])

    # The disclosure page first, so the generic pass also cleans its banner.
    disc = os.path.join(SITE, 'disclosure.html')
    if os.path.isfile(disc):
        with open(disc, encoding='utf-8') as fh:
            page = fh.read()
        page = re.sub(r'<p class="assoc-line">.*?</p>',
                      '<p class="assoc-line">%s</p>' % NEW_P2, page, flags=re.S)
        save(disc, page)
        patch_text(disc, [(OLD_P1, NEW_P1), (OLD_ITEM, NEW_ITEM),
                          (OLD_LINK_LINE, NEW_LINK_LINE)])

    html_files = []
    for root, _dirs, files in os.walk(SITE):
        for name in files:
            if name.endswith('.html'):
                html_files.append(os.path.join(root, name))

    go_pattern = re.compile(r'href="/go/([A-Za-z0-9_-]+)"')
    for path in sorted(html_files):
        with open(path, encoding='utf-8') as fh:
            text = fh.read()
        orig = text
        pairs = [
            ('<span class="aff-en" lang="en" dir="ltr">%s</span>' % OLD_EN, ''),
            (OLD_ARIA, NEW_ARIA),
            ('<span class="aff-ar">%s</span>' % OLD_BANNER_AR,
             '<span class="aff-ar">%s</span>' % NEW_BANNER_AR),
            (OLD_FOOTER, NEW_FOOTER),
        ]
        for slug, asin in GO_TO_ASIN.items():
            pairs.append(('href="/go/%s"' % slug,
                          'href="https://www.amazon.eg/dp/%s"' % asin))
        for old, new in pairs:
            text = text.replace(old, new)
        text = NOTE_RE.sub(NEW_NOTE, text)
        text = text.replace('?tag=' + TAG, '').replace('&tag=' + TAG, '')
        if text != orig:
            save(path, text)
            changed_files += 1
            changed_spots += 1

    # --- verify nothing of the old claim or a dead /go/ link survives -------
    leftovers = []
    for path in sorted(html_files + [js]):
        if not os.path.isfile(path):
            continue
        with open(path, encoding='utf-8') as fh:
            text = fh.read()
        for needle in (TAG, OLD_EN, OLD_BANNER_AR, 'Amazon Associates'):
            if needle in text:
                leftovers.append('%s: %s' % (path, needle))
        for m in go_pattern.finditer(text):
            leftovers.append('%s: /go/%s still linked' % (path, m.group(1)))
    print('affiliate-cleanup: %d files changed, %d replacement passes'
          % (changed_files, changed_spots))
    if leftovers:
        print('affiliate-cleanup: STILL PRESENT:')
        for item in leftovers[:20]:
            print('  ' + item)
        return 1
    print('affiliate-cleanup: no affiliate tag, no Associates claim, no /go/ link left')
    return 0


if __name__ == '__main__':
    sys.exit(main())
