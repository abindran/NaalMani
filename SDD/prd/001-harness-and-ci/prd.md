---
status: Draft
supersedes: []
---

# PRD: Harness and CI

## Problem

Later features have no enforced harness. Nothing checks types, lint,
tests, traceability, or docs before merge. Production deploy has no
tagged version gate.

## Users

- The owner.
- The AI agents.

## Goals

A working harness so every later feature is checked before merge.
Tools and versions: [tech stack](../../project/tech-stack.md).
Do not restate them.

- Strict type checking.
- Lint fails on any warning. The format check fails when files
  differ, except files under `tests/golden/`.
- The stack's pre-commit hook runs lint and format.
- Vitest unit, property, and golden tests live under `tests/`.
  Layout: [tech stack](../../project/tech-stack.md).
- Vitest coverage: `REQ-HRN-005`.
- Property tests: `REQ-HRN-006`.
- Golden-file tests: `REQ-HRN-007`.
- Playwright automation lives under `automation/`. Layout:
  [tech stack](../../project/tech-stack.md).
- End-to-end cases: `REQ-HRN-008`. Chromium only.
- Traceability: `REQ-HRN-009`.
- Doc generation: `REQ-HRN-010`.
- CI: `REQ-HRN-011`.
- Version-tagged production deploy: `REQ-HRN-012`. Version and
  tag rules: [git](../../_shared/skills/git/SKILL.md). Host
  pins: [tech stack](../../project/tech-stack.md).
- A minimal placeholder page exists only to prove build and deploy.
- The repository uses the license named in the tech stack.

## Non-goals

- A calculation engine or ephemeris.
- Real UI design.

## Owner-only

The agent MUST list these and MUST NEVER work around them.

- Squash-only merge setting, with the title as the commit message.
- Connecting Cloudflare Pages, turning preview deployments off,
  and turning off Git auto-deploy for `main`.
- Adding the release secrets named in the tech stack.
- Tag protection rules so release tags stay immutable, with a
  ruleset bypass that still lets the release workflow create
  `v*` tags.
- Secrets beyond those named in the tech stack.
- Verifying extracted golden values before they are committed.
- Branch protection that requires CI.
- Starting a release by manual dispatch, and any major or
  breaking version bump.

## Open questions

- Does the existing PRD approval cover the design-source
  Changes on `REQ-HRN-001` and `REQ-HRN-003`, or must the
  owner approve those Changes again?
- The PRD was edited after approval to drop Swiss Ephemeris
  and to treat committed 2027 YAML as the site data source.
  Fresh owner approval words are required.
- Confirm the first release version. The git skill default is
  `v0.1.0`.

## Changes

- `REQ-HRN-001` added. Scaffold the app from the tech stack, with
  pins, a lockfile, and frozen installs. Include the UI toolchain
  for the placeholder page.
- `REQ-HRN-002` added. CI typechecks with `tsc --noEmit`.
- `REQ-HRN-003` added. ESLint is the one JavaScript linter.
  It uses the
  stack's typescript-eslint `strict-type-checked` and
  `stylistic-type-checked` configs, plus
  `explicit-function-return-type` and
  `explicit-module-boundary-types`. Warnings fail. Stylelint
  and markdownlint fail on any warning. Formatting belongs to
  the format check. ESLint turns off a format rule that the
  format check also judges. Stylelint and markdownlint do not
  turn a rule off for that check. The format check fails when
  files differ. The format check excludes `tests/golden/`.
- `REQ-HRN-004` added. The pre-commit hook runs the same lint
  and format checks as CI.
- `REQ-HRN-005` added. Vitest unit, property, and golden tests
  live under the stack's `tests/` tree. Coverage must reach
  100% of lines, branches, functions, and statements under
  `src/`, including Astro pages. Coverage includes only `src/`.
  Files under `tests/` and `automation/` are not coverage
  targets. Files named `*.test.ts` or `*.spec.ts` are
  excluded. A file with no executable statements is not a gap.
- `REQ-HRN-006` added. Canonical YAML for site data follows
  the stack's Site data rules: UTF-8 block style, two-space
  indent, no blank lines, no document markers, keys sorted at
  every depth by Unicode code point, array order kept, Tamil
  as characters, decimal numbers with no exponent and no
  trailing `.0`. `1.50` is not canonical. `1.5` is. A strict
  Zod schema validates each file. A test fails when a write
  breaks one of those rules. fast-check generates a value.
  Two canonical writes of that value return the same bytes.
  The tests do not call a model and do not assert panchangam
  results.
- `REQ-HRN-007` added. The golden source is every daily sheet
  JPEG for 2027, 365 files, at
  `/wp-content/dctimages/daily/2027/{dd}-{mm}-2027.jpeg` on
  `www.dailycalendartamil.com`. `{dd}` and `{mm}` are two digits,
  as in `01-01-2027.jpeg`. Commit each JPEG under the stack's
  golden images path as `{dd}-{mm}-2027.jpeg`. An agent reads
  each image once, with multimodal vision, and writes structured
  YAML under the stack's golden normalized path as
  `{dd}-{mm}-2027.yml`. That read is a one-time data task. It
  is not a CI step. There is no OCR service and no API key.
  The stack's golden attribution file holds the attribution and
  the note that the site owner granted permission to commit
  these images in this repository. The owner verifies the YAML
  before it is committed. The agent MUST NOT commit it without
  that check. The committed images and the committed YAML are
  the site's data source for every daily field in 2027, and
  the golden truth for tests. CI validates each committed
  YAML file against the schema. A missing file or a schema
  failure fails. The committed YAML must be canonical, and CI
  fails if it is not. Prettier MUST NOT reformat files under
  the stack's golden tree. For each of the 365 days, both the
  JPEG and the YAML must be present. A file in those golden
  directories whose stem is not one of those 365
  `{dd}-{mm}-2027` names fails. A JPEG name ends in `.jpeg`.
  A YAML name ends in `.yml`. CI does not build a second
  extraction. Build and CI MUST NOT fetch the website, MUST
  NOT call a model, and MUST NOT read the images to extract
  again. There is no calculation engine.
  The YAML object has these properties. Keys are
  `gregorianDay`, `gregorianMonth`, `gregorianYear`,
  `gregorianMonthName`, `tamilYear`, `tamilMonth`, `tamilDay`,
  `weekday`, `islamicMonth`, `islamicDay`, `arrow`, `dateMark`,
  `tithis`, `tithiCell`, `nakshatras`, `thyajyam`, `yoga`,
  `notes`, `headerAdvice`, `headerLabel`, `lowerCell`, `sunrise`, `lagna`,
  `gowriNallaNeram`, `nallaNeram`, `rahuKalam`, `kuligai`,
  `yamagandam`, `soolam`, `parigaram`, `karana`, `rasiPalan`,
  `chandrashtamam`, `planetCells`, and `transitLines`.
  Those are the only keys. A key outside that set fails.
  An extra key at any depth fails. The schema must not drop
  it. `arrow`, `dateMark`, and `headerLabel` are omitted when
  the sheet does not print them. Every other listed key is
  required. A nested object has only the keys named for it.
  `vinadi` may be absent only for `60 (முழுவதும்)`.
  `arrow` is the string `horizontal`, `up`, or `down`.
  The property is omitted when no arrow is printed. It stores
  direction only, not a place. `dateMark` is the string
  `star`, `filledCircle`, or `openCircle`. It is not an
  object. Place is not a property. A filled circle is
  `filledCircle`. An open circle is `openCircle`. The
  property is omitted when none of those marks is printed.
  A day stores at most one of them. A day that prints more
  than one fails schema validation.
  `tithis` and `nakshatras` are arrays of objects with `name`
  (string), `naazhigai` (printed digit string), `vinadi`
  (printed digit string), and `clock` (string). For
  `60 (முழுவதும்)`, the `vinadi` property is absent, not null
  and not `""`, and `clock` is `முழுவதும்`. A printed `N.0`,
  such as `57.0`, stores `vinadi` as `0`, and the property is
  present. `thyajyam` is an array of objects with `label`
  (string `தியா` or `சேஷம்`) and `intervals` (array of
  strings). A printed Tamil digit zero (U+0BE6) stays that
  character, not ASCII `0`. ASCII `0` is stored only when the
  sheet prints ASCII `0`. `yoga` is an array of strings.
  `transitLines` is an array of strings, one string per
  printed line, from the top of the center block to the
  bottom. The printed characters are kept, including a dash
  and a parenthetical note. The line is not split on the dash.
  `lagna` is an object with `sign` and `duration`, both
  strings. `sign` includes `லக்ன` when printed. `duration` is
  the one printed `N.N` token, not split into integers. A
  blank lagna cell stores both properties as `""`.
  `gowriNallaNeram` and `nallaNeram` are objects with
  `morning` and `evening`, both strings. `morning` is the
  span printed with `காலை`, without that label or its colon.
  `evening` is the span printed with `மாலை`, without that
  label or its colon. A printed
  dash stays in that string. A blank span is `""`.
  `rasiPalan` is an array of objects with `sign` and `note`,
  both strings. `planetCells` is an array of objects with
  `index` (number) and `text` (string). No marks store
  `""`. One mark stores that mark. Several marks are joined
  with one space.
  A stored string keeps no newline. Every line break in a
  stored string is one space, except a line break the yoga
  rules call a token boundary, and except a line break inside
  a tithi or nakshatra name. Those name breaks join with no
  space, and the exact nakshatra match uses that joined
  string. This is the stored-string line-break rule. It
  covers every stored string, including a yoga name and an
  Islamic month.
  - Gregorian date. `gregorianDay`, `gregorianMonth`,
    `gregorianYear`, and `tamilDay` are numbers, not
    zero-padded strings. If the sheet omits the year digits,
    the year comes from the file name. The Tamil name of that
    Gregorian month is its own property.
  - Tamil year, Tamil month, and Tamil day.
  - Weekday.
  - Islamic date. `islamicMonth` is a string. `islamicDay` is
    a number. A month name broken across lines follows
    the stored-string line-break rule.
  - The arrow is only a directional mark: horizontal, up, or
    down. It may sit between the month numeral and the year
    digits, in the year slot, or below the date. A star, a
    filled circle, or an open circle is `dateMark`, wherever
    it is printed beside the date. Position does not choose
    the field. Shape does. `dateMark` stores no place. A star
    or a circle is not the arrow.
  - Every timed tithi on the opening line. The opening line is
    the tithi and nakshatra timings before the first `தியா` or
    `சேஷம்`, including a wrap of one of those timings. A wrap
    does not start a new field. A timing whose name
    is one of the 27 nakshatra names in the glossary is a
    nakshatra, not a tithi. The match is the exact string.
    A timing is a tithi or a nakshatra only when it is a
    name plus `N.N` and a parenthetical clock, or the form
    `60 (முழுவதும்)`, and it sits before thyajyam.
    `தியா`, `சேஷம்`, and a yoga name are not tithis. Every other
    such timing on that line is a tithi. Each one stores the
    name, naazhigai and vinadi as the printed digit strings,
    and the clock time
    as a string. That string keeps `கா.` or `மா.` and drops
    the parenthesis characters. It also drops one colon that
    is the next character after `கா.` or `மா.`. A later colon
    in the time stays.
    The ending tithi is the last timed tithi on
    that line. An earlier tithi timing on that line is also
    stored. The nakshatra timing is `nakshatras`.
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
    belongs to yoga when it is the first such token. A later
    one is notes. If `மேல்` is present, yoga runs from the
    name before `மேல்` through the next token that contains
    `யோகம்`, inclusive, even when that first name also contains
    `யோகம்`. If `மேல்` is absent, yoga is one array element:
    the first token that contains `யோகம்`. If `மேல்` is present and no
    later token contains `யோகம்`, yoga runs from the name
    before `மேல்` through `மேல்`, inclusive. Spaces inside a
    name are kept. A line break inside one yoga token is one
    space, by the stored-string rule. The yoga span ends at
    its last token. Prose on that same line after the span,
    and the following lines of that paragraph, is the notes.
    A line break inside the notes is one space in the notes
    string, not inside a yoga token. A line break is also a token
    boundary, and is not stored as a space, when the next
    line starts with `N.N`, with `மேல்`, or with the next
    name after `மேல்`. `N.N` stuck to `மேல்` is two
    elements. A name stuck to a number is two elements. A
    period after the name is dropped. `N.N` and `மேல்` are
    their own elements.
    `சித்த யோகம் 29.18 மேல் அமிர்த யோகம்` is
    `["சித்த யோகம்", "29.18", "மேல்", "அமிர்த யோகம்"]`.
    The notes paragraph starts after the yoga span. A token
    that contains `யோகம்` and sits outside that span stays in
    the notes.
  - Yoga, always an array of tokens. A single name is one
    token. A changeover is a name, an optional `N.N`, and
    `மேல்`, plus a second name when a later token contains
    `யோகம்`. `மேல்` is required for a changeover. With no
    second name, the span still ends at `மேல்`.
  - Notes paragraph. It is the prose after the ending tithi,
    nakshatra, thyajyam, and yoga values, including text on
    the yoga line after the yoga span.
  - The header advice text. Length is the number of Unicode
    code points. `headerAdvice` is required. When the band
    above the date grid has no text block, `headerAdvice` is
    `""` and `headerLabel` is omitted. One text block is
    `headerAdvice`, and `headerLabel` is omitted. When there
    are two or more, the block with the greatest length is
    `headerAdvice`. A tie uses the leftmost of those blocks.
    Every other block, from left to right, is joined with one
    space into `headerLabel`. A drawing is not a text block.
    Both strings follow the stored-string line-break rule.
  - The lower-cell paragraph. It may be a dietary note or a
    remedy. The stored value is the printed text.
  - Sunrise.
  - Lagna irruppu. `sign` is the printed sign text, including
    `லக்ன`. `duration` is one printed `N.N` token, not split
    into integers. The words `இருப்பு நாழிகை வினாடி` are not
    stored. A blank cell stores both properties as `""`.
  - Gowri nalla neram. `morning` and `evening` are the printed
    spans. The labels `காலை` and `மாலை`, and a colon after
    either label, are not stored. A printed dash stays in the
    span string.
  - Nalla neram, morning and evening, the same way.
  - Rahu kalam, kuligai, and yamagandam, each stored as the
    printed clock span.
  - Soolam and parigaram, each stored as the printed text.
  - Karana, stored as the printed clock span.
  - Rasi palan. Each item is an object with `sign` and `note`.
    `sign` is the name in the left cell. `note` is the text in
    the right cell, row by row from மேஷம் through மீனம்.
    Array order is not key-sorted.
  - Chandrashtamam, stored as the printed text.
  - Planet grid. The grid is four columns and four rows. The
    center is the inner two columns of the inner two rows.
    Those four slots are not planet cells. They hold
    `transitLines`. The twelve outer cells are `planetCells`,
    read left to right, then the next row, skipping that
    center. `index` is a number from 0 through 11 in that
    order. Array order is that same order. `index` is not a
    sign name and not a sign number. The sign is not printed
    in the cell, so the YAML does not invent one. `text` is
    `""` when the cell has no mark, the one mark when it has
    one, and the marks joined with one space when it has
    several. Each transit line is one string. A dash and a
    parenthetical note stay in that string.
  - Each time field keeps its own printed token. Ending tithi
    and nakshatra store naazhigai and vinadi as the printed
    digit strings from the unparenthesized `N.N`, and store the
    parenthetical clock time as a string. A Tamil digit zero
    stays U+0BE6. `60 (முழுவதும்)` stores those printed digits,
    omits the `vinadi` property, and sets `clock` to
    `முழுவதும்`. A printed `N.0` stores `vinadi` as `0`.
    Thyajyam stores the tokens from its own field, and no
    clock time. Lagna irruppu stores `sign` and `duration`,
    and no clock time. The words `இருப்பு நாழிகை வினாடி` are
    not stored. Sunrise is the bare time under `சூ.உ.`.
    Karana, rahu kalam, kuligai, and yamagandam are spans with
    no `கா.` or `மா.` prefix. Gowri nalla neram and nalla neram
    use the labels `காலை` and `மாலை`. Those labels are not
    stored. A blank string field is `""`. A blank lagna cell
    stays an object whose `sign` and `duration` are `""`.
    A hyphen run is copied as printed.
  - The image file keeps any drawing. The YAML does not.
  - This feature ships the runner and the dataset pipeline.
    The committed YAML is the site data. There is no
    calculation engine and no ephemeris.
- `REQ-HRN-008` added. End-to-end YAML cases follow the stack's
  automation model. Layout, case fields, locators, reporting,
  and the schema and registry unit tests:
  [tech stack](../../project/tech-stack.md). One case opens
  the placeholder page.
- `REQ-HRN-009` added. The traceability check follows
  [traceability](../../_shared/traceability.md). It reads every
  feature PRD under `SDD/prd/`.
  `SDD/specs/<feature>/status.md` governs this check, and it
  matches that feature PRD's `status`. Before that status is
  `Delivered`, the PRD is the only live source. A pull request
  includes the implementation when its diff changes a file
  outside `SDD/`. On that diff only: every `Delivered`
  feature is checked, except one whose PRD path is an exact
  `supersedes` entry of a later `Delivered` feature. A
  feature that is not `Delivered` is
  checked when `SDD/specs/<feature>/` is in the diff. A spec
  directory is in the diff when at least one file whose path
  starts with `SDD/specs/<feature>/` is in the diff. It is
  not in the diff when no such file is in the diff. The
  directory entry itself is not what the diff lists. If none
  is in the diff, no not-`Delivered` feature is checked,
  except the only feature that is not `Delivered` is still
  checked when its spec directory is already on the branch.
  On that implementation diff, if more than one feature is
  not `Delivered` and none of those directories is in the
  diff, the check fails. When more than one feature is not
  `Delivered` and the diff includes at least one of those
  spec directories, only those features are checked. Another
  not-`Delivered` feature whose directory is not in the diff
  is not checked, and a missing test for it does not fail.
  The sole not-`Delivered` feature is still checked when its
  directory is not in the diff. "Not in the diff" means no
  file under that directory is in the diff, not that the
  directory is missing from the repository. A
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
  `changed` bullets. A test for an ID that is not live fails
  only for a feature the check is already checking. A feature
  that is not checked does not fail, including when a retired
  ID still has a test. A docs-only diff does not check a
  feature that is not `Delivered`, so a retired ID there does
  not fail that diff. `supersedes` lists repo-relative PRD
  paths, matched as exact strings, such as
  `SDD/prd/001-harness-and-ci/prd.md`. When a later feature
  is `Delivered` and its `supersedes` lists another PRD path,
  the replaced feature is not checked and its spec leaves
  the live set. A test whose only home was that replaced
  feature does not fail. The later feature's spec stays, and
  an ID it states stays live. The check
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
- `REQ-HRN-014` added. The repository uses the license named
  in the tech stack. The root `LICENSE` file and the
  `package.json` `license` field are the artifacts that
  record it.
- `REQ-HRN-001` changed. Design tokens, component contracts,
  and layout contracts live under `SDD/design/`. Code MUST
  take design values from that source. Follow
  [design](../../design/README.md).
- `REQ-HRN-003` changed. Stylelint `declaration-strict-value`
  and CI MUST fail a design value that is not sourced from
  `SDD/design/`.
- `REQ-HRN-001` changed. There is no ephemeris dependency.
- `REQ-HRN-007` changed. Committed 2027 normalized YAML is
  the site's data source for every daily field, not only a
  test oracle. Process rules:
  [tech stack](../../project/tech-stack.md).
- `REQ-HRN-006` changed. Canonical form for that site data is
  YAML per the stack's Site data rules.
- `REQ-HRN-014` changed. AGPL-3.0-only is the owner's choice.
- `REQ-HRN-012` changed. Replace deploy-from-main with the
  owner-triggered version-tagged release in
  [git](../../_shared/skills/git/SKILL.md). Host and wrangler
  pins: [tech stack](../../project/tech-stack.md). No deploy on
  merge to `main`. No preview deploy.

Status, shipped specs, and append-only PRDs:
[workflow](../../_shared/workflow.md).
