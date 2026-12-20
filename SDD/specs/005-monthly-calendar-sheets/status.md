---
status: Ready
---

# Status

File: `SDD/specs/005-monthly-calendar-sheets/status.md`.

`status` values and transitions: [workflow](../../_shared/workflow.md).

## Phase

Current phase: Review the PRD

In Review — Awaiting Owner Approval.

PRD, Spec, Plan, and Design are Ready for owner approval together in
this SDD-only package. Implementation must not start until those
gates are Approved.

## Approvals

| Date | Gate | Owner's words |
| --- | --- | --- |
| | | |

## Review

### Document review (PRD, Spec, Plan, Design)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Should-fix | `prd.md` / `spec.md` REQ-MONTH-010 | Dec grouped with 6-row months | Dec kept as dense 5-row screenshot; only Jan/May/Oct are 6-row. |
| Should-fix | `spec.md` REQ-MONTH-005 | Vermilion via summary `அரசு விடுமுறை` | Icon-only: Sunday / `govt_holiday_emblem` / `tier_3_festival`. |
| Should-fix | `prd.md` / `spec.md` REQ-MONTH-001 | Claimed unused `banner_notes` input | Dropped; monthly derivation uses day `icons` + catalog. |
| Should-fix | `layouts/monthly-sheet.md` / `DESIGN.md` / `prd.md` | Vermilion text lagged Spec festival rule | Aligned to Sunday + emblem + Tier-3. |
| Nit | `layouts/monthly-sheet.md` wireframe | English “New Year” / uneven weekday labels | Tamil festival sample; short `ச` weekday. |
| Nit | `layouts/web-shell.md` | Status/Delivered vs Monthly contract | Set Ready; Daily stays shipped, Monthly with 005. |
| Nit | `spec.md` Open questions | Raster pair left open | Locked `1800×1272` in tokens. |
| Nit | `DESIGN.md` monthly-weekday | Sunday vermilion missing in YAML | Added `monthly-weekday-sunday` component. |

Verdict: Pass

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| npx @google/design.md lint SDD/design/DESIGN.md | local (0 errors, 0 warnings) |
| ruff check naalmani tests | not applicable |
| python -m unittest discover -s tests -v | not applicable |

NEVER record a check as passed that did not run.
