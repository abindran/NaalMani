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
- 2026-11-27. "Use oxlint with typescript 7". Withdrawn by the
  owner's words "We can go with typescript 6 itself with eslint and typedoc".
- 2026-11-28. "Use
  <https://www.dailycalendartamil.com/tamil-calendar-january-2027/>
  as data source"
- 2026-11-28. "The images like the attached in the website is
  the data source first"
- 2026-11-28. "I have got the website owners permission. Proceed"
- 2026-11-28. "Images: commit the raw images"
- 2026-11-28. "OCR: Google Cloud Vision". Withdrawn by the
  owner's words "No issue . I only need the data".
- 2026-11-28. "Fields: everything on the sheet"
- 2026-11-28. "Range: all of 2027"
- 2026-11-28. "No issue . I only need the data"
- 2026-11-28. "We can go with typescript 6 itself with eslint and typedoc"
- 2026-12-03. "We can keep unit tests under tests folder. Other
  playwright automation test under a separate automation folder"

## Findings

2026-12-03. The Page Object Model and the YAML case format
will follow the owner's reference project. That reference is
pending.

2026-12-03 document review after layout-dedupe fixes, paths
only. Verdict: Pass.

- Nit. Goals and REQ-HRN-003 still name `tests/golden/` for
  the format-check exclusion.
- Nit. `REQ-HRN-005` repeats the stack's coverage
  include/exclude wording.
- Nit. An owner quote may wrap across a line break.

2026-12-03 earlier document review, paths only. Verdict:
Changes needed. Fixed on this branch.

- Should-fix. `prd.md` restated the golden folder layout
  already owned by the tech stack.
- Should-fix. The prior Pass predated the tests/automation
  split input.
- Nit. The lint rule named the Playwright config path again.
- Nit. Goals restated the coverage include/exclude rule.

2026-11-28 document review, paths only. Verdict: Pass.

- None.

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| markdownlint | local |

NEVER record a check as passed that did not run.
