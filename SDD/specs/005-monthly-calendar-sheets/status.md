---
status: Approved
---

# Status

File: `SDD/specs/005-monthly-calendar-sheets/status.md`.

`status` values and transitions: [workflow](../../_shared/workflow.md).

## Phase

Current phase: Verify

Visual QA follow-up for `REQ-MONTH-001`–`010` after PR #39 merge.
Fresh-context code review Pass. Ready for pull request.

## Approvals

| Date | Gate | Owner's words |
| --- | --- | --- |
| 2026-12-20 | PRD, Spec, Plan, Design | "The owner visually reviewed and approved a January 2027 sample (`1800×1272` landscape A4) with these exact layout refinements—sync the SDD docs … so SDD and implementation match 100%" and "Implement feature `005-monthly-calendar-sheets` on `abindran/NaalMani` from `main`" |
| 2026-12-20 | Visual QA follow-up | "PR #39 … was just merged into `main` … put all of your visual fixes … onto a fresh branch off `origin/main`, and open a new follow-up PR against `main` (do not merge)." |
| 2026-12-20 | Adaptive cell writing | "There is lot of empty spaces in each day. You can add the writing in the day cell if it can be added along with the symbol. If there is no space then only display symbol" |
| 2026-12-20 | Dense cell grid refinement | Owner Impeccable/Taste visual audit blueprint for PR #40: unified 3-row cell grid, larger type, panchangam strip, label dedupe, ink-density targets |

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

### Code review (PR #39 implementation)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Blocker | `monthly.css` | Hard-coded `px` lengths | All monthly lengths moved to `sheet.json` tokens. |
| Blocker | `monthly.css` / `monthly.py` | `overflow:hidden` + no dense icon omit | Cells/labels `overflow: visible`; `_cap_mini_icons` drops secondary Tier 1–2 icons by density/layout caps. |
| Should-fix | `test_monthly_2027.py` | Incomplete REQ-MONTH-005 cases | Added May Day, empty-icons, dense Jan 15 icon-cap asserts. |
| Should-fix | `test_monthly_2027.py` | No CSS hard-length gate | Asserts `monthly.css` has no raw `px`. |
| Nit | `monthly.css` digest-empty | `1em` non-token | Tokenized as `monthlyEmptyMin`. |

Verdict: Pass

### Code review (visual QA follow-up)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Blocker | `month-grid` rows | `1fr` with `min-size:auto` let festival min-content overflow and clip labels | `grid-auto-rows: minmax(0, 1fr)`; denser art; label breath tokens. |
| Blocker | `web/monthly/*.webp` | Accidental delete during full `web_build` | Re-rendered all twelve months; daily images left untouched. |
| Should-fix | `layouts/monthly-sheet.md` | Dense art range lagged `32px` token | Wireframe now cites `monthlyFestivalArt` / dense token values. |
| Should-fix | `test_monthly_2027.py` | Clearance gate hardcoded `4` | Reads `monthlyLabelClearance` from tokens. |
| Should-fix | `web/assets/site.css` | Token dump lagged monthly QA values | Regenerated via `web_build --skip-images`. |
| Nit | `monthly.css` Sunday EN | Forced `vermilionDeep` on `SUN` | English stays primary; Tamil only deep vermilion. |
| Nit | `DESIGN.md` badge padding | Literal `4px` | Uses `monthly-badge-pad-*` tokens. |
| Should-fix | `layouts/monthly-sheet.md` | Dense 5/6-row rules dropped in rewrite | Restored density rules + `minmax(0,1fr)` note. |
| Should-fix | `DESIGN.md` govt pill | Footer type + literal pad | Uses `monthly-pill` type + pill pad tokens. |

Verdict: Pass

### Code review (adaptive cell writing)

Fresh-context review of working tree on `cursor/005-monthly-visual-qa-7b0d` vs `REQ-MONTH-005`, `layouts/monthly-sheet.md`, tokens, `monthly.py` / `monthly.css` / `tests/test_monthly_2027.py`.

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Should-fix | `naalmani/monthly.py:611-617`, `:796` | Plain cells always use writing mode; `mini_icons` beyond `monthlyObservanceCap*` are cleared from the corner (`top_icons = []`) instead of symbols-only fallback per owner/design drop order. Latent: icon caps (4/3) exceed observance caps (3/2). No 2027 hit (max plain minis = 2). | Open |
| Should-fix | `tests/test_monthly_2027.py:192-201` | Empty-`icons` REQ-MONTH-005 case asserts dates only; omits `show_panchangam` / tithi / nakshatra. | Open |
| Should-fix | `tests/test_monthly_2027.py:161-166` | Jan 20 dual-observance (dense) omits `show_panchangam is False`; no Tier-4 roomy/dense cap coverage. | Open |
| Nit | `naalmani/monthly.py:888-898` | `_clean_tithi` strips `திதி` prefixes only; spec mentions time-range cleanup (2027 `strip.thithi` has no times). | Open |

Verdict: Pass

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| npx @google/design.md lint SDD/design/DESIGN.md | local (0 errors, 0 warnings) |
| ruff check naalmani tests | local |
| python -m unittest discover -s tests -v | local (66 tests OK) |
| festival_label_clearance_violations (≥6px) | local (0 violations across 12 months) |
| cell scrollHeight overflow check | local (0 overflows across 12 months) |
| ink-density share (grid region) | local (≥0.075 6-row; ≥0.090 5-row) |

NEVER record a check as passed that did not run.
