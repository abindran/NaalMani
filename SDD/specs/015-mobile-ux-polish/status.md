---
status: Approved
---

# Status

File: `SDD/specs/015-mobile-ux-polish/status.md`.

`status` values and transitions: [workflow](../../_shared/workflow.md).

## Phase

Current phase: Implement

## Approvals

| Date | Gate | Owner's words |
| --- | --- | --- |
| 2026-12-21 | PRD, Spec, Plan, end-to-end | "Owner approved end-to-end implementation — do NOT pause at intermediate PRD/Spec/Plan approval gates. Keep SDD and code strictly in sync." |

## Review

### Document review (PRD, Spec, Plan, Design)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Should-fix | `spec.md:19-40` (REQ-MOBILE-001) | AC requires focus return to the trigger on dismiss; the SHALL body never states focus management / restore. | Open |
| Should-fix | `spec.md:67-83` (REQ-MOBILE-003) | Body requires collapsed-on-mobile feeds drawer (core above-the-fold goal); no Given/When/Then asserts collapsed/`open` absence at `40rem`. | Open |
| Should-fix | `plan.md:30-31` vs `spec.md:67-76` | Plan adds desktop `matchMedia` auto-open for `feeds-drawer`; Spec/PRD only require collapsed-on-mobile. Unspecified behavior. | Open |
| Should-fix | `DESIGN.md:494-496` / Components lightbox vs `spec.md:21-23` | Spec requires keyboard-activatable sheet + zoom cue; DESIGN prose says “tappable” only and omits keyboard activation. | Open |
| Should-fix | `DESIGN.md:571` vs `spec.md:69-70` | DESIGN Components apply `feeds-drawer` to the homepage; REQ-MOBILE-003 scopes only `/holidays/` and `/muhurtham/`. | Open |
| Should-fix | `spec.md:156-169` (REQ-MOBILE-009) | One REQ mixes product behavior (count, Tamil dates, dash strip, CACHE) with process (design.md lint, named test module). Prefer process in plan/validation. | Open |
| Nit | `spec.md` REQ-MOBILE-001/006/009 | Mixed `shall` / `SHALL` casing across requirements. | Open |
| Nit | `spec.md:45-46` vs `tokens/sheet.json:148` | Compact nav “≥40px” while `webNavMin` is `44px` — compatible but unclear which is the contract. | Open |
| Nit | `spec.md:45-46` / `DESIGN.md` header | Soft `≤ ~115px` header budget has no token while plan says CSS is tokens-only. | Open |

Verdict: Changes needed

### Code review (implementation)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Should-fix | `naalmani/web_build.py:1914` / lightbox keydown | Lightbox sets `aria-modal="true"` but does not trap Tab; focus can leave the dialog into page chrome behind the overlay (REQ-MOBILE-001 a11y). | Open |
| Should-fix | `tests/test_mobile_ux_polish.py:99` | REQ-MOBILE-007/008 acceptance names offline + 404; `favicon_and_skip_link` only samples root/search/day/month (implementation OK; coverage gap). | Open |
| Should-fix | `naalmani/web_build.py:2926` | Live search count (`data-search-count`) has no `aria-live`; SR users may miss updates while typing (REQ-MOBILE-009). | Open |
| Nit | `naalmani/web_build.py:1892` | Feeds drawer auto-`open` uses `min-width: 48rem` (desktop) instead of compact `40rem`; still collapsed at ≤40rem so REQ-MOBILE-003 holds. | Open |
| Nit | `tests/test_mobile_ux_polish.py:138` | REQ-002/003/004/006 share one bundled test via aliases; weak failure localization. | Open |

Verdict: Changes needed

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| npx @google/design.md lint SDD/design/DESIGN.md | not applicable |
| ruff check naalmani tests | not applicable |
| python3 -m unittest discover -s tests -v | local |

NEVER record a check as passed that did not run.
