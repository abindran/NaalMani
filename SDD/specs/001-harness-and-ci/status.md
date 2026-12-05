---
status: Draft
---

# Status

File: `SDD/specs/001-harness-and-ci/status.md`.

`status` values and transitions: [workflow](../../_shared/workflow.md).

## Phase

Current phase: Review the PRD

## Approvals

| Date       | Gate | Owner's words    |
| ---------- | ---- | ---------------- |
| 2026-12-03 | PRD  | Approved 001 PRD |

## Inputs

- 2026-11-27. "Scrap the data for golden test"
- 2026-11-27. "Coverage threshold: 100% (lines, branches,
  functions, statements)."
- 2026-11-27. "Playwright: Chromium only."
- 2026-11-27. "Deploy: no preview deploys; deploy from main
  only.". Withdrawn by the owner's words "Every deployment
  should be got tagged version" and Owner selected: "Deploy
  only when a tag is pushed".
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
- 2026-12-05. "There is no need for Ephemeris. Every detailed
  should be fetched from the website for every day in 2027"
- 2026-12-05. "Keep AGPL-3.0"
- 2026-12-05. "At first start scrape the required data for
  every day and put it in a structured yml file. Get all the
  data from the daily images in the website"
- 2026-12-05. "Every deployment should be got tagged version"
- 2026-12-05. Owner selected: "Deploy only when a tag is
  pushed". Applied as: production deploys only for a version
  tag created by the owner-triggered release workflow; a
  merge to `main` does not deploy; a hand-pushed tag does
  not deploy.
- 2026-12-05. Owner selected: "Semantic versions bumped from
  the PR type"

## Findings

2026-12-05 document review of version-tagged deploy docs
(REQ-HRN-012), paths only. Round 1 verdict: Changes needed.
Round 2 after fixes: Pass.

- None leftover.

2026-12-05. Open. The PRD was edited again for
version-tagged deploys. Fresh owner approval words are
still required; the 2026-12-03 approval row does not cover
these edits.

2026-12-05 document review of the Draft PRD and harness
spec after dropping Swiss Ephemeris and locking structured
YAML site data, paths only. Verdict: Pass.

- Should-fix leftover. Site data process home in
  `tech-stack.md` still omits JPEG URL pattern, no OCR/API
  key, and no image re-read on Build/CI that the PRD states.
- Should-fix leftover. `prd.md` Changes restates Site data
  canonical and process rules already owned by the stack.
- Should-fix leftover. Workflow has no `Approved` to
  `Draft` edge; status records that reset for fresh
  approval.
- Nit. Spec restates `{dd}-{mm}-2027.yml` after deferring
  paths to the stack.
- Nit. `REQ-HRN-006` acceptance covers only sorted keys and
  trailing zeros among canonical rules.
- Nit. Goals restate the `tests/golden/` format exclusion.

2026-12-05. Open. The PRD was edited after approval (drop
Swiss Ephemeris; committed 2027 YAML is the site data
source). The workflow has no `Approved` to `Draft` edge, so
the PRD and feature status were set back to `Draft` for
fresh owner approval words. The 2026-12-03 approval row is
kept as history and does not cover these edits.

2026-12-05. Open. Whether the prior PRD approval covers the
later design-source Changes on `REQ-HRN-001` and
`REQ-HRN-003`, or those need a new approval.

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

| Check        | Record |
| ------------ | ------ |
| markdownlint | local  |

NEVER record a check as passed that did not run.
