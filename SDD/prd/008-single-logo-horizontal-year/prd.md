---
status: Approved
supersedes: []
---

# PRD: Single-logo horizontal year datehead

## Problem

On 2027 daily sheets with exactly one holiday mark (one icon or one
text pill), the datehead still switches to the compact classic
banner: left `D-M`, a wide open artwork canvas, and a far-right
vertical stacked `2/0/2/7`. That leaves a large cream gulf beside a
single mark. The year does not need to collapse when only one logo
is present.

## Users

People who read a 2027 Tamil daily sheet (print PNG or web WebP),
and operators who maintain the renderer, design tokens, tests, and
`web/images/` rebuild.

## Goals

- Keep full horizontal `D-M-YYYY` when a day has exactly one logo
  (one icon or one pill / banner note), placed cleanly alongside
  that single mark with balanced breathing room and no vertical
  year stack.
- Preserve the zero-logo centered `D-M-YYYY` banner unchanged.
- Preserve the two-or-more-logo classic `D-M` + vertical year
  layout and all multi-logo clearance guarantees (including
  `2027-12-11`).
- Keep SDD design, tokens, spec, and renderer strictly in sync;
  rebuild affected 2027 WebP sheets; lock behavior with tests.

## Non-goals

- Changing multi-logo (≥2) classic banner geometry beyond keeping
  it as today.
- Changing zero-logo datehead appearance.
- Changing panchangam, quote, rasi, or ruled-frame bands.
- Years other than 2027.
- Scraping or replacing icon artwork.

## Changes

- `REQ-HEAD-001` added. Datehead logo-count modes: 0 keeps
  centered horizontal `D-M-YYYY`; exactly 1 keeps horizontal
  `D-M-YYYY` beside the single logo (no year stack); 2 or more
  keep compact `D-M` + vertical year.
- `REQ-HEAD-002` added. Single-logo days scale and position so the
  widest `DD-MM-YYYY` dates plus the widest single icon or pill
  have zero overlap, zero clipping, and balanced whitespace.
- `REQ-ICON-008` changed (in
  `SDD/specs/004-sheet-holiday-icons/spec.md`). Classic stacked-year
  banner applies only when logo count (icons + banner notes) is
  two or more; one-logo days follow `REQ-HEAD-001`.
- `REQ-ICON-009` changed. A day with exactly one banner note and
  no icons uses the single-logo horizontal `D-M-YYYY` datehead.

Owner approval (end-to-end): "In the daily calendar if there is
[only] one logo. There is no need for that much space the year can
be displayed as normal with that one logo" — approved end-to-end;
do not stop at intermediate PRD/Spec gates; keep SDD and code
strictly in sync and open a clean PR against `main`, do not merge.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
