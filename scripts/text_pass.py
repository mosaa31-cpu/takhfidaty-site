#!/usr/bin/env python3
"""Text pass on the visitor-facing Arabic: finish the truncated meta descriptions,
fix the airfryer typo, and make the generators stop cutting a description mid-sentence.

Run from the repo root: python3 scripts/text_pass.py
Idempotent: a pair already applied is skipped, a pair whose "old" text is missing fails loudly.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def edit(path, pairs, required=True):
    p = ROOT / path
    if not p.exists():
        print("missing", path)
        return
    s = p.read_text(encoding='utf-8')
    before = s
    for old, new in pairs:
        if old in s:
            s = s.replace(old, new)
        elif new in s:
            continue
        elif required:
            raise SystemExit(f"NOT FOUND in {path}: {old[:70]!r}")
    if s != before:
        p.write_text(s, encoding='utf-8')
        print("edited", path)
    else:
        print("unchanged", path)


FASHION_TAIL = "وقارنه بمقاسك في قطعة عندك بتقيس."
FASHION_FULL = "وقارنه بمقاسك في قطعة عندك بتقيس كويس، لأن نفس المقاس ممكن يفرق بين ماركة والتانية."

# 1) meta descriptions that stopped mid-sentence
edit("site/archive.html", [(
    "أرشيف تخفيضاتي: كل عرض اتنشر على الموقع محفوظ بأسبوعه، وبروابط لصفحات المنتجات اللي لسه موجودة كل العروض مرصودة من صفحات أمازون، والسعر المعتمد هو اللي في.",
    "أرشيف تخفيضاتي: كل عرض اتنشر على الموقع محفوظ بأسبوعه، وبروابط لصفحات المنتجات اللي لسه موجودة. كل العروض مرصودة من صفحات أمازون، والسعر المعتمد هو اللي في صفحة المنتج.",
)])

edit("site/c/arts.html", [(
    "شوف الملحقات اللي جاية معاها، وإن كانت.",
    "شوف الملحقات اللي جاية معاها، وإن كانت مناسبة للخامة اللي بتشتغل عليها.",
)])

edit("site/c/beauty.html", [(
    "لكل واحدة طريقة اختيار مختلفة، فابدأ من.",
    "لكل واحدة طريقة اختيار مختلفة، فابدأ من مواصفات المنتج نفسه: الموديل والاستخدام والحجم.",
)])

edit("site/c/fashion.html", [
    (FASHION_TAIL, FASHION_FULL),
    ("بتقيس كويس، لأن.", "بتقيس كويس، لأن نفس المقاس ممكن يفرق بين ماركة والتانية."),
])

for n in range(2, 10):
    edit(f"site/c/fashion-page-{n}.html", [(FASHION_TAIL, FASHION_FULL)], required=False)

edit("site/c/grocery.html", [(
    "العبوة الكبيرة أرخص في.",
    "العبوة الكبيرة أرخص في الكيلو بس ممكن تبوظ لو الاستهلاك بطيء.",
)])

edit("site/c/home.html", [(
    "قبل ما تختار، شوف.",
    "قبل ما تختار، شوف المساحة اللي عندك بالظبط، ومحتاج الحاجة تشتغل بكهربا عادية ولا خط مباشر.",
)])

edit("site/c/pets.html", [(
    "وشوف سهولة التنضيف لو الحاجة.",
    "وشوف سهولة التنضيف لو الحاجة بتتستخدم يوميًا.",
)])

edit("site/c/sports.html", [(
    "شوف الوزن اللي.",
    "شوف الوزن اللي الحاجة بتتحمله والمقاس المناسب لطولك أو وزنك.",
)])

# 2) the airfryer typo, in the generated page and in its source table
edit("site/articles/airfryer-guide.html", [("ترياجعه", "تراجعه")])
edit("scripts/articles.py", [("ترياجعه", "تراجعه")])

# 3) generators: never end a description on a dangling word
GP = ROOT / "scripts/gen_pages.py"
if "DANGLING = " not in GP.read_text(encoding='utf-8'):
    edit("scripts/gen_pages.py", [(
        "TAIL_WORDS = {'من', 'في', 'على', 'مع', 'و', 'أو', 'إلى', 'عن', 'لل', 'ال', 'بـ', 'كـ', 'ذات'}",
        "TAIL_WORDS = {'من', 'في', 'على', 'مع', 'و', 'أو', 'إلى', 'عن', 'لل', 'ال', 'بـ', 'كـ', 'ذات'}\n"
        "# words that leave a sentence hanging when the cut lands on them\n"
        "DANGLING = {'لأن', 'وإن', 'إن', 'لو', 'اللي', 'شوف', 'قارن', 'اتأكد', 'افتح', 'راجع', 'ومحتاج', 'ولا'}",
    )])

edit("scripts/gen_pages.py", [
    (
        "        room = limit - len(out) - 1\n"
        "        if room >= 40:\n"
        "            cut = part[:room].rsplit(' ', 1)[0].rstrip(' ،,.')\n"
        "            if cut:\n"
        "                out = (out + ' ' + cut).rstrip(' ،,.')\n"
        "        break",
        "        room = limit - len(out) - 1\n"
        "        if room >= 40:\n"
        "            chunk = part[:room]\n"
        "            ends = list(re.finditer(r'[.؟!]\\s', chunk))\n"
        "            if ends:\n"
        "                cut = chunk[:ends[-1].end()].strip()\n"
        "            else:\n"
        "                cut = chunk.rsplit(' ', 1)[0].rstrip(' ،,.')\n"
        "                words = cut.split()\n"
        "                while len(words) > 2 and words[-1] in (TAIL_WORDS | DANGLING):\n"
        "                    words.pop()\n"
        "                cut = ' '.join(words).rstrip(' ،,.') + '…'\n"
        "            if cut:\n"
        "                out = (out + ' ' + cut).rstrip(' ،,.')\n"
        "        break",
    ),
    (
        "    out = out.strip()\n"
        "    if out and out[-1] not in '.!؟':\n"
        "        out += '.'",
        "    out = out.strip()\n"
        "    if out and out[-1] not in '.!؟…':\n"
        "        out += '.'",
    ),
])

edit("scripts/archive.py", [
    (
        "    if len(text) < floor:\n"
        "        text = text + META_TAIL\n"
        "        if len(text) > limit:\n"
        "            text = text[:limit].rsplit(' ', 1)[0].rstrip(' ،,.') + '.'\n"
        "    return text",
        "    if len(text) < floor:\n"
        "        text = text + META_TAIL\n"
        "        if len(text) > limit:\n"
        "            chunk = text[:limit]\n"
        "            ends = list(re.finditer(r'[.؟!]\\s', chunk))\n"
        "            if ends:\n"
        "                text = chunk[:ends[-1].end()].strip()\n"
        "            else:\n"
        "                cut = chunk.rsplit(' ', 1)[0].rstrip(' ،,.')\n"
        "                words = cut.split()\n"
        "                while len(words) > 2 and words[-1] in ('من', 'في', 'على', 'مع', 'و', 'أو', 'إلى', 'عن', 'اللي', 'لأن', 'وإن'):\n"
        "                    words.pop()\n"
        "                text = ' '.join(words).rstrip(' ،,.') + '…'\n"
        "    return text",
    ),
])

print("text pass done")
sys.exit(0)

# run marker 1
