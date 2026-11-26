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

- MUST use ESLint 10.15.0 with typescript-eslint 8.74.0 on
  `strict-type-checked`.
- MUST use eslint-plugin-astro 3.2.1, Prettier 3.10.1,
  prettier-plugin-astro 1.1.2, Stylelint 18.1.0, and
  markdownlint-cli2 0.24.2.
- MUST use TypeDoc 0.28.20 to generate the docs.
- MUST use eslint-plugin-jsdoc 65.5.5 to require a summary,
  `@param`, and `@returns` on exported functions, types, and
  components.
- MUST ban other comments with eslint-plugin-no-comments 1.2.1.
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
