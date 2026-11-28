# Tech stack

## Runtime

- MUST use Node.js 22.23.5 and pnpm 12.23.0.
- MUST pin pnpm in `packageManager` and Node.js in `engines`.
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

- Feature 001 does not add the ephemeris dependency.
- Later features MUST run Swiss Ephemeris only at build time.
- Later features MUST use `@swisseph/node` 1.6.0. It was
  published on 2026-11-28. `@kuntay/swisseph` 0.2.2 still exists;
  last push 2026-08-06.

## Tests

- MUST use Vitest 5.1.2 and `@vitest/coverage-v8` 5.1.2.
- CI MUST enforce 100% of lines, branches, functions, and
  statements under `src/`, including Astro pages. Files named
  `*.test.ts` or `*.spec.ts` are excluded. A file with no
  executable statements is not a gap.
- MUST use fast-check 4.11.0 for property tests.
- MUST keep golden-file tests against a reference panchangam
  dataset. Feature 001 checks the committed dataset. Comparison
  to computed output starts with the first panchangam feature.
- An agent reads those sheet images once and writes the
  normalized JSON. CI validates that JSON and MUST NOT call a
  model.
- MUST use Playwright 1.65.1, Chromium only, with the Page Object
  Model.
- MUST keep cases in YAML under `tests/e2e/cases/`, validated by Zod.
- One runner MUST map step and check names to page-object methods.
- NEVER put selectors or code in that YAML.
- Locators MUST use `getByRole`, `getByLabel`, or `getByTestId`.
- Each case MUST carry its REQ id.
- Unknown step names and unknown check names MUST fail.

## Validation

- MUST use Zod 4.6.7 and `yaml` 2.9.1.

## Lint

- MUST use Oxlint 1.95.0 and oxlint-tsgolint 7.0.2009.
- MUST set `options.typeAware` and `options.denyWarnings`.
- MUST set categories `correctness`, `suspicious`, `pedantic`,
  `perf`, `restriction`, and `style` to `error`.
- MUST set every type-aware rule to `error`, including nursery
  type-aware rules. MUST NOT enable the nursery category.
- A restriction rule may be off only when Astro requires it, and
  only with a written reason.
- MUST run Oxlint before ESLint.
- MUST use ESLint 10.15.0 for rules Oxlint does not cover.
- MUST use eslint-plugin-oxlint 1.95.0, built from the Oxlint
  config, so an ESLint rule Oxlint already covers is off.
- MUST set `linterOptions.reportUnusedDisableDirectives` to `error`.
- MUST pass `--max-warnings 0`.
- Do not install typescript-eslint. Its peer excludes
  TypeScript 7.0.2. Its 8.74.0 `strict-type-checked` config has
  no rule
  that Oxlint 1.95.0 leaves uncovered. tsgolint 7.0.2009 does not
  implement `naming-convention` or the type-aware
  `prefer-destructuring`. Neither is in `strict-type-checked`.
- MUST use eslint-plugin-unicorn 80.0.0 recommended rules.
- MUST use eslint-plugin-sonarjs 4.2.3 recommended rules.
- MUST use eslint-plugin-import-x 4.18.1 rules `no-cycle`,
  `no-default-export`, and `no-extraneous-dependencies`.
  Astro pages, layouts, content files, and the Astro, ESLint,
  Vitest, and Playwright config files may default-export.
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
- MUST use eslint-plugin-yml 3.10.0 and eslint-plugin-jsonc
  3.4.2, each on its recommended rules.
- MUST use Prettier 3.10.1 and prettier-plugin-astro 1.1.2.
  CI MUST run `prettier --check`. That check MUST ignore
  `tests/golden/`.
- MUST use Stylelint 18.1.0, stylelint-config-standard 41.1.0,
  and stylelint-declaration-strict-value 1.13.0.
- MUST use markdownlint-cli2 0.24.2 with every rule on, except a
  rule whose conflict with Prettier is documented.
- DROPPED: stylelint-config-strict 5.0.0. That version was
  published on 2016-04-26.
- TypeDoc 0.28.20 is the docs generator. Its peer is TypeScript
  5.0.x through 6.0.x, so this feature does not install it and CI
  does not run it against TypeScript 7.0.2.
- MUST use eslint-plugin-jsdoc 65.5.5 to require a summary,
  `@param`, and `@returns` on exported functions and components.
  An exported type requires a summary only.
- MUST ban other comments with eslint-plugin-no-comments 1.2.1.
  Its `allow` list replaces the default, so it MUST include
  `global`, `eslint`, and a backslash followed by a star, so
  the expression matches a literal star. A TSDoc body starts
  with a star. An unescaped star makes the expression invalid.
- `complexity`, `max-depth`, and `max-lines` use Oxlint's
  pedantic defaults.
- MUST fail on warnings.
- MUST run lefthook 2.2.3 on pre-commit.

## CI and host

- CI typecheck MUST run `tsc --noEmit`. TypeScript 7.0.2
  publishes that CLI as `tsc`. `@typescript/native-preview`
  7.0.0-dev.20260707.2 publishes `tsgo` and is not this compiler.
- GitHub Actions MUST run on every PR: install, Oxlint, ESLint,
  Stylelint, markdownlint, `prettier --check`, `tsc --noEmit`,
  unit tests with coverage, golden tests, Playwright, the
  traceability check, and the build.
- MUST host on Cloudflare Pages at `naalmani.uyil.org`.
- The owner's connection on that host MUST deploy `main` after
  merge. CI does not deploy.

## License

- MUST use AGPL-3.0-only. The Swiss Ephemeris license requires it.
