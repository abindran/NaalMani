---
status: Approved
---

# Status

File: `SDD/specs/005-monthly-calendar-sheets/status.md`.

`status` values and transitions: [workflow](../../_shared/workflow.md).

## Phase

Current phase: Verify

Implementation complete for `REQ-MONTH-001`–`010`. Fresh-context code
review Pass. Ready for pull request.

## Approvals

| Date | Gate | Owner's words |
| --- | --- | --- |
| 2026-12-20 | PRD, Spec, Plan, Design | "The owner visually reviewed and approved a January 2027 sample (`1800×1272` landscape A4) with these exact layout refinements—sync the SDD docs … so SDD and implementation match 100%" and "Implement feature `005-monthly-calendar-sheets` on `abindran/NaalMani` from `main`" |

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

Owner visual approval synced into `monthly-sheet.md`, `sheet.json`,
`spec.md`, and `DESIGN.md` (header colors, marigold weekday band,
plain/single/multi cell anatomy, Tamil footer titles, type scale).

### Code review

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Blocker | `monthly.css` | Hard-coded `px` lengths | All monthly lengths moved to `sheet.json` tokens. |
| Blocker | `monthly.css` / `monthly.py` | `overflow:hidden` + no dense icon omit | Cells/labels `overflow: visible`; `_cap_mini_icons` drops secondary Tier 1–2 icons by density/layout caps. |
| Should-fix | `test_monthly_2027.py` | Incomplete REQ-MONTH-005 cases | Added May Day, empty-icons, dense Jan 15 icon-cap asserts. |
| Should-fix | `test_monthly_2027.py` | No CSS hard-length gate | Asserts `monthly.css` has no raw `px`. |
| Nit | `monthly.css` digest-empty | `1em` non-token | Tokenized as `monthlyEmptyMin`. |

Verdict: Pass

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| npx @google/design.md lint SDD/design/DESIGN.md | local (0 errors, 0 warnings) |
| ruff check naalmani tests | local |
| python -m unittest discover -s tests -v | local (63 tests OK) |

NEVER record a check as passed that did not run.
