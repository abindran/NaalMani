---
status: Approved
supersedes:
  - SDD/prd/008-single-logo-horizontal-year/prd.md
---

# PRD: All-horizontal year datehead

## Problem

On 2027 daily sheets with two or more holiday marks (icons and/or
text pills), the datehead still collapses the year into a far-right
vertical stacked `2/0/2/7` beside a wide scatter canvas. After
single-logo days already keep full horizontal `D-M-YYYY`, multi-logo
days look inconsistent and waste cream space that the year no longer
needs to surrender.

## Users

People who read a 2027 Tamil daily sheet (print PNG or web WebP),
and operators who maintain the renderer, design tokens, tests, and
`web/images/` rebuild.

## Goals

- Keep full horizontal `D-M-YYYY` on every 2027 day — including
  every multi-logo day (2, 3, 4, and 5+ logos) — with zero vertical
  stacked year.
- Arrange multi-logo marks in a crisp right-side cluster beside the
  date that fills the datehead height (no single-line icon row with
  empty cream underneath; 2 logos stack vertically; 3–5+ use a
  balanced 2-row grid so `D-M-YYYY` stays larger).
- Preserve 0-logo and 1-logo datehead layouts byte-identical
  (SHA-256 unchanged for those WebPs when inputs are unchanged).
- Keep SDD design, tokens, spec, and renderer strictly in sync;
  rebuild affected multi-logo 2027 WebP sheets; lock all 365 days
  with non-overlap tests.

## Non-goals

- Changing zero-logo or one-logo datehead appearance.
- Changing panchangam, quote, rasi, or ruled-frame bands.
- Years other than 2027.
- Scraping or replacing icon artwork.

## Changes

- `REQ-HEAD-001` changed. Logo-count modes: 0 keeps centered
  horizontal `D-M-YYYY`; 1+ keep horizontal `D-M-YYYY` beside the
  logo cluster (no year stack for any logo count).
- `REQ-HEAD-003` added. Multi-logo (2+) days keep horizontal
  `D-M-YYYY`, pack logos in a content-sized right cluster with
  balanced margins, scale within readable Sivakasi proportions
  (floor `{spacing.icon-multi-scale-min}`), and guarantee zero
  overlap / clipping / motto collision for all 365 days of 2027.
- `REQ-ICON-008` changed (in
  `SDD/specs/004-sheet-holiday-icons/spec.md`). Classic vertical
  year stack is removed for multi-logo days; artwork sits in the
  horizontal-year multi-logo cluster per `REQ-HEAD-003`.
- `REQ-HEAD-002` unchanged. Single-logo fit rules stay as shipped
  in `008-single-logo-horizontal-year`.

### 2027 multi-logo audit (source for Goals)

| Logos | Days |
| --- | ---: |
| 0 | 94 |
| 1 | 139 |
| 2 | 85 |
| 3 | 33 |
| 4 | 7 |
| 5 | 7 |
| **2+ (rebuild)** | **132** |

Named wide / dense fixtures: `2027-01-01` (2 icons),
`2027-01-14` (1 festival + 1 pill), `2027-01-15` (4 icons + note),
`2027-10-28` / `2027-10-29`, November 2-logo pill pairs, and
`2027-12-11` (3 art icons + 2 pills).

Owner approval (end-to-end): "Can we do the same for more than one
logo too" — approved end-to-end; do not stop at intermediate
PRD/Spec gates; keep SDD and code strictly in sync and open a clean
PR against `main`, do not merge.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
