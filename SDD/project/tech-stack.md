# Tech stack

## Runtime

- MUST use Node.js 22.23.5 and pnpm 12.23.0.
- MUST pin pnpm in `packageManager` and Node.js in `engines`.
- MUST use exact versions. NEVER use `^` or `~`.
- MUST commit the lockfile.
- CI MUST install with `--frozen-lockfile`.

## App

- MUST use Astro 7.4.13 with static output.
- MUST use TypeScript 6.0.3 with `strict`,
  `noUncheckedIndexedAccess`, and `exactOptionalPropertyTypes`.
- MUST set `noUnusedLocals`, `noUnusedParameters`,
  `noImplicitReturns`, `noFallthroughCasesInSwitch`,
  `noImplicitOverride`, `noPropertyAccessFromIndexSignature`,
  `useUnknownInCatchVariables`, `verbatimModuleSyntax`,
  `isolatedModules`, and `forceConsistentCasingInFileNames`.
- MUST set `allowUnreachableCode` and `allowUnusedLabels` to false.
- NEVER use `any`.

## UI

- MUST use Tailwind CSS 4.3.5.
- MUST self-host `@fontsource/noto-sans-tamil` 5.3.0 and
  `@fontsource/noto-sans` 5.3.0.
- MUST ship the Tamil and Latin subsets only.
- NEVER request a font from another host.

## Site data

This section is the only home for the 2027 site data source
process. Field-by-field schema lives in the feature PRD and
spec. There is no ephemeris dependency and no calculation
engine.

- Every daily field for all 365 days of 2027 MUST come from
  the daily sheets on `www.dailycalendartamil.com`.
- An agent reads each sheet image once with multimodal vision
  and writes canonical YAML that matches the golden 2027
  schema. The owner verifies that YAML before commit.
- The committed normalized YAML under
  `tests/golden/normalized/2027/` is the site's data source,
  not only a test reference. Each day file is
  `{dd}-{mm}-2027.yml`. The committed JPEGs live under
  `tests/golden/images/2027/`. Attribution lives in
  `tests/golden/ATTRIBUTION.md`.
- Canonical YAML is UTF-8 block style with a two-space
  indent, no blank lines, and no document markers. Object
  keys are sorted at every depth by Unicode code point.
  Array order stays as written. Tamil text stays as
  characters. A number uses decimal form with no exponent
  and no trailing `.0`. A strict Zod schema validates each
  file.
- CI MUST validate that committed YAML. Build and CI MUST
  NEVER fetch the website and MUST NEVER call a model.

## Tests

This section is the only home for the `tests/` and
`automation/` layouts.

- MUST use Vitest 5.1.2 and `@vitest/coverage-v8` 5.1.2.
- Vitest unit, property, and golden tests MUST live under
  `tests/`:
  - `tests/unit/` for unit tests.
  - `tests/property/` for property tests.
  - `tests/golden/images/2027/` for the committed sheet
    JPEGs.
  - `tests/golden/normalized/2027/` for the committed
    normalized YAML (the site data source).
  - `tests/golden/ATTRIBUTION.md` for attribution.
- CI MUST enforce 100% of lines, branches, functions, and
  statements under `src/`, including Astro pages. Coverage
  MUST include only `src/`. Files under `tests/` and
  `automation/` are not coverage targets. Files named
  `*.test.ts` or `*.spec.ts` are excluded. A file with no
  executable statements is not a gap.
- MUST use fast-check 4.11.0 for property tests.
- Golden tests MUST validate the committed site data against
  the golden 2027 schema and the canonical YAML rules.
- MUST use Playwright 1.65.1, Chromium only, with the Page Object
  Model.
- All Playwright automation MUST live under `automation/`:
  - `automation/cases/` for YAML cases.
  - `automation/pages/` for page objects.
  - `automation/components/` for shared page components.
  - `automation/schema/` for the strict Zod case schema.
  - `automation/registry/` for explicit step and check name
    maps to page-object methods. NEVER use reflection.
  - `automation/runner/` for the runner.
  - `automation/fixtures/` for fixtures.
  - `automation/playwright.config.ts` for the Playwright
    config.
- A YAML case MUST have `id` (the REQ id), `name`, `page`,
  `steps` (a list), and `checks` (a list). It MAY have
  `extends`. It MAY have `tags`. Each step and each check is
  a name plus optional data and expected values.
- NEVER put selectors or code in that YAML.
- An unknown step name or unknown check name MUST fail.
- NEVER provide a custom-code escape hatch.
- `extends` MUST be acyclic and MUST resolve deterministically.
  Load the base case first. The extending case overlays
  fields. When the extender sets `steps` or `checks`, that
  list replaces the base list. A cycle MUST fail before the
  case runs.
- Locators MUST use accessible roles and names first.
  `data-testid` is the fallback only.
- One Playwright test MUST run per case.
- The runner MUST copy each case `id` onto that test as `@`
  plus that id.
- The report MUST be HTML only.
- Screenshots and traces MUST be kept on failure only.
- Unit tests for the schema, the registry, and unknown-name
  failures MUST live under `tests/`.

## Validation

- MUST use Zod 4.6.7 and `yaml` 2.9.1.

## Lint

- MUST use ESLint 10.15.0.
- MUST use typescript-eslint 8.74.0 on `strict-type-checked`
  and `stylistic-type-checked`.
- MUST enable `explicit-function-return-type` and
  `explicit-module-boundary-types`.
- MUST use eslint-config-prettier 10.1.9 after those configs.
  It turns off ESLint format rules, including the format rules
  inside `stylistic-type-checked`. Prettier checks formatting.
  ESLint and `prettier --check` do not both judge one format
  rule.
- MUST set `linterOptions.reportUnusedDisableDirectives` to `error`.
- MUST pass `--max-warnings 0`.
- DROPPED: Oxlint 1.95.0, oxlint-tsgolint 7.0.2009, and
  eslint-plugin-oxlint 1.95.0. ESLint with typescript-eslint
  already covers those rules. One home per rule.
- MUST use eslint-plugin-unicorn 80.0.0 recommended rules.
- MUST use eslint-plugin-sonarjs 4.2.3 recommended rules.
- MUST use eslint-plugin-import-x 4.18.1 rules `no-cycle`,
  `no-default-export`, and `no-extraneous-dependencies`.
  Astro pages, layouts, content files, the Astro and ESLint
  configs, the Vitest config, and the Playwright config may
  default-export.
- MUST use eslint-plugin-promise 7.3.0, eslint-plugin-regexp
  3.3.3, and eslint-plugin-security 4.2.1, each on its
  recommended rules.
- MUST use `@eslint-community/eslint-plugin-eslint-comments` 4.8.1
  so a disable needs a description and unlimited disables fail.
- MUST use eslint-plugin-astro 3.2.2 `flat/recommended` and
  `flat/jsx-a11y-strict`. It does not export `strict`.
- MUST use eslint-plugin-jsx-a11y-x 0.2.0 so the Astro
  `flat/jsx-a11y-strict` config can load.
  Do not install `eslint-plugin-jsx-a11y`. Version 6.10.2 does
  not accept ESLint 10, and installing it would load that peer.
- MUST use eslint-plugin-yml 3.10.0 recommended rules and
  eslint-plugin-jsonc 3.4.2 `recommended-with-json`.
- MUST use Prettier 3.10.1 and prettier-plugin-astro 1.1.2.
  CI MUST run `prettier --check`. That check MUST ignore
  `tests/golden/`.
- MUST use Stylelint 18.1.0, stylelint-config-standard 41.1.0,
  and stylelint-declaration-strict-value 1.13.0 for
  `color`, `background-color`, `font-family`, and `z-index`.
  Those values MUST come from [design source](../design/README.md).
  NEVER hard-code them in style or application code.
- MUST use markdownlint-cli2 0.24.2 with every rule on.
  No markdownlint rule is turned off. Stylelint uses
  stylelint-config-standard in full. No Stylelint rule is
  turned off for Prettier. Source must pass Stylelint,
  markdownlint, and `prettier --check`.
- DROPPED: stylelint-config-strict 5.0.0. That version was
  published on 2016-04-26.
- MUST use TypeDoc 0.28.20. Its peer includes TypeScript 6.0.x.
  CI MUST run the TypeDoc build.
- MUST use eslint-plugin-jsdoc 65.5.5 to require a summary,
  `@param`, and `@returns` on exported functions and components.
  An exported type requires a summary only.
- MUST ban other comments with eslint-plugin-no-comments 1.2.1.
  Its `allow` list replaces the default, so it MUST include
  `global`, `eslint`, and a backslash followed by a star, so
  the expression matches a literal star. A TSDoc body starts
  with a star. An unescaped star makes the expression invalid.
- MUST enable ESLint `complexity`, `max-depth`, and `max-lines`
  at ESLint's default options.
- MUST fail on warnings.
- MUST run lefthook 2.2.3 on pre-commit.

## CI and host

- CI typecheck MUST run `tsc --noEmit`. TypeScript 6.0.3
  publishes that CLI as `tsc`.
- GitHub Actions MUST run on every PR: install, ESLint,
  Stylelint, markdownlint, `prettier --check`, `tsc --noEmit`,
  the TypeDoc build, unit tests with coverage, golden tests,
  Playwright, the traceability check, and the build.
- MUST host on Cloudflare Pages project `naalmani` at
  `naalmani.uyil.org`.
- MUST use wrangler 4.171.0 for production deploys. That
  version was current on npm on 2026-12-05 (published
  2026-12-03). Tagging and version bump rules live only in
  [git](../_shared/skills/git/SKILL.md). NEVER restate them
  here.
- Cloudflare Pages Git auto-deploy for `main` MUST be off.
  There is no preview deploy.
- Release deploys MUST use repository secrets
  `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`.

## License

- MUST use AGPL-3.0-only. That license is the owner's choice.
- The repo root `LICENSE` file is that license text.
- `package.json` `license` MUST be `AGPL-3.0-only`.
