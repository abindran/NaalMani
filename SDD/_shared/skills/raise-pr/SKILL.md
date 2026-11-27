---
name: raise-pr
description: >
  MUST be used before opening any pull request. Check the branch,
  run local checks, fill the template, and target main.
---

# Raise a pull request

1. Confirm the code review verdict is Pass in the feature status file.
   Follow [review](../review/SKILL.md) and
   [status](../../templates/status.md).
2. Check the branch name with
   [create-branch](../create-branch/SKILL.md).
3. Run lint and tests locally. Follow
   [traceability](../../traceability.md).
4. Pick the template.
   - `bugfix__` and `hotfix__`: `?template=bugfix.md`.
   - Every other branch: the default template.
5. Fill every section.
   - Spec: path to the spec, or N/A.
   - Requirements: REQ IDs, or N/A.
   - Summary: why, and what.
   - Bug fix also: Current behavior, Expected behavior, Root cause.
   - QA: the spec's Given/When/Then scenarios.
   - Validation: copy the table from the feature status file.
     Follow [status](../../templates/status.md).
6. Target `main`.
7. Title: `[CHANGE_TYPE] Short description`.
   `CHANGE_TYPE` MUST be `FEATURE`, `BUGFIX`, `BUILD`,
   `ENHANCEMENT`, or `HOTFIX`, and MUST match the branch prefix.
   It MUST match `^\[(FEATURE|BUGFIX|BUILD|ENHANCEMENT|HOTFIX)\] \S.*$`.
   Example: `[BUILD] Decide tech stack`.
   NEVER use another title format.
8. Squash-merge into `main`. The commit message is that title.
   Follow the hard rule in [AI_ROOT](../../../AI_ROOT.md).
