---
status: Approved
---

# Design spec: Monthly sheet

This file holds the design contract for the printable Tamil monthly
wall calendar sheet. Follow [design source](../README.md) and
[DESIGN.md](../DESIGN.md).

## Tokens used

Color, type, spacing, and radius come from `SDD/design/tokens/sheet.json`.
Monthly keys use the `monthly*` prefix. Daily tear-off tokens stay
unchanged. Narrative names live in `SDD/design/DESIGN.md`.

Locked landscape raster: `{spacing.monthly-sheet-width}` ×
`{spacing.monthly-sheet-height}` (`1800px` × `1272px`).

## Structure

One composition on warm paper inside a crisp navy outer frame with
rounded corners: header banner, marigold weekday band, Sun–Sat date
grid, three framed footer cards. Not a dashboard. No cards in the
grid. Hierarchy comes from vermilion Sundays/holidays, temple-green
month badges, indigo rules, and marigold accents.

### ASCII wireframe

```
+======== navy rounded outer frame ================================+
|           ஜனவரி 2027 · JANUARY 2027  (centered)                    |
|   ஸ்ரீ பராபவ · மார்கழி – தை  |  ரஜப் – ஷஃபான்   (centered)           |
| -------------------- marigold hairline ------------------------- |
| ஞாயிறு | திங்கள் | … | சனி   marigold band                         |
|  SUN   |  MON   | … | SAT                                        |
+----+----+----+----+----+----+----+
| … cells: plain / single-festival / multi-festival …              |
+----+----+----+----+----+----+----+
| [marigold bar] பண்டிகைகள்… | [marigold] விரத… | [marigold] குறியீடுகள் |
| framed navy card          | 2-col grid        | 2-col legend        |
+==================================================================+
```

### Header banner

- Line 1 centered: Tamil `month_ta` + year in primary indigo
  (`#1B2A6B`) · English MONTH + year in vermilion (`#C4352A`).
- Line 2 centered: Tamil year(s)/months in temple green (`#085C34`),
  `|`, then Hijri months in indigo. Omit null Hijri months.
- Marigold (`#F6C85A`) hairline under the banner.

### Weekday rule

Seven equal columns on a marigold band, Sunday first. Each column
shows the Tamil weekday name above a compact English sub-label
(`SUN`…`SAT`). Sunday Tamil label uses deep vermilion (`#8E1E16`)
for AA contrast on marigold; other weekdays primary indigo.

### Grid and cell anatomy

**Plain days** (no Tier-3 festival) — fill empty middle thoughtfully:

```
+------------------+
| 3                |  <- English day top-left
| [ico] சர்வ ஏகாதசி |  <- symbol + Tamil observance writing (when space)
|     விசாகம்      |  <- subtle nakshatra (secondary)
|     ஏகாதசி       |  <- subtle tithi (secondary)
| [badge]      ta  |  <- optional temple-green month pill; Tamil day
+------------------+
```

When space is tight (many observances on a dense 6-row month), drop
panchangam first, then fall back to **symbols only** in the
top-right corner (no observance writing). Tier-4 Tamil labels may
join the middle writing stack on roomy plain days only.

**Single-festival days** (exactly one Tier-3 festival):

```
+------------------+
| 15          [ico]|  <- Tier 1–2 as symbols only (no observance writing)
| [தை] 1           |  <- Tamil month pill + day under English
|      [art]       |  <- Tier-3 art (`monthlyFestivalArt` 44px; dense 32px)
|   தைப்பொங்கல்     |  <- festival label; ≥8–10px breath below
+------------------+
```

Art + festival label win the middle. Observance writing is omitted;
mini-icons stay top-right symbols only. Never use `overflow: hidden`
on cells or labels.

**Multi-festival days** (two or more Tier-3; show up to 2):

```
+------------------+
| 16        [icos] |  <- symbols only
| [தை] 2           |
| மாட்டுப் பொங்கல்  |  <- stacked festival labels; no Tier-3 art
| திருவள்ளுவர் தினம்|
+------------------+
```

- Tamil month changeovers use a compact temple-green pill badge with
  white bold text (`மார்கழி`, `தை`, …).
- English/Tamil numerals and Tier 1–2 mini-icons stay bold and
  generous for print clarity.
- **5-row months:** roomier cell padding (`monthly-cell-pad`),
  English date `{typography.monthly-day}`, Tamil
  `{typography.monthly-tamil}`, mini-icons up to
  `{spacing.monthly-icon-max}`, festival art
  `{spacing.monthly-festival-art}`; plain cells show observance
  writing + tithi/nakshatra when derived.
- **6-row months (Jan, May, Oct 2027):** tighter padding
  (`monthly-cell-pad-dense`), denser type (`monthly-day-dense`,
  `monthly-tamil-dense`, `monthly-label-dense`), mini-icons at
  `{spacing.monthly-icon-dense}`, festival art
  `{spacing.monthly-festival-art-dense}`. Prefer dropping secondary
  mini-icons, then panchangam, then observance writing before
  clipping Tamil. Multi-festival cells omit Tier-3 art. Grid rows
  use `minmax(0, 1fr)` so content never overflows the sheet.
- Empty leading/trailing cells: surface fill, hairline border, no
  invented dates.
- English dates vermilion on Sundays, `govt_holiday_emblem`, and any
  `tier_3_festival`; otherwise indigo.

### Footer digest strip

Three equal framed cards with navy borders, rounded corners, and a
marigold header bar (centered bold indigo title):

1. **பண்டிகைகள் & அரசு விடுமுறைகள்** — date + Tamil name; government
   holidays show a crisp vermilion-outlined `அரசு விடுமுறை` pill
   aligned to the right of the row.
2. **விரத & சுப நாட்கள்** — 2-column grid of grouped labels; omit
   empty groups.
3. **குறியீடுகள்** — 2-column legend of mini-icons used this month.

Panels share balanced height and fill the footer without cramped
overflow or large empty voids.

## States

- Missing Hijri on some days: those days do not contribute a Hijri
  month name to the header span.
- Day with empty `icons`: cell shows English + Tamil dates only.
- Month with no festivals: festivals column shows no rows (or a
  single quiet empty state with no invented text).
- Daily sheet layout is out of this surface.

## Out of scope

Interactive month widgets, motion, a second theme, recreating daily
panchangam bands inside cells, scraped clipart.

## Open questions

None. Raster size is locked at 1800×1272 in tokens. Owner-approved
January 2027 sample layout refinements are the visual source of truth.
