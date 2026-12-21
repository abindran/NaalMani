---
name: bootstrap-harness
description: >
  MUST use before the first feature of a project. Read every tool and
  version from SDD/project/tech-stack.md, then scaffold the harness.
---

# Bootstrap the harness

The harness MUST be feature 001. Follow [workflow](../../workflow.md).
Do not restate those gates.

Read every tool and version from
[the tech stack](../../../project/tech-stack.md).
NEVER name a tool or version that the stack file does not list.

1. MUST scaffold the app with the stack's framework and runtime pins,
   a lockfile, and frozen installs. Design values MUST come from
   [design source](../../../design/README.md).
2. MUST enable the stack's strict type checking.
3. MUST add the stack's linters and formatter, and MUST fail on any
   warning.
4. MUST add the stack's pre-commit hook, and it MUST run lint and
   format.
5. MUST add Vitest tests under the stack's `tests/` tree, with
   the stack's enforced coverage threshold.
6. MUST add Playwright automation under the stack's
   `automation/` tree.
7. MUST add a traceability check that fails on an untested requirement
   ID or an orphan test. Follow [traceability](../../traceability.md).
   Do not restate it.
8. MUST add doc generation when the stack defines it.
9. MUST add a CI workflow that runs every check on each pull request.
   That workflow MUST pass before the owner merges. Follow
   [git](../git/SKILL.md).
10. MUST add the production deploy workflow from
    [git](../git/SKILL.md) and [tech stack](../../../project/tech-stack.md),
    deploying with the stack's wrangler pin to the host named in
    the stack (for NaalMani: `.github/workflows/deploy.yml` on
    qualifying `main` pushes).
11. MUST list owner-only steps in the pull request, and NEVER work
    around them: the repository merge settings named in
    [git](../git/SKILL.md), connecting the host, and the secrets
    named in the stack.
