---
status: Draft
---

# Spec: Harness and CI

This file holds the behavior to ship for feature 001. Follow
[workflow](../../_shared/workflow.md). The source PRD is
Draft again after post-approval edits. This spec MUST stay
Draft until the owner gives fresh PRD approval words.

## Source PRD

`SDD/prd/001-harness-and-ci/prd.md`

Pins, layouts, and the 2027 site data process:
[tech stack](../../project/tech-stack.md).
Design source: [design](../../design/README.md).

## Requirements

### REQ-HRN-001

The system shall scaffold the app from the tech stack with
exact pins, a committed lockfile, and frozen installs. The
scaffold shall include the UI toolchain for a placeholder
page at `/`. There is no ephemeris dependency and no
calculation engine.

`package.json` shall set `packageManager` to the stack's pnpm
pin and `engines.node` to the stack's Node pin. Dependency
versions shall be exact. Scripts shall cover every CI job in
REQ-HRN-011.

`tsconfig` shall enable every TypeScript flag the stack
requires, and shall set `allowUnreachableCode` and
`allowUnusedLabels` to false.

Design values shall follow [design](../../design/README.md).
Tokens under `SDD/design/tokens/` shall be JSON. A Node
built-in script shall generate CSS custom properties and the
Tailwind theme bridge from that JSON. The app shall import
those generated files. The owner supplies token values. An
empty token file is allowed for the placeholder. Hard-coded
design values are forbidden.

#### Acceptance (REQ-HRN-001)

- Given a clean install from the lockfile
- When CI runs install with `--frozen-lockfile`
- Then the install succeeds and no ephemeris package is
  listed

- Given `package.json`
- When it is read
- Then `packageManager` and `engines.node` match the stack
  pins and dependency versions are exact

- Given `tsconfig`
- When it is read
- Then every stack TypeScript flag is set as required

- Given a `color`, `background-color`, `font-family`, or
  `z-index` declaration not using a generated custom property
- When Stylelint runs
- Then the check fails

- Given a spacing, radius, or breakpoint value hard-coded
  outside the generated Tailwind theme bridge
- When CI runs
- Then the check fails

### REQ-HRN-002

WHEN CI runs on a pull request, the system shall typecheck with
`tsc --noEmit`.

#### Acceptance (REQ-HRN-002)

- Given TypeScript sources that violate a required flag
- When CI runs `tsc --noEmit`
- Then the job fails

### REQ-HRN-003

The system shall lint with every ESLint, Stylelint,
markdownlint, and Prettier rule the stack requires. ESLint is
the one JavaScript linter. Warnings fail. `prettier --check`
fails when files differ and ignores the stack's golden tree.
Design-value enforcement follows
[design](../../design/README.md).

#### Acceptance (REQ-HRN-003)

- Given a source file with an ESLint warning
- When CI runs ESLint with `--max-warnings 0`
- Then the job fails

- Given a stylesheet that hard-codes `color`,
  `background-color`, `font-family`, or `z-index` not from
  the generated custom properties
- When CI runs Stylelint
- Then the job fails

- Given a file that differs from Prettier output
- When CI runs `prettier --check`
- Then the job fails

### REQ-HRN-004

The system shall run lefthook on pre-commit with ESLint,
Stylelint, markdownlint, and `prettier --check`.

#### Acceptance (REQ-HRN-004)

- Given a staged change that fails ESLint
- When the pre-commit hook runs
- Then the commit is rejected

### REQ-HRN-005

The system shall keep Vitest unit, property, and golden tests
under the stack's `tests/` tree. Coverage shall follow the
stack: 100% of lines, branches, functions, and statements
under `src/` only.

#### Acceptance (REQ-HRN-005)

- Given a statement under `src/` with no covering test
- When CI runs unit tests with coverage
- Then the job fails

### REQ-HRN-006

The system shall provide a canonical YAML writer under
`src/` for site data. Canonical form follows the stack's
Site data rules. A strict Zod schema validates each file.
Property tests under `tests/property/` with fast-check shall
fail when a write breaks those rules. Two canonical writes of
the same value shall return the same bytes. Those tests shall
not call a model and shall not assert panchangam results.

#### Acceptance (REQ-HRN-006)

- Given a YAML value whose keys are not sorted
- When the canonical writer runs twice
- Then both outputs match and keys are sorted

- Given a number `1.5` and a number that would print as `1.50`
- When each is written canonically
- Then the first is `1.5` and the second has no trailing zero
  in the fraction

### REQ-HRN-007

The system shall use the committed 2027 daily sheet JPEGs and
their normalized YAML as the site's data source for every
daily field, and as the golden truth for tests. The site data
process lives in [tech stack](../../project/tech-stack.md).
Paths and file-name patterns follow that layout. Each day
file is `{dd}-{mm}-2027.yml`. The owner verifies YAML before
commit. CI validates schema and canonical form. Build and CI
never fetch the website, never call a model, and never
re-read images to extract. There is no calculation engine.

Golden validation code lives under `tests/`. The golden schema
types are:

| Field                | Type and rule                                     |
| -------------------- | ------------------------------------------------- |
| `gregorianDay`       | number                                            |
| `gregorianMonth`     | number                                            |
| `gregorianYear`      | number; file name when sheet omits year           |
| `gregorianMonthName` | string                                            |
| `tamilYear`          | string                                            |
| `tamilMonth`         | string                                            |
| `tamilDay`           | number                                            |
| `weekday`            | string                                            |
| `islamicMonth`       | string                                            |
| `islamicDay`         | number                                            |
| `arrow`              | `horizontal`, `up`, or `down`; optional           |
| `dateMark`           | `star`, `filledCircle`, or `openCircle`; optional |
| `tithis`             | array of timing objects                           |
| `tithiCell`          | string                                            |
| `nakshatras`         | array of timing objects                           |
| `thyajyam`           | array of thyajyam objects                         |
| `yoga`               | array of strings                                  |
| `notes`              | string                                            |
| `headerAdvice`       | string; may be `""`                               |
| `headerLabel`        | string; optional                                  |
| `lowerCell`          | string                                            |
| `sunrise`            | string                                            |
| `lagna`              | `{sign, duration}` strings                        |
| `gowriNallaNeram`    | `{morning, evening}` strings                      |
| `nallaNeram`         | `{morning, evening}` strings                      |
| `rahuKalam`          | string                                            |
| `kuligai`            | string                                            |
| `yamagandam`         | string                                            |
| `soolam`             | string                                            |
| `parigaram`          | string                                            |
| `karana`             | string                                            |
| `rasiPalan`          | twelve `{sign, note}` from மேஷம் to மீனம்            |
| `chandrashtamam`     | string                                            |
| `planetCells`        | twelve `{index, text}`; indexes 0 through 11      |
| `transitLines`       | array of strings, top to bottom                   |

A timing object has `name` (string), `naazhigai` (printed digit
string), `vinadi` (printed digit string), and `clock`
(string). For `60 (முழுவதும்)`, `vinadi` is omitted and
`clock` is `முழுவதும்`. A thyajyam object has `label`
(`தியா` or `சேஷம்`) and `intervals` (array of strings).

Those top-level keys are the only keys. An extra key at any
depth fails. `arrow`, `dateMark`, and `headerLabel` are
omitted when absent. Every other listed key is required.

A yoga token boundary is a line break before `N.N`, before
`மேல்`, or before the next name after `மேல்`. That break is
not stored as a space inside a yoga token. All other stored
string line breaks follow the PRD stored-string rule.

#### Acceptance (REQ-HRN-007)

- Given all 365 JPEG and YAML pairs present and canonical
- When CI runs golden tests
- Then the job passes

- Given one missing YAML for a day in 2027
- When CI runs golden tests
- Then the job fails

- Given one missing JPEG for a day in 2027
- When CI runs golden tests
- Then the job fails

- Given a YAML file with a key outside the allowed set
- When CI runs golden tests
- Then the job fails

- Given a YAML file that is not canonical
- When CI runs golden tests
- Then the job fails

- Given a day YAML that stores more than one `dateMark`
- When CI runs golden tests
- Then the job fails

- Given a file whose stem is not one of the 365 day names
- When CI runs golden tests
- Then the job fails

- Given CI golden tests
- When those tests run
- Then the website is not fetched, no model is called, and
  no image is re-read for extraction

### REQ-HRN-008

End-to-end YAML cases shall follow the stack's automation
model. Layout, case fields, `extends` resolution, registry,
locators, runner, and report rules live only in the
[tech stack](../../project/tech-stack.md).

One case with `id` `REQ-HRN-013` shall open the placeholder
page at `/`. Unit tests for the schema, the registry, and
unknown-name failures shall live under `tests/`.

#### Acceptance (REQ-HRN-008)

- Given a YAML case with an unknown step name
- When the runner loads the case
- Then the run fails

- Given the `REQ-HRN-013` case
- When Playwright runs
- Then one Chromium test opens `/` and an HTML report is
  written

### REQ-HRN-009

The system shall run a traceability check under `src/` that
follows [traceability](../../_shared/traceability.md) and the
PRD rules for which features and IDs are checked. A unit test
under `tests/` carries `[REQ-...]` in the name. A Playwright
test under `automation/` carries the `@REQ-...` tag from the
case `id`.

#### Acceptance (REQ-HRN-009)

- Given an implementation diff with a live REQ that has no
  tagged test
- When the traceability check runs
- Then the check fails

- Given the feature status file and the PRD disagree on
  `status`
- When the traceability check runs
- Then the check fails

### REQ-HRN-010

WHEN CI runs on a pull request, the system shall run the
TypeDoc build the stack requires.

#### Acceptance (REQ-HRN-010)

- Given TypeDoc configured for the stack pin
- When CI runs the TypeDoc build and the build errors
- Then the job fails

### REQ-HRN-011

WHEN a pull request is opened or updated, CI shall run these
jobs. Each job after install shall `needs` the previous job
in this list, and shall fail when its check fails:

1. Install with `--frozen-lockfile`
2. ESLint
3. Stylelint
4. markdownlint
5. `prettier --check`
6. `tsc --noEmit`
7. TypeDoc build
8. Unit tests with coverage
9. Golden tests
10. Playwright
11. Traceability check
12. Build

Branch protection that requires a green CI run before merge
is owner-only.

#### Acceptance (REQ-HRN-011)

- Given ESLint fails
- When CI evaluates later jobs
- Then each later job is skipped or failed because it `needs`
  a successful prior job

### REQ-HRN-012

WHEN the owner starts the release workflow by manual
dispatch, the system shall follow the release rules in
[git](../../_shared/skills/git/SKILL.md) and deploy with the
host pins in [tech stack](../../project/tech-stack.md). A
merge to `main` shall not deploy. There shall be no preview
deploy. IF every change since the last tag maps to `none`,
THEN the system shall create no tag and shall not deploy.

#### Acceptance (REQ-HRN-012)

- Given a merge to `main` with no release dispatch
- When PR CI finishes
- Then no production deploy job runs and no Cloudflare
  production deployment is created, and no preview deploy runs

- Given a hand-pushed `vMAJOR.MINOR.PATCH` tag
- When host and workflows settle
- Then no production deploy runs for that tag

- Given the owner dispatches release on a `main`-reachable
  commit whose CI suite is green and that has a non-`none`
  bump since the last tag
- When the release workflow runs
- Then it creates an annotated `vMAJOR.MINOR.PATCH` tag and
  deploys that tag with the stack's wrangler pin to project
  `naalmani` in the same workflow

- Given squash titles `[FEATURE] …` and `[BUGFIX] …` since
  the last tag
- When the release workflow computes the next version
- Then the bump is minor

- Given merged PRs since the last tag with no owner major
  decision
- When the release workflow computes the next version
- Then the bump is never major

- Given the owner dispatches release on a commit whose CI
  suite has not passed
- When the release workflow evaluates deploy
- Then no tag is created and the deploy job does not run

- Given only `docs` changes since the last tag
- When the release workflow computes the next version
- Then it creates no tag and does not deploy

- Given no release tag exists yet and only `docs` changes on
  `main`
- When the owner dispatches release
- Then it creates no tag and does not deploy

- Given no release tag exists yet, a non-`none` bump, and the
  owner accepts the default first version
- When the first release runs on a green commit
- Then the tag is `v0.1.0`

- Given an existing release tag whose deploy failed
- When the owner dispatches release naming that tag
- Then the workflow redeploys that tag and does not create a
  new tag

- Given an existing release tag
- When any job runs
- Then that tag is not moved or deleted

- Given the CI workflow file
- When it is inspected
- Then it defines no preview deploy job and no deploy-on-merge
  step

### REQ-HRN-013

The system shall ship a minimal placeholder page at `/` that
proves build and deploy.

#### Acceptance (REQ-HRN-013)

- Given the scaffolded app
- When the build runs
- Then `/` is present in the build output

### REQ-HRN-014

The repository shall use the license named in the tech stack.
The root `LICENSE` file and the `package.json` `license`
field shall record it.

#### Acceptance (REQ-HRN-014)

- Given the repository root
- When `LICENSE` and `package.json` are read
- Then both state the stack's license id

## Out of scope

- A calculation engine or ephemeris
- Owner-invented NaalMani visual designs beyond the
  design-source contract
- OCR services and API keys
- Preview deploys
- Fetching dailycalendartamil.com at build or CI time

## Open questions

- Does the existing PRD approval cover the
  `REQ-HRN-001` and `REQ-HRN-003` design-source Changes
  added after that approval, or must the owner approve
  those Changes again?
- The PRD is Draft again after the ephemeris, YAML site-data,
  and related edits. Fresh owner approval words are required.
- Confirm the first release version. The git skill default is
  `v0.1.0`.

`status` values and transitions:
[workflow](../../_shared/workflow.md).
