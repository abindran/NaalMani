# Phase 6

Every page has a canonical URL, Tamil and English `hreflang`, an Open Graph title and image, and JSON-LD for the page and the breadcrumb. The home page also names the site. Titles include `Tamil Daily Calendar` and are at most 60 characters. Descriptions are at most 160 characters.

`/sitemap.xml` lists the 790 pages. `/robots.txt` points at that sitemap. The social image is `public/og.svg`. It is drawn in the repository. No remote image host.

About, method, privacy, and sources are published in both languages. The privacy page names the two `localStorage` keys and says the analytics beacon stays out unless `PUBLIC_CF_BEACON_TOKEN` is set at deploy time. The token is not in git. A build without the variable does not mention Cloudflare in the HTML.

## Checks

`pnpm check:links` reads all 790 pages. It checks the title, the description, Open Graph, JSON-LD, the sitemap entry, and internal links. It fails if the analytics host appears.

Chrome opened the home page, a day page, and the privacy page on the local preview. The home page shows the January grid and the festival list. The day page shows the summary and the chart. The privacy page names `naalmani-theme` and `naalmani-city`.

Lighthouse was not added as a dependency. The link check is the repeatable gate.

`pnpm test`: 98 tests. Coverage of `src/lib` is 100 percent.

`pnpm check:repro`: sha256 `d138e50797d79af80dc2c3637f822bc871747d0f4350ce7dd160b17a037cd8ee`, 819 files.

`pnpm check:data`: sha256 `3be5ed2f7c77c0780c6779c4e1e8917435ae588816cd53f395a949c0f3b72abd`.
