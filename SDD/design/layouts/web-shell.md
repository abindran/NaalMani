---
status: Ready
---

# Design spec: Web shell

This file holds the design contract for the public calendar site.
Daily view behavior from `003` stays; Monthly view contracts here
land with feature `005`. Follow [design source](../README.md) and
[DESIGN.md](../DESIGN.md).

## Tokens used

Color, type, spacing, radius, breakpoint, and z-index come from
`SDD/design/tokens/sheet.json`. Web-specific sizes use the `web*`
keys for navigation chrome and the cream navy sheet frame. Print
sheet sizes stay for the PNG renderer that builds each day's sheet
image. The outer canvas uses `--color-page` (`#FFFFFF`). The framed
sheet uses `--color-paper` fill, `--color-primary` border,
`--space-webFrameLine`, `--space-webFramePad` /
`--space-webFramePadLg`, and `--radius-webFrame`.

## Structure

Root `/` redirects to a day. Each day page is `/YYYY-MM-DD/`. The
page is a single column on a pure white canvas: a தினசரி /
மாதாந்திரம் (Daily / Monthly) view toggle, nav, optional fallback
cue, then the framed sheet image. Max content width uses
`--space-webMax`. Frame padding is even on desktop and slightly
tighter on mobile with no horizontal overflow.

In Daily view, nav is previous / date picker / next for civil days.
The image is `/images/YYYY-MM-DD.webp`. Day bands live inside that
image, not as a second HTML layout.

In Monthly view, nav is previous month / month picker / next month
for `2027-01`…`2027-12`, plus download/print. The image is
`/monthly/2027-MM.webp` from the monthly renderer. Deep links
`#monthly/2027-MM` and `?view=monthly&month=2027-MM` open Monthly
view for that month.

## States

- Previous on `2027-01-01` and Next on `2027-12-31` are inert in
  Daily view.
- Previous on `2027-01` and Next on `2027-12` are inert in Monthly
  view.
- Fallback cue shows only when `?fallback=1` is present on a day
  page.
- A missing day or monthly image path is a build failure; the site
  does not invent a substitute.

## Out of scope

Print PNG capture internals beyond calling the renderer. A second
theme. Motion beyond page navigation and swipe. An interactive
month scheduler.

## Open questions

None.
