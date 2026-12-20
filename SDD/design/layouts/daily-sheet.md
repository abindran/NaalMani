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
  `{spacing.icon-canvas-top}` down toward the motto. Items span
  88–95% of that width and height so no large cream void sits beside
  `DD-M` or `2027`.
- **Density-scaled editorial composition** (fewer items = bolder
  scale; group by meaning; organic stagger; ISO-date seeded
  micro-offsets). Art sizes use roomy / mid / dense tokens for
  1–2 / 3–4 / 5+ icons:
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
