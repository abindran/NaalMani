---
status: Draft
---

# Status

File: `SDD/specs/001-harness-and-ci/status.md`.

`status` values and transitions: [workflow](../../_shared/workflow.md).

## Phase

Current phase: Review the PRD

## Approvals

| Date | Gate | Owner's words |
| --- | --- | --- |

## Inputs

- 2026-11-27. "Scrap the data for golden test"
- 2026-11-27. "Coverage threshold: 100% (lines, branches,
  functions, statements)."
- 2026-11-27. "Playwright: Chromium only."
- 2026-11-27. "Deploy: no preview deploys; deploy from main only."
- 2026-11-27. "Cloudflare Pages project name: naalmani."
- 2026-11-27. "Make the linting as strict as possible."
- 2026-11-27. "Typescript should be stricter"
- 2026-11-27. "Use oxlint with typescript 7"
- 2026-11-28. "Use
  <https://www.dailycalendartamil.com/tamil-calendar-january-2027/>
  as data source"
- 2026-11-28. "The images like the attached in the website is
  the data source first"

## Findings

2026-11-28 document review, paths only. Verdict: Changes needed.

- Blocker. `prd.md:79`. Whether the terms allow the scrape and
  the commit is still open.
- Blocker. `prd.md:93`. The date range is still open.
- Blocker. `prd.md:99`. The OCR engine is still open.
- Blocker. `prd.md:103`. The golden schema fields are still open.
- Blocker. `prd.md:110`. Whether the raw image bytes are
  committed is still open.

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| markdownlint | local |

NEVER record a check as passed that did not run.
