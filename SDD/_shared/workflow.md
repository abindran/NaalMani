# Workflow

The gates run in this order. Do not skip one.

1. PRD
2. Spec
3. Plan
4. Tasks
5. Tests first
6. Implement
7. Verify

The owner approves the PRD, the spec, and the plan. Later gates do not
need a separate approval. The owner merges.

## PRD

The agent may draft the PRD and list open questions.

The agent may not treat a draft as approved, and may not write a spec
before approval.

## Spec

The agent may draft the spec from the approved PRD, with requirement IDs
and acceptance criteria.

The agent may not write production code, and may not widen the PRD.

## Plan

The agent may draft the plan from the approved spec.

The agent may not start implementation, and may not add work the spec
does not require.

## Tasks

The agent may split the approved plan into ordered tasks. Each task names
a requirement ID.

The agent may not add a task with no requirement, and may not start it
before the plan is approved.

## Tests first

The agent may write the tests for a requirement before the implementation.
Each test names its requirement ID.

The agent may not implement behavior that has no test, and may not weaken
a requirement so a test passes.

## Implement

The agent may change code only for an approved spec and a requirement ID.

The agent may not add features, dependencies, or refactors the spec does
not require. Comments stay minimal.

## Verify

The agent may run the checks named in the plan and open a pull request
with the repository template. The pull request targets `main`.

The agent may not merge. Continuous integration must pass before merge.
