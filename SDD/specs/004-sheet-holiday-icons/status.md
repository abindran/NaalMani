---
status: Approved
---

# Status

File: `SDD/specs/004-sheet-holiday-icons/status.md`.

`status` values and transitions: [workflow](../../_shared/workflow.md).

## Phase

Current phase: Verify

PRD, Spec, and Plan are Approved. Classic Tamil banner layout
landed for icon/`banner_notes` days. Opening/updating the pull
request.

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
| Should-fix | Classic banner SDD | Owner directed left/right zones → classic banner | Updated spec REQ-ICON-008/009, PRD Changes, layouts, DESIGN, tokens. |
| Nit | `DESIGN.md` year-stack | Bound `{typography.date}` (286px) | Bound `{typography.icon-caption}`; CSS sizes digits with `{spacing.year-stack}`. |

Verdict: Pass

### Code review (classic banner)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Blocker | `sheet.css` tier-4 pills | Long Tamil labels wrapped past 2 lines / overflowed 160px | Raised `iconPillMax` to 260px in SDD+tokens; pills use `width:auto` + wrap; longest labels fit in ≤2 lines. |
| Should-fix | Layout tests | Token/class checks only | Assert classic banner classes, stacked year digits, full captions, no ellipsis/line-clamp. |
| Should-fix | `sheet.css` caption line-height | Was 1.15 vs DESIGN 1.2 | Set to 1.2. |
| Nit | `sheet.json` `iconCaptionMax` | Unused in CSS | open (caption uses min/default sizes). |

Verdict: Pass

### Code review (organic scatter)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Should-fix | REQ-ICON-008 | Owner: icons must not sit on one baseline | SDD + `scatter_banner_layout` seed from ISO date; absolute x/y with collision checks across all 271 icon days. |

Verdict: Pass

### Code review (tiered editorial composition)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Blocker | Squint test / hierarchy | v3 icons flattened at 32–48px | Tier scales: hero 80–96 (dense 76), observance 60–72, badge 38–46; `--art-size` per item. |
| Blocker | Dead voids beside `DD-M` / `2027` | Canvas ignored actual `DD-M` width | Dynamic `_canvas_width` from digit advance + breath; pocket placement fills left/center/right. |
| Should-fix | Grouping by meaning | Micro-badges mixed with heroes | Left pocket for `tier_1`, hero field for `tier_2`/`tier_3`, right/lower for pills + notes. |
| Should-fix | Caption detachment | Labels floated from art | Flex column `gap: iconPairGap` (4px); box height includes caption. |

Verdict: Pass

### Code review (bold fill / tight SVG crop)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Blocker | Empty face inside SVGs | Artwork tiny in 120×120 viewBox | Tight-cropped all 48 Tier 1–3 SVG viewBoxes to ink bbox (+3.5% margin). |
| Blocker | Cream voids in icon banner | Under-scaled marks + pocket gulfs | Tight SVG crops; density scales; LTR spring fill with % positions across flex banner; notes pin beside `2027`. |
| Should-fix | Timid captions/pills/notes | 12–14px type | Density caption tokens 14–21px; pill padding/border tokens raised. |

Verdict: Pass

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| npx @google/design.md lint SDD/design/DESIGN.md | local (0 errors, 0 warnings) |
| python3 -m ruff check naalmani/render.py tests/test_icons_2027.py | local |
| python3 -m unittest tests.test_icons_2027 | local (12 OK) |

NEVER record a check as passed that did not run.
