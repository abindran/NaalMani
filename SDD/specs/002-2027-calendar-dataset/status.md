---
status: Ready
---

# Status

File: `SDD/specs/002-2027-calendar-dataset/status.md`.

`status` values and transitions: [workflow](../../_shared/workflow.md).

## Phase

Current phase: Verify

## Approvals

| Date | Gate | Owner's words |
| --- | --- | --- |
| | | |

The kickoff asked to draft this SDD and land the 2027 dataset in
one pull request awaiting owner review and merge. Owner gate
approval is still required before merge. NEVER self-approve.

## Review

A fresh review read the PRD, spec, plan, tasks, status, dataset,
and `tests/test_data_2027.py`.

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Should-fix | `data/2027/2027-01-01.json` vs `examples/1-1-2027.json` | Layout specimen and dataset disagree on Saturn's sign for 1 January 2027. | Plan and audit note that the specimen is layout-only; the dataset follows the printed sheets. |
| Should-fix | `plan.md` | Plan cited an attached audit with no file in the feature folder. | Added `chart-audit-summary.md` under this feature. |
| Should-fix | `status.md` | Phase and Validation lagged the working tree. | Phase set to Verify; Validation recorded as local. |
| Should-fix | `tasks.md` | Tasks were unchecked after the work landed. | Tasks marked complete. |
| Should-fix | `spec.md` REQ-DATA-002 | Null fields were allowed in data but not stated. | Spec now allows null when the printed sheet omits a region. |
| Nit | `spec.md` intro | Wording sounded shipped while status is Ready. | Intro now says proposed contract. |

Verdict: Pass

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| ruff check naalmani tests | local |
| python -m unittest discover -s tests -v | local |

NEVER record a check as passed that did not run.
