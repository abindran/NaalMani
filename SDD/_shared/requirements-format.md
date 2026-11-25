# Requirements format

## IDs

`REQ-<AREA>-<NNN>`

- `AREA` is a short uppercase token, such as `CAL`.
- `NNN` is three digits, starting at `001` inside that area.
- An ID is permanent. Never reuse it, even if the requirement is removed.

## Wording

Write each requirement in EARS form.

- Ubiquitous: The system shall ...
- Event-driven: WHEN `<trigger>`, the system shall ...
- State-driven: WHILE `<state>`, the system shall ...
- Unwanted: IF `<condition>`, THEN the system shall ...

## Acceptance criteria

Give at least one Given/When/Then scenario for each requirement.

- Given `<context>`
- When `<action>`
- Then `<outcome>`

## Required sections

A requirements document has these sections:

- Requirements
- Out of scope
- Open questions
