# AI root

You MUST read this file before any action. ALWAYS follow the order below.
You MUST NOT skip ahead to code.

## Reading order

1. [Project constitution](project/constitution.md)
2. [Workflow](_shared/workflow.md)
3. [Requirements format](_shared/requirements-format.md)
4. [Traceability](_shared/traceability.md)
5. [Branch naming](_shared/guidelines/branch-naming.md)
6. [Merge requests](_shared/guidelines/merge-requests.md)
7. [Project guidelines](project/guidelines.md)
8. The active PRD, spec, plan, and tasks for the change, if they exist

## Hard rules

You MUST read this file before any action. ALWAYS follow it.
ALWAYS start a change from an approved spec in `SDD/specs/`.

The gates MUST run in this order: PRD, spec, plan, tasks, implement,
tests, verify.
You MUST NOT write or change code without an approved spec and REQ ID.
Tests MUST be in the same pull request as the implementation.
Every requirement MUST have at least one test tagged with its REQ ID.
A pull request MUST NOT be opened until the tests pass.
NEVER commit or push directly to `main`.
NEVER create a branch outside `SDD/_shared/guidelines/branch-naming.md`.
NEVER open a PR without the PR template.
NEVER merge when CI fails.
NEVER add unnecessary comments.

`SDD/AI_ROOT.md` and `SDD/_shared/workflow.md` are the only source of
workflow rules. Do not define them anywhere else.

## Skills

ALWAYS load `SDD/_shared/skills/create-branch/SKILL.md` before creating
a branch.
ALWAYS load `SDD/_shared/skills/raise-pr/SKILL.md` before opening a PR.
NEVER create a branch or PR without following the matching skill.

Available skills:

- [create-branch](_shared/skills/create-branch/SKILL.md)
- [raise-pr](_shared/skills/raise-pr/SKILL.md)

## Files

- [Workflow](_shared/workflow.md)
- [Requirements format](_shared/requirements-format.md)
- [Traceability](_shared/traceability.md)
- [PRD template](_shared/templates/prd.md)
- [Spec template](_shared/templates/spec.md)
- [Plan template](_shared/templates/plan.md)
- [Tasks template](_shared/templates/tasks.md)
- [ADR template](_shared/templates/adr.md)
- [Branch naming](_shared/guidelines/branch-naming.md)
- [Merge requests](_shared/guidelines/merge-requests.md)
- [create-branch skill](_shared/skills/create-branch/SKILL.md)
- [raise-pr skill](_shared/skills/raise-pr/SKILL.md)
- [Constitution](project/constitution.md)
- [Tech stack](project/tech-stack.md)
- [Project guidelines](project/guidelines.md)
- [Glossary](project/glossary.md)
- [Engineering how-tos](kb-instructions/dev/README.md)
- [PRDs](prd/README.md)
- [Specs](specs/README.md)
- [Decisions](decisions/README.md)
- [Default pull request template](../.github/pull_request_template.md)
- [Bug-fix pull request template](../.github/PULL_REQUEST_TEMPLATE/bugfix.md)
