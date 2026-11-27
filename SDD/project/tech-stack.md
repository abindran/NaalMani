# Tech stack

## Runtime

- MUST use Node.js 22.23.5 and pnpm 12.23.0.
- MUST pin both in `packageManager` and `engines`.
- MUST use exact versions. NEVER use `^` or `~`.
- MUST commit the lockfile.
- CI MUST install with `--frozen-lockfile`.

## App

- MUST use Astro 7.4.13 with static output.
- MUST use TypeScript 7.0.2 with `strict`,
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

## Ephemeris

- MUST run Swiss Ephemeris only at build time.
- MUST use `@swisseph/node` 1.5.0. Its repository was pushed on
  2026-11-24. `@kuntay/swisseph` 0.2.2 still exists; last push
  2026-08-06.

## Tests

- MUST use Vitest 5.1.2 and `@vitest/coverage-v8` 5.1.2.
- CI MUST enforce a coverage threshold.
- MUST use fast-check 4.11.0 for property tests.
- MUST keep golden-file tests against a reference panchangam dataset.
- MUST use Playwright 1.65.1 with the Page Object Model.
- MUST keep cases in YAML under `tests/e2e/cases/`, validated by Zod.
- One runner MUST map step and check names to page-object methods.
- NEVER put selectors or code in that YAML.
- Locators MUST use `getByRole`, `getByLabel`, or `getByTestId`.
- Each case MUST carry its REQ id.
- Unknown step names MUST fail.

## Validation

- MUST use Zod 4.6.7 and `yaml` 2.9.1.

## Lint

- MUST use ESLint 10.15.0.
- MUST set `linterOptions.reportUnusedDisableDirectives` to `error`.
- MUST pass `--max-warnings 0`.
- MUST use eslint-plugin-unicorn 80.0.0 recommended rules.
- MUST use eslint-plugin-sonarjs 4.2.3.
- MUST use eslint-plugin-import-x 4.18.1 rules `no-cycle`,
  `no-default-export` where Astro allows it, and
  `no-extraneous-dependencies`.
- MUST use eslint-plugin-promise 7.3.0, eslint-plugin-regexp 3.3.3,
  and eslint-plugin-security 4.2.1.
- MUST use `@eslint-community/eslint-plugin-eslint-comments` 4.8.1
  so a disable needs a description and unlimited disables fail.
- MUST use eslint-plugin-astro 3.2.2 strict and jsx-a11y-strict.
- MUST use eslint-plugin-yml 3.10.0 and eslint-plugin-jsonc 3.4.2.
- MUST use Prettier 3.10.1 and prettier-plugin-astro 1.1.2.
  CI MUST run `prettier --check`.
- MUST use Stylelint 18.1.0, stylelint-config-standard 41.1.0,
  and stylelint-declaration-strict-value 1.13.0.
- MUST use markdownlint-cli2 0.24.2 with every rule on, except a
  rule whose conflict with Prettier is documented.
- DROPPED: typescript-eslint `strict-type-checked`,
  `stylistic-type-checked`, `explicit-function-return-type`, and
  `explicit-module-boundary-types`. typescript-eslint 8.74.0 peer
  is `typescript >=4.8.4 <6.1.0`. The pin is TypeScript 7.0.2.
- DROPPED: stylelint-config-strict 5.0.0. Last published
  2022-06-27.
- MUST use TypeDoc 0.28.20 to generate the docs.
- MUST use eslint-plugin-jsdoc 65.5.5 to require a summary,
  `@param`, and `@returns` on exported functions, types, and
  components.
- MUST ban other comments with eslint-plugin-no-comments 1.2.1.
- Complexity, max-depth, and max-lines limits are not set.
- MUST fail on warnings.
- MUST run lefthook 2.2.3 on pre-commit.

## CI and host

- GitHub Actions MUST run on every PR: install, lint, typecheck,
  unit tests with coverage, golden tests, Playwright, the
  traceability check, the TypeDoc build, and the build.
- MUST host on Cloudflare Pages at `naalmani.uyil.org`.
- That host MUST deploy `main` after merge.

## License

- MUST use AGPL-3.0-only. The Swiss Ephemeris license requires it.
