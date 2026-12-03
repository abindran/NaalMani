---
name: git
description: >
  ALWAYS load before any branch, commit, or pull request work.
  Single home for every git rule.
---

# Git

This file is the only home for branch, commit, and pull request
rules.

## Hard rules

- NEVER commit or push directly to `main`.
- NEVER merge a pull request. The owner reviews and merges.
- NEVER land a change on `main` when CI fails.
- ALWAYS squash-merge to one commit. NEVER merge-commit or
  rebase-merge.
- The squash commit message MUST be the pull request title.
- NEVER open a pull request without the matching template.
- NEVER open a pull request until the review verdict in the
  feature status file is Pass. Follow
  [review](../review/SKILL.md) and
  [status](../../templates/status.md).

## Change types

Pick one:

- `feature` for a new feature.
- `bugfix` for a bug fix.
- `build` for a dependency, build change, or third-party upgrade.
- `enhancement` for an improvement to an existing feature.
- `hotfix` for an urgent production fix.
- `docs` for documentation-only work.

The pull request title type MUST match the branch prefix:

| Branch prefix | Title type |
| --- | --- |
| `feature` | `FEATURE` |
| `bugfix` | `BUGFIX` |
| `build` | `BUILD` |
| `enhancement` | `ENHANCEMENT` |
| `hotfix` | `HOTFIX` |
| `docs` | `DOCS` |

## Branch

1. Pick one change type.
2. Build `<changetype>__<short_description>`.
   - Use lowercase letters, digits, and underscores only.
   - Put a double underscore after the type.
   - Separate words with a single underscore.
3. Validate the name against:

   `^(feature|bugfix|build|enhancement|hotfix|docs)__[a-z0-9]+(_[a-z0-9]+)*$`

4. Update `main`, then create the branch from that `main`.

Examples:

- `feature__three_pane_new_ui`
- `bugfix__zone12_modal_not_closed_on_transition`
- `build__ember_1_7_0_upgrade`
- `enhancement__rest_2_0`
- `docs__centralize_git_rules`

## Commit

1. Commit only on the working branch from this skill.
2. Write a clear commit message that names the change.
3. Push the working branch to the remote.
4. NEVER push commits meant for a new change onto a branch whose
   pull request the owner already merged.

## Refresh from main

1. Fetch the latest `main`.
2. Rebase the working branch onto that `main`.
3. Resolve conflicts on the working branch.
4. Force-push only that working branch with `--force-with-lease`.
5. NEVER rebase `main`. NEVER force-push `main`.

## Pull request

1. Confirm the review verdict is Pass in the feature status file.
2. Confirm the branch name matches this skill.
3. Run lint and tests locally. Those checks MUST pass before
   the pull request opens. Follow
   [traceability](../../traceability.md).
4. Pick the template.
   - `bugfix__` and `hotfix__`: `?template=bugfix.md`.
   - Every other branch: the default template.
5. Fill every section.
   - Spec: path to the spec, or N/A.
   - Requirements: REQ IDs, or N/A.
   - Summary: why, and what.
   - Bug fix also: Current behavior, Expected behavior, Root
     cause.
   - QA: the spec's Given/When/Then scenarios.
   - Validation: copy the table from the feature status file.
     Follow [status](../../templates/status.md).
6. Target `main`.
7. Title: `[CHANGE_TYPE] Short description`.
   `CHANGE_TYPE` MUST be one of the title types in this skill,
   and MUST match the branch prefix.
   It MUST match
   `^\[(FEATURE|BUGFIX|BUILD|ENHANCEMENT|HOTFIX|DOCS)\] \S.*$`.
   Example: `[DOCS] Centralize git rules in one skill`.
   NEVER use another title format.
8. Leave the pull request open. NEVER merge it.

## Owner merge

The owner reviews the pull request and merges it.

- The repository MUST use squash-only merge.
- The squash commit message MUST be the pull request title.
- CI MUST be green before that merge.

List those merge settings as owner-only when a harness pull
request names them. NEVER work around them.

## Merge before cleanup

When the owner merges before leftover local work is pushed:

1. NEVER push more commits to the merged branch.
2. Fetch the latest `main`.
3. Create a new branch from that `main` with this skill.
4. Commit the leftover work on that branch.
5. Open a new pull request with this skill.
