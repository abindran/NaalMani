# Design source

This directory is the only home for design source in SDD.

## Hard rules

- Every design value in the sheet MUST come from this directory.
- `DESIGN.md` is the narrative and the Google Labs token spec.
- `tokens/sheet.json` is the file the renderer reads.
  Top-level keys are `color`, `fontFamily`, `fontSize`,
  `spacing`, `radius`, `breakpoint`, and `zIndex`.
  Nested keys are token names. Leaf values are strings.
- The sheet stylesheet uses the custom properties the
  renderer emits from `tokens/sheet.json`. It MUST NOT
  hard-code a color, a font family, or a length.
- Component and layout contracts live under `components/`
  and `layouts/`.
- An agent MUST NOT invent a second palette. Change
  `DESIGN.md` and `tokens/sheet.json` together.

## Specs

Write a design spec from
[design-spec](../_shared/templates/design-spec.md).
Path: `SDD/design/components/<name>.md` or
`SDD/design/layouts/<name>.md`.
