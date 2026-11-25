# Branch naming

Format: `<changetype>__<short_description>`

- All lowercase.
- Only letters, digits, and underscores.
- A double underscore follows the type.
- Words in the description are separated by a single underscore.

Types:

- `feature__` for a new feature
- `bugfix__` for a bug fix
- `build__` for a dependency, build change, or third-party upgrade
- `enhancement__` for an improvement to an existing feature
- `hotfix__` for an urgent production fix

Regex:

```text
^(feature|bugfix|build|enhancement|hotfix)__[a-z0-9]+(_[a-z0-9]+)*$
```

Examples:

- `feature__three_pane_new_ui`
- `bugfix__zone12_modal_not_closed_on_transition`
- `bugfix__change_group_member_to_moderator`
- `build__ember_1_7_0_upgrade`
- `enhancement__rest_2_0`
