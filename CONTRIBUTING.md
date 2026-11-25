# Contributing

## Setup

Use Node.js 22.23.4 and pnpm 10.33.4, then `pnpm install`.

Before a pull request, run `pnpm verify` and `pnpm check:data`. The `verify` GitHub Actions job runs the verify steps, then `pnpm check:data`, then `pnpm check:repro`. Markdown is part of `pnpm lint`.

The pre-commit hook runs ESLint and Prettier on staged files through lint-staged. A commit-msg hook is optional and is not installed. Add one locally if you want a message convention. Do not make a commit-msg check required in CI.

## Determinism

Do not read the clock or a random source. These fail lint:

- `Date.now`
- `Date()` or `new Date()` with no argument
- `performance.now`
- `Math.random`
- `crypto.randomUUID`
- `crypto.getRandomValues`
- `localeCompare`

When a later phase needs an instant, pass that instant in. Format it in `Asia/Kolkata` only. Sort with `stableSortByKey` (UTF-16 code unit order, original order when keys tie).

`pnpm check:repro` must stay green. Do not embed build times, host paths, or unsorted maps in `dist/`.

`pnpm check:data` regenerates `data/2027` and fails if any generated file changes. Commit the generator output. Do not hand-edit those files.

## Comments

Do not add filler comments, commented-out code, or comments that restate the next line.

A comment is allowed only when it is:

- a license header, or
- a short note of a constraint the code itself cannot show

## Lint disables

Every inline disable names the rule and includes a description:

```text
eslint-disable-next-line no-empty -- storage is optional in private browsing
```

`eslint-disable` without a rule name fails lint. An unused disable fails lint. Change the code when that removes the need for a disable.
