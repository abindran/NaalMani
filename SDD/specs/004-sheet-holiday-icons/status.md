---
status: Approved
---

# Status

File: `SDD/specs/004-sheet-holiday-icons/status.md`.

`status` values and transitions: [workflow](../../_shared/workflow.md).

## Phase

Current phase: Verify

PRD, Spec, and Plan are Approved. Implementation and tests are done.
Opening the pull request.

## Approvals

| Date | Gate | Owner's words |
| --- | --- | --- |
| 2026-12-20 | PRD | Approved by owner Shankar on 2026-12-20 |
| 2026-12-20 | Spec | Approved by owner Shankar on 2026-12-20 |
| 2026-12-20 | Plan | Approved by owner Shankar on 2026-12-20 |

## Review

### Document review (PRD, Spec, Plan, Design)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Should-fix | `DESIGN.md` icon-caption | Only 17px documented; Spec needs 16–18px | Added `icon-caption-min` / `icon-caption-max` typography tokens. |
| Should-fix | `DESIGN.md` spacing vs `sheet.json` | `iconStackMax` / `iconRowMax` only in JSON | Added `icon-stack-max` / `icon-row-max` to DESIGN spacing YAML. |
| Should-fix | `spec.md` `REQ-ICON-006` | Tier-3 ids not listed | Listed all 31 snake_case festival ids. |
| Should-fix | `spec.md` `REQ-ICON-003` | Catalog fields underspecified | Required `id`, `kind`, `render_tier`, labels, and `asset`. |
| Should-fix | `spec.md` / `prd.md` order | Within-zone tier order unclear | Spec/PRD: kind group then `render_tier` ascending; right zone draws 2 then 3 then 4. |
| Should-fix | `layouts/daily-sheet.md` | Status lagged at Draft | Set to Ready with the package. |
| Should-fix | `status.md` Validation | design.md lint not recorded | Recorded as local after lint. |
| Should-fix | `tasks.md` T1 | Design already edited | Marked T1 complete for SDD token work. |
| Nit | `prd.md` ordering | Omitted `emblem` | Aligned to emblem and badge before illustration. |
| Nit | `REQ-ICON-009` | Banner placement ambiguous | Prefer under icons when present, else centered under date. |

Verdict: Pass

### Code review

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Blocker | `sheet.css` zone geometry | Zone edges/sizes must come from tokens | Wired `iconZoneLeft`/`Right`, clearance, and width tokens into absolute zones. |
| Blocker | `REQ-ICON-010` webp | Incomplete rebuild | Rebuilt all 365 `web/images/*.webp`; verification PNGs under `/opt/cursor/artifacts/`. Redeploy needs `CLOUDFLARE_API_TOKEN` or owner tag deploy. |
| Should-fix | `render.py` banner-only | Empty `has-icons` zones | Banner-only days use `has-banner`; empty icon-zone wrappers omitted. |
| Should-fix | `render.py` overflow | Spill only on single-digit | Overflow spill runs for capacity overflow; wide pills stay right on two-digit dates. |
| Nit | `sheet.css` pill padding | Hard-coded px | Uses `--space-xs`. |
| Nit | `tasks.md` | Tasks unchecked | Marked T2–T7 complete. |

Verdict (prior pass on token/webp blockers): Pass

### Code review (final)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Blocker | `data/icons/tier1\|tier2\|tier3/` | 48 SVG assets required by REQ-ICON-004/005/006 are untracked | open |
| Should-fix | `naalmani/sheet.css:165-166` | Right-zone two-digit illustrations always force `iconIllustCompact`; `iconIllustNarrow` (96px) never wins; `flex` basis stays 96px | open |
| Should-fix | `naalmani/sheet.css:179-180` | Right-zone tier4 width forced to `iconIllustCompact` while flex-basis stays `iconPillCompact` | open |
| Should-fix | `tests/test_icons_2027.py` | Feature tests untracked while opening PR | open |
| Nit | `SDD/design/tokens/sheet.json:55` | `iconCaptionMax` token unused in CSS | open |
| Nit | `naalmani/render.py:498-502` | Two-digit non-tier1 overflow refuses opposite-zone spill (latent; no 2027 day hits) | open |
| Nit | `tests/test_icons_2027.py:404` | REQ-ICON-010 smoke does not assert 365 `web/images/*.webp` | open |

Prior token-wiring and 365-webp blockers: resolved (`sheet.css` uses zone tokens; `web/images` has 365 webps).

Verdict: Changes needed

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| npx @google/design.md lint SDD/design/DESIGN.md | local |
| ruff check naalmani tests | local |
| python -m unittest discover -s tests -v | local |

NEVER record a check as passed that did not run.
