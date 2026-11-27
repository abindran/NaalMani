# Response format

Every reply at the end of an SDD step MUST use this shape.

- Feature and phase. Read them from the feature status file.
  Follow [status](templates/status.md).
- Done. What changed, with file paths.
- Checks. Use the Validation table.
  Follow [status](templates/status.md).
- Blockers.
- Human input needed. The exact approval or decision the owner
  must give, or `None`.
- Next step.

NEVER pad.
NEVER restate file contents.
ALWAYS name the exact owner command needed at a gate.
