#!/usr/bin/env python3
"""Put the Amazon Associates tag (or no tag) everywhere from one place.

The tag lives in exactly one file, data/affiliate.json. This script reads it and
writes it into everything that has to carry it, then verifies the result:

  scripts/gen_pages.py      TAG      -> generated /p/ pages
  scripts/prerender.py      TAG      -> cards injected into the static pages
  functions/p/[asin].js     AFF_TAG  -> the dynamic product page
  site/assets/deals.js      var TAG  -> the client-side card renderer
  site/assets/site.js       var TAG  -> the click beacon / link fixer
  site/_redirects           ?tag=    -> the /go/<slug> 302 rules
  the disclosure wording    banner, footer, article note, /disclosure, /about, /privacy

Empty tag = no affiliate links and neutral disclosure wording; any other value =
tagged links plus the Associates disclosure naming that tag.

Usage: python scripts/affiliate_apply.py [site]
"""
import json
import os
import re
import sys

SITE = sys.argv[1] if len(sys.argv) > 1 else 'site'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONF = os.path.join(ROOT, 'data', 'affiliate.json')

TAG = (json.load(open(CONF, encoding='utf-8')).get('tag') or '').strip()

changed = []


def save(path, text, old):
    if text != old:
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(text)
        changed.append(path)


def patch(path, pairs):
    if not os.path.isfile(path):
        return
    with open(path, encoding='utf-8') as fh:
        text = fh.read()
    old = text
    for pattern, repl in pairs:
        text = pattern.sub(repl, text) if hasattr(pattern, 'sub') else text.replace(pattern, repl)
    save(path, text, old)


# --- the tag in code --------------------------------------------------------
patch(os.path.join(ROOT, 'scripts', 'gen_pages.py'),
      [(re.compile(r"^TAG = [^\n#]*", re.M), "TAG = %r" % TAG)])
patch(os.path.join(ROOT, 'scripts', 'prerender.py'),
      [(re.compile(r"^TAG = [^\n#]*", re.M), "TAG = %r" % TAG)])
patch(os.path.join(ROOT, 'functions', 'p', '[asin].js'),
      [(re.compile(r'const AFF_TAG = "[^"]*";'), 'const AFF_TAG = "%s";' % TAG)])
patch(os.path.join(SITE, 'assets', 'deals.js'),
      [(re.compile(r"var TAG = '[^']*';"), "var TAG = '%s';" % TAG)])
patch(os.path.join(SITE, 'assets', 'site.js'),
      [(re.compile(r"var TAG = '[^']*';"), "var TAG = '%s';" % TAG)])

# --- /go/ redirects ---------------------------------------------------------
redirects = os.path.join(SITE, '_redirects')
if os.path.isfile(redirects):
    with open(redirects, encoding='utf-8') as fh:
        text = fh.read()
    old = text
    lines = []
    for line in text.split('\n'):
        if line.startswith('/go/'):
            parts = line.split()
            if len(parts) >= 2:
                # 2027-01-02 (main/Ahmed): /go/<slug> لازم يعدّي على وركر العدّ
                # (takhfidaty-go) وإلا النقرة مش بتتسجل خالص — القاعدة الثابتة كانت
                # بتروح أمازون على طول والعدّاد وقف من 1/1 19:04. الوركر بيحوّل لأمازون
                # بنفس التاج ويسجّل النقرة. الـtag بيتحط جوّه الوركر (AFFILIATE_TAG).
                if 'amazon.eg/dp/' in parts[1]:
                    parts[1] = 'https://takhfidaty-go.mosaa31.workers.dev' + parts[0]
                else:
                    dest = re.sub(r'[?&]tag=[^&]*', '', parts[1])
                    if TAG:
                        dest += ('&' if '?' in dest else '?') + 'tag=' + TAG
                    parts[1] = dest
                line = '  '.join(parts)
        lines.append(line)
    save(redirects, '\n'.join(lines), old)

# --- the disclosure wording -------------------------------------------------
AFF = bool(TAG)

BANNER_RE = re.compile(r'<span class="aff-ar">[^<]*</span>')
BANNER_AFF = '<span class="aff-ar">بناخد عمولة على مشتريات أمازون المؤهلة من غير ما يتغير السعر</span>'
BANNER_OFF = '<span class="aff-ar">لينكات الشراء بتودي على متجر أمازون</span>'

FOOTER_RE = re.compile(r'<span>(?:(?!</span>).)*(?:بيشارك في برنامج أمازون|لينكات أمازون في الموقع)(?:(?!</span>).)*</span>')
COPYRIGHT = ('<span>© 2026 تخفيضاتي. مفيش أسعار محفوظة على الموقع. السعر المعتمد هو اللي '
             'في صفحة المنتج على أمازون.</span>')
FOOTER_AFF = ('<span>الموقع بيشارك في برنامج أمازون أسوشيتس (Amazon Associates) بهوية '
              '%s. بناخد عمولة على المشتريات المؤهلة من غير ما يتغير السعر اللي بتدفعه.</span>' % TAG)
FOOTER_OFF = ('<span>لينكات أمازون في الموقع بتوصل لصفحة المنتج على أمازون مصر، والسعر '
              'المعتمد هو اللي في صفحة المنتج. مفيش عمولة بتتاخد على اللينكات دلوقتي.</span>')

NOTE_RE = re.compile(r'<p class="disclosure-note">.*?</p>', re.S)
NOTE_AFF = ('<p class="disclosure-note">المقال ده مش إعلان. اللينكات اللي بتودي على أمازون '
            'في الصفحة دي لينكات تابعة موسومة بتاج %s، وبناخد عمولة من أمازون على المشتريات '
            'المؤهلة من غير ما يتغير السعر اللي بتدفعه. '
            '<a href="/disclosure">تفاصيل الإفصاح</a>.</p>' % TAG)
NOTE_OFF = ('<p class="disclosure-note">المقال ده مش إعلان. اللينكات اللي بتودي على أمازون '
            'في الصفحة دي بتوصل لصفحة المنتج على أمازون مصر، ومفيش عليها تاج أفلييت، ومفيش '
            'عمولة بتتاخد منها دلوقتي. <a href="/disclosure">تفاصيل الإفصاح</a>.</p>')

BANNER, FOOTER, NOTE = ((BANNER_AFF, FOOTER_AFF, NOTE_AFF) if AFF
                        else (BANNER_OFF, FOOTER_OFF, NOTE_OFF))

html_files = []
for root, _dirs, files in os.walk(SITE):
    for name in files:
        if name.endswith('.html'):
            html_files.append(os.path.join(root, name))
for path in sorted(html_files):
    patch(path, [(BANNER_RE, BANNER), (FOOTER_RE, FOOTER), (NOTE_RE, NOTE)])
    # a footer that lost its copyright line (an earlier pass overwrote it) gets it back
    with open(path, encoding='utf-8') as fh:
        text = fh.read()
    if 'footer-bottom' in text and '© 2026' not in text:
        old = text
        text = text.replace('<div class="footer-bottom">',
                            '<div class="footer-bottom">\n      ' + COPYRIGHT, 1)
        save(path, text, old)
    # collapse an identical footer span that an earlier pass left twice
    with open(path, encoding='utf-8') as fh:
        text = fh.read()
    dup = re.compile(r'(<span>(?:(?!</span>).)*بيشارك في برنامج أمازون(?:(?!</span>).)*</span>)'
                     r'\s*\1')
    if dup.search(text):
        save(path, dup.sub(r'\1', text), text)

# --- every direct amazon.eg link in the HTML -------------------------------
AMZ_HREF = re.compile(r'href="(https://www\.amazon\.eg/dp/[A-Z0-9]{10})([^"]*)"')


def fix_amazon_href(match):
    url, rest = match.group(1), match.group(2)
    if TAG:
        if 'tag=' in rest:
            return match.group(0)
        sep = '&' if rest.startswith('?') else '?'
        return 'href="%s%s%stag=%s"' % (url, rest, sep, TAG)
    return 'href="%s%s"' % (url, re.sub(r'[?&]tag=[^&"]*', '', rest))


for path in sorted(html_files):
    with open(path, encoding='utf-8') as fh:
        text = fh.read()
    old = text
    text = AMZ_HREF.sub(fix_amazon_href, text)
    save(path, text, old)

# /disclosure
P1_AFF = ('<p>تخفيضاتي موقع مستقل، وبيشارك في برنامج أمازون أسوشيتس (Amazon Associates) '
          'لمصر بهوية <bdi dir="ltr">%s</bdi>. اللينكات اللي بتودي على أمازون في الموقع '
          'لينكات تابعة موسومة بالهوية دي، وبناخد عمولة من أمازون على المشتريات المؤهلة '
          'اللي بتيجي من خلالها، والسعر اللي بتدفعه مش بيتغير بسببها.</p>' % TAG)
P1_OFF = ('<p>تخفيضاتي موقع مستقل للعروض والمقالات. اللينكات اللي بتودي على أمازون في '
          'الموقع بتوصل لصفحة المنتج على أمازون مصر، ومفيش عليها تاج أفلييت، ومفيش عمولة '
          'بتتاخد منها دلوقتي.</p>')
ASSOC_AFF = ('<p class="assoc-line"><strong lang="en" dir="ltr">As an Amazon Associate I '
             'earn from qualifying purchases.</strong><br>يعني إحنا أعضاء في برنامج أمازون '
             'أسوشيتس، وبنكسب عمولة من المشتريات المؤهلة، والسعر اللي بتدفعه مش بيتغير بسبب '
             'اللينك.</p>')
ASSOC_OFF = ('<p class="assoc-line">لو انضم الموقع لبرنامج أمازون أسوشيتس في المستقبل، '
             'هنحدّث الصفحة دي وهنوضح إن اللينكات بقت تابعة وموسومة، وإننا بناخد عمولة على '
             'المشتريات المؤهلة. السعر اللي بتدفعه مش بيتأثر بأي حال.</p>')
DISC_P_RE = re.compile(r'<p\b(?![^>]*assoc-line)[^>]*>(?:(?!</p>).)*'
                       r'(?:أسوشيتس|موقع مستقل)(?:(?!</p>).)*</p>', re.S)
ASSOC_RE = re.compile(r'<p class="assoc-line">.*?</p>', re.S)

disc = os.path.join(SITE, 'disclosure.html')
if os.path.isfile(disc):
    with open(disc, encoding='utf-8') as fh:
        text = fh.read()
    old = text
    text = DISC_P_RE.sub(P1_AFF if AFF else P1_OFF, text)
    text = ASSOC_RE.sub(ASSOC_AFF if AFF else ASSOC_OFF, text)
    text = text.replace('مفيش عمولة بتتاخد على اللينكات دلوقتي، ولو بقى فيه عمولة مستقبلاً '
                        'مش هتأثر على اختيارنا:', 'العمولة مش بتأثر على اختيارنا:')
    text = text.replace('لينك المنتج بيوديك', 'اللينك التابع بيوديك')
    save(disc, text, old)

ABOUT_RE = re.compile(r'<p>[^<]*الموقع (?:بيكسب من عمولة|مش بيكسب من أي عمولة)[^<]*</p>')
ABOUT_AFF = ('<p>الموقع بيكسب من عمولة أمازون على المشتريات المؤهلة اللي بتيجي من اللينكات '
             'التابعة في الموقع (تاج %s). العمولة دي مش بتغيّر السعر اللي بتدفعه، ومش بتأثر '
             'على اختيارنا للعروض. <a href="/disclosure">الإفصاح الكامل هنا</a>.</p>' % TAG)
ABOUT_OFF = ('<p>الموقع مش بيكسب من أي عمولة على اللينكات دلوقتي: لينكات أمازون هنا بتوصل '
             'لصفحة المنتج من غير تاج أفلييت، ومفيش عمولة بتتاخد منها. لو انضمينا لبرنامج '
             'أمازون أسوشيتس مستقبلاً، هنوضح ده في الإفصاح.</p>')
patch(os.path.join(SITE, 'about.html'), [(ABOUT_RE, ABOUT_AFF if AFF else ABOUT_OFF)])

PRIV_RE = re.compile(r'<p>[^<]*اللينكات اللي بتودي على أمازون في الموقع[^<]*</p>')
PRIV_AFF = ('<p>اللينكات اللي بتودي على أمازون في الموقع لينكات تابعة موسومة بتاج %s، يعني '
            'أمازون بتعرف إنك جيت من الموقع، وبناخد عمولة لو اشتريت. ده مش بيغيّر السعر اللي '
            'بتدفعه. مفيش بيانات شخصية بتتنقل مننا للمتجر، لأننا أصلاً مش بنجمعها.</p>' % TAG)
PRIV_OFF = ('<p>اللينكات اللي بتودي على أمازون في الموقع بتوصل لصفحة المنتج من غير تاج '
            'أفلييت، ومفيش عمولة بتتاخد منها دلوقتي. لو بقى فيه حساب أفلييت مستقبلاً، هنوضحه '
            'في صفحة الإفصاح. مفيش بيانات شخصية بتتنقل مننا للمتجر، لأننا أصلاً مش بنجمعها.</p>')
patch(os.path.join(SITE, 'privacy.html'), [(PRIV_RE, PRIV_AFF if AFF else PRIV_OFF)])

# --- verify -----------------------------------------------------------------
problems = []
if TAG:
    tag_re = re.compile(r'https://www\.amazon\.eg/dp/[A-Z0-9]{10}(?!\?tag=' + re.escape(TAG) + ')')
    for path in html_files:
        with open(path, encoding='utf-8') as fh:
            text = fh.read()
        for m in tag_re.finditer(text):
            problems.append('%s: %s without the tag' % (path, m.group(0)))
    if os.path.isfile(redirects):
        with open(redirects, encoding='utf-8') as fh:
            for line in fh:
                if line.startswith('/go/') and 'amazon.eg/dp/' in line and 'tag=' not in line:
                    problems.append('_redirects: %s without the tag' % line.split()[0])
for path in html_files + [redirects]:
    if os.path.isfile(path):
        with open(path, encoding='utf-8') as fh:
            if 'takhfidaty-21' in fh.read() and 'takhfidaty00-21' not in TAG:
                problems.append('%s: stale tag takhfidaty-21' % path)

print('affiliate-apply: tag=%r, %d files changed' % (TAG, len(changed)))
if problems:
    print('affiliate-apply: PROBLEMS:')
    for item in problems[:15]:
        print('  ' + item)
    sys.exit(1)
print('affiliate-apply: every amazon.eg link and /go/ rule carries the configured tag')
