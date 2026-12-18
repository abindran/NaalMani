---
name: review
description: >
  MUST use before an owner approves a PRD, spec, or plan, and before
  opening a pull request. Review in a fresh context.
---

# Review

Document review covers a PRD, spec, or plan. Code review covers the
code change.

The reviewer MUST run in a fresh context (a new session or subagent).
Pass ONLY file paths: the artifact, its PRD or spec, and the diff or
branch. NEVER pass the author's summary.
The author MUST NEVER review their own work.

Check the linked spec and REQ IDs. Follow
[AI root](../../../AI_ROOT.md),
[tech stack](../../../project/tech-stack.md), and
[traceability](../../traceability.md). Do not restate them.

Record each finding as Blocker, Should-fix, or Nit, with `file:line`.
Then give a verdict: Pass or Changes needed.
Record the findings in the feature status file. Follow
[status](../../templates/status.md).
A Blocker MUST be fixed before the owner gate.
Opening a pull request follows [git](../git/SKILL.md).
