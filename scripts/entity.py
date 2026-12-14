#!/usr/bin/env python3
"""تنضيف JSON-LD على كل صفحات الموقع.

اتنين حاجات:
  1. كل بلوك JSON-LD لازم يكون فيه "@context": "https://schema.org"، وإلا جوجل
     مش بيعتبره بيانات منظمة أصلًا. الصفحات القديمة كانت بتطلع Organization
     و WebSite و BlogPosting من غير @context.
  2. كيان الموقع (Organization) بيتكتب كامل في كل صفحة: الاسم واللوجو واللغة
     والبلد واللينكات الرسمية، عشان محركات البحث تعرف مين صاحب الموقع.

بيتنفذ من scripts/update.py بعد توليد كل الصفحات، فبيغطي الصفحات المولّدة
والصفحات المكتوبة بالإيد.
"""

import json
import os
import re

SITE_BASE = 'https://takhfidaty.pages.dev'

ORG = {
    '@context': 'https://schema.org',
    '@type': 'Organization',
    '@id': SITE_BASE + '/#org',
    'name': 'تخفيضاتي',
    'alternateName': 'Takhfidaty',
    'url': SITE_BASE + '/',
    'email': 'mosaa31@gmail.com',
    'logo': {
        '@type': 'ImageObject',
        'url': SITE_BASE + '/assets/img/og/og-site.png',
        'width': 1200,
        'height': 630,
    },
    'areaServed': {'@type': 'Country', 'name': 'مصر'},
    'knowsLanguage': 'ar',
    'sameAs': ['https://t.me/takhfidaty_eg'],
    'contactPoint': {
        '@type': 'ContactPoint',
        'contactType': 'customer support',
        'email': 'mosaa31@gmail.com',
        'availableLanguage': ['ar', 'en'],
    },
}

SCRIPT_RE = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)


def _fix(match):
    body = match.group(2)
    try:
        obj = json.loads(body)
    except Exception:  # noqa: BLE001 - leave anything we cannot parse untouched
        return match.group(0)
    if not isinstance(obj, dict):
        return match.group(0)
    if obj.get('@type') == 'Organization' and str(obj.get('@id', '')).endswith('#org'):
        new = json.dumps(ORG, ensure_ascii=False)
    elif '@context' not in obj:
        new = json.dumps({'@context': 'https://schema.org', **obj}, ensure_ascii=False)
    else:
        return match.group(0)
    return match.group(1) + new + match.group(3)


def apply(site):
    """Rewrite every JSON-LD block that is missing @context or is the org entity."""
    changed = 0
    for root, _dirs, files in os.walk(site):
        for f in files:
            if not f.endswith('.html'):
                continue
            path = os.path.join(root, f)
            h = open(path, encoding='utf-8').read()
            if 'application/ld+json' not in h:
                continue
            new = SCRIPT_RE.sub(_fix, h)
            if new != h:
                open(path, 'w', encoding='utf-8').write(new)
                changed += 1
    return changed


if __name__ == '__main__':
    import sys
    print('entity: %d files updated' % apply(sys.argv[1] if len(sys.argv) > 1 else 'site'))
