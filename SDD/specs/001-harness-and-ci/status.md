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

## Findings

2026-11-27 document review, paths only. Verdict: Changes needed.

- Blocker. `SDD/prd/001-harness-and-ci/prd.md:61`. Sources, terms,
  and the date range are still open, so `REQ-HRN-007` cannot be
  carried out yet.
- Should-fix. `prd.md:102`. A preview deploy could still be created
  outside the CI workflow.
- Should-fix. `prd.md:93`. After a spec exists, the REQ ID source
  is not named.

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| markdownlint | local |

NEVER record a check as passed that did not run.
