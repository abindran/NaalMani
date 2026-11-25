# Phase 8

Two things that need no account are in the site.

The service worker at `public/sw.js` caches a page after it has been opened, plus the home pages, the manifest, and the icon. The first visit still needs the network. The cache name is `naalmani-2027-v1`, not a clock. The manifest uses the SVG icon already in the repository.

`/naalmani-2027.ics` is the festivals and holidays as one calendar file. Every event uses the stamp `20241123T000000Z`. The festival pages link to it.

Accounts, Cloudflare D1, AdSense, and Razorpay are not built. The boundary is [docs/plans/paid-features.md](../plans/paid-features.md) and [docs/decisions/0009-no-accounts.md](../decisions/0009-no-accounts.md).

## Checks

`pnpm test`: 100 tests. Coverage of `src/lib` is 100 percent.

`pnpm check:links`: 790 pages. The worker, the manifest, and the calendar file are in the build.

`pnpm check:repro`: sha256 `2b478a36ee656a9344ef7f88c4db8825c2c038bac32d098b7a9a1bc5d2df0f52`, 824 files.

`pnpm check:data`: sha256 `3be5ed2f7c77c0780c6779c4e1e8917435ae588816cd53f395a949c0f3b72abd`.
