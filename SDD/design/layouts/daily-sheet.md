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
`header.datehead`. Logo count is `len(icons) + len(banner_notes)`.
Zero logos keep the centered `D-M-YYYY` line. Exactly one logo
keeps horizontal `D-M-YYYY` beside that single mark. Two or more
logos use the classic Tamil banner: left `DD-M`, an open 2D center
artwork canvas, and a far-right stacked year. The quote sits under
the datehead. One ruled frame holds the identity row, the
panchangam, the sunrise bar, and the lower grid. The sidebar is
இராசி பலன் over சந்திராஷ்டமம். The lower grid places Gowri and
Nalla Neram on marigold, Soolam beside them, the rasi chart at the
right, Rahu under Gowri, and the note under the middle two columns.

### Zero-mark datehead

When logo count is 0, keep the centered horizontal `D-M-YYYY`
datehead from before holiday icons.

### Single-logo datehead

Used when logo count is exactly 1 (one icon, or one banner note).

- Full horizontal `D-M-YYYY` with the same day / hyphen / month /
  year colors as the zero-mark datehead; year is one horizontal
  span, never a vertical stack.
- Single mark sits beside the date with gap
  `{spacing.icon-single-gap}`, optically centered with the
  numerals; mark uses roomy density art/pill sizing.
- No wide multi-logo scatter canvas and no `{spacing.year-stack}`
  column.
- WHEN natural date width plus gap plus mark width exceeds the
  sheet inner width, THEN apply a uniform layout scale floored at
  `{spacing.icon-single-scale-min}` so numerals and mark stay
  in-bounds without overlap or clipping.

### Classic banner datehead

Used when logo count is 2 or more.

- Left: `{typography.date}` day (vermilion) and month (temple green)
  with a `{color.hyphen}` hyphen between; no trailing hyphen.
- Far right: four year digits stacked top-to-bottom in
  `{colors.primary}`, sized by `{spacing.year-stack}`.
- Center canvas: left edge = actual `DD-M` width +
  `{spacing.icon-canvas-breath}`; right edge =
  `{spacing.icon-canvas-breath}` before the year stack; height =
  `{spacing.icon-canvas-height}` from
  `{spacing.icon-canvas-top}` down toward the motto. Items span
  88–95% of that width and height so no large cream void sits beside
  `DD-M` or `2027`.
- **Density-scaled editorial composition** (fewer items = bolder
  scale; group by meaning; organic stagger; ISO-date seeded
  micro-offsets). Art sizes use roomy / mid / dense tokens for
  2 / 3–4 / 5+ icons on multi-logo days:
  - Left pocket near `DD-M`: `tier_1_badge` micro-badges
    (`{spacing.icon-badge-roomy}` / `{spacing.icon-badge-mid}` /
    `{spacing.icon-badge-dense}` art, matching caption tokens,
    pair gap `{spacing.icon-pair-gap}`).
  - Central field: `tier_3_festival` heroes
    (`{spacing.icon-hero-roomy}` / `{spacing.icon-hero-mid}` /
    `{spacing.icon-hero-dense}`) and `tier_2_observance`
    (`{spacing.icon-observance-roomy}` /
    `{spacing.icon-observance-mid}` /
    `{spacing.icon-observance-dense}`), unboxed, tight-cropped SVG
    viewBoxes so visible ink fills the art box.
  - Right/lower pocket: `tier_4_label_badge` pills and
    `banner_notes` callouts (bold stacked block,
    `{spacing.icon-note-max}` wide) that fill the right column on
    single-hero days.
  - Item clearance `{spacing.icon-item-clearance}` between boxes.
- Captions stay tightly paired under their graphic. No clipping or
  ellipsis.

## States

A missing quote, Hijri date, panchangam line, time, note, chart mark,
or rasi palan leaves that slot empty. The rule, the label, and the
cell stay. The sheet does not substitute another date. A day with
empty `icons` and `banner_notes` keeps the centered datehead. A day
with exactly one logo keeps horizontal `D-M-YYYY` beside that mark.

## Out of scope

Screen layout, motion, and a second theme. Scraped copyrighted
clipart for holiday marks.

## Open questions

None.
