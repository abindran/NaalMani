# Design source

This directory is the only home for design source in SDD.

## Hard rules

- Every design value in code MUST come from this directory.
- The owner supplies token values. An agent MUST NOT invent
  product visual design.
- Tokens live as JSON under `tokens/`. Top-level keys are
  `color`, `fontFamily`, `spacing`, `radius`, `breakpoint`,
  and `zIndex`. Nested keys are token names. Leaf values are
  strings.
- A Node script that uses only Node built-ins MUST read that
  JSON and write generated CSS custom properties and the
  Tailwind theme bridge under a generated path the app
  imports. NEVER hand-edit the generated files.
- Component contracts live under `components/` as design-spec
  files. Layout contracts live under `layouts/` as design-spec
  files.
- Application and style code MUST use the generated custom
  properties or Tailwind theme keys. NEVER hard-code a token
  value.
- Stylelint `declaration-strict-value` MUST fail on
  `color`, `background-color`, `font-family`, and `z-index`
  when the value is not a custom property from the generated
  file. Spacing, radius, and breakpoint values enter code only
  through the generated Tailwind theme; a hard-coded length or
  breakpoint in app or style code outside that generated file
  MUST fail CI.
- Until the owner supplies values, `tokens/` MAY hold JSON
  objects that include the required top-level keys with empty
  objects as values. The placeholder page may render without
  visual tokens. It still MUST NOT hard-code design values.

## Specs

Write a design spec from
[design-spec](../_shared/templates/design-spec.md).
Path: `SDD/design/components/<name>.md` or
`SDD/design/layouts/<name>.md`.
