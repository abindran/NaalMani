---
status: Ready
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

One composition on warm paper: header banner, weekday rule, Sun–Sat
date grid, footer digest strip. Not a dashboard. No cards in the
grid. Hierarchy comes from vermilion Sundays/holidays, temple-green
Tamil dates, indigo rules, and marigold accent rules.

### ASCII wireframe

```
+------------------------------------------------------------------+
|  ஜனவரி 2027 · JANUARY 2027                                         |
|  ஸ்ரீ பராபவ · மார்கழி – தை     |  ரஜப் – ஷஃபான்                      |
+------------------------------------------------------------------+
| ஞா | தி | செ | பு | வி | வெ | ச                                      |
+----+----+----+----+----+----+----+
|    |    |    |    |    | 1  | 2  |   <- leading empties OK
|    |    |    |    |    | ta | ta |
|    |    |    |    |    |ico |    |
+----+----+----+----+----+----+----+
| ... populated cells: EN date, TA date, mini-icons, label ...     |
+----+----+----+----+----+----+----+
| 31 |    |    |    |    |    |    |   <- trailing empties OK
+----+----+----+----+----+----+----+
| Festivals & Holidays   | Viratham & Auspicious   | Symbol Legend |
| 1 · புத்தாண்டு …        | அமாவாசை: 7              | ● அமாவாசை    |
| 15 · தைப்பொங்கல் …      | சுப முகூர்த்தம்: …       | ★ கார்த்திகை  |
+------------------------------------------------------------------+
```

### Header banner

- Line 1: Tamil `month_ta` + year · English MONTH + year.
- Line 2 left: Tamil year(s) with ஸ்ரீ prefix when traditional,
  then dual Tamil solar months spanned (`start – end`).
- Line 2 right: Hijri month names spanned (omit nulls).
- Marigold hairline under the banner; indigo ink on paper.

### Weekday rule

Seven equal columns, Sunday first: ஞாயிறு … சனி. Sunday label in
vermilion; other weekdays in primary indigo.

### Grid and cell anatomy

```
+------------------+
| 15          [ico]|  <- English day (bold); mini-icons top-right
| தை 1             |  <- Tamil month name on day-1 / changeover
| தைப்பொங்கல்       |  <- optional festival label (one line)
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
  mini-icons before clipping Tamil.
- Empty leading/trailing cells: surface fill, hairline border, no
  invented dates.
- English dates in vermilion on Sundays, days with
  `govt_holiday_emblem`, and days with any `tier_3_festival` icon;
  otherwise primary indigo.
- Tamil dates: temple green. Borders and body: primary indigo.

### Footer digest strip

Three compact columns on paper with indigo rules:

1. **Monthly Festivals & Holidays** — date + Tamil name, ascending.
2. **Viratham & Auspicious Dates** — grouped labels from the spec
   digest table; omit empty groups.
3. **Symbol Legend** — only mini-icons used this month.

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

None. Raster size is locked at 1800×1272 in tokens.
