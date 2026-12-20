---
status: Approved
---

# Spec: Single-logo horizontal year datehead

This file holds the contract for daily datehead layout modes by
logo count. Follow [workflow](../../_shared/workflow.md).

## Source PRD

`SDD/prd/008-single-logo-horizontal-year/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-HEAD-001

WHEN a daily sheet datehead is built, the system shall choose the
layout from the logo count `len(icons) + len(banner_notes)`:

- **0 logos:** Keep the existing centered horizontal `D-M-YYYY`
  datehead with no icon banner and no year stack.
- **Exactly 1 logo:** Keep the full horizontal `D-M-YYYY` (day
  vermilion, hyphen near-black, month temple green, year primary
  as one horizontal year span). Place the single mark (one icon
  with art+caption, or one tier-4 pill, or one banner note) cleanly
  beside that date string. Do **not** emit a vertical year stack
  (`2/0/2/7`). Do **not** open the wide multi-logo artwork canvas
  that stretches between `D-M` and a stacked year.
- **2 or more logos:** Keep full horizontal `D-M-YYYY` beside a
  content-sized multi-logo cluster per
  `SDD/specs/009-all-horizontal-year-datehead/spec.md`
  (`REQ-HEAD-003`) — no vertical year stack.

Tokens and narrative come from `SDD/design/DESIGN.md`,
`SDD/design/layouts/daily-sheet.md`, and
`SDD/design/tokens/sheet.json`.

- Given a day with `icons: []` and `banner_notes: []`
- When the datehead HTML is built
- Then the header uses centered horizontal `D-M-YYYY` and has no
  `year-stack` and no `icon-banner`
- Given a day with exactly one icon and no banner notes (for
  example `2027-01-03`)
- When the datehead HTML is built
- Then the header contains horizontal `D-M-YYYY` (a single year
  span `2027`), contains the one icon mark, and does not contain
  `year-stack`
- Given a day with exactly one tier-4 pill and no other marks (for
  example `2027-10-30`)
- When the datehead HTML is built
- Then the header keeps horizontal `D-M-YYYY` beside that pill and
  has no `year-stack`
- Given a day with two or more icons or notes (for example
  `2027-12-11` or `2027-10-28`)
- When the datehead HTML is built
- Then the header keeps horizontal `D-M-YYYY` with no `year-stack`
  (see `REQ-HEAD-003`)

### REQ-HEAD-002

WHEN the datehead uses the exactly-one-logo mode, the system shall
scale and position the horizontal `D-M-YYYY` and the single mark so
they fit the sheet inner width with balanced breathing room
(`{spacing.icon-single-gap}` between date and mark). Widest
two-digit day and month dates (`28-10-2027`, `24-11-2027`,
`30-12-2027`, and peers) plus the widest single icon label or
widest single pill MUST show zero bounding-box overlap, zero
clipping of numerals or mark text, and no large empty canvas gulf
between `D-M` and a stacked year. Vertical alignment keeps the
mark optically centered with the date numerals inside the
datehead. IF the natural widths exceed the sheet inner width,
THEN the system shall apply a uniform layout scale (floor
`{spacing.icon-single-scale-min}`) so both date and mark remain
fully visible.

- Given `2027-01-03` (narrow `3-1-2027` + one observance)
- When the single-logo datehead is measured
- Then horizontal year is used, the mark sits beside the date with
  `{spacing.icon-single-gap}`, and the mark box does not overlap
  the date box
- Given `2027-10-30` (wide `30-10-2027` + widest single pill)
- When the single-logo datehead is measured
- Then both the full horizontal date and the pill fit in-bounds
  with no overlap and no clipping
- Given every 2027 day whose logo count is exactly 1
- When layout boxes are checked
- Then date and mark axis-aligned boxes do not overlap

## Out of scope

Multi-logo cluster layout details (owned by
`009-all-horizontal-year-datehead`). Zero-logo visual changes.
Panchangam, quote, rasi, and ruled-frame bands. Years other than
2027.

## Open questions

None. Owner approved the one-logo horizontal-year behavior
end-to-end.

`status` values and transitions: [workflow](../../_shared/workflow.md).
