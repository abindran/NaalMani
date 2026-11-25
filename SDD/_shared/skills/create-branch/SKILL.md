---
name: create-branch
description: >
  MUST be used before creating any git branch. Pick the change type,
  build the branch name, and branch from an up-to-date main.
---

# Create a branch

1. Pick one change type.
   - `feature` for a new feature.
   - `bugfix` for a bug fix.
   - `build` for a dependency, build change, or third-party upgrade.
   - `enhancement` for an improvement to an existing feature.
   - `hotfix` for an urgent production fix.
2. Build `<changetype>__<short_description>`.
   - Use lowercase letters, digits, and underscores only.
   - Put a double underscore after the type.
   - Separate words with a single underscore.
3. Validate the name against this regex:

   `^(feature|bugfix|build|enhancement|hotfix)__[a-z0-9]+(_[a-z0-9]+)*$`

4. Update `main`, then create the branch from that `main`.

Examples:

- `feature__three_pane_new_ui`
- `bugfix__zone12_modal_not_closed_on_transition`
- `bugfix__change_group_member_to_moderator`
- `build__ember_1_7_0_upgrade`
- `enhancement__rest_2_0`

NEVER push directly to `main`.
NEVER use another branch-name format.
