# Workflow

Gates, in order. Do not skip one.

1. PRD
2. Spec
3. Plan
4. Tasks
5. Implement
6. Tests
7. Verify
8. Deliver

The owner approves the PRD, the spec, and the plan. The owner merges
by the squash rule in [AI_ROOT](../AI_ROOT.md).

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

## Tests

Write tests after the implementation.
Follow [traceability](traceability.md).
Do not weaken a requirement so a test passes.

## Verify

Open the pull request by following [raise-pr](skills/raise-pr/SKILL.md).

## Deliver

After the work is done and verified, update the spec and set `status`
to `Delivered`. Follow [Shipped behavior](#shipped-behavior).

## Shipped behavior

Specs under `SDD/specs` describe shipped behavior only.
Proposed behavior stays in the PRD `Changes` section until Deliver.
A PRD whose `status` is `Delivered` MUST NEVER be edited.
A change to shipped behavior MUST be a new PRD.
Its `supersedes` lists the PRD paths it replaces, or is empty.
