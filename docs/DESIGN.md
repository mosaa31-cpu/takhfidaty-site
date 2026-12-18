---
version: alpha
name: تخفيضاتي (Takhfidaty)
description: Arabic RTL deals site for Amazon Egypt. Editorial cream ground, black chrome, one yellow action colour, navy for price and secondary actions.
colors:
  ink: "#0a0a0e"
  ink-2: "#3d3a35"
  ink-3: "#6b655c"
  paper: "#fdf5e7"
  card: "#ffffff"
  card-2: "#fbf8f3"
  line: "#e8e0d1"
  line-2: "#f1eadc"
  accent: "#ffc72c"
  accent-hover: "#ffd45c"
  accent-soft: "#fff3d1"
  navy: "#0b1220"
  navy-hover: "#1a2438"
  deal: "#e22b2b"
  deal-soft: "#fcebe9"
  on-dark: "#ffffff"
  on-dark-2: "#cbd2dc"
  on-dark-3: "#8c94a1"
---

# تخفيضاتي — DESIGN.md

## Overview

تخفيضاتي is an Arabic (RTL) editorial deals site for Amazon Egypt. It is read, not operated: the visitor scans a page of offers, opens the product page, and leaves for Amazon. The design job is trust and scanability, not persuasion.

The identity was chosen by the owner and is fixed: **black chrome, one yellow action colour, cream paper, navy for price and secondary actions.** Every future change starts from these four colours. Adding a fifth brand colour, or turning the cream ground into a dark theme, is a re-decision the owner has to make, not a design call.

Two constraints sit above taste:

1. **No prices, discount percentages or price dates anywhere on the site.** Amazon Associates terms (site decision 2026-12-09). Cards carry "السعر على أمازون" instead.
2. **Arabic is a joined script.** Positive letter-spacing breaks the joins; it is banned on Arabic text.

## Colors

- **Ink (#0a0a0e):** header, footer, hero band, headings, primary button text on yellow.
- **Paper (#fdf5e7):** the page ground. Warm cream is deliberate: it is the identity the owner picked, not a default.
- **Accent (#ffc72c):** the single action colour. One primary action per screen. Yellow on ink is 12.7:1.
- **Navy (#0b1220):** the "go to Amazon" button, the save chip, prose links. Reads as the serious, transactional colour.
- **Ink-2 (#3d3a35) / Ink-3 (#6b655c):** body secondary text and metadata. Ink-3 is the lightest text allowed on cream (5.3:1). Never lighten it.
- **Line (#e8e0d1) / Line-2 (#f1eadc):** 1px card borders and dividers.
- **Deal (#e22b2b):** reserved for discount badges and list markers. Never for buttons.
- **On-dark / On-dark-2 / On-dark-3:** white, #cbd2dc and #8c94a1 for text on ink. All three pass 4.5:1 on #0a0a0e.

Contrast rules that are not negotiable: body text ≥ 4.5:1, large text ≥ 3:1, placeholder text ≥ 4.5:1 (it is text). The old placeholder #8c857a was 3.65:1 on white and was replaced by ink-3 (5.77:1).

## Typography

One family: **Cairo** (variable 200–900, self-hosted woff2, Arabic subset). No second family, no serif, no display face. Weight carries hierarchy: 900 for h1 and prices, 800 for card titles and section heads, 700 for labels and buttons, 400 for body.

- **Body:** 18.5px / 1.8 on desktop, 16px / 1.8 at ≤720px. Arabic needs the extra line height.
- **Measure:** 62ch maximum on prose, category intros and leads. Longer lines were measured at 95–155 characters and were capped.
- **Letter-spacing:** `0` on all Arabic text. Negative tracking only on Latin/numeric strings (prices, ASINs). Never positive tracking on a label that contains Arabic.
- **Numbers:** prices, dates and counts stay in Latin digits inside `direction: ltr; unicode-bidi: isolate` spans so they don't reorder inside RTL text.

```yaml
typography:
  display:
    fontFamily: Cairo
    fontSize: 41px
    fontWeight: 900
    lineHeight: 1.3
    letterSpacing: 0
  h1:
    fontFamily: Cairo
    fontSize: 36px
    fontWeight: 900
    lineHeight: 1.3
    letterSpacing: 0
  h2:
    fontFamily: Cairo
    fontSize: 30px
    fontWeight: 800
    lineHeight: 1.35
    letterSpacing: 0
  h3:
    fontFamily: Cairo
    fontSize: 19px
    fontWeight: 800
    lineHeight: 1.5
    letterSpacing: 0
  body-lg:
    fontFamily: Cairo
    fontSize: 18.5px
    fontWeight: 400
    lineHeight: 1.8
    letterSpacing: 0
  body-md:
    fontFamily: Cairo
    fontSize: 16px
    fontWeight: 400
    lineHeight: 1.8
    letterSpacing: 0
  body-sm:
    fontFamily: Cairo
    fontSize: 15px
    fontWeight: 400
    lineHeight: 1.75
    letterSpacing: 0
  label:
    fontFamily: Cairo
    fontSize: 15px
    fontWeight: 700
    lineHeight: 1.4
    letterSpacing: 0
  meta:
    fontFamily: Cairo
    fontSize: 13.5px
    fontWeight: 600
    lineHeight: 1.6
    letterSpacing: 0
  price:
    fontFamily: Cairo
    fontSize: 21px
    fontWeight: 900
    lineHeight: 1.2
    letterSpacing: 0
```

## Layout

A single centred column, `--wrap: 1160px`, with 20px inline padding on every side of the page.

- **Deal grid:** `repeat(auto-fill, minmax(252px, 1fr))`, 18px gap. At ≤720px it drops to `minmax(158px, 1fr)` with a 12px gap, so two cards fit a 390px phone.
- **Rhythm:** sections are 32px apart vertically (28px on phones); card interiors use 12–17px padding and 5–8px internal gaps.
- **Header:** 68px tall, sticky, ink background at 98% opacity. At ≤720px the nav wraps into a 3-column grid of pills.
- **Reading column:** 62ch for prose; the article page is 760px wide with the measure capped inside it.

```yaml
spacing:
  xs: 4px
  sm: 8px
  md: 12px
  lg: 18px
  xl: 24px
  xxl: 32px
  page-inline: 20px
  section: 32px
  card-padding: 16px
  grid-gap: 18px
  wrap: 1160px
```

## Elevation & Depth

Depth is a single soft shadow, never a stack of them: `0 1px 2px rgba(10,10,14,.05), 0 10px 28px rgba(10,10,14,.07)`. Cards sit on the cream ground with a 1px line border and lift 3px on hover with the heavier variant `0 2px 4px …, 0 18px 40px rgba(10,10,14,.13)`.

Bands (the hero and the closing CTA) are full-bleed ink rectangles with 26px radius on the inner card. They carry a single low-opacity radial glow as the only decoration: `radial-gradient(circle, rgba(255,199,44,.40), transparent 65%)`.

## Shapes

Soft, generous rounding. Nothing sharp, nothing pill-shaped except chips, filters and nav pills.

```yaml
rounded:
  sm: 10px
  md: 12px
  lg: 14px
  card: 18px
  panel: 24px
  band: 26px
  pill: 9999px
```

## Motion & Micro-interaction

Motion is feedback, never decoration. Hover lift 3px and shadow in 160ms; colour and background changes in 120–150ms; button press translates 1px. Nothing loops, nothing animates on load, nothing moves without a pointer or focus.

`prefers-reduced-motion: reduce` removes transitions and animations entirely. That is the whole contract.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease
  hover-lift:
    duration: 160ms
    delay: 0ms
    timingFunction: ease
  press:
    duration: 120ms
    delay: 0ms
    timingFunction: ease
```

## Voice & Content Strategy

- **Tone:** Egyptian colloquial Arabic, first person plural, plain. "بنرصد عروض أمازون مصر أول بأول." No marketing superlatives, no exclamation marks, no MSA formality.
- **Capitalisation:** Arabic has no case; Latin product names keep their own casing.
- **Terminology:** «عرض» for a deal, «قسم» for a category, «مقال» for an article. Never «منتج مميز» or «أفضل صفقة».
- **Button labels:** the outcome, not the mechanic. «شوف السعر على أمازون», «اقرأ قبل ما تشتري», «فاجئني», «شارك». Never «اضغط هنا».
- **Price language:** the site never states a price. The card says «السعر والحالة على أمازون، وبيتغيروا في أي وقت.» — that sentence is the legal position, keep it verbatim.
- **Numbers and dates:** Arabic-Indic digits for counts on marketing surfaces (٤٩٢ عرض), Latin digits for prices and dates (15 ديسمبر 2026). Times as HH:MM.
- **Empty and error states:** say what is missing and what the visitor can do. No apologising, no jokes.

## Components

- **Buttons** — `btn-primary` (yellow on ink text, 12px radius), `btn-deal` (navy, white text, the Amazon action), `btn-ghost` (white with line border), `btn-outline` (transparent, navy fill on hover), `btn-sm` (13.5px). All ≥44px tall on phones.
- **Chips** — category tags on cards and cards' meta: `#f4eee2` ground, ink-2 text, 12.5px, pill, 28px minimum height.
- **Filters** — pills with `aria-pressed`; pressed state is ink ground with white text.
- **Deal card** — white, 18px radius, 1px line border, 190px image well (138px on phones), then chip, title (h2), one-line price note, navy CTA, and a 13.5px guide link. Four actions maximum, one of them primary.
- **Price-on-Amazon block** — cream fill, 12px radius, "السعر على أمازون" in 14.5px bold over a 13.5px explanation.
- **Search bar** — full-width white field, 44px tall, ink-3 placeholder, search icon at the inline end, «فاجئني» button at the inline start.
- **Skip link** — fixed, 44px tall in every state, slides into view on focus. Never resize on focus.
- **Focus ring** — one ring for the whole site: `outline: 3px solid #ffc72c; outline-offset: 2px; box-shadow: 0 0 0 5px rgba(10,10,14,.55)`. It has to be visible on cream and on the black header; the old #875b07 ring was invisible on the header.

```yaml
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: 11px 18px
    height: 44px
  button-primary-hover:
    backgroundColor: "{colors.accent-hover}"
  button-deal:
    backgroundColor: "{colors.navy}"
    textColor: "{colors.on-dark}"
    rounded: "{rounded.md}"
    padding: 11px 18px
    height: 44px
  button-deal-hover:
    backgroundColor: "{colors.navy-hover}"
  button-ghost:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
  chip:
    backgroundColor: "#f4eee2"
    textColor: "{colors.ink-2}"
    rounded: "{rounded.pill}"
    typography: "{typography.meta}"
    padding: 3px 10px
  deal-card:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: 16px
  search-field:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    height: 44px
  focus-ring:
    backgroundColor: "{colors.accent}"
    rounded: "{rounded.sm}"
```

## Do's and Don'ts

- Do keep the four-colour identity. Do not introduce a fifth brand colour or a dark mode without the owner's word.
- Do use yellow for exactly one action per screen. Do not put two yellow buttons side by side.
- Do set `letter-spacing: 0` on Arabic. Do not track Arabic labels, kickers or footers.
- Do keep every interactive target at least 24×24 (WCAG AA) and 44px tall for card actions on phones.
- Do keep prose at 62ch. Do not let body text run the full 1160px column.
- Do show prices only through Amazon. Do not print a price, a discount percentage or a price date on the site.
- Do keep one focus ring, visible on both cream and black. Do not rely on the browser default.
- Do put product-card titles at `h2` under a page `h1`. Do not skip heading levels.
- Do write Egyptian colloquial Arabic. Do not switch to MSA in the same page.
- Do keep the cream ground. The "cream palette" warning from automated design linters is an accepted, documented deviation: the owner chose it and it is the identity.
