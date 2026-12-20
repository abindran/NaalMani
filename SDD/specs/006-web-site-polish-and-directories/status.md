---
status: Ready
---

# Status

File: `SDD/specs/006-web-site-polish-and-directories/status.md`.

`status` values and transitions: [workflow](../../_shared/workflow.md).

## Phase

Current phase: Review the PRD

## Approvals

| Date | Gate | Owner's words |
| --- | --- | --- |
| | | |

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| npx @google/design.md lint SDD/design/DESIGN.md | not applicable |
| ruff check naalmani tests | not applicable |
| python -m unittest discover -s tests -v | not applicable |
| desktop/mobile screenshots (daily, monthly, holidays, muhurtham) | not applicable |

NEVER record a check as passed that did not run.
