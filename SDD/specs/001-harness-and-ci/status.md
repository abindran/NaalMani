---
status: Approved
---

# Status

File: `SDD/specs/001-harness-and-ci/status.md`.

`status` values and transitions: [workflow](../../_shared/workflow.md).

## Phase

Current phase: Review the spec

## Approvals

| Date | Gate | Owner's words |
| --- | --- | --- |
| 2026-12-03 | PRD | Approved 001 PRD |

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
- 2026-12-03. Owner selected: "Steps as a list"
- 2026-12-03. Owner selected: "Yes, data and expected values in YAML"
- 2026-12-03. Owner selected: "Allow extends in v1"
- 2026-12-03. Owner selected: "Accessible roles and names
  first, data-testid as fallback"
- 2026-12-03. Owner selected: "HTML report only"
- 2026-12-03. "We can have design related files under SDD as
  well. Since everything will be deterministic and everything
  in code must comes from SDD"

## Findings

2026-12-03. The Playwright automation model is decided in
[tech stack](../../project/tech-stack.md).

2026-12-03 document review of the Draft harness spec, paths
only. Verdict: Pass.

- Should-fix leftover. Whether the PRD approval covers the
  later design-source Changes, or those need a new approval.
- Nit. “Scripts shall cover every CI job” is not also named
  in the PRD.

2026-12-03 document review of the locked automation model,
paths only. Verdict: Pass.

- None.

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
