# Naalmani

Naalmani (நாள்மணி) is a Tamil daily calendar and panchangam. Tamil is served at `/` and English at `/en/`.

Tamil is `/` and English is `/en/`. The 2027 calendar pages, search, and trust pages are static. Phase 3 locked True Chitra, apparent sunrise, and a sunset month start. The rules are in [docs/methodology.md](docs/methodology.md). The comparison is in [docs/accuracy/2027.md](docs/accuracy/2027.md). Thiyajyam offsets are still pending. Agent instructions are in [AGENTS.md](AGENTS.md).

## Stack

- [Astro](https://astro.build) 7, static output
- TypeScript 6.0.3, extending `astro/tsconfigs/strictest`, plus `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noUnusedLocals`, `noUnusedParameters`, `noImplicitOverride`, `noFallthroughCasesInSwitch`, and `noPropertyAccessFromIndexSignature`
- Tailwind CSS 4, with the Naalmani saffron, maroon, and cream tokens
- Self-hosted Noto Sans Tamil and Noto Sans (no font CDN)
- Vitest and fast-check
- ESLint, Prettier, and Stylelint
- Swiss Ephemeris 2.10.03 via `@kuntay/swisseph` 0.2.2 (WebAssembly), with `ephe/sepl_18.se1` and `ephe/semo_18.se1`
- Zod 4 for the city, astronomy, Thiyajyam, and day-record schemas
- Node.js 22.23.4 and pnpm 10.33.4

TypeScript 7.0.2 is published, and this project does not use it. `typescript-eslint` 8.73.0 accepts TypeScript below 6.1, and `@astrojs/check` 0.9.12 accepts TypeScript 5 or 6.

ESLint is 10, which `eslint-plugin-astro` 3 requires. `eslint-plugin-jsx-a11y` 6.10.2 is applied through that plugin's `jsx-a11y-strict` config. Its published peer range still stops at ESLint 9, so `package.json` allows ESLint 10 for that peer.

`import/no-cycle`, `import/no-duplicates`, and `import/order` come from `eslint-plugin-import-x`. `eslint-plugin-import` 2.32.0 still calls `sourceCode.getTokenOrCommentAfter()`, which ESLint 10 removed, so the original package cannot lint this repository. The fork keeps those three rule names.

Disable comments use `require-description`, `no-unused-disable`, and `no-unlimited-disable` from `@eslint-community/eslint-plugin-eslint-comments`, registered as `eslint-comments`. `eslint-plugin-eslint-comments` 3.2.0 calls `context.getSourceCode()`, which ESLint 10 also removed.

## Requirements

- Node.js 22.23.4 (`.nvmrc`)
- pnpm 10.33.4 (`packageManager`)

```bash
corepack enable
corepack prepare pnpm@10.33.4 --activate
pnpm install
```

Dependencies are pinned to exact versions. `.npmrc` sets `save-exact=true` and `engine-strict=true`. Commit `pnpm-lock.yaml` with every dependency change.

## Scripts

| Command             | What it does                                                          |
| ------------------- | --------------------------------------------------------------------- |
| `pnpm dev`          | Astro dev server. Tamil at `/`, English at `/en/`.                    |
| `pnpm build`        | Static build into `dist/`.                                            |
| `pnpm preview`      | Serve `dist/`.                                                        |
| `pnpm lint`         | ESLint (`--max-warnings=0`) and Stylelint.                            |
| `pnpm format`       | Prettier write.                                                       |
| `pnpm format:check` | Prettier check.                                                       |
| `pnpm typecheck`    | `astro check` and `tsc --noEmit`.                                     |
| `pnpm test`         | Vitest with coverage.                                                 |
| `pnpm verify`       | `format:check`, `lint`, `typecheck`, `test`, and `build`.             |
| `pnpm check:repro`  | Build twice and fail if `dist/` is not byte-identical.                |
| `pnpm compute`      | Write 2027 day records. `--year 2027 --city chennai` or `--city all`. |
| `pnpm check:data`   | Compute `data/2027` again and fail on any byte difference.            |
| `pnpm accuracy`     | Rewrite `docs/accuracy/2027.md` from the saved reference pages.       |
| `pnpm collect`      | Fetch reference pages one at a time. Not part of the build.           |
| `pnpm build:manual` | Rewrite `data/manual` from the saved reference pages.                 |

GitHub Actions runs `pnpm install --frozen-lockfile`, then the `verify` steps, then `pnpm check:data`, then `pnpm check:repro`.

The pre-commit hook runs ESLint and Prettier on staged files. A commit-msg hook is optional and is not installed.

## Determinism

Later calendar output has to be reproducible. This shell already enforces that:

- Do not call `Date.now`, `new Date()` or `Date()` with no argument, `performance.now`, `Math.random`, `crypto.randomUUID`, `crypto.getRandomValues`, or `localeCompare`. ESLint rejects these. Pass an explicit instant. Do not read the host clock.
- The canonical time zone is `Asia/Kolkata` (`src/lib/time-zone.ts`). Do not format instants in the host zone.
- Sort with `stableSortByKey` (`src/lib/stable-sort.ts`): UTF-16 code unit order, original order when keys tie.
- `pnpm check:repro` builds twice with `TZ=Asia/Kolkata`, `SOURCE_DATE_EPOCH=1732320000`, and `ASTRO_TELEMETRY_DISABLED=1`, then compares a sorted content hash of every file under `dist/`.
- CI sets the same `TZ`, `SOURCE_DATE_EPOCH`, and `ASTRO_TELEMETRY_DISABLED`.

## Languages

`astro.config.ts` sets the default locale to `ta` and does not prefix it. Tamil is `/`. English is `/en/`. Each page emits `canonical`, `hreflang` for `ta` and `en`, and `hreflang="x-default"` for Tamil.

## Theme and type

Design tokens live in `src/styles/global.css`. The light palette is cream, maroon, and saffron. Dark tokens apply when `data-theme="dark"` is set (the `dark` class is set with it) or, when no theme has been stored, when `prefers-color-scheme` is dark. An explicit light choice sets `data-theme="light"` and wins over the system preference.

Noto Sans Tamil and Noto Sans are imported from `@fontsource` with `font-display: swap`. The family stack is `"Noto Sans Tamil", "Noto Sans", ui-sans-serif, system-ui, sans-serif`.

## Comments and lint disables

Do not add filler comments or comments that repeat the code. A comment is allowed only as a license header, or where the reason is not obvious from the code.

Every inline lint disable names the rule and gives a description. A disable that names no rule, and a disable that is unused, fails lint. See `CONTRIBUTING.md`.

## License

AGPL-3.0-only. Swiss Ephemeris is included under AGPL-3.0-or-later. See `ephe/NOTICE.md`.

## Owner setup

Branch protection, the `uyil.org` zone, Cloudflare Pages, and Cloudflare Web Analytics are not configured from this repository. Naalmani is served at `https://naalmani.uyil.org`. The steps below are for the repository owner.

### Branch protection on `main`

The token available in the Phase 1 setup could not administer this repository. `PUT /repos/abindran/NaalMani/branches/main/protection` returned HTTP 403, `Resource not accessible by integration`. The repository permission object on that token has `admin: false`. Add the rule in the GitHub UI.

Classic rule: **Settings → Branches → Add branch protection rule**.

- Branch name pattern: `main`
- Require a pull request before merging, with 1 approval, and dismiss stale pull request approvals when new commits are pushed
- Require status checks to pass before merging
- Require branches to be up to date before merging
- Required status check: `verify` (the job name in `.github/workflows/ci.yml`)
- Require conversation resolution before merging
- Allow force pushes: off
- Allow deletions: off
- Do not enable "Include administrators" / "Do not allow bypassing the above settings". Leave the owner able to repair `main` if the check is stuck.

If the UI offers rulesets instead: **Settings → Rules → Rulesets → New branch ruleset**. Enforcement: Active. Target: the default branch. Block force pushes, restrict deletions, require a pull request with 1 approval, and require the status check `verify`.

### Domain and Cloudflare zone

1. Use the Cloudflare account that will own the site.
2. Add the site `uyil.org` and finish plan selection. Naalmani uses the subdomain `naalmani.uyil.org` on that zone.
3. At the registrar for `uyil.org`, replace the nameservers with the two Cloudflare nameservers shown for the zone.
4. Wait until the zone status is Active.
5. After Pages is connected, set SSL/TLS to Full (strict).

### Cloudflare Pages

Do not install `@astrojs/cloudflare`. Output stays `static`, and the build directory stays `dist`.

1. Cloudflare dashboard → **Workers & Pages → Create application → Pages → Import an existing Git repository**.
2. Authorize GitHub and select `abindran/NaalMani`.
3. Production branch: `main`.
4. Build command: `pnpm build`.
5. Build output directory: `dist`.
6. Environment variables for both Production and Preview:
   - `NODE_VERSION` = `22.23.4`
   - `PNPM_VERSION` = `10.33.4`
7. Save and deploy. Do not add an analytics token.
8. On the Pages project, open **Custom domains** and add `naalmani.uyil.org`. No `www` redirect is needed.

`public/_headers` and `public/_redirects` ship with the build. Handover, rollback, and why there is no nightly rebuild are in [docs/launch](docs/launch/handover.md). A service worker caches pages you have opened. Accounts, ads, and payments are not part of the site. The plan is in [docs/plans/paid-features.md](docs/plans/paid-features.md).

### Cloudflare Web Analytics

The layout loads the Cloudflare beacon only when `PUBLIC_CF_BEACON_TOKEN` is set. Leave it unset here. Do not commit the token.

1. Cloudflare dashboard → **Analytics & logs → Web Analytics → Add a site**.
2. Site: `naalmani.uyil.org`.
3. Leave automatic injection off. Do not commit the site token or the beacon snippet. A later change can add the snippet after a separate approval.
