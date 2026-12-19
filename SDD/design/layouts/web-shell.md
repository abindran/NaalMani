---
status: Delivered
---

# Design spec: Web shell

This file holds the design contract for the public daily calendar
site. Follow [design source](../README.md) and [DESIGN.md](../DESIGN.md).

## Tokens used

Color, type, spacing, radius, breakpoint, and z-index come from
`SDD/design/tokens/sheet.json`. Web-specific sizes use the `web*`
keys. Print sheet sizes stay for the PNG renderer.

## Structure

Root `/` redirects to a day. Each day page is `/YYYY-MM-DD/`. The
page is a single column on paper: nav, optional fallback cue, date
numerals, quote, identity, summary, strip, neram boxes, soolam row,
raahu row, note, South Indian rasi chart, rasi palan, Chandirashtamam.
Max content width uses `--space-webMax`. The chart is a 4 by 4 grid
with an open center.

## States

- Missing fields leave empty slots.
- Previous on `2027-01-01` and Next on `2027-12-31` are inert.
- Fallback cue shows only when `?fallback=1` is present.

## Out of scope

Print PNG capture. A second theme. Motion beyond page navigation.

## Open questions

None.
