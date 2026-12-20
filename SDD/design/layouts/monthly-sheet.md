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

Every populated cell uses one 3-row CSS grid:
`grid-template-rows: auto minmax(0, 1fr) auto`.

**Row 1 — top bar (all layouts):**

```
| 15                 [தை] 1 |  <- English left; badge + Tamil right
|                      [ico]|  <- leftover mini-icons under Tamil date
```

**Plain / observance days:**

```
| 3                    19 |
| [ico] சர்வ ஏகாதசி        |  <- middle: symbol + Tamil writing
| விசாகம்                 |  <- bottom strip: nakshatra
| ஏகாதசி                  |  <- bottom strip: tithi
```

With 3+ observance rows, the bottom strip collapses to one inline
line: `nakshatra · tithi`. Tier-4 rows without an icon share the same
text column as icon labels (`grid-template-columns: icon | 1fr`).

**Single-festival days:**

```
| 15          [தை] 1 [ico]|  <- symbols only for Tier 1–2
|         [art]           |  <- festival-body spans rows 2–4
|      தைப்பொங்கல்         |  <- text-wrap: balance; art min-height
```

**Multi-festival days:**

```
| 16               2 [ico]|
|   மாட்டுப் பொங்கல்       |
|   திருவள்ளுவர் தினம்     |
```

- Deduplicate displayed labels (NFC, strip ZW chars, collapse space;
  exact match) in order Tier-3 > Tier 1–2 > Tier-4 > tithi >
  nakshatra before caps.
- **5-row months:** roomier type/pad via base monthly tokens.
- **6-row months (Jan, May, Oct 2027):** denser `*Dense` tokens via
  `.monthly-sheet.is-dense` CSS custom properties. Grid rows use
  `minmax(0, 1fr)`.
- Empty leading/trailing cells: surface fill, hairline border, no
  invented dates.
- English dates vermilion on Sundays, `govt_holiday_emblem`, and any
  `tier_3_festival`; otherwise indigo.
- Bottom clearance ≥ `monthlyLabelClearance` (6px). Never
  `overflow: hidden` on cells or labels.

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
- Day with empty `icons`: cell shows English + Tamil dates and the
  panchangam strip when derivable.
- Month with no festivals: festivals column shows no rows (or a
  single quiet empty state with no invented text).
- Daily sheet layout is out of this surface.

## Out of scope

Interactive month widgets, motion, a second theme, recreating full
daily tear-off bands inside cells, scraped clipart.

## Open questions

None. Raster size is locked at 1800×1272 in tokens. Owner-approved
January 2027 sample layout refinements are the visual source of truth.
