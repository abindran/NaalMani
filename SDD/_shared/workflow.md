# Workflow

Gates, in order. Do not skip one.

1. PRD
2. Review the PRD
3. Spec
4. Review the spec
5. Plan
6. Review the plan
7. Tasks
8. Implement
9. Tests
10. Review the code
11. Verify
12. Deliver

Follow [review](skills/review/SKILL.md) at each Review step.

The owner approves the PRD, the spec, and the plan. The owner merges.
Follow [git](skills/git/SKILL.md).

`status` is `Draft`, `Ready`, `Approved`, or `Delivered`.

- `Draft` to `Ready`
- `Ready` to `Approved` or `Draft`
- `Approved` to `Delivered`

MUST read the feature [status](templates/status.md) file first when
resuming. State lives in files. NEVER in chat.
NEVER approve your own gate.
MUST write an approval only in the turn that carries the owner's
explicit approval, and MUST quote it.

## PRD

Draft the PRD. Do not write a spec before approval.

## Spec

Read the shipped spec. Follow [Shipped behavior](#shipped-behavior).
Follow [requirements format](requirements-format.md).
Do not write production code. Do not widen the PRD.

## Plan

Draft the plan from the approved spec.
Do not start implementation. Do not add work the spec does not require.

## Tasks

Split the approved plan into ordered tasks. Each task names a
requirement ID.
Do not start before the plan is approved.

## Implement

Change code only for an approved spec and a requirement ID.
Do not add work the spec does not require.
Do not open a pull request from this gate.
Design values MUST come from [design source](../design/README.md).

## Tests

Write tests after the implementation.
Follow [traceability](traceability.md).
Do not weaken a requirement so a test passes.

## Verify

Open the pull request by following [git](skills/git/SKILL.md).

## Deliver

After the work is done and verified, update the spec and set `status`
to `Delivered`. Follow [Shipped behavior](#shipped-behavior).

## Shipped behavior

Specs under `SDD/specs` describe shipped behavior only.
Proposed behavior stays in the PRD `Changes` section until Deliver.
A PRD whose `status` is `Delivered` MUST NEVER be edited.
A change to shipped behavior MUST be a new PRD.
Its `supersedes` lists the PRD paths it replaces, or is empty.
