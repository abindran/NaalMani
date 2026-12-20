---
status: Approved
---

# Plan: SEO, Open Graph, and crawler files

## Source spec

`SDD/specs/008-seo-and-og-cards/spec.md`

## Approach

1. **Design source.** Extend `SDD/design/DESIGN.md` (Web shell) and
   `layouts/web-shell.md` to document social preview meta tags,
   JSON-LD on `/`, `sitemap.xml`, and `robots.txt`. No new palette
   tokens. Keep `npx @google/design.md lint SDD/design/DESIGN.md` at
   0/0.

2. **Shared head builder.** Expand `shell_head` in
   `naalmani/web_build.py` (and the duplicated heads in `root_html` /
   `monthly_landing_html`) to accept OG/Twitter fields: title,
   description, canonical, image URL, image type, width, height, alt,
   plus optional JSON-LD. Centralize constants
   (`og:site_name` = `நாள்மணி · NaalMani`, `og:locale` = `ta_IN`,
   `og:type` = `website`, `twitter:card` = `summary_large_image`).

3. **Description helpers.** Add deterministic helpers that build
   bilingual daily descriptions from day JSON (ISO date, Tamil
   month/day, tithi, nakshatra from summary, icon labels) and monthly /
   directory descriptions from month festival digests. Preserve
   literal `சூன்ய` when present.

4. **Page wiring.** Pass per-surface image URLs and dimensions into
   daily (`/images/YYYY-MM-DD.webp`, `1446×748`), monthly
   (`/monthly/YYYY-MM.webp`, `1800×1272`), root
   (`/images/2027-01-01.webp`), and `/monthly/` + `/holidays/` +
   `/muhurtham/` (`/monthly/2027-01.webp`). Add JSON-LD `WebSite` only
   on `/`.

5. **Sitemap and robots.** In `build_web`, write deterministic
   `web/sitemap.xml` (381 URLs, fixed changefreq/priority, no
   lastmod) and `web/robots.txt`. Regenerate committed `web/` HTML
   heads via HTML-only rebuild (`--skip-images`) so images/PDF stay.

6. **Oct 18 verification.** Inspect day JSON, scraper URL/logic, and
   neighboring tithi sequence; report authenticity of `சூன்ய` in the
   PR. Change data only for a proven scraper bug.

7. **Tests.** Add `tests/test_seo.py` with `[REQ-SEO-*]` tags covering
   heads, image file existence, sitemap, and robots. Run ruff, full
   unittest, and design.md lint before the PR.

## Risks

- **Head duplication** in root / monthly-landing HTML drifting from
  `shell_head`; mitigated by routing those pages through the shared
  helper or a shared meta fragment.
- **Description length / special characters** breaking attributes;
  mitigated by existing `_esc` and concise field joins.
- **Sitemap churn** if URL set drifts from routes; mitigated by
  deriving locs from the same `day_dates()` / `month_keys()` helpers
  and asserting count 381.
- **Live source HTML** for future dates may not match requested day
  (known scraper limitation); mitigated by verifying soonya via
  committed dataset patterns and source JPEG availability rather than
  forcing a live HTML re-scrape overwrite.

`status` values and transitions: [workflow](../../_shared/workflow.md).
