---
version: alpha
name: NaalMani
description: Print-quality Tamil daily and monthly calendar sheets on warm paper, with vermilion, temple green, deep indigo, and marigold.
---

# NaalMani

## Overview

NaalMani prints traditional Tamil calendar sheets on warm paper. The daily tear-off sheet is dense, ruled, and calm, with oversized date numerals, optional original holiday and observance marks in the date head, and a clear path from the quote down through the panchangam into the time boxes and the rasi sidebar. The monthly wall sheet is a second print object: a landscape Sun–Sat grid with a bilingual header, compact observance mini-icons, and a footer digest — not an interactive calendar app. Empty scraped fields stay as quiet ruled cells so a partial day still looks composed.

## Colors

The print sheet ground is warm paper. The public web canvas is pure white so the cream-framed day image reads as a tear-off sheet on a clean page. Indigo carries text, rules, and the sidebar title. Vermilion, temple green, and magenta mark the date parts. Marigold replaces neon yellow for the English month, the auspicious-time boxes, and Chandirashtamam. Small text on marigold uses the deeper vermilion and the deeper green so the pairs stay above WCAG AA.

- **Primary (#1B2A6B):** Deep indigo for body text, rules, the weekday, the rasi sidebar title, and the web sheet frame border.
- **On primary (#FFFFFF):** Title text on the indigo sidebar bar.
- **Vermilion (#C4352A):** The day numeral and chart marks.
- **Vermilion deep (#8E1E16):** Labels and the English month on marigold.
- **Temple green (#085C34):** The month numeral, the Tamil year, Nalla Neram, and the Hijri day.
- **Marigold (#F6C85A):** Accent fills. Not fluorescent yellow.
- **Magenta (#A01462):** The Tamil day number and the Hijri month.
- **Paper (#FBF4E6):** The print sheet ground and the web sheet frame fill.
- **Page (#FFFFFF):** The outer web page canvas behind the nav and framed sheet.
- **Surface (#FFFDF8):** Cells inside the ruled frame.
- **Hairline (#D9D3E6):** The light rule between rasi rows.
- **Hyphen (#1A1A1A):** The marks between the Gregorian numerals.
- **Muted ink (#4A5678):** Subtle secondary cell lines (tithi / nakshatra).

```yaml
colors:
  primary: "#1B2A6B"
  on-primary: "#FFFFFF"
  vermilion: "#C4352A"
  vermilion-deep: "#8E1E16"
  temple-green: "#085C34"
  marigold: "#F6C85A"
  magenta: "#A01462"
  paper: "#FBF4E6"
  page: "#FFFFFF"
  surface: "#FFFDF8"
  hairline: "#D9D3E6"
  hyphen: "#1A1A1A"
  muted-ink: "#4A5678"
```

## Typography

Tamil is set in Noto Sans Tamil so vowel signs and ligatures shape. The Gregorian numerals and the Tamil and Hijri day numbers use Noto Sans Display. Times use tabular figures. The date line is large, then a clear gap, then the quote. Body text stays bold and compact, with line height that does not collide inside the cells.

```yaml
typography:
  date:
    fontFamily: Noto Sans Display
    fontSize: 286px
    fontWeight: 700
    lineHeight: 0.78
    letterSpacing: -0.03em
  quote:
    fontFamily: Noto Sans Tamil
    fontSize: 28px
    fontWeight: 700
    lineHeight: 1.35
  body:
    fontFamily: Noto Sans Tamil
    fontSize: 20px
    fontWeight: 700
    lineHeight: 1.35
  label:
    fontFamily: Noto Sans Tamil
    fontSize: 22px
    fontWeight: 700
    lineHeight: 1.2
  time:
    fontFamily: Noto Sans Tamil
    fontSize: 20px
    fontWeight: 700
    lineHeight: 1.25
    fontFeature: "tnum"
  sidebar:
    fontFamily: Noto Sans Tamil
    fontSize: 16px
    fontWeight: 700
    lineHeight: 1.2
  web-body:
    fontFamily: Noto Sans Tamil
    fontSize: 17px
    fontWeight: 700
    lineHeight: 1.4
  web-nav:
    fontFamily: Noto Sans Tamil
    fontSize: 16px
    fontWeight: 700
    lineHeight: 1.2
  web-cue:
    fontFamily: Noto Sans Tamil
    fontSize: 15px
    fontWeight: 700
    lineHeight: 1.2
  web-header:
    fontFamily: Noto Sans Tamil
    fontSize: 15px
    fontWeight: 700
    lineHeight: 1.2
  web-action:
    fontFamily: Noto Sans Tamil
    fontSize: 15px
    fontWeight: 700
    lineHeight: 1.2
  web-filter:
    fontFamily: Noto Sans Tamil
    fontSize: 14px
    fontWeight: 700
    lineHeight: 1.2
  web-toast:
    fontFamily: Noto Sans Tamil
    fontSize: 14px
    fontWeight: 700
    lineHeight: 1.2
  web-dir-title:
    fontFamily: Noto Sans Tamil
    fontSize: 20px
    fontWeight: 700
    lineHeight: 1.3
  web-dir-meta:
    fontFamily: Noto Sans Tamil
    fontSize: 14px
    fontWeight: 700
    lineHeight: 1.3
  web-search-input:
    fontFamily: Noto Sans Tamil
    fontSize: 1rem
    fontWeight: 700
    lineHeight: 1.2
  web-brand:
    fontFamily: Noto Sans Tamil
    fontSize: 18px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption:
    fontFamily: Noto Sans Tamil
    fontSize: 16px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-min:
    fontFamily: Noto Sans Tamil
    fontSize: 14px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-max:
    fontFamily: Noto Sans Tamil
    fontSize: 20px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-badge:
    fontFamily: Noto Sans Tamil
    fontSize: 15px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-badge-roomy:
    fontFamily: Noto Sans Tamil
    fontSize: 17px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-badge-mid:
    fontFamily: Noto Sans Tamil
    fontSize: 15px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-badge-dense:
    fontFamily: Noto Sans Tamil
    fontSize: 14px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-observance:
    fontFamily: Noto Sans Tamil
    fontSize: 16px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-observance-roomy:
    fontFamily: Noto Sans Tamil
    fontSize: 18px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-observance-mid:
    fontFamily: Noto Sans Tamil
    fontSize: 16px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-observance-dense:
    fontFamily: Noto Sans Tamil
    fontSize: 15px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-hero:
    fontFamily: Noto Sans Tamil
    fontSize: 18px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-hero-roomy:
    fontFamily: Noto Sans Tamil
    fontSize: 20px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-hero-mid:
    fontFamily: Noto Sans Tamil
    fontSize: 18px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-hero-dense:
    fontFamily: Noto Sans Tamil
    fontSize: 16px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-pill:
    fontFamily: Noto Sans Tamil
    fontSize: 16px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-pill-roomy:
    fontFamily: Noto Sans Tamil
    fontSize: 19px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-pill-mid:
    fontFamily: Noto Sans Tamil
    fontSize: 17px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-pill-dense:
    fontFamily: Noto Sans Tamil
    fontSize: 15px
    fontWeight: 700
    lineHeight: 1.2
  icon-caption-note:
    fontFamily: Noto Sans Tamil
    fontSize: 20px
    fontWeight: 700
    lineHeight: 1.25
  icon-caption-note-roomy:
    fontFamily: Noto Sans Tamil
    fontSize: 21px
    fontWeight: 700
    lineHeight: 1.25
  icon-caption-note-mid:
    fontFamily: Noto Sans Tamil
    fontSize: 20px
    fontWeight: 700
    lineHeight: 1.25
  icon-caption-note-dense:
    fontFamily: Noto Sans Tamil
    fontSize: 19px
    fontWeight: 700
    lineHeight: 1.25
  monthly-title:
    fontFamily: Noto Sans Tamil
    fontSize: 44px
    fontWeight: 700
    lineHeight: 1.15
  monthly-subtitle:
    fontFamily: Noto Sans Tamil
    fontSize: 24px
    fontWeight: 700
    lineHeight: 1.25
  monthly-weekday:
    fontFamily: Noto Sans Tamil
    fontSize: 18px
    fontWeight: 700
    lineHeight: 1.15
  monthly-weekday-en:
    fontFamily: Noto Sans Display
    fontSize: 11px
    fontWeight: 700
    lineHeight: 1.1
  monthly-day:
    fontFamily: Noto Sans Display
    fontSize: 60px
    fontWeight: 700
    lineHeight: 0.9
  monthly-day-dense:
    fontFamily: Noto Sans Display
    fontSize: 48px
    fontWeight: 700
    lineHeight: 0.9
  monthly-tamil:
    fontFamily: Noto Sans Tamil
    fontSize: 28px
    fontWeight: 700
    lineHeight: 1.0
  monthly-tamil-dense:
    fontFamily: Noto Sans Tamil
    fontSize: 22px
    fontWeight: 700
    lineHeight: 1.0
  monthly-label:
    fontFamily: Noto Sans Tamil
    fontSize: 16px
    fontWeight: 700
    lineHeight: 1.2
  monthly-label-dense:
    fontFamily: Noto Sans Tamil
    fontSize: 15px
    fontWeight: 700
    lineHeight: 1.2
  monthly-observance:
    fontFamily: Noto Sans Tamil
    fontSize: 14px
    fontWeight: 700
    lineHeight: 1.2
  monthly-observance-dense:
    fontFamily: Noto Sans Tamil
    fontSize: 13px
    fontWeight: 700
    lineHeight: 1.2
  monthly-panchangam:
    fontFamily: Noto Sans Tamil
    fontSize: 13px
    fontWeight: 600
    lineHeight: 1.3
  monthly-panchangam-dense:
    fontFamily: Noto Sans Tamil
    fontSize: 12px
    fontWeight: 600
    lineHeight: 1.3
  monthly-footer:
    fontFamily: Noto Sans Tamil
    fontSize: 14px
    fontWeight: 700
    lineHeight: 1.25
  monthly-footer-dense:
    fontFamily: Noto Sans Tamil
    fontSize: 12px
    fontWeight: 700
    lineHeight: 1.2
  monthly-footer-title:
    fontFamily: Noto Sans Tamil
    fontSize: 15px
    fontWeight: 700
    lineHeight: 1.2
  monthly-badge:
    fontFamily: Noto Sans Tamil
    fontSize: 14px
    fontWeight: 700
    lineHeight: 1.0
  monthly-badge-dense:
    fontFamily: Noto Sans Tamil
    fontSize: 13px
    fontWeight: 700
    lineHeight: 1.0
  monthly-min-text:
    fontFamily: Noto Sans Tamil
    fontSize: 13px
    fontWeight: 600
    lineHeight: 1.2
  monthly-min-text-dense:
    fontFamily: Noto Sans Tamil
    fontSize: 12px
    fontWeight: 600
    lineHeight: 1.2
  monthly-pill:
    fontFamily: Noto Sans Tamil
    fontSize: 11px
    fontWeight: 700
    lineHeight: 1.1
  monthly-pill-dense:
    fontFamily: Noto Sans Tamil
    fontSize: 10px
    fontWeight: 700
    lineHeight: 1.1
```

## Layout

The daily sheet is a fixed 1446 by 748 print. The monthly sheet is a fixed landscape 1800 by 1272 print (A4 landscape proportion). See `@layouts/monthly-sheet.md` for the monthly wireframe, cell anatomy, and 5-row vs 6-row density rules. The datehead layout follows logo count (`icons` length plus `banner_notes` length). On empty-mark days (0 logos), the date numerals stay centered as `D-M-YYYY`. On every day with one or more logos, the full horizontal `D-M-YYYY` stays beside the mark cluster — no vertical stacked year. Exactly-one-logo days place a single icon or pill with gap `{spacing.icon-single-gap}` and uniform scale down to `{spacing.icon-single-scale-min}`. Multi-logo days (2+) keep the same horizontal year beside a content-sized right cluster that fills the datehead height (not a flex-grown gulf and not a single top-pinned icon row with empty cream underneath): two logos stack vertically across the cluster height; three to five-plus use a balanced 2-row grid (roomy / mid / dense for 2 / 3–4 / 5+ icons) with badges and heroes in the grid and pills/notes in a stacked right column, so the narrower cluster keeps `D-M-YYYY` larger. Scale the whole date+cluster group down to `{spacing.icon-multi-scale-min}` and shrink pills/notes when needed so numerals stay prominent. SVG assets use tight-cropped viewBoxes so the visible ink fills the art box. Placement is organic and asymmetric (ISO-date seeded), never one flat baseline, with tight icon-to-caption pairing. Tamil captions print in full with no clipping. Tier-2/3 art sits unboxed on paper. A short gap follows before the quote. The lower time grid uses fixed row heights so the marigold boxes, the note, and the rasi chart stay compact and the chart cells stay near square. A 280px sidebar holds இராசி பலன் and சந்திராஷ்டமம். Spacing follows a 4, 8, 12, 18, 28 scale. The machine values live in `@tokens/sheet.json`.

```yaml
spacing:
  xs: 4px
  sm: 8px
  md: 12px
  lg: 18px
  xl: 28px
  sheet-width: 1446px
  sheet-height: 748px
  sidebar: 280px
  date-gap: 8px
  quote-gap: 8px
  lower-top: 104px
  lower-bottom: 84px
  web-pad: 16px
  web-pad-lg: 24px
  web-gap: 12px
  web-max: 1446px
  web-nav-min: 44px
  web-chart: 288px
  web-line: 2px
  web-frame-line: 3.5px
  web-frame-pad: 12px
  web-frame-pad-lg: 20px
  web-header-gap: 6px
  web-header-pad-y: 10px
  web-header-pad-x: 8px
  web-header-link-pad-y: 6px
  web-header-link-pad-x: 8px
  web-action-gap: 8px
  web-action-pad-y: 8px
  web-action-pad-x: 14px
  web-filter-gap: 8px
  web-filter-pad-y: 6px
  web-filter-pad-x: 12px
  web-toast-pad-y: 10px
  web-toast-pad-x: 14px
  web-dir-gap: 16px
  web-dir-entry-gap: 8px
  web-dir-entry-min: 40px
  web-lightbox-pad: 12px
  web-skip-pad-y: 10px
  web-skip-pad-x: 14px
  icon-clearance: 16px
  icon-banner-min: 520px
  icon-banner-max: 820px
  icon-canvas-height: 268px
  icon-canvas-top: 6px
  icon-canvas-breath: 16px
  icon-single-gap: 24px
  icon-single-scale-min: 0.72
  icon-multi-scale-min: 0.68
  icon-scatter-gap: 14px
  icon-scatter-pad: 6px
  icon-pair-gap: 4px
  icon-item-clearance: 14px
  icon-note-max: 240px
  icon-badge-min: 52px
  icon-badge-max: 90px
  icon-badge-roomy: 84px
  icon-badge-mid: 64px
  icon-badge-dense: 56px
  icon-observance-min: 76px
  icon-observance-max: 120px
  icon-observance-roomy: 112px
  icon-observance-mid: 92px
  icon-observance-dense: 82px
  icon-hero-min: 98px
  icon-hero-max: 145px
  icon-hero-roomy: 138px
  icon-hero-mid: 128px
  icon-hero-dense: 108px
  icon-pill-max: 260px
  icon-pill-pad-y: 8px
  icon-pill-pad-x: 18px
  icon-pill-border: 2px
  icon-stack-max: 3
  icon-row-max: 4
  digit-advance: 0.55
  monthly-sheet-width: 1800px
  monthly-sheet-height: 1272px
  monthly-pad: 22px
  monthly-frame-line: 3px
  monthly-header-gap: 8px
  monthly-header-rule: 2.5px
  monthly-subtitle-top: 4px
  monthly-rule-top: 8px
  monthly-weekday-band: 46px
  monthly-grid-gap: 2px
  monthly-cell-pad: 8px
  monthly-cell-pad-dense: 6px
  monthly-cell-pad-bottom: 8px
  monthly-cell-pad-bottom-dense: 7px
  monthly-cell-gap: 5px
  monthly-cell-gap-dense: 4px
  monthly-icon-max: 24px
  monthly-icon-dense: 20px
  monthly-festival-art: 56px
  monthly-festival-art-dense: 40px
  monthly-festival-art-min: 32px
  monthly-festival-art-min-dense: 28px
  monthly-observance-icon: 18px
  monthly-observance-icon-dense: 16px
  monthly-observance-icon-gap: 5px
  monthly-observance-icon-gap-dense: 4px
  monthly-meta-gap: 2px
  monthly-panchangam-inline-gap: 8px
  monthly-footer-min: 180px
  monthly-footer-gap: 12px
  monthly-pill-pad-y: 1px
  monthly-pill-pad-x: 7px
  monthly-pill-border: 1.5px
  monthly-badge-pad-y: 2px
  monthly-badge-pad-x: 7px
  monthly-label-clearance: 6
```

## Web shell

The public site at `https://naalmani.uyil.org` is a reading surface for pre-rendered Tamil calendar sheets. The outer page canvas is pure white. **UI chrome defaults to English** in committed HTML (`html lang="en"`), with a live Tamil (`தமிழ்`) option — so the English default works with JavaScript disabled and without a Tamil flash. Every shell page starts with a visually-hidden-until-focused **Skip to main content** link to `#main-content`, and the document head links a PNG favicon at `/assets/icons/icon-192.png`. A compact site header carries the brand (**NaalMani** / **நாள்மணி**) with Daily | Monthly | Holidays | Muhurtham | Search (Tamil: தினசரி | மாதாந்திரம் | விடுமுறைகள் | முகூர்த்தம் | தேடல்) on cream-adjacent controls with navy text and temple-green active states. On viewports at or below the compact breakpoint (`40rem` / 640px) the header is at most two rows (≤ ~115px): brand + **EN | தமிழ்** (and optional Install App) on row one; a single-line horizontal-scroll pill nav on row two — no four-row stack and no horizontal page overflow. Beside the nav on wider viewports, the Sivakasi-styled segmented language control **EN | தமிழ்** toggles chrome locale, persists `naalmani.lang`, honors optional `?lang=en` / `?lang=ta` (including when root `/` redirects into a day URL), and updates `document.documentElement.lang` without reload. A Daily / Monthly (தினசரி / மாதாந்திரம்) view toggle remains on day and monthly pages for in-page monthly view and `#monthly/2027-MM` / `?view=monthly&month=2027-MM` deep links on desktop, and is hidden on compact/mobile because Daily and Monthly already sit in the top nav. In Daily view, navigation is previous, a compact date field, and next; a fallback cue appears only when the root page clamped an out-of-2027 local date; the tear-off sheet image (`/images/YYYY-MM-DD.webp`) sits inside a warm paper frame with a crisp rounded indigo outer border and even cream padding, and is tappable/clickable and keyboard-activatable to open an accessible fullscreen lightbox (`role="dialog"`) with 1× / 1.75× / 2.5× zoom and overflow pan so small Tamil print stays readable on phones. In Monthly view, navigation is previous month, a month picker for `2027-01`…`2027-12`, and next month, with the same lightbox for `/monthly/2027-MM.webp`. Bare `/monthly/` redirects to the local 2027 month (or January outside 2027). A Sivakasi-themed sheet action bar — Download / Print / Share (பதிவிறக்கு / அச்சிடு / பகிர்) — sits with the framed sheet on every daily and monthly page (direct WebP download, print-only sheet CSS, Web Share with copy-link toast). Monthly pages, the `/monthly/` landing fallback, `/holidays/`, and `/muhurtham/` also offer **Download 2027 PDF (12 Months)** (Tamil: **2027 PDF பதிவிறக்கு (12 மாதங்கள்)**) — a real `<a download>` of the committed twelve-page A4 landscape bundle at `/downloads/naalmani-2027-monthly.pdf`. Directory pages `/holidays/` and `/muhurtham/` list government holidays, festivals, Subha Muhurtham, and key viratham dates from day JSON with month groups, English-default search fields (16px / `1rem` inputs so iOS does not zoom on focus; short placeholders that fit at 390px), and filter tabs or pills that switch to Tamil with the toggle; search and filters sit above a collapsed-on-mobile `<details class="feeds-drawer">` Subscribe summary so the first entries stay above the fold; authentic Tamil festival and observance names stay in the data rows while `data-search` carries Tamil plus English/transliteration keywords for instant filtering alongside the active category; date/title rows keep ≥40px tap targets. Dedicated `/search/` loads the deterministic `/assets/search-index-2027.json` and shows a live result count plus clickable result rows to `/YYYY-MM-DD/` across holidays, festivals, and muhurtham, with Tamil Gregorian month names in date labels when the UI language is Tamil; search details omit placeholder dash runs. Compact calendar-feed controls offer Subscribe (`webcal://`), Download `.ics`, and Copy URL for the deterministic RFC 5545 feeds under `/feeds/` (holidays, festivals & observances, Subha Muhurtham, and all-events); `/holidays/` and `/muhurtham/` are the primary Subscribe surfaces (including All), and the homepage lists all four for noscript/crawlers. The site is an installable Progressive Web App: a deterministic `manifest.webmanifest` (short_name NaalMani, standalone, vermilion theme `#C4352A`, paper background `#FBF4E6`), Sivakasi geometric calendar icons under `/assets/icons/`, and every shell head linking the favicon, manifest, apple-touch-icon, theme-color, and apple-mobile-web-app tags. An unobtrusive English-default **Install App** control (Tamil via the language toggle) appears in the header only when `beforeinstallprompt` fires. A dependency-free service worker (`naalmani-v1-016`) precaches a light app shell (including `/search/`, the search index, and trust pages `/about/`, `/privacy/`, `/contact/`), serves HTML network-first with `/offline/` fallback, and cache-first / stale-while-revalidate for visited static assets including `.json` — without precaching all daily WebPs or the monthly PDF. The `/offline/` page matches the Sivakasi shell with English-default copy and links to Today, Monthly, Holidays, Muhurtham, and Search. Calendar sheet WebPs remain 100% authentic Sivakasi Tamil and are never rewritten by the language toggle. Every daily page also exposes a visible `<section class="day-details">` under the framed sheet: English-default labels with Tamil i18n, authentic Tamil values from `data/2027/`, a short lede, and a definition list of present panchangam and observance fields so humans, screen readers, and crawlers can read the day without opening the image. Trust pages `/about/`, `/privacy/`, and `/contact/` carry original multi-paragraph English-default copy with full Tamil i18n; `/privacy/` includes Google advertising-cookie disclosure and opt-out links. A compact site footer on every HTML shell links About, Privacy Policy, Contact, Uyil, and GitHub with ≥40px tap targets and no horizontal overflow. Optional build hooks `NAALMANI_ADSENSE_PUB_ID` and `NAALMANI_CONTACT_EMAIL` write `ads.txt` / AdSense head tags or a mailto only when configured — never a fabricated publisher id or email in the default tree. Every HTML shell page carries absolute canonical, bilingual meta description, Open Graph (`og:type` website, `og:site_name` நாள்மணி · NaalMani, `og:locale` ta_IN, url/title/description, WebP `og:image` with exact sheet width/height), and Twitter `summary_large_image` tags so shared links preview the matching day or month sheet. Root `/` also emits JSON-LD `WebSite`. Deterministic `sitemap.xml` (including trust hubs at weekly / 0.8) and `robots.txt` sit at the site root for crawlers. Breakpoints and web sizes live in `@tokens/sheet.json` under `breakpoint` (`compact` / `desktop`) and the `web*` keys. The stylesheet uses emitted custom properties only.

## Elevation & Depth

The sheet is flat. Hierarchy comes from the indigo rule, the marigold fills, and the size of the date. There is no shadow and no stacked card.

## Shapes

The outer frame has a wide top radius and a smaller bottom radius, like a tear-off sheet. Inner cells are square. The chart is a 4 by 4 rule with the center 2 by 2 left open.

```yaml
rounded:
  sheet: 18px
  sheet-bottom: 10px
  none: 0px
  web: 12px
  web-sm: 8px
  web-frame: 14px
  web-pill: 999px
  icon-pill: 999px
  monthly-sheet: 14px
  monthly-panel: 10px
  monthly-badge: 999px
```

## Motion & Micro-interaction

The print sheet itself is still. Web chrome may use a short lightbox zoom scale change; reduced-motion visitors get an instant scale with no transition.

```yaml
motion:
  state-change:
    duration: 0ms
    delay: 0ms
    timingFunction: linear
  lightbox-zoom:
    duration: 150ms
    delay: 0ms
    timingFunction: ease-out
```

## Voice & Content Strategy

- **Tone of voice:** Plain and specific. The sheet states the day. It does not add slogans when the source has none.
- **Capitalization:** Tamil labels stay as printed on a calendar. English field names stay out of the sheet.
- **Terminology:** Use Nalla Neram, Gowri Nalla Neram, Raahu Kaalam, Yemagandam, Kuligai, Soolam, Parigaram, Chandirashtamam, and Rasi Palan as in the glossary.
- **Empty states:** Leave the cell. Do not print "None", a dash, or another day's panchangam.
- **Numbers and dates:** The Gregorian date is `D-M-YYYY` with no leading zeros. Clock text keeps the source digits. Times use tabular figures.

## Components

- **Date numerals:** Day in vermilion, month in temple green, year in indigo, hyphens in near-black, on paper. One or more logos keep the year as a horizontal span beside the mark cluster — never a vertical year stack.
- **Icon badge:** Tier-1 micro-badge in the left pocket of the logo cluster, 38–46px, indigo and vermilion on paper, 12–13px Tamil caption with a 4px pair gap.
- **Icon illustration:** Tier-2 observance (60–72px) and tier-3 hero festival (80–96px) unboxed art commanding the cluster field, with tightly paired captions.
- **Icon label badge:** Tier-4 Tamil pill, parchment fill, indigo text, pill radius, 13px caption, full unclipped text.
- **Banner note:** Compact stacked maroon callout in the cluster right pocket (or stacked with pills when dense), never on the numerals.
- **Quote:** Indigo Tamil line under the date, with space above it even when the quote is empty.
- **Identity row:** Tamil year and solar month, Tamil day, marigold English month, weekday, Hijri month and day.
- **Panchangam and strip:** Indigo prose, then a vermilion sunrise, lagna, and tithi bar.
- **Neram boxes:** Marigold fill. Titles and labels in deep vermilion or temple green. Times in indigo.
- **Soolam, Rahu, note:** Surface cells. The note is centered.
- **Rasi chart:** Twelve outer cells and an empty center. Planet marks in vermilion. Empty cells stay blank.
- **Rasi palan:** Twelve rows. Sign names in vermilion, notes in indigo. A missing note leaves the row.
- **Chandirashtamam:** Marigold footer. Title in deep vermilion, value in temple green.
- **Web site header:** Compact two-row mobile bar (brand + language/install; horizontal-scroll pill nav) and wider desktop row defaulting to English (Daily | Monthly | Holidays | Muhurtham | Search; Tamil தினசரி | மாதாந்திரம் | விடுமுறைகள் | முகூர்த்தம் | தேடல்) on the white page canvas; navy text, temple-green active, cream surface pills, no chaotic wrap or page overflow on mobile.
- **Web brand:** Header wordmark **NaalMani** / **நாள்மணி** linking home; indigo text, temple-green focus.
- **Web skip link:** Visually hidden until focused; marigold surface, deep vermilion text; jumps to `#main-content`.
- **Web search field:** Directory and `/search/` text inputs on cream surface with navy border and `1rem` (16px) type; short English-default placeholders and aria-labels with Tamil via the language toggle; temple-green focus.
- **Web search results:** Lightweight result rows (not card chrome) with indigo Tamil titles, date/category meta, live result count, Tamil month names when UI language is Tamil, and optional muhurtham timing detail; temple-green hover.
- **Web language toggle:** Compact segmented **EN | தமிழ்** control in the header tools row; cream surface, navy border, temple-green pressed segment; `aria-pressed` on each segment; stays crisp on mobile row one.
- **Web nav:** Touch-sized previous and next links on the white page canvas, indigo text, temple-green when active; English-default labels with Tamil via the language toggle.
- **Web view toggle:** Daily / Monthly (தினசரி / மாதாந்திரம்) control on the white page canvas for desktop in-page switching; active view in temple green; hidden at compact/mobile widths.
- **Web sheet lightbox:** Fullscreen dialog over indigo-tinted page; close control ≥44×44px; zoom toggles 1× / 1.75× / 2.5×; overflow scroller for pan; English-default cues with Tamil i18n.
- **Web sheet action bar:** Download / Print / Share (பதிவிறக்கு / அச்சிடு / பகிர்) controls under the local nav; cream surface, navy border, temple-green focus; share toast on marigold with deep vermilion text (Link copied / இணைப்பு நகலெடுக்கப்பட்டது).
- **Web PDF download:** On monthly pages (action bar), the `/monthly/` landing, `/holidays/`, and `/muhurtham/`, a Sivakasi-styled control **Download 2027 PDF (12 Months)** (Tamil: **2027 PDF பதிவிறக்கு (12 மாதங்கள்)**) links to `/downloads/naalmani-2027-monthly.pdf` with `download="naalmani-2027-monthly.pdf"`; same cream / navy / vermilion accent language as the sheet action bar.
- **Web calendar feeds:** `<details class="feeds-drawer">` Subscribe summary (collapsed on compact/mobile) wrapping Subscribe (.ics) / Download .ics / Copy URL — required after search on `/holidays/` and `/muhurtham/`; the homepage may reuse the same drawer for noscript/crawlers; cream surface, navy border, vermilion accent bar matching the sheet action bar; English defaults with Tamil via the language toggle.
- **Web install control:** Compact **Install App** (நிறுவு) button in the header tools row; cream surface, navy border, temple-green focus; hidden until `beforeinstallprompt`; English default with Tamil via the language toggle.
- **Web offline page:** Full-bleed cream paper canvas with indigo title, vermilion accent rule, and temple-green links to Today / Monthly / Holidays / Muhurtham; English-default copy with Tamil via the language toggle.
- **Web site footer:** Compact cream bar under main content on every shell page with About / Privacy Policy / Contact / Uyil / GitHub links; indigo text, temple-green focus, ≥40px tap targets, no horizontal overflow.
- **Web day details:** Visible paper-surface section under the daily sheet with English-default labels (Tamil i18n), authentic Tamil values, short lede, and definition-list timings/observances from day JSON — additive text, not a second sheet layout.
- **Web trust pages:** `/about/`, `/privacy/`, `/contact/` on the white page canvas with indigo headings, vermilion accent rule, and English-default multi-paragraph copy with full Tamil i18n.
- **Web PWA icons:** Geometric tear-off calendar motif on paper fill with vermilion day block, indigo frame, and marigold accent; maskable icon keeps the motif inside the Android safe zone.
- **Web sheet frame:** Warm paper fill, indigo outer border, rounded corners, and cream padding around the day or monthly sheet image.
- **Web fallback cue:** Soft marigold bar, deep vermilion text, only with `?fallback=1`.
- **Web directory filters:** Holidays tabs and muhurtham category pills; cream surface, navy border, temple-green active; AND-combined with the directory search field.
- **Web directory entry:** Month-grouped list rows with indigo date links to day and month sheets and `data-search` keyword haystacks for instant filtering.
- **Monthly header:** Centered bilingual month line (Tamil indigo, English vermilion) and Tamil (temple green) / Hijri (indigo) span with `|`, marigold hairline beneath, inside a navy rounded outer frame.
- **Monthly weekday:** Marigold band with Tamil names above English `SUN`…`SAT` sub-labels; Sunday Tamil in deep vermilion for AA contrast; English sub-labels stay indigo; other Tamil weekdays indigo.
- **Monthly cell:** Surface fill, indigo hairline, unified 3-row grid. Top bar: English left; Tamil date + month badge top-right with leftover mini-icons under it. Plain: middle observance writing (symbol + Tamil; Tier-4 shares text column); bottom muted panchangam strip (inline when 3+ rows). Festival: same top bar; festival-body spans middle+bottom with art min-height and balanced labels; observances symbols-only. Dedupe labels Tier-3 > Tier 1–2 > Tier-4 > tithi > nakshatra.
- **Monthly month badge:** Temple-green pill with white bold Tamil month text on Gregorian day 1 and Tamil day 1 changeovers.
- **Monthly cell holiday:** English date in vermilion on Sundays, `govt_holiday_emblem` days, and `tier_3_festival` days.
- **Monthly footer:** Three navy-framed cards with marigold header bars — பண்டிகைகள் & அரசு விடுமுறைகள் (vermilion-outlined அரசு விடுமுறை pills), விரத & சுப நாட்கள் (2-col), குறியீடுகள் (2-col legend).

```yaml
components:
  date-day:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.vermilion}"
    typography: "{typography.date}"
  date-month:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.temple-green}"
    typography: "{typography.date}"
  date-year:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.primary}"
    typography: "{typography.date}"
  date-hyphen:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.hyphen}"
    typography: "{typography.date}"
  icon-badge:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.primary}"
    typography: "{typography.icon-caption}"
    padding: 4px
  icon-illustration:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.primary}"
    typography: "{typography.icon-caption}"
    padding: 0px
  icon-label-badge:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    typography: "{typography.icon-caption}"
    rounded: "{rounded.icon-pill}"
    padding: 8px
  banner-note:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.vermilion-deep}"
    typography: "{typography.icon-caption}"
    padding: 4px
  quote:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.primary}"
    typography: "{typography.quote}"
    padding: 14px
  english-month:
    backgroundColor: "{colors.marigold}"
    textColor: "{colors.vermilion-deep}"
    typography: "{typography.label}"
  weekday:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    typography: "{typography.label}"
  tamil-day:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.magenta}"
  hijri-day:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.temple-green}"
  panchangam:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    typography: "{typography.body}"
    padding: 12px
  time-strip:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.vermilion-deep}"
    typography: "{typography.time}"
  neram-label:
    backgroundColor: "{colors.marigold}"
    textColor: "{colors.vermilion-deep}"
    typography: "{typography.label}"
    padding: 10px
  neram-time:
    backgroundColor: "{colors.marigold}"
    textColor: "{colors.primary}"
    typography: "{typography.time}"
  nalla-title:
    backgroundColor: "{colors.marigold}"
    textColor: "{colors.temple-green}"
    typography: "{typography.label}"
  note:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    typography: "{typography.body}"
    padding: 12px
  rasi-chart:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.vermilion}"
  rasi-name:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.vermilion}"
    typography: "{typography.sidebar}"
  rasi-note:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    typography: "{typography.sidebar}"
  row-rule:
    backgroundColor: "{colors.hairline}"
    textColor: "{colors.primary}"
  sidebar-title:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    typography: "{typography.label}"
  chandira-title:
    backgroundColor: "{colors.marigold}"
    textColor: "{colors.vermilion-deep}"
    typography: "{typography.label}"
  chandira-value:
    backgroundColor: "{colors.marigold}"
    textColor: "{colors.temple-green}"
    typography: "{typography.sidebar}"
    rounded: "{rounded.none}"
  web-site-header:
    backgroundColor: "{colors.page}"
    textColor: "{colors.primary}"
    typography: "{typography.web-header}"
    rounded: "{rounded.web-sm}"
    padding: "{spacing.web-header-pad-y} {spacing.web-header-pad-x}"
  web-site-header-active:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.temple-green}"
    typography: "{typography.web-header}"
    rounded: "{rounded.web-sm}"
    padding: "{spacing.web-header-link-pad-y} {spacing.web-header-link-pad-x}"
  web-brand:
    backgroundColor: "{colors.page}"
    textColor: "{colors.primary}"
    typography: "{typography.web-brand}"
    padding: "{spacing.web-header-link-pad-y} {spacing.web-header-link-pad-x}"
  web-skip-link:
    backgroundColor: "{colors.marigold}"
    textColor: "{colors.vermilion-deep}"
    typography: "{typography.web-toast}"
    rounded: "{rounded.web-sm}"
    padding: "{spacing.web-skip-pad-y} {spacing.web-skip-pad-x}"
  web-sheet-lightbox:
    backgroundColor: "{colors.page}"
    textColor: "{colors.primary}"
    typography: "{typography.web-action}"
    padding: "{spacing.web-lightbox-pad}"
  web-language-toggle:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    typography: "{typography.web-header}"
    rounded: "{rounded.web-sm}"
    padding: "{spacing.web-header-link-pad-y} {spacing.web-header-link-pad-x}"
  web-language-toggle-active:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.temple-green}"
    typography: "{typography.web-header}"
    rounded: "{rounded.web-sm}"
    padding: "{spacing.web-header-link-pad-y} {spacing.web-header-link-pad-x}"
  web-nav:
    backgroundColor: "{colors.page}"
    textColor: "{colors.primary}"
    typography: "{typography.web-nav}"
    rounded: "{rounded.web-sm}"
    padding: 12px
  web-sheet-frame:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.primary}"
    rounded: "{rounded.web-frame}"
    padding: "{spacing.web-frame-pad}"
  web-fallback-cue:
    backgroundColor: "{colors.marigold}"
    textColor: "{colors.vermilion-deep}"
    typography: "{typography.web-body}"
    padding: 12px
  web-view-toggle:
    backgroundColor: "{colors.page}"
    textColor: "{colors.primary}"
    typography: "{typography.web-nav}"
    rounded: "{rounded.web-sm}"
    padding: 12px
  web-sheet-action:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    typography: "{typography.web-action}"
    rounded: "{rounded.web-sm}"
    padding: "{spacing.web-action-pad-y} {spacing.web-action-pad-x}"
  web-calendar-feeds:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    typography: "{typography.web-action}"
    rounded: "{rounded.web-sm}"
    padding: "{spacing.web-action-pad-y} {spacing.web-action-pad-x}"
  web-feeds-drawer:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    typography: "{typography.web-action}"
    rounded: "{rounded.web-sm}"
    padding: "{spacing.web-action-pad-y} {spacing.web-action-pad-x}"
  web-install-control:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    typography: "{typography.web-action}"
    rounded: "{rounded.web-sm}"
    padding: "{spacing.web-action-pad-y} {spacing.web-action-pad-x}"
  web-offline-page:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.primary}"
    typography: "{typography.web-dir-title}"
    padding: "{spacing.web-pad-lg}"
  web-share-toast:
    backgroundColor: "{colors.marigold}"
    textColor: "{colors.vermilion-deep}"
    typography: "{typography.web-toast}"
    rounded: "{rounded.web-sm}"
    padding: "{spacing.web-toast-pad-y} {spacing.web-toast-pad-x}"
  web-dir-filter:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    typography: "{typography.web-filter}"
    rounded: "{rounded.web-pill}"
    padding: "{spacing.web-filter-pad-y} {spacing.web-filter-pad-x}"
  web-dir-filter-active:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.temple-green}"
    typography: "{typography.web-filter}"
    rounded: "{rounded.web-pill}"
    padding: "{spacing.web-filter-pad-y} {spacing.web-filter-pad-x}"
  web-dir-entry:
    backgroundColor: "{colors.page}"
    textColor: "{colors.primary}"
    typography: "{typography.web-dir-meta}"
    padding: "{spacing.web-dir-entry-gap}"
  web-search-field:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    typography: "{typography.web-search-input}"
    rounded: "{rounded.web-sm}"
    padding: "{spacing.web-filter-pad-y} {spacing.web-filter-pad-x}"
  monthly-header:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.primary}"
    typography: "{typography.monthly-title}"
    padding: 12px
  monthly-header-english:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.vermilion}"
    typography: "{typography.monthly-title}"
  monthly-header-tamil-span:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.temple-green}"
    typography: "{typography.monthly-subtitle}"
  monthly-header-hijri-span:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.primary}"
    typography: "{typography.monthly-subtitle}"
  monthly-weekday:
    backgroundColor: "{colors.marigold}"
    textColor: "{colors.primary}"
    typography: "{typography.monthly-weekday}"
  monthly-weekday-sunday:
    backgroundColor: "{colors.marigold}"
    textColor: "{colors.vermilion-deep}"
    typography: "{typography.monthly-weekday}"
  monthly-cell:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    typography: "{typography.monthly-day}"
    padding: 8px
  monthly-cell-holiday:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.vermilion}"
    typography: "{typography.monthly-day}"
    padding: 8px
  monthly-tamil:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.temple-green}"
    typography: "{typography.monthly-tamil}"
  monthly-month-badge:
    backgroundColor: "{colors.temple-green}"
    textColor: "{colors.on-primary}"
    typography: "{typography.monthly-badge}"
    rounded: "{rounded.monthly-badge}"
    padding: "{spacing.monthly-badge-pad-y} {spacing.monthly-badge-pad-x}"
  monthly-observance:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    typography: "{typography.monthly-observance}"
  monthly-panchangam:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.muted-ink}"
    typography: "{typography.monthly-panchangam}"
  monthly-footer:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.primary}"
    typography: "{typography.monthly-footer}"
    padding: 8px
  monthly-footer-panel:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    typography: "{typography.monthly-footer}"
    rounded: "{rounded.monthly-panel}"
    padding: 0px
  monthly-footer-header:
    backgroundColor: "{colors.marigold}"
    textColor: "{colors.primary}"
    typography: "{typography.monthly-footer-title}"
    padding: 6px
  monthly-govt-pill:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.vermilion}"
    typography: "{typography.monthly-pill}"
    rounded: "{rounded.icon-pill}"
    padding: "{spacing.monthly-pill-pad-y} {spacing.monthly-pill-pad-x}"
```

## Do's and Don'ts

- Do keep the tear-off structure: date, quote, identity row, panchangam, time bar, neram boxes, chart, rasi palan, Chandirashtamam.
- Do leave a visible gap between the date numerals and the quote.
- Do compose icons by meaning: micro-badges left, heroes center-right, pills/notes right, with ISO-date seeded organic stagger.
- Do keep hero festivals unmistakably larger than micro-badges on the squint test.
- Do keep icons clear of both numeral groups, the quote, and the ruled frame.
- Do pair every Tamil caption tightly under its graphic with no clipping or ellipsis.
- Do draw tier-2/3 festival art unboxed on paper.
- Do use original badge and festival artwork only.
- Do use marigold, not neon yellow.
- Do keep text on marigold at the deep vermilion, indigo, or temple green.
- Do keep the monthly sheet as one landscape composition: header, Sun–Sat grid, footer digest.
- Do tighten type and icons on 6-row months before clipping Tamil.
- Do derive monthly labels and digests from day JSON and the icon catalog only.
- Don't invent panchangam, rasi palan, or chart marks the scrape did not provide.
- Don't print another day's table on the requested date.
- Don't scrape or paste copyrighted clipart into the datehead.
- Don't hard-code a color or a length in the sheet stylesheet. Read `@tokens/sheet.json`.
- Don't turn the monthly sheet into an interactive scheduler or card dashboard.
- Don't hard-code per-month festival lists.
- Do keep the site header additive to the Daily/Monthly view toggle.
- Do default web UI chrome to English with a live EN | தமிழ் toggle; keep sheet WebPs authentic Tamil.
- Do derive holiday and muhurtham directory entries from day JSON icons only.
- Do keep Tamil festival and observance names in directory data rows in both locales.
- Do offer the twelve-month A4 landscape PDF download from monthly and directory surfaces without burying it in footer-only chrome.
- Do offer deterministic RFC 5545 `.ics` subscribe/download controls for holidays, festivals, muhurtham, and all-events feeds.
- Do ship an installable PWA shell with vermilion theme-color, paper background, light SW precache (including `/search/` and the search index), and an English-default offline page with Tamil i18n.
- Do offer instant Tamil + English/transliterated search on `/holidays/`, `/muhurtham/`, and `/search/` from day JSON only.
- Do keep the compact mobile header to two rows with a horizontal-scroll nav and a tappable sheet lightbox for reading dense Tamil print.
- Do keep directory search above the fold; collapse calendar feeds on compact viewports.
- Do keep a compact site footer with About, Privacy, Contact, Uyil, and GitHub on every HTML shell page.
- Do expose verified day JSON as visible HTML day-details under each daily sheet for readers, screen readers, and crawlers.
- Do ship About, Privacy, and Contact trust pages with English-default copy and full Tamil i18n.
- Don't commit a fabricated AdSense publisher id or contact email; write ads.txt and mailto only from configured env hooks.
- Don't precache every daily WebP or the monthly PDF in the service-worker install.
- Don't hard-code holiday or muhurtham date tables in the web shell.
- Don't hard-code web chrome colors or lengths; read `@tokens/sheet.json`.
- Don't invent PDF pages for missing monthly rasters.
- Don't rewrite calendar sheet WebPs or the monthly PDF when switching UI language.
