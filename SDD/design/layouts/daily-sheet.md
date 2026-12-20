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
Zero logos keep the centered `D-M-YYYY` line. One or more logos
keep horizontal `D-M-YYYY` beside the mark cluster — never a
vertical stacked year. The quote sits under the datehead. One
ruled frame holds the identity row, the panchangam, the sunrise
bar, and the lower grid. The sidebar is இராசி பலன் over
சந்திராஷ்டமம். The lower grid places Gowri and Nalla Neram on
marigold, Soolam beside them, the rasi chart at the right, Rahu
under Gowri, and the note under the middle two columns.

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
- No wide multi-logo scatter canvas and no vertical year column.
- WHEN natural date width plus gap plus mark width exceeds the
  sheet inner width, THEN apply a uniform layout scale floored at
  `{spacing.icon-single-scale-min}` so numerals and mark stay
  in-bounds without overlap or clipping.

### Multi-logo horizontal datehead

Used when logo count is 2 or more.

- Full horizontal `D-M-YYYY` (same colors as zero-mark); year is
  one horizontal span, never a vertical stacked year.
- Marks pack into a content-sized right cluster with gap
  `{spacing.icon-single-gap}` from the date. The datehead group is
  centered; the cluster is `flex: 0 0 auto` (no space-between
  cream gulf).
- Never list all marks in one single horizontal row with empty
  cream under them. The cluster spans `{spacing.icon-canvas-height}`
  top-to-bottom beside the date numerals.
- **2 logos:** stack both marks in one vertical column (two icons,
  icon+pill, or two pills) with item clearance
  `{spacing.icon-item-clearance}`, vertically distributed across
  the cluster height so there is zero dead void underneath.
- **3–5+ logos:** balanced **2-row grid / cluster** (about 2×2 for
  3–4 logos, 2×2–3 for 5 logos), density-scaled roomy / mid /
  dense for 2 / 3–4 / 5+ icons:
  - Art marks (`tier_1_badge`, `tier_2_observance`,
    `tier_3_festival`) fill the 2-row grid cells with matching
    density art sizes and `{spacing.icon-pair-gap}` captions.
  - `tier_4_label_badge` pills and `banner_notes` form a stacked
    right column spanning both rows (`{spacing.icon-note-max}`
    wide) when present.
  - Item clearance `{spacing.icon-item-clearance}` between boxes.
  - The narrower 2-row cluster keeps `D-M-YYYY` larger / bolder.
- WHEN natural date width plus gap plus cluster width exceeds the
  sheet inner width, THEN apply a uniform layout scale floored at
  `{spacing.icon-multi-scale-min}`. IF still too wide at that
  floor, THEN shrink shrinkable pills/notes inside the cluster
  until the group fits. Captions stay fully visible with no
  clipping or ellipsis.

## States

A missing quote, Hijri date, panchangam line, time, note, chart mark,
or rasi palan leaves that slot empty. The rule, the label, and the
cell stay. The sheet does not substitute another date. A day with
empty `icons` and `banner_notes` keeps the centered datehead. A day
with one or more logos keeps horizontal `D-M-YYYY` beside its marks.

## Out of scope

Screen layout, motion, and a second theme. Scraped copyrighted
clipart for holiday marks.

## Open questions

None.
