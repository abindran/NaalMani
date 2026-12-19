---
status: Approved
---

# Status

File: `SDD/specs/003-daily-calendar-web/status.md`.

`status` values and transitions: [workflow](../../_shared/workflow.md).

## Phase

Current phase: Verify

## Approvals

| Date | Gate | Owner's words |
| --- | --- | --- |
| 2026-12-19 | PRD | Approve the PRD |
| 2026-12-19 | PRD | PRD and Spec approved |
| 2026-12-19 | Spec | PRD and Spec approved |
| 2026-12-19 | Plan | proceed straight through full implementation |
| 2026-12-19 | Spec pivot | I want to generate image with this layout and display it in the website |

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

Verdict: Pass

### Code review (image pivot)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Should-fix | `tests/test_web_build.py:112` | REQ-WEB-001 / REQ-WEB-008: `test_build_emits_site_files` calls `build_web(..., render_images=False)`, so regeneration/determinism never proves WebP emission or matching image bytes across runs. | |
| Nit | `naalmani/web_build.py:139` | REQ-WEB-006 Then: `site.css` still hard-codes `0` lengths (`margin`/`padding`/`top`/`border`/`clip`). | |
| Nit | `SDD/design/DESIGN.md:82` | `web-date` / `web-date-mobile` typography still describes HTML numerals after Web shell switched to a sheet `<img>`. | |
| Nit | `SDD/design/tokens/sheet.json:41` | Unused `webDate` / `webQuote` / `webChart` / `webSide` / `webTitle` / `webLabel` / `webHyphen` tokens remain from the HTML sheet approach. | |
| Nit | `naalmani/web_build.py:27` | REQ-WEB-006 loads Noto Sans Display via Google Fonts, but chrome CSS never references `--font-display`. | |

Verdict: Changes needed

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| ruff check naalmani tests | local |
| python -m unittest discover -s tests -v | local |
| npx @google/design.md lint SDD/design/DESIGN.md | local |

NEVER record a check as passed that did not run.
