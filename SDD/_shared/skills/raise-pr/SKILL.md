---
name: raise-pr
description: >
  MUST be used before opening any pull request. Check the branch,
  run local checks, fill the template, and target main.
---

# Raise a pull request

1. Check that the branch name matches
   [branch naming](../../guidelines/branch-naming.md).
2. Confirm the tests were written after the implementation and are in
   this same branch. Every requirement has at least one test tagged
   with its REQ ID. Run lint and tests locally. Do not open the
   request until the tests pass.
3. Pick the template.
   - Use `bugfix.md` via `?template=bugfix.md` for `bugfix__` and
     `hotfix__` branches.
   - Use the default template for every other branch.
4. Fill every section.
   - Spec: path to the spec, or N/A.
   - Requirements: REQ IDs, or N/A.
   - Summary: why the change is needed, and what changed.
   - For a bug fix, also fill Current behavior, Expected behavior,
     and Root cause.
   - QA: the spec's Given/When/Then scenarios.
5. Target `main`.
6. Set the title to `<changetype>: <summary>`.

NEVER merge when continuous integration fails.
NEVER merge without the approval that
[the workflow](../../workflow.md) defines.
