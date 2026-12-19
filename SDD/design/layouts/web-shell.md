---
status: Ready
---

# Design spec: Web shell

This file holds the design contract for the public daily calendar
site. Follow [design source](../README.md) and [DESIGN.md](../DESIGN.md).

## Tokens used

Color, type, spacing, radius, breakpoint, and z-index come from
`SDD/design/tokens/sheet.json`. Web-specific sizes use the `web*`
keys for navigation chrome. Print sheet sizes stay for the PNG
renderer that builds each day's sheet image.

## Structure

Root `/` redirects to a day. Each day page is `/YYYY-MM-DD/`. The
page is a single column on paper: nav, optional fallback cue, then
the pre-rendered tear-off sheet image for that day at
`/images/YYYY-MM-DD.webp`. Max content width uses `--space-webMax`.
The image keeps the print sheet aspect ratio and scales to the
column width. The sheet bands, rasi chart, and sidebar live inside
the image, not as a second HTML layout.

## States

- Previous on `2027-01-01` and Next on `2027-12-31` are inert.
- Fallback cue shows only when `?fallback=1` is present.
- A missing image path is a build failure; the site does not invent
  a substitute day.

## Out of scope

Print PNG capture internals beyond calling the renderer. A second
theme. Motion beyond page navigation and swipe.

## Open questions

None.
