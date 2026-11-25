# Branch naming

A branch name MUST match `<changetype>__<short_description>`.

- All lowercase.
- Only letters, digits, and underscores.
- A double underscore follows the type.
- Words in the description are separated by a single underscore.

Allowed types are `feature`, `bugfix`, `build`, `enhancement`, and
`hotfix`.

Regex:

```text
^(feature|bugfix|build|enhancement|hotfix)__[a-z0-9]+(_[a-z0-9]+)*$
```

Follow [create-branch](../skills/create-branch/SKILL.md) for the steps.
Do not copy those steps here.
