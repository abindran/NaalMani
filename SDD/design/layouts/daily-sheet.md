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

The page ground is paper. The Gregorian date numerals sit in
`header.datehead`, centered, with optional holiday and observance
icons in two side zones that never cover the numerals. The quote
sits under the datehead. One ruled frame holds the identity row,
the panchangam, the sunrise bar, and the lower grid. The sidebar is
இராசி பலன் over சந்திராஷ்டமம். The lower grid places Gowri and
Nalla Neram on marigold, Soolam beside them, the rasi chart at the
right, Rahu under Gowri, and the note under the middle two columns.

### Datehead icon zones

Left zone: from `{spacing.icon-zone-left}` to the date block minus
`{spacing.icon-clearance}`. Right zone: from the date block plus
`{spacing.icon-clearance}` to `{spacing.icon-zone-right}`.
Tier-1 badges fill the left zone first (44–56px, stack up to three).
Tiers 2–4 fill the right zone first. Overflow spills to the opposite
zone. At most two items per row per side. Icons stay out of the
quote and the ruled frame. Banner notes sit under the icon group or
centered under the date without covering numerals.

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
