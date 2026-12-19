---
status: Delivered
---

# Status

File: `SDD/specs/003-daily-calendar-web/status.md`.

`status` values and transitions: [workflow](../../_shared/workflow.md).

## Phase

Current phase: Deliver

## Approvals

| Date | Gate | Owner's words |
| --- | --- | --- |
| 2026-12-19 | PRD | Approve the PRD |
| 2026-12-19 | PRD | PRD and Spec approved |
| 2026-12-19 | Spec | PRD and Spec approved |
| 2026-12-19 | Plan | proceed straight through full implementation |
| 2026-12-19 | Deliver | Merged pull request #30. |

## Review

### Spec review

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Blocker | `REQ-WEB-006` | Hard-coded CSS / weak design rules | Spec tightened; CSS uses token custom properties. |
| Should-fix | `REQ-WEB-001` / `008` | `404.html` and test tags | Included in generator and tests. |

Verdict: Pass (after fixes; owner authorized full implementation)

### Code review

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Blocker | `site.css` lengths | Hard-coded `100vh` / line-heights | Tokenized as `webViewport`, `webLineBody`, `webLineDate`, `webFull`. |
| Should-fix | drift tests | Missing tamil.year / hijri.day | Asserted. |
| Should-fix | media query | Prefer token-backed width | Desktop breakpoint emitted from tokens at build time. |
| Should-fix | `tests/test_web_build.py` | Image rebuild not proven in temp build | Added Chrome-gated deterministic single-day WebP render test. |
| Nit | unused web date tokens | Leftover HTML-sheet type tokens | Left for chrome sizing; DESIGN web-date scales removed. |
| Nit | Google Fonts Display | Loaded but unused after image pivot | Removed from day/root font link. |

Verdict: Pass

### Code review (white canvas + cream frame)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Should-fix | `DESIGN.md` web-sheet-frame | Desktop pad only documented as 12px | Point padding at `{spacing.web-frame-pad}`; CSS still uses pad + padLg tokens. |
| Nit | `site.css` zero literals / `@media` | Pre-existing REQ-WEB-006 literal debt | Left; frame rules use custom properties only. |

Verdict: Pass

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| ruff check naalmani tests | local |
| python -m unittest discover -s tests -v | local |
| npx @google/design.md lint SDD/design/DESIGN.md | local |
