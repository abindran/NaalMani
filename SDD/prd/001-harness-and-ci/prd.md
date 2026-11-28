---
status: Draft
supersedes: []
---

# PRD: Harness and CI

## Problem

Later features have no enforced harness. Nothing checks types, lint,
tests, traceability, or docs before merge. Deploy of `main` is
separate.

## Users

- The owner.
- The AI agents.

## Goals

A working harness so every later feature is checked before merge.
Tools and versions: [tech stack](../../project/tech-stack.md).
Do not restate them.

- Strict type checking.
- Lint fails on any warning. The format check fails when files
  differ.
- The stack's pre-commit hook runs lint and format.
- Vitest coverage must reach 100% of lines, branches, functions,
  and statements under `src/`, including Astro pages. Files named
  `*.test.ts` or `*.spec.ts` are excluded.
- Property tests: `REQ-HRN-006`.
- Golden-file tests: `REQ-HRN-007`.
- End-to-end cases: `REQ-HRN-008`. Chromium only.
- Traceability: `REQ-HRN-009`.
- Doc generation: `REQ-HRN-010`.
- CI: `REQ-HRN-011`.
- Deploy `main` only. No preview deploy. The Cloudflare Pages
  project name is `naalmani`.
- A minimal placeholder page exists only to prove build and deploy.
- The repository uses the license named in the tech stack.

## Non-goals

- A panchangam engine.
- Ephemeris integration.
- Real UI design.

## Owner-only

The agent MUST list these and MUST NEVER work around them.

- Squash-only merge setting, with the title as the commit message.
- Connecting Cloudflare Pages, including turning preview
  deployments off.
- Secrets.
- Verifying extracted golden values before they are committed.
- Branch protection that requires CI.

## Open questions

None.

## Changes

- `REQ-HRN-001` added. Scaffold the app from the tech stack, with
  pins, a lockfile, and frozen installs. Include the UI toolchain
  for the placeholder page. Do not add the ephemeris dependency.
- `REQ-HRN-002` added. CI typechecks with `tsc --noEmit`.
- `REQ-HRN-003` added. ESLint is the one JavaScript linter.
  It uses the
  stack's typescript-eslint `strict-type-checked` and
  `stylistic-type-checked` configs, plus
  `explicit-function-return-type` and
  `explicit-module-boundary-types`. Warnings fail. Stylelint
  and markdownlint fail on any warning. The format check fails
  when files differ. The format check excludes
  `tests/golden/`.
- `REQ-HRN-004` added. The pre-commit hook runs the same lint
  and format checks as CI.
- `REQ-HRN-005` added. Vitest coverage must reach 100% of lines,
  branches, functions, and statements under `src/`, including
  Astro pages. Files named `*.test.ts` or `*.spec.ts` are
  excluded. A file with no executable statements is not a gap.
- `REQ-HRN-006` added. Canonical JSON is UTF-8. Object keys are
  sorted at every depth by Unicode code point. Array order stays
  as written. Tamil text stays as characters, not a backslash-u
  escape. Insignificant whitespace is omitted. JSON numbers
  use decimal form, with no exponent and no trailing `.0`.
  A test fails when
  a write breaks one of those rules. fast-check generates a JSON
  value. Two canonical writes of that value return the same
  bytes. The tests do not call a model and do not assert
  panchangam results.
- `REQ-HRN-007` added. The golden source is every daily sheet
  JPEG for 2027, 365 files, at
  `/wp-content/dctimages/daily/2027/{dd}-{mm}-2027.jpeg` on
  `www.dailycalendartamil.com`. `{dd}` and `{mm}` are two digits,
  as in `01-01-2027.jpeg`. Commit the bytes at
  `tests/golden/images/2027/{dd}-{mm}-2027.jpeg`. An agent reads
  each image once, with multimodal vision, and writes structured
  JSON at `tests/golden/normalized/2027/{dd}-{mm}-2027.json`.
  That read is a one-time data task. It is not a CI step. There
  is no OCR service and no API key.
  `tests/golden/ATTRIBUTION.md` holds the attribution and the
  note that the site owner granted permission to commit these
  images in this repository. The owner
  verifies the JSON before it is committed. The agent MUST NOT
  commit it without that check. The committed images and the
  committed JSON are the golden truth. CI validates each
  committed JSON file against the schema. A missing file or a
  schema failure fails. The committed JSON must be canonical,
  and CI fails if it is not. Prettier MUST NOT reformat files
  under `tests/golden/`. For each of the 365 days, both the
  JPEG and the JSON must be present. CI does not build a second
  extraction.
  CI MUST NOT call a model and MUST NOT read the images to
  extract again.
  The JSON object has these properties. Keys are
  `gregorianDay`, `gregorianMonth`, `gregorianYear`,
  `gregorianMonthName`, `tamilYear`, `tamilMonth`, `tamilDay`,
  `weekday`, `islamicMonth`, `islamicDay`, `arrow`, `dateMark`,
  `tithis`, `tithiCell`, `nakshatras`, `thyajyam`, `yoga`,
  `notes`, `headerAdvice`, `headerLabel`, `lowerCell`, `sunrise`, `lagna`,
  `gowriNallaNeram`, `nallaNeram`, `rahuKalam`, `kuligai`,
  `yamagandam`, `soolam`, `parigaram`, `karana`, `rasiPalan`,
  `chandrashtamam`, `planetCells`, and `transitLines`.
  `arrow` is `horizontal`, `up`, or `down`, and is omitted
  when no arrow is printed. `dateMark` is `star` or `circle`,
  and is omitted when neither is printed.
  Nested shapes: `tithis` and `nakshatras` are arrays of
  `{name, naazhigai, vinadi, clock}`. For `60 (முழுவதும்)`,
  omit `vinadi` and set `clock` to `முழுவதும்`. `thyajyam` is
  an array of `{label, intervals}`. `intervals` is an array of
    strings. A printed Tamil digit zero (U+0BE6) stays that
    character, not ASCII `0`. ASCII `0` is stored only when
    the sheet prints ASCII `0`. `yoga` and
  `transitLines` are arrays of strings. `lagna` is
  `{sign, duration}`, both strings. A blank lagna cell is
  `""`. `gowriNallaNeram` and
  `nallaNeram` are `{morning, evening}` strings. A blank
  span is `""`. `rasiPalan`
  is an array of `{sign, note}`. `planetCells` is an array of
  `{index, text}`. Empty text is `""`.
  - Gregorian date. `gregorianDay`, `gregorianMonth`,
    `gregorianYear`, and `tamilDay` are JSON numbers, not
    zero-padded strings. If the sheet omits the year digits,
    the year comes from the file name. The Tamil name of that
    Gregorian month is its own property.
  - Tamil year, Tamil month, and Tamil day.
  - Weekday.
  - Islamic date. `islamicMonth` is a string. `islamicDay` is
    a JSON number. A month name broken across lines is joined
    with no space.
  - The arrow is only a directional mark: horizontal, up, or
    down. It may sit between the numerals, in the year slot, or
    below the date. A star or a circle on the same day is also
    stored, as `star` or `circle`. Both can appear with the
    arrow. `dateMark` holds one of them, not both. A star or
    a circle is not the arrow.
  - Every timed tithi on the opening line. A timing whose name
    is one of the 27 nakshatra names is a nakshatra, not a
    tithi. A timing is a tithi or a nakshatra only when it is a
    name plus `N.N` and a parenthetical clock, before thyajyam.
    `தியா`, `சேஷம்`, and a yoga name are not tithis. Every other
    such timing on that line is a tithi. Each one stores the
    name, naazhigai and vinadi as the printed digit strings,
    and the clock time
    as a string. That string keeps `கா.` or `மா.` and drops
    the parenthesis characters. The ending tithi is the last timed tithi on
    that line. An earlier tithi timing on that line is also
    stored. The nakshatra timing is the nakshatra field.
  - Tithi cell name, stored even when it matches the ending
    tithi.
  - Nakshatras, an array. Each item is a name and its end time
    in naazhigai, vinadi, and clock time. One nakshatra is a
    one-item array.
  - Every thyajyam value. The label `தியா` or `சேஷம்` is
    stored. The following tokens, including `0`, one `N.N`, or a
    comma-separated pair as two interval strings, with the
    space after the comma dropped, belong to
    thyajyam. A line break after that comma continues the pair.
    The second number stays an interval. The comma is not kept
    on the first interval. A name followed by `மேல்` does not belong to
    thyajyam. A second label starts another thyajyam value.
    A name followed by
    `N.N` and `மேல்` belongs to yoga, not thyajyam. A yoga
    name with no `மேல்`, such as one ending in `யோகம்`, also
    belongs to yoga. If `மேல்` is present, yoga runs from the
    name before `மேல்` through the next token that contains
    `யோகம்`, inclusive, even when that first name also contains
    `யோகம்`. If `மேல்` is absent, yoga is one array element:
    the token that contains `யோகம்`. Spaces inside that
    name are kept. A line break is a token boundary. Inside a
    name that is one element, that break is one space. `N.N`
    stuck to `மேல்` is two elements. A name stuck to a number
    is two elements. A line break inside the name is one space.
    A period after the name is dropped. `N.N` and `மேல்` are
    their own elements.
    `சித்த யோகம் 29.18 மேல் அமிர்த யோகம்` is
    `["சித்த யோகம்", "29.18", "மேல்", "அமிர்த யோகம்"]`.
    The notes paragraph starts after that span. A
    later `யோகம்` stays in the notes.
  - Yoga, always an array of tokens. A single name is one
    token. A changeover is a name, an optional `N.N`, `மேல்`,
    and a second name. `மேல்` is required for a changeover.
  - Notes paragraph. It is the prose after the ending tithi,
    nakshatra, thyajyam, and yoga values.
  - The header advice text. A second label beside that
    sentence is `headerLabel`, not part of the sentence and
    not a drawing. `headerLabel` is omitted when no second
    label is printed. Wrapped lines in this field, in
    the notes paragraph, and in the lower-cell paragraph are
    joined with one space. Newlines are not stored.
  - The lower-cell paragraph. It may be a dietary note or a
    remedy. The stored value is the printed text.
  - Sunrise.
  - Lagna irruppu: the printed sign text, including `லக்ன`,
    plus one printed `N.N` token. The words `இருப்பு நாழிகை
    வினாடி` are not stored. That token is not split into
    integers.
  - Gowri nalla neram, morning and evening. A printed dash is
    stored.
  - Nalla neram, morning and evening, the same way.
  - Rahu kalam, kuligai, and yamagandam, each stored as the
    printed clock span.
  - Soolam and parigaram, each stored as the printed text.
  - Karana, stored as the printed clock span.
  - Rasi palan. Each item is the sign name in the left cell and
    the note in the right cell, row by row from மேஷம் through
    மீனம். Array order is not key-sorted.
  - Chandrashtamam, stored as the printed text.
  - Planet grid. Cells are an array in printed order, starting
    at the top-left and moving left to right, then the next
    row, skipping the center. There are 12 outer cells, indexed
    from 0. The sign is not printed in the cell, so the JSON
    stores the index and the marks, and does not invent a sign
    name. The cell text is the
    planet marks, joined with one space when several are
    printed, which may be
    more than one, or empty. The center is a separate array of
    transit lines. Each line keeps the printed tokens,
    including a parenthetical note.
  - Each time field keeps its own printed token. Ending tithi
    and nakshatra store naazhigai and vinadi as the printed
    digit strings from the unparenthesized `N.N`, and store the
    parenthetical clock time as a string. A Tamil digit zero
    stays U+0BE6. `60 (முழுவதும்)` stores those printed digits, no
    vinadi, and the string `முழுவதும்`. Thyajyam stores the tokens from its own
    field, and no clock time. Lagna irruppu stores the rising
    sign plus `N.N`, and no clock time. The words `இருப்பு
    நாழிகை வினாடி` are not stored. Sunrise is the bare time
    under `சூ.உ.`.
    Karana, rahu kalam, kuligai, and yamagandam are spans with
    no `கா.` or `மா.` prefix. Gowri nalla neram and nalla neram
    use the labels `காலை` and `மாலை`. Those labels are not
    stored. A blank cell is `""`. A hyphen run is copied as
    printed.
  - The image file keeps any drawing. The JSON does not.
  - This feature computes no panchangam output. It ships the
    runner and the dataset pipeline. Comparison to computed
    output starts with the first panchangam feature.
- `REQ-HRN-008` added. End-to-end YAML cases under `tests/e2e/cases/`
  have no selectors or code. They are schema-validated. One runner
  maps step names and check names to page-object methods. They use
  the stack's locator limits, carry a REQ id, and fail on an
  unknown step or an unknown check name. The runner copies
  the case REQ id onto the Playwright test as `@` plus that
  id. One case opens the
  placeholder page. The browser is Chromium only.
- `REQ-HRN-009` added. The traceability check follows
  [traceability](../../_shared/traceability.md). It reads every
  feature PRD under `SDD/prd/`.
  `SDD/specs/<feature>/status.md` governs this check, and it
  matches that feature PRD's `status`. Before that status is
  `Delivered`, the PRD is the only live source. A pull request
  includes the implementation when its diff changes a file
  outside `SDD/`. On that diff only: every `Delivered`
  feature is checked; a feature that is not `Delivered` is
  checked when `SDD/specs/<feature>/` is in the diff. If
  none is in the diff, no not-`Delivered` feature is checked,
  except the only
  feature that is not `Delivered` is still checked when its
  spec directory is already on the branch. On that
  implementation diff, if more than one
  feature is not `Delivered` and none of those paths is in
  the diff, the check fails. "Not in the diff"
  means the path is absent from the diff, not missing from
  the repository. A
  missing test for a live requirement of a checked feature
  fails. A feature that is not checked does not fail. A
  docs-only diff, one with no file outside `SDD/`, checks a
  feature only when that feature is `Delivered`, and then a
  missing test fails. A feature that is not `Delivered` does
  not fail a docs-only diff for a missing test. After
  `Delivered`, the spec is the
  only live source and the check reads the spec. The spec is
  written at the Spec gate. At Deliver it records the shipped
  behavior. Before `Delivered`, an ID is live when the PRD's
  latest bullet for it is `added` or `changed`, and retired
  when that bullet is `removed`. After `Delivered`, an ID is
  live when the spec states it. The spec has no `added` or
  `changed` bullets. A
  test for an ID that is not live fails. When a later
  feature is `Delivered` and its `supersedes` lists another
  PRD path, the replaced feature's spec leaves the live set.
  The later feature's spec stays, and an ID it states stays
  live. The check
  fails if the feature
  status file and the PRD `status` differ. The check fails if
  `SDD/_shared/traceability.md`, `SDD/AI_ROOT.md`, or
  `SDD/project/tech-stack.md` is missing, or if a feature PRD or
  `SDD/specs/<feature>/status.md` is missing. A missing spec does
  not fail before that status is `Delivered`. After that, a
  missing spec fails. A missing ADR does not fail.
- `REQ-HRN-010` added. CI runs the TypeDoc build the stack
  requires.
- `REQ-HRN-011` added. CI runs install, ESLint, Stylelint,
  markdownlint, `prettier --check`, `tsc --noEmit`, the TypeDoc
  build, unit tests with coverage, golden tests, Playwright,
  the traceability check, and the build on each pull request.
  Each must pass before merge.
- `REQ-HRN-012` added. The owner's Cloudflare Pages connection
  deploys `main` only, to project `naalmani` at
  `naalmani.uyil.org`. CI does not deploy. The CI workflow MUST
  NOT define a preview deploy.
- `REQ-HRN-013` added. A minimal placeholder page proves build and
  deploy.
- `REQ-HRN-014` added. The repository uses the license named in the
  tech stack.

Status, shipped specs, and append-only PRDs:
[workflow](../../_shared/workflow.md).
