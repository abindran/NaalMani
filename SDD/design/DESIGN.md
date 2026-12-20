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

The daily sheet is a fixed 1446 by 748 print. The monthly sheet is a fixed landscape 1800 by 1272 print (A4 landscape proportion). See `@layouts/monthly-sheet.md` for the monthly wireframe, cell anatomy, and 5-row vs 6-row density rules. On days with holiday icons or banner notes, the datehead uses the classic Tamil banner: left `DD-M`, an open 2D artwork canvas bound tightly after the actual `DD-M` width and before the stacked year, and a far-right stacked year. Icons use a bold, density-scaled editorial composition that fills 88–95% of the canvas width and height: fewer marks get larger art and captions; micro-badges tuck near `DD-M`, hero festivals command the center, and pills or banner notes fill the right column so no large cream void sits beside `2027`. SVG assets use tight-cropped viewBoxes so the visible ink fills the art box. Placement is organic and asymmetric (ISO-date seeded), never one flat baseline, with tight icon-to-caption pairing. On empty-mark days, the date numerals stay centered as `D-M-YYYY`. Tamil captions print in full with no clipping. Tier-2/3 art sits unboxed on paper. A short gap follows before the quote. The lower time grid uses fixed row heights so the marigold boxes, the note, and the rasi chart stay compact and the chart cells stay near square. A 280px sidebar holds இராசி பலன் and சந்திராஷ்டமம். Spacing follows a 4, 8, 12, 18, 28 scale. The machine values live in `@tokens/sheet.json`.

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
  icon-clearance: 16px
  icon-banner-min: 520px
  icon-banner-max: 820px
  icon-canvas-height: 268px
  icon-canvas-top: 6px
  icon-canvas-breath: 16px
  icon-scatter-gap: 14px
  icon-scatter-pad: 6px
  icon-pair-gap: 4px
  icon-item-clearance: 14px
  icon-note-max: 240px
  year-stack: 58px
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

The public site at `https://naalmani.uyil.org` is a reading surface for pre-rendered Tamil calendar sheets. The outer page canvas is pure white. A தினசரி / மாதாந்திரம் (Daily / Monthly) toggle sits with the navigation chrome. In Daily view, navigation is previous, a compact date field, and next; a fallback cue appears only when the root page clamped an out-of-2027 local date; the tear-off sheet image (`/images/YYYY-MM-DD.webp`) sits inside a warm paper frame with a crisp rounded indigo outer border and even cream padding. In Monthly view, navigation is previous month, a month picker for `2027-01`…`2027-12`, and next month, with download/print for `/monthly/2027-MM.webp` in the same cream frame pattern. Deep links may open Monthly view via `#monthly/2027-MM` or `?view=monthly&month=2027-MM`. Breakpoints and web sizes live in `@tokens/sheet.json` under `breakpoint` and the `web*` keys. The stylesheet uses emitted custom properties only.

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
  icon-pill: 999px
  monthly-sheet: 14px
  monthly-panel: 10px
  monthly-badge: 999px
```

## Motion & Micro-interaction

The sheet is a still print. Nothing moves, fades, or loops. Reduced motion does not apply because there is no animation.

```yaml
motion:
  state-change:
    duration: 0ms
    delay: 0ms
    timingFunction: linear
```

## Voice & Content Strategy

- **Tone of voice:** Plain and specific. The sheet states the day. It does not add slogans when the source has none.
- **Capitalization:** Tamil labels stay as printed on a calendar. English field names stay out of the sheet.
- **Terminology:** Use Nalla Neram, Gowri Nalla Neram, Raahu Kaalam, Yemagandam, Kuligai, Soolam, Parigaram, Chandirashtamam, and Rasi Palan as in the glossary.
- **Empty states:** Leave the cell. Do not print "None", a dash, or another day's panchangam.
- **Numbers and dates:** The Gregorian date is `D-M-YYYY` with no leading zeros. Clock text keeps the source digits. Times use tabular figures.

## Components

- **Date numerals:** Day in vermilion, month in temple green, year in indigo, hyphens in near-black, on paper.
- **Icon badge:** Tier-1 micro-badge tucked near `DD-M`, 38–46px, indigo and vermilion on paper, 12–13px Tamil caption with a 4px pair gap.
- **Icon illustration:** Tier-2 observance (60–72px) and tier-3 hero festival (80–96px) unboxed art commanding the central-right field, with tightly paired captions.
- **Icon label badge:** Tier-4 Tamil pill, parchment fill, indigo text, pill radius, 13px caption, full unclipped text.
- **Banner note:** Compact stacked maroon callout in the right pocket (or centered strip when dense), never on the numerals.
- **Quote:** Indigo Tamil line under the date, with space above it even when the quote is empty.
- **Identity row:** Tamil year and solar month, Tamil day, marigold English month, weekday, Hijri month and day.
- **Panchangam and strip:** Indigo prose, then a vermilion sunrise, lagna, and tithi bar.
- **Neram boxes:** Marigold fill. Titles and labels in deep vermilion or temple green. Times in indigo.
- **Soolam, Rahu, note:** Surface cells. The note is centered.
- **Rasi chart:** Twelve outer cells and an empty center. Planet marks in vermilion. Empty cells stay blank.
- **Rasi palan:** Twelve rows. Sign names in vermilion, notes in indigo. A missing note leaves the row.
- **Chandirashtamam:** Marigold footer. Title in deep vermilion, value in temple green.
- **Web nav:** Touch-sized previous and next links on the white page canvas, indigo text, temple-green when active.
- **Web view toggle:** தினசரி / மாதாந்திரம் control on the white page canvas; active view in temple green.
- **Web sheet frame:** Warm paper fill, indigo outer border, rounded corners, and cream padding around the day or monthly sheet image.
- **Web fallback cue:** Soft marigold bar, deep vermilion text, only with `?fallback=1`.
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
  year-stack:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.primary}"
    typography: "{typography.icon-caption}"
    padding: 0px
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
