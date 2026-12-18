---
status: Draft
---

# Design spec: Daily sheet

This file holds the design contract for the tear-off sheet.
Follow [design source](../README.md) and [DESIGN.md](../DESIGN.md).

## Tokens used

Color, type, spacing, and radius come from `SDD/design/tokens/sheet.json`.
The narrative names live in `SDD/design/DESIGN.md`.

## Structure

The page ground is paper. The date numerals and the quote sit above
one ruled frame. The frame's main column is the identity row, the
panchangam, the sunrise bar, and the lower grid. The sidebar is
இராசி பலன் over சந்திராஷ்டமம். The lower grid places Gowri and
Nalla Neram on marigold, Soolam beside them, the rasi chart at the
right, Rahu under Gowri, and the note under the middle two columns.

## States

A missing quote, Hijri date, panchangam line, time, note, chart mark,
or rasi palan leaves that slot empty. The rule, the label, and the
cell stay. The sheet does not substitute another date.

## Out of scope

Screen layout, motion, and a second theme.

## Open questions

None.
