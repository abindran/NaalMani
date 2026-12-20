---
status: Approved
---

# Spec: All-horizontal year datehead

This file holds the contract for horizontal `D-M-YYYY` on every
daily datehead, including multi-logo days. Follow
[workflow](../../_shared/workflow.md).

## Source PRD

`SDD/prd/009-all-horizontal-year-datehead/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-HEAD-001

WHEN a daily sheet datehead is built, the system shall choose the
layout from the logo count `len(icons) + len(banner_notes)`:

- **0 logos:** Keep the existing centered horizontal `D-M-YYYY`
  datehead with no icon banner and no year stack.
- **Exactly 1 logo:** Keep the full horizontal `D-M-YYYY` beside
  the single mark per `REQ-HEAD-002` (no year stack).
- **2 or more logos:** Keep the full horizontal `D-M-YYYY` (day
  vermilion, hyphen near-black, month temple green, year primary
  as one horizontal year span). Place all marks in a content-sized
  right-side cluster per `REQ-HEAD-003`. Do **not** emit a vertical
  year stack (`2/0/2/7`). Do **not** open a flex-grown canvas that
  stretches between `D-M` and a stacked year.

Tokens and narrative come from `SDD/design/DESIGN.md`,
`SDD/design/layouts/daily-sheet.md`, and
`SDD/design/tokens/sheet.json`.

- Given a day with `icons: []` and `banner_notes: []`
- When the datehead HTML is built
- Then the header uses centered horizontal `D-M-YYYY` and has no
  `year-stack` and no `icon-banner`
- Given a day with exactly one icon (for example `2027-01-03`)
- When the datehead HTML is built
- Then the header keeps horizontal `D-M-YYYY` beside that mark and
  has no `year-stack`
- Given a day with two or more logos (for example `2027-01-01`,
  `2027-01-14`, or `2027-12-11`)
- When the datehead HTML is built
- Then the header contains horizontal `D-M-YYYY` (a single year
  span `2027`), contains every mark, and does not contain
  `year-stack`
- Given every 2027 day
- When the datehead HTML is built
- Then no day emits `year-stack`

### REQ-HEAD-003

WHEN the datehead uses the multi-logo (2+) horizontal-year mode,
the system shall:

1. Place bold horizontal `D-M-YYYY` on the left of a centered
   datehead group and pack all icons / pills / banner notes into a
   content-sized right cluster (flex `0 0 auto`, not a
   space-between gulf). Gap between date and cluster is
   `{spacing.icon-single-gap}`.
2. Do **not** list all marks in one single horizontal row that
   leaves a large empty cream void under the icons. The cluster
   MUST span the vertical height of the datehead (top-to-bottom
   of the date numerals / `{spacing.icon-canvas-height}`) with
   clean breathing room above the motto and table border.
3. For **2 logos**, stack the two marks in one vertical column
   (or size and vertically distribute them across the full
   datehead height) so there is zero dead vertical void under
   them. Two pills stack; icon+pill stacks; two icons stack or
   fill height with balanced clearance.
4. For **3–5+ logos** (including `2027-12-11` and `2027-10-28`),
   arrange marks in a **balanced 2-row grid / cluster** (about
   2×2 for 3–4 logos, 2×2–3 for 5 logos). Keep editorial order:
   badges and heroes/observances fill the grid cells; pills and
   banner notes form a stacked right column spanning both rows
   when present. Density stays roomy / mid / dense for
   2 / 3–4 / 5+ icons. Because the 2-row cluster is narrower,
   `D-M-YYYY` stays larger and closer to full Sivakasi scale.
5. Scale the whole date+cluster group uniformly when natural width
   exceeds the sheet inner width, floored at
   `{spacing.icon-multi-scale-min}`, so date numerals stay
   prominent and readable. IF a day still cannot fit at that floor
   with natural mark sizes, THEN shrink shrinkable pills/notes
   inside the cluster until the group fits — never clip numerals,
   marks, or the Tamil motto, and never overlap axis-aligned boxes.
6. Guarantee for every 2027 day: zero vertical-year elements; zero
   overlap among the date box, every icon/pill/note box, and the
   sheet side margins; every mark fully in-bounds inside the
   cluster canvas height `{spacing.icon-canvas-height}`; no
   single-line-only packing for logo count ≥ 2.

- Given `2027-01-01` (narrow `1-1-2027` + two micro-badges)
- When the multi-logo datehead is measured
- Then horizontal year is used, both badges stack or fill the
  cluster height (not a top-pinned single row), and there is no
  `year-stack`
- Given `2027-01-14` (`14-1-2027` + festival + pill)
- When the multi-logo datehead is measured
- Then the two marks stack vertically beside the date with no
  empty void under them
- Given `2027-10-28` and `2027-12-11`
- When the multi-logo datehead is measured
- Then marks use a 2-row cluster (not one horizontal row), date
  scale is ≥ `{spacing.icon-multi-scale-min}`, and boxes do not
  overlap
- Given every 2027 day whose logo count is 2 or more
- When layout boxes are checked
- Then the date box does not overlap any mark box, mark boxes do
  not overlap each other (item clearance), the cluster height
  span is > 40% of `{spacing.icon-canvas-height}`, and HTML has
  no `year-stack`

## Out of scope

Zero-logo and one-logo visual changes. Panchangam, quote, rasi,
and ruled-frame bands. Years other than 2027.

## Open questions

None. Owner approved multi-logo horizontal-year behavior
end-to-end. Extreme dense+wide days scale within
`{spacing.icon-multi-scale-min}` with pill/note shrink — no day
requires a vertical year fallback.

`status` values and transitions: [workflow](../../_shared/workflow.md).
