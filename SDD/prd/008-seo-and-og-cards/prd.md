---
status: Approved
supersedes: []
---

# PRD: SEO, Open Graph, and crawler files

## Problem

The public site at `https://naalmani.uyil.org` already ships canonical
URLs and short meta descriptions, but shared links lack Open Graph and
Twitter Card tags with the matching sheet image, and crawlers have no
deterministic `sitemap.xml` or `robots.txt`. Without those, social
previews fall back to generic text and search engines must invent their
own crawl graph.

## Users

Visitors who share a day or month page on chat, mail, or social apps;
search and preview crawlers; operators who regenerate the static `web/`
shell after dataset updates.

## Goals

- Emit complete Open Graph, Twitter Card, canonical, and meta
  description tags on every HTML surface (`/`, every daily page, every
  monthly page, `/monthly/`, `/holidays/`, `/muhurtham/`) with absolute
  `https://naalmani.uyil.org` URLs and exact sheet image dimensions.
- Point `og:image` / `twitter:image` at the committed WebP for that
  surface (`/images/YYYY-MM-DD.webp` or `/monthly/YYYY-MM.webp`, with
  crisp representative images for index/directory pages).
- Add JSON-LD `WebSite` structured data on `/`.
- Generate deterministic `web/sitemap.xml` (every canonical URL, fixed
  `changefreq` / `priority`, no non-deterministic timestamps) and
  `web/robots.txt` that allows all crawlers and names the sitemap.
- Keep design.md lint 0/0, `ruff`, and unit/integration coverage before
  the pull request.
- Separately verify whether `data/2027/2027-10-18.json` `strip.thithi`
  `திதி: சூன்ய` is authentic source calendar language or a scrape bug;
  fix only a verified scraper bug.

## Non-goals

- Years other than 2027.
- Server-side rendering, CDN image transforms, or dynamic OG image
  APIs.
- Inventing or silently overwriting valid day JSON to “fix” soonya
  thithi when the source calendar publishes that value.
- Submitting sitemaps to Search Console or verifying Google ownership.
- Changing print sheet rasters, directory page bodies, or the PDF
  bundle from `007`.
- Playwright coverage for v1.

## Changes

- `REQ-SEO-001` added. Every daily page head carries canonical, a
  concise Tamil+English description (date, Tamil month/day, nakshatra/
  tithi, festival/holiday when present), full Open Graph tags
  (`og:type`, `og:site_name`, `og:locale`, `og:url`, `og:title`,
  `og:description`, `og:image`, `og:image:type`, `og:image:width`,
  `og:image:height`, `og:image:alt`), and Twitter Card tags
  (`twitter:card` = `summary_large_image`, title, description, image)
  with `og:image` at `https://naalmani.uyil.org/images/YYYY-MM-DD.webp`
  and exact daily sheet dimensions.
- `REQ-SEO-002` added. Every monthly page head carries the same full
  canonical / description / OG / Twitter set with month-specific
  Tamil+English title and festival summary description, and
  `og:image` at `https://naalmani.uyil.org/monthly/YYYY-MM.webp`
  (`1800×1272`).
- `REQ-SEO-003` added. Root `/`, `/monthly/`, `/holidays/`, and
  `/muhurtham/` carry full canonical / description / OG / Twitter tags
  with crisp representative images (`/images/2027-01-01.webp` for `/`,
  `/monthly/2027-01.webp` for the three index/directory surfaces), and
  `/` also emits JSON-LD `WebSite` structured data.
- `REQ-SEO-004` added. `web/sitemap.xml` lists every canonical URL on
  `https://naalmani.uyil.org` (`/`, `/monthly/`, `/holidays/`,
  `/muhurtham/`, all twelve `/monthly/2027-MM/`, all 365 `/2027-MM-DD/`)
  with deterministic `changefreq` and `priority` and no
  non-deterministic timestamps; `web/robots.txt` allows all crawlers
  and points at `Sitemap: https://naalmani.uyil.org/sitemap.xml`.
- `REQ-SEO-005` added. Unit/integration tests cover OG/Twitter/
  canonical tags across daily, monthly, root, holidays, and muhurtham
  pages, `og:image` file existence under `web/`, sitemap XML structure
  and complete URL count, and `robots.txt`; design source mentions the
  social/crawler surface; design.md lint stays 0/0; operators run
  `ruff` and the full unit suite. Oct 18 2027 `திதி: சூன்ய` is verified
  against source patterns and reported; data is changed only for a
  proven scraper bug.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
