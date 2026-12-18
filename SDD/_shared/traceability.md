# Traceability

- A unit test under `tests/` carries `[REQ-...]` in the test
  name.
- A Playwright test under `automation/` carries the `@REQ-...`
  tag.
- Tests MUST ship in the same pull request as the implementation.
- Every requirement MUST have at least one test tagged with its REQ ID.
- Every test references a requirement.
- Opening that pull request follows [git](skills/git/SKILL.md).

A CI check for this is planned. It is not built yet.
