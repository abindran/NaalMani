# Phase 7

`public/_headers` is the Cloudflare Pages header file. It sets `nosniff`, a referrer policy, `DENY` for frames, a permissions policy, HSTS for one year, and a content security policy. Scripts and styles from this site are allowed, including the inline scripts the pages already use. `eval` is not allowed. Hashed files under `/assets/` can be cached for a year. City JSON can be cached for a day. HTML can be cached for an hour.

`public/_redirects` sends `/tamil-calendar` and `/en/tamil-calendar` to the 2027 year pages.

There is no daily cron. The reason is in [docs/decisions/0008-no-daily-rebuild.md](../decisions/0008-no-daily-rebuild.md). Handover is [docs/launch/handover.md](../launch/handover.md). Rollback is [docs/launch/rollback.md](../launch/rollback.md). Rebuild is [docs/launch/rebuild.md](../launch/rebuild.md).

## Checks

`pnpm test`: 99 tests. Coverage of `src/lib` is 100 percent.

`pnpm check:links`: 790 pages, and the built `_headers` and `_redirects` files are present.

`pnpm check:repro`: sha256 `e0a8f57a539be14d5ef08a019ef28e73bcaee50f9702ecf37665f806557a3827`, 821 files.

`pnpm check:data`: sha256 `3be5ed2f7c77c0780c6779c4e1e8917435ae588816cd53f395a949c0f3b72abd`.
