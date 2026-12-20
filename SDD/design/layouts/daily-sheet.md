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
datehead uses the classic Tamil banner: left `DD-M`, a wide center
artwork band, and a far-right stacked year. On days with neither
icons nor banner notes, the datehead stays the pre-feature centered
`D-M-YYYY` line. The quote sits under the datehead. One ruled frame
holds the identity row, the panchangam, the sunrise bar, and the
lower grid. The sidebar is இராசி பலன் over சந்திராஷ்டமம். The lower
grid places Gowri and Nalla Neram on marigold, Soolam beside them,
the rasi chart at the right, Rahu under Gowri, and the note under
the middle two columns.

### Classic banner datehead

Used when `icons` or `banner_notes` is non-empty.

- Left: `{typography.date}` day (vermilion) and month (temple green)
  with a `{color.hyphen}` hyphen between; no trailing hyphen.
- Far right: four year digits stacked top-to-bottom in
  `{colors.primary}`, sized by `{spacing.year-stack}` so the stack
  spans the banner height.
- Center canvas: `{spacing.icon-banner-min}`–`{spacing.icon-banner-max}`
  wide by `{spacing.icon-canvas-height}` tall between the month and
  the year stack, with `{spacing.icon-clearance}` from both numeral
  groups. Use the wider canvas on 1-digit `DD-M` days and the
  narrower canvas on 2-digit days.
- Icons scatter organically across the canvas (`x` and `y` vary;
  not one baseline) in tier order 1→4. Placement is seeded from the
  ISO date. Boxes use `{spacing.icon-scatter-gap}` between items and
  `{spacing.icon-scatter-pad}` from canvas edges. Tier-1 badges
  44–56px, unboxed tier-2/3 illustrations 95–135px, tier-4 pills up
  to 260px (≤2 wrapped lines), each with a full Tamil caption.
- Banner notes sit in a reserved collision-free strip on the canvas
  above the quote.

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
