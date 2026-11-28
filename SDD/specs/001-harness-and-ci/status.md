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

## Findings

2026-11-27 document review, paths only. Verdict: Changes needed.

- Blocker. `SDD/prd/001-harness-and-ci/prd.md:64`. Sources, terms,
  and the date range are still open, so `REQ-HRN-007` cannot be
  carried out yet.

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| markdownlint | local |

NEVER record a check as passed that did not run.
