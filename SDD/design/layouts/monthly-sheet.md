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

One composition on warm paper: header banner, marigold weekday band,
Sun–Sat date grid, footer digest strip. Not a dashboard. No cards in
the grid. Hierarchy comes from vermilion Sundays/holidays, temple-green
Tamil dates and month badges, indigo rules, and marigold accents.

### ASCII wireframe

```
+------------------------------------------------------------------+
|           ஜனவரி 2027 · JANUARY 2027  (centered)                    |
|   ஸ்ரீ பராபவ · மார்கழி – தை  |  ரஜப் – ஷஃபான்   (centered)           |
| -------------------- marigold hairline ------------------------- |
+------------------------------------------------------------------+
| ஞாயிறு | திங்கள் | செவ்வாய் | புதன் | வியாழன் | வெள்ளி | சனி |  marigold band
+----+----+----+----+----+----+----+
|    |    |    |    |    | 1  | 2  |   <- leading empties OK
|    |    |    |    |    |badge|   |
+----+----+----+----+----+----+----+
| ... cells: plain / single-festival / multi-festival ...          |
+----+----+----+----+----+----+----+
| 31 |    |    |    |    |    |    |   <- trailing empties OK
+----+----+----+----+----+----+----+
| பண்டிகைகள் & அரசு விடுமுறைகள் | விரத & சுப நாட்கள் | குறியீடுகள் |
| 1 · … [அரசு விடுமுறை]         | அமாவாசை: 7           | ● அமாவாசை  |
| 15 · தைப்பொங்கல் …            | சுப முகூர்த்தம்: …    | ★ கார்த்திகை |
+------------------------------------------------------------------+
```

### Header banner

- Line 1 centered: Tamil `month_ta` + year in primary indigo
  (`#1B2A6B`) · English MONTH + year in vermilion (`#C4352A`), e.g.
  `ஜனவரி 2027 · JANUARY 2027`.
- Line 2 centered: Tamil year(s) with ஸ்ரீ when traditional, then dual
  Tamil solar months spanned (`start – end`) in temple green
  (`#085C34`), a `|` separator, then Hijri month names spanned in
  primary indigo. Omit null Hijri months.
- Marigold (`#F6C85A`) hairline under the banner.

### Weekday rule

Seven equal columns on a marigold band, Sunday first: ஞாயிறு …
சனி. Sunday label (`ஞாயிறு`) in deep vermilion (`#8E1E16`) for AA
contrast on marigold; other weekdays in primary indigo.

### Grid and cell anatomy

**Plain days** (no Tier-3 festival):

```
+------------------+
| 15          [ico]|  <- English day top-left; Tier 1–2 mini-icons top-right
|                  |
|              ta  |  <- Tamil day bottom-right (temple green)
+------------------+
```

**Single-festival days** (exactly one Tier-3 festival):

```
+------------------+
| 15          [ico]|  <- English day; mini-icons top-right
| தை 1             |  <- Tamil date tucked under English on the left
|      [art]       |  <- small Tier-3 festival illustration centered
|   தைப்பொங்கல்     |  <- Tamil festival label under the art
+------------------+
```

**Multi-festival days** (two or more Tier-3 festivals; show up to 2):

```
+------------------+
| 16        [icos] |  <- mini-icons slightly scaled to avoid collision
| தை 2             |  <- Tamil date under English
| மாட்டுப் பொங்கல்  |  <- stacked Tamil festival labels (no Tier-3 art)
| திருவள்ளுவர் தினம்|
+------------------+
```

- **5-row months:** roomier cell padding (`monthly-cell-pad`),
  English date `{typography.monthly-day}`, Tamil
  `{typography.monthly-tamil}`, mini-icons up to
  `{spacing.monthly-icon-max}`.
- **6-row months (Jan, May, Oct 2027):** tighter padding
  (`monthly-cell-pad-dense`), slightly smaller type
  (`monthly-day-dense`, `monthly-tamil-dense`,
  `monthly-label-dense`), mini-icons at
  `{spacing.monthly-icon-dense}`. Prefer dropping secondary
  mini-icons before clipping Tamil; multi-festival cells omit
  Tier-3 art and may scale mini-icons further.
- Empty leading/trailing cells: surface fill, hairline border, no
  invented dates.
- English dates in vermilion on Sundays, days with
  `govt_holiday_emblem`, and days with any `tier_3_festival` icon;
  otherwise primary indigo.
- Tamil dates: temple green. On Gregorian day 1 and every Tamil day
  1 changeover, a temple-green Tamil month badge (e.g. `மார்கழி`,
  `தை`) prints with the Tamil day.
- Borders and body: primary indigo.

### Footer digest strip

Three compact columns on paper with indigo rules and Tamil titles:

1. **பண்டிகைகள் & அரசு விடுமுறைகள்** — date + Tamil name ascending;
   government-holiday days also show an `அரசு விடுமுறை` pill tag.
2. **விரத & சுப நாட்கள்** — grouped labels from the spec digest
   table; omit empty groups.
3. **குறியீடுகள்** — only mini-icons actually used this month,
   crisp and unclipped (icon + Tamil name).

Footer type uses `{typography.monthly-footer}`. On 6-row months the
footer may compress line height but must stay legible; never overlap
the grid.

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
