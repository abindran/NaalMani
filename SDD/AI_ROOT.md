# AI root

You MUST read this file before any action. ALWAYS follow it.

## Hard rules

ALWAYS start a change from an approved spec in `SDD/specs/`.
You MUST NOT write or change code without an approved spec and REQ ID.
ALWAYS load the git skill before any branch, commit, or PR work.
NEVER write inline or explanatory comments. MUST write TSDoc on exports only.
SDD is the single source of truth. When code and an SDD spec
disagree, MUST stop and reconcile them: update the code to match
the approved SDD, or update the SDD first with owner approval if
the requirement intentionally changed. NEVER treat code as
authoritative over SDD, and NEVER silently follow either.

Gates live only in [workflow](_shared/workflow.md).

## When doing this, load

| When | Load |
| --- | --- |
| Running a gate | [workflow](_shared/workflow.md) |
| Replying at the end of an SDD step | [response-format](_shared/response-format.md) |
| Writing a requirement | [format](_shared/requirements-format.md) |
| Adding tests | [traceability](_shared/traceability.md) |
| Branch, commit, or pull request work | [git](_shared/skills/git/SKILL.md) |
| Reviewing a PRD, spec, plan or code | [review](_shared/skills/review/SKILL.md) |
| Writing a PRD | `prd/NNN-feature/` + [template](_shared/templates/prd.md) |
| Writing a spec | [spec template](_shared/templates/spec.md) |
| Writing a plan | [template](_shared/templates/plan.md) |
| Writing tasks | [template](_shared/templates/tasks.md) |
| Recording status | [status](_shared/templates/status.md) |
| Recording a decision | [adr template](_shared/templates/adr.md) |
| Checking principles | [constitution](project/constitution.md) |
| Choosing a stack | [tech stack](project/tech-stack.md) |
| Writing or changing design | [design source](design/README.md) |
| Writing a design spec | [design-spec](_shared/templates/design-spec.md) |
| Bootstrapping a project | [bootstrap-harness](_shared/skills/bootstrap-harness/SKILL.md) |
| Using a calendar term | [glossary](project/glossary.md) |

Paths: `SDD/prd/NNN-feature/`, `SDD/specs/NNN-feature/spec.md`,
`SDD/decisions/ADR-NNNN-title.md`, `SDD/design/`. Do not reuse
`NNN` or `NNNN`.
