---
status: Ready
---

# Design spec: Daily sheet

This file holds the design contract for the tear-off sheet.
Follow [design source](../README.md) and [DESIGN.md](../DESIGN.md).

## Tokens used

Color, type, spacing, and radius come from `SDD/design/tokens/sheet.json`.
The narrative names live in `SDD/design/DESIGN.md`.

## Structure

The page ground is paper. The Gregorian date sits in
`header.datehead`. On days with holiday icons or banner notes, the
datehead uses the classic Tamil banner: left `DD-M`, an open 2D
center artwork canvas, and a far-right stacked year. On days with
neither icons nor banner notes, the datehead stays the pre-feature
centered `D-M-YYYY` line. The quote sits under the datehead. One
ruled frame holds the identity row, the panchangam, the sunrise
bar, and the lower grid. The sidebar is இராசி பலன் over
சந்திராஷ்டமம். The lower grid places Gowri and Nalla Neram on
marigold, Soolam beside them, the rasi chart at the right, Rahu
under Gowri, and the note under the middle two columns.

### Classic banner datehead

Used when `icons` or `banner_notes` is non-empty.

- Left: `{typography.date}` day (vermilion) and month (temple green)
  with a `{color.hyphen}` hyphen between; no trailing hyphen.
- Far right: four year digits stacked top-to-bottom in
  `{colors.primary}`, sized by `{spacing.year-stack}`.
- Center canvas: left edge = actual `DD-M` width +
  `{spacing.icon-canvas-breath}`; right edge =
  `{spacing.icon-canvas-breath}` before the year stack; height =
  `{spacing.icon-canvas-height}` from
  `{spacing.icon-canvas-top}` down toward the motto.
- **Tiered editorial composition** (group by meaning; organic
  stagger inside pockets; ISO-date seeded micro-offsets):
  - Left pocket near `DD-M`: `tier_1_badge` micro-badges
    (`{spacing.icon-badge-min}`–`{spacing.icon-badge-max}` art,
    `{typography.icon-caption-badge}`, pair gap
    `{spacing.icon-pair-gap}`).
  - Central-right field: `tier_3_festival` heroes
    (`{spacing.icon-hero-min}`–`{spacing.icon-hero-max}`, or
    `{spacing.icon-hero-dense}` when 2+ heroes on a 2-digit date)
    and `tier_2_observance`
    (`{spacing.icon-observance-min}`–`{spacing.icon-observance-max}`),
    unboxed, with matching caption sizes and
    `{spacing.icon-pair-gap}`.
  - Right/lower pocket: `tier_4_label_badge` pills and
    `banner_notes` callouts (compact stacked block,
    `{spacing.icon-note-max}` wide).
  - Item clearance `{spacing.icon-item-clearance}` between boxes.
- Captions stay tightly paired under their graphic. No clipping or
  ellipsis.

### Zero-mark datehead

When both `icons` and `banner_notes` are empty, keep the centered
horizontal `D-M-YYYY` datehead from before holiday icons.

## States

A missing quote, Hijri date, panchangam line, time, note, chart mark,
or rasi palan leaves that slot empty. The rule, the label, and the
cell stay. The sheet does not substitute another date. A day with
empty `icons` and `banner_notes` keeps the datehead looking as it
did before holiday icons.

## Out of scope

Screen layout, motion, and a second theme. Scraped copyrighted
clipart for holiday marks.

## Open questions

None.
