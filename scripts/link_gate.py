#!/usr/bin/env python3
"""بوابة اللينكات: تمنع أي نشر فيه لينك أمازون غير مباشر أو دومين غريب.

الفكرة: الوسيط بيننا وبين أمازون = Redirecting Link ومخالف لسياسة الأفلييت
(بند 2(e))، والشراء اللي بيعدي عليه بيبقى غير مؤهل. البوابة بتفشل الرفعة لو
أي HTML في مجلد النشر لسه فيه /go/ أو لينك أمازون على دومين غير amazon.eg.

الاستخدام: python scripts/link_gate.py site [--fix]
"""
import json
import os
import re
import sys

TAG_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        'data', 'affiliate.json')
GO_RE = re.compile(r'href="(?:https?://[^"]*?)?/go/([^"?#]+)')
AMZ_RE = re.compile(r'href="https?://([^/"]+)/(?:dp|gp/product)/([A-Za-z0-9]{10})[^"]*"')
ASIN_RE = re.compile(r'^[A-Z0-9]{10}$')


def tag():
    try:
        return json.load(open(TAG_FILE, encoding='utf-8'))['tag']
    except (OSError, ValueError, KeyError):
        return None


def main_root(root='site', fix=False):
    aff = tag()
    if not aff:
        print('link_gate: no affiliate tag in data/affiliate.json')
        return 2
    files = 0
    go_left = 0
    amz_bad = 0
    unresolved = []
    for dirpath, _dirs, names in os.walk(root):
        for n in names:
            if not n.endswith('.html'):
                continue
            p = os.path.join(dirpath, n)
            s = open(p, encoding='utf-8').read()
            orig = s
            for m in GO_RE.finditer(s):
                slug = m.group(1)
                if ASIN_RE.match(slug.upper()):
                    s = s.replace(m.group(0), 'href="https://www.amazon.eg/dp/%s?tag=%s"' % (slug.upper(), aff))
                else:
                    unresolved.append((p, slug))
            for m in AMZ_RE.finditer(s):
                host = m.group(1).lower()
                if host not in ('www.amazon.eg', 'amazon.eg'):
                    s = s.replace(m.group(0), 'href="https://www.amazon.eg/dp/%s?tag=%s"' % (m.group(2), aff))
                    amz_bad += 1
            # العد على الأصل: لو --fix اشتغل، الملف بقى نضيف ومش معنى ده إنه كان نضيف
            go_left += len(GO_RE.findall(orig))
            if s != orig and fix:
                open(p, 'w', encoding='utf-8').write(s)
            files += 1
    print('link_gate: %d html files | /go/ links left: %d | amazon on a foreign domain: %d | slugs with no asin: %d'
          % (files, go_left, amz_bad, len(unresolved)))
    for p, slug in unresolved[:10]:
        print('  unresolved: %s -> /go/%s' % (p, slug))
    if go_left or amz_bad or unresolved:
        print('link_gate: FAIL')
        return 1
    print('link_gate: OK')
    return 0


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else 'site'
    return main_root(root, fix='--fix' in sys.argv)


if __name__ == '__main__':
    sys.exit(main())
