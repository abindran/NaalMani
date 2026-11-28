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
- 2026-11-28. "I have got the website owners permission. Proceed"
- 2026-11-28. "Images: commit the raw images"
- 2026-11-28. "OCR: Google Cloud Vision". Withdrawn by the
  later words "supersedes the Google Cloud Vision answer".
- 2026-11-28. "Fields: everything on the sheet"
- 2026-11-28. "Range: all of 2027"
- 2026-11-28. "No issue . I only need the data"
- 2026-11-28. "supersedes the Google Cloud Vision answer"

## Findings

2026-11-28 document review. Verdict: Changes needed.

- Blocker. `prd.md` thyajyam must say whether `தியா` and
  `சேஷம்` are stored, and that a name before `மேல்` is yoga.
- Should-fix. `REQ-HRN-009`. An implementation diff with two
  undelivered features does not name which feature is built.

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| markdownlint | local |

NEVER record a check as passed that did not run.
