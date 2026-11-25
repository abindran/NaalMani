# Naalmani

Naalmani (நாள்மணி) is a Tamil daily calendar and panchangam. Tamil is served at `/`. English is served at `/en/`. The public site is `https://naalmani.uyil.org`. The year in this repository is 2027. Calculation rules are in `docs/methodology.md`.

## Setup

Use Node.js 22.23.4 and pnpm 10.33.4.

```bash
corepack enable
corepack prepare pnpm@10.33.4 --activate
pnpm install
```

Dependencies are exact. Commit `pnpm-lock.yaml` with every dependency change.

## Build and test

| Command                                   | What it does                                              |
| ----------------------------------------- | --------------------------------------------------------- |
| `pnpm dev`                                | Astro dev server                                          |
| `pnpm build`                              | Static build into `dist/`                                 |
| `pnpm verify`                             | Format, lint, types, tests, and build                     |
| `pnpm check:data`                         | Compute `data/2027` again and fail on any byte difference |
| `pnpm check:repro`                        | Build twice and fail if `dist/` is not byte-identical     |
| `pnpm compute --year 2027 --city chennai` | Write one city, or `--city all`                           |
| `pnpm accuracy`                           | Rewrite `docs/accuracy/2027.md` from the snapshots        |
| `pnpm collect --help`                     | Polite collector. Not part of the build                   |

GitHub Actions runs `pnpm install --frozen-lockfile`, then the verify steps, then `pnpm check:data`, then `pnpm check:repro`.

## Code style

TypeScript extends `astro/tsconfigs/strictest`, plus `noUncheckedIndexedAccess` and `exactOptionalPropertyTypes`. ESLint is strict-type-checked with zero warnings. Prettier formats the code. Stylelint checks CSS. markdownlint-cli2 checks Markdown.

Do not add filler comments. A comment is a licence header or a constraint the code cannot show. An inline lint disable names the rule and the reason.

## Testing

Vitest covers `src/lib` at 100 percent statements, branches, functions, and lines. Property tests use fast-check with a fixed seed. Golden checks read `data/2027/chennai.json`. Parser tests read `data/reference/snapshots/`.

## Pull requests and commits

One phase is one branch and one pull request. Run `pnpm verify`, `pnpm check:data`, and `pnpm check:repro` before merging. Commit messages say what changed. Do not commit generated `dist/` or `coverage/`.

## Security

The site is static. It has no database, no accounts, no ads, and no payments. Do not commit a Cloudflare analytics token. The layout reads `PUBLIC_CF_BEACON_TOKEN` and omits the beacon when the variable is unset. The collector is the only step that uses the network, and the build does not run it.

## Data sources

See `SOURCES.md` and `docs/permissions/collection.md`. Manual data names its source. Missing Rasi Palan or holiday text is reported and not invented. `docs/manual/coverage-2027.md` lists the gaps. Thiyajyam offsets stay empty until a collected page prints a real range.

## Owner steps

These cannot be done from the repository:

1. Branch protection on `main`, as written in the README.
2. Cloudflare zone for `uyil.org`, Pages project, and the custom domain `naalmani.uyil.org`.
3. Cloudflare Web Analytics token, stored as an environment variable, not in git.
4. Search Console and Bing verification, and sitemap submission.
5. The Tamil Nadu government holiday order for 2027, when it is published.

Handover, rollback, and the rebuild rule are in `docs/launch`. Do not add a daily cron.
