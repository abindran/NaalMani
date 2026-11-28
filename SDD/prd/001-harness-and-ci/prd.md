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
- TypeDoc is not run: `REQ-HRN-010`.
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
- `REQ-HRN-003` added. Oxlint runs first, with type-aware rules
  and warnings as errors. ESLint then covers only the rules Oxlint
  does not, and turns off the rules Oxlint already covers.
  Stylelint and markdownlint fail on any warning. The format check
  fails when files differ.
- `REQ-HRN-004` added. The pre-commit hook runs the same lint
  and format checks as CI.
- `REQ-HRN-005` added. Vitest coverage must reach 100% of lines,
  branches, functions, and statements under `src/`, including
  Astro pages. Files named `*.test.ts` or `*.spec.ts` are
  excluded. A file with no executable statements is not a gap.
- `REQ-HRN-006` added. Canonical JSON is UTF-8. Object keys are
  sorted at every depth by Unicode code point. Array order stays
  as written. Tamil text stays as characters, not a backslash-u
  escape. Insignificant whitespace is omitted. A test fails when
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
  schema failure fails.   The committed JSON must be canonical,
  and CI fails if it is not. Prettier MUST NOT reformat files
  under `tests/golden/`. For each of the 365 days, both the
  JPEG and the JSON must be present. CI does not build a second
  extraction.
  CI MUST NOT call a model and MUST NOT read the images to
  extract again.
  The JSON object has these properties:
  - Gregorian date. If the sheet omits the year digits, the
    year comes from the file name. The Tamil name of that
    Gregorian month is its own property.
  - Tamil year, Tamil month, and Tamil day.
  - Weekday.
  - Islamic date.
  - The arrow between the date numerals, or under the month
    numeral when the year is omitted. The value is the printed
    direction: horizontal, up, or down.
  - Every timed tithi on the opening line. Each one stores the
    name, naazhigai and vinadi as integers, and the clock time
    as a string. A second timing on that line is not dropped.
  - Tithi cell name, stored even when it matches the ending
    tithi.
  - Nakshatra name, and its end time in naazhigai, vinadi, and
    clock time.
  - Every thyajyam value. The label `தியா` or `சேஷம்` is
    stored. The following tokens, including `0`, one `N.N`, or a
    comma-separated pair, belong to thyajyam. A name followed by
    `N.N` and `மேல்` belongs to yoga, not thyajyam.
  - Yoga. A single name is stored when there is no changeover.
    A changeover stores the printed sequence: a name, optional
    `N.N` and `மேல்`, and a second name when printed.
  - Notes paragraph. It is the prose after the ending tithi,
    nakshatra, thyajyam, and yoga values.
  - The header advice text.
  - The lower-cell paragraph. It may be a dietary note or a
    remedy. The stored value is the printed text.
  - Sunrise.
  - Lagna irruppu: the printed sign text, including `லக்ன`,
    plus one printed `N.N` token. That token is not split into
    integers.
  - Gowri nalla neram, morning and evening. A printed dash is
    stored.
  - Nalla neram, morning and evening, the same way.
  - Rahu kalam, kuligai, and yamagandam, each stored as the
    printed clock span.
  - Soolam and parigaram.
  - Karana, stored as the printed clock span.
  - Rasi palan. Each item is the sign name in the left cell and
    the note in the right cell, row by row from மேஷம் through
    மீனம். Array order is not key-sorted.
  - Chandrashtamam, stored as the printed text.
  - Planet grid. Cells are an array in printed order, starting
    at the top-left and moving left to right, then the next
    row. The stored position is that index, so the sign is not
    dropped. The cell text is the planet marks, which may be
    more than one, or empty. The center is a separate array of
    transit lines. Each line keeps the printed tokens,
    including a parenthetical note.
  - Each time field keeps its own printed token. Ending tithi
    and nakshatra store naazhigai and vinadi as integers from
    the unparenthesized `N.N`, and store the parenthetical clock
    time as a string. Thyajyam stores the tokens from its own
    field, and no clock time. Lagna irruppu stores the rising
    sign plus `N.N`, and no clock time. Sunrise is the bare time
    under `சூ.உ.`.
    Karana, rahu kalam, kuligai, and yamagandam are spans with
    no `கா.` or `மா.` prefix. Gowri nalla neram and nalla neram
    use the labels `காலை` and `மாலை`. A missing span is dashes.
  - The image file keeps any drawing. The JSON does not.
  - This feature computes no panchangam output. It ships the
    runner and the dataset pipeline. Comparison to computed
    output starts with the first panchangam feature.
- `REQ-HRN-008` added. End-to-end YAML cases under `tests/e2e/cases/`
  have no selectors or code. They are schema-validated. One runner
  maps step names and check names to page-object methods. They use
  the stack's locator limits, carry a REQ id, and fail on an
  unknown step or an unknown check name. One case opens the
  placeholder page. The browser is Chromium only.
- `REQ-HRN-009` added. The traceability check follows
  [traceability](../../_shared/traceability.md). It reads every
  feature PRD under `SDD/prd/`.
  `SDD/specs/<feature>/status.md` governs this check, and it
  matches that feature PRD's `status`. Before that status is
  `Delivered`, the PRD is the only live source. A pull request
  includes the implementation when its diff changes a file
  outside `SDD/`. Then every `Delivered` feature is checked,
  and so is every feature that is not `Delivered` whose
  `SDD/specs/<feature>/` is in the diff. If a feature that is
  not `Delivered` is the only such feature, it is checked even
  when its spec directory is not in the diff. Not in the diff
  does not mean the directory is missing. If several are not
  `Delivered` and a spec directory is absent, that feature
  fails the check. This spec-directory rule applies only when
  the diff changes a file outside `SDD/`. A missing test for a
  live requirement of a checked feature fails. A docs-only
  diff checks a
  feature only when that feature is `Delivered`, and then a
  missing test fails. A feature that is not `Delivered` does
  not fail a docs-only diff for a missing test. After
  `Delivered`, the spec is the
  only live source and the check reads the spec. The spec is
  written at the Spec gate. At Deliver it records the shipped
  behavior. An ID is live when the current live source lists
  it, and retired when that source does not. Before
  `Delivered`, the live source is the PRD. After `Delivered`,
  it is the spec. A superseded spec is not a live source. A
  test for an ID that no live source lists fails. When a later
  feature is `Delivered` and its PRD `supersedes` another, that
  other spec leaves the live set. The check fails if the feature
  status file and the PRD `status` differ. The check fails if
  `SDD/_shared/traceability.md`, `SDD/AI_ROOT.md`, or
  `SDD/project/tech-stack.md` is missing, or if a feature PRD or
  `SDD/specs/<feature>/status.md` is missing. A missing spec does
  not fail before that status is `Delivered`. After that, a
  missing spec fails. A missing ADR does not fail.
- `REQ-HRN-010` added. This feature does not run TypeDoc. The
  tech stack records that its peer is TypeScript 5.0.x through
  6.0.x.
- `REQ-HRN-011` added. CI runs install, Oxlint, ESLint,
  Stylelint, markdownlint, `prettier --check`, `tsc --noEmit`,
  unit tests with coverage, golden tests, Playwright, the
  traceability check, and the build on each pull request. Each
  must pass before merge.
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
