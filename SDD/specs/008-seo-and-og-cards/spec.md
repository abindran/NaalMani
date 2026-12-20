---
status: Approved
---

# Spec: SEO, Open Graph, and crawler files

This file holds the proposed contract for social preview meta tags,
structured data, sitemap, and robots. Follow
[workflow](../../_shared/workflow.md). Shipped behavior lands here
only after Deliver.

## Source PRD

`SDD/prd/008-seo-and-og-cards/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-SEO-001

WHEN a daily page (`/YYYY-MM-DD/`) is generated, the system shall emit
an HTML `<head>` that includes:

1. `<link rel="canonical" href="https://naalmani.uyil.org/YYYY-MM-DD/">`
2. `<meta name="description" …>` whose content is a concise bilingual
   (Tamil + English) description that includes the civil ISO date,
   Tamil month and day from day JSON, tithi from `strip.thithi` (or
   the cleaned tithi text), nakshatra when available from day JSON
   summary / panchangam text, and any festival or holiday labels from
   that day's `icons` (Tamil labels). Literal source values such as
   `சூன்ய` SHALL be preserved when present; the description MUST NOT
   invent a substitute tithi.
3. Open Graph tags:
   - `og:type` = `website`
   - `og:site_name` = `நாள்மணி · NaalMani`
   - `og:locale` = `ta_IN`
   - `og:url` = the canonical URL
   - `og:title` = a bilingual day title that includes `நாள்மணி` and
     the ISO date (and MAY include weekday / Tamil month)
   - `og:description` = the same description as meta description
   - `og:image` = `https://naalmani.uyil.org/images/YYYY-MM-DD.webp`
   - `og:image:type` = `image/webp`
   - `og:image:width` / `og:image:height` = the locked daily sheet
     pixel size from design tokens (`1446` × `748`)
   - `og:image:alt` = bilingual alt text for that day's sheet
4. Twitter Card tags:
   - `twitter:card` = `summary_large_image`
   - `twitter:title` = same as `og:title`
   - `twitter:description` = same as `og:description`
   - `twitter:image` = same as `og:image`

All absolute URLs SHALL use origin `https://naalmani.uyil.org`. Output
is deterministic for the same day JSON and tokens.

- Given `data/2027/2027-10-18.json` and a built day page
- When `web/2027-10-18/index.html` is read
- Then canonical is `https://naalmani.uyil.org/2027-10-18/`
- Then `og:image` is `https://naalmani.uyil.org/images/2027-10-18.webp`
- Then `og:image:width` is `1446` and `og:image:height` is `748`
- Then `og:image:type` is `image/webp`
- Then `og:image:alt` is present and non-empty
- Then `twitter:card` is `summary_large_image`
- Then meta description mentions `2027-10-18` and includes tithi text
  from that day's JSON (including `சூன்ய` when present)
- Given day JSON with festival icons
- When the description is built
- Then at least one icon `tamil_label` appears in the description

### REQ-SEO-002

WHEN a monthly page (`/monthly/YYYY-MM/`) is generated, the system
shall emit the same full canonical / meta description / Open Graph /
Twitter Card set as `REQ-SEO-001`, with:

- Canonical `https://naalmani.uyil.org/monthly/YYYY-MM/`
- Month-specific bilingual title and description that summarize the
  Gregorian month and notable festivals/holidays in that month
  derived from day JSON icons (deterministic; empty festival list is
  allowed and MUST NOT invent dates)
- `og:image` = `https://naalmani.uyil.org/monthly/YYYY-MM.webp`
- `og:image:type` = `image/webp`
- `og:image:width` / `og:image:height` = locked monthly sheet size
  (`1800` × `1272`)
- `og:site_name` = `நாள்மணி · NaalMani`, `og:locale` = `ta_IN`,
  `og:type` = `website`
- Twitter tags mirror OG title / description / image with
  `twitter:card` = `summary_large_image`

- Given `web/monthly/2027-10/index.html`
- When the markup is read
- Then canonical is `https://naalmani.uyil.org/monthly/2027-10/`
- Then `og:image` is `https://naalmani.uyil.org/monthly/2027-10.webp`
- Then `og:image:width` is `1800` and `og:image:height` is `1272`
- Then `og:image:type` is `image/webp`
- Then `twitter:card` is `summary_large_image`
- Then title and description mention the month (`2027-10` or Tamil /
  English October wording)

### REQ-SEO-003

WHEN root `/`, `/monthly/`, `/holidays/`, or `/muhurtham/` is
generated, the system shall emit the full canonical / meta
description / Open Graph / Twitter Card set with:

| Surface | Canonical | Representative `og:image` |
| --- | --- | --- |
| `/` | `https://naalmani.uyil.org/` | `https://naalmani.uyil.org/images/2027-01-01.webp` (`1446×748`) |
| `/monthly/` | `https://naalmani.uyil.org/monthly/` | `https://naalmani.uyil.org/monthly/2027-01.webp` (`1800×1272`) |
| `/holidays/` | `https://naalmani.uyil.org/holidays/` | `https://naalmani.uyil.org/monthly/2027-01.webp` (`1800×1272`) |
| `/muhurtham/` | `https://naalmani.uyil.org/muhurtham/` | `https://naalmani.uyil.org/monthly/2027-01.webp` (`1800×1272`) |

Shared OG constants: `og:type` = `website`, `og:site_name` =
`நாள்மணி · NaalMani`, `og:locale` = `ta_IN`, `og:image:type` =
`image/webp`, matching width/height for the chosen image, bilingual
titles/descriptions appropriate to each surface, and Twitter
`summary_large_image` mirroring OG title/description/image.

WHEN `/` is generated, the system shall also include a JSON-LD
`<script type="application/ld+json">` block for a `WebSite` with
`@context` `https://schema.org`, `name` including NaalMani / நாள்மணி,
and `url` `https://naalmani.uyil.org/`. Directory and monthly-landing
pages are not required to emit JSON-LD in v1.

- Given `web/index.html`
- When read
- Then canonical, OG, and Twitter tags are present
- Then `og:image` is `https://naalmani.uyil.org/images/2027-01-01.webp`
- Then `og:image:width` is `1446` and `og:image:height` is `748`
- Then JSON-LD `WebSite` includes `@context` `https://schema.org`,
  a `name` that includes both `நாள்மணி` and `NaalMani`, and `url`
  `https://naalmani.uyil.org/`
- Given `web/monthly/index.html`, `web/holidays/index.html`, and
  `web/muhurtham/index.html`
- When each is read
- Then each has canonical + OG + Twitter with
  `og:image` `https://naalmani.uyil.org/monthly/2027-01.webp`
- Then each has `og:image:width` `1800` and `og:image:height` `1272`

### REQ-SEO-004

WHEN the web site is generated, the system shall write:

1. `web/sitemap.xml` — a valid XML sitemap listing every canonical
   public HTML URL:
   - `https://naalmani.uyil.org/`
   - `https://naalmani.uyil.org/monthly/`
   - `https://naalmani.uyil.org/holidays/`
   - `https://naalmani.uyil.org/muhurtham/`
   - `https://naalmani.uyil.org/monthly/2027-01/` …
     `https://naalmani.uyil.org/monthly/2027-12/`
   - `https://naalmani.uyil.org/2027-01-01/` …
     `https://naalmani.uyil.org/2027-12-31/` (365 days)

   Total URL count SHALL be `4 + 12 + 365 = 381`. Each `<url>` SHALL
   include `<loc>`, `<changefreq>`, and `<priority>`. The generator
   SHALL NOT emit non-deterministic timestamps (`<lastmod>` is
   omitted). The same inputs SHALL produce the same sitemap bytes.
   Priorities SHALL be: `/` `1.0`; `/monthly/`, `/holidays/`,
   `/muhurtham/` `0.8`; monthly pages `0.7`; daily pages `0.6`.
   Changefreq SHALL be: `/`, `/monthly/`, `/holidays/`, `/muhurtham/`
   `weekly`; monthly and daily pages `monthly`.

2. `web/robots.txt` — plain text containing `User-agent: *`,
   `Allow: /`, and
   `Sitemap: https://naalmani.uyil.org/sitemap.xml` (deterministic
   newlines).

- Given a completed `build_web` (HTML-only is enough)
- When `web/sitemap.xml` is parsed
- Then it contains exactly 381 `<loc>` entries and every required URL
- Then it has no `<lastmod>`
- Given `web/robots.txt`
- When read
- Then it allows `*` and names the sitemap URL above

### REQ-SEO-005

WHEN this feature is validated, the system shall:

1. Keep `npx @google/design.md lint SDD/design/DESIGN.md` at 0 errors
   and 0 warnings after design-source notes for social meta, sitemap,
   and robots on the web shell.
2. Ship unit/integration tests under `tests/` tagged
   `[REQ-SEO-001]`…`[REQ-SEO-005]` that assert OG/Twitter/canonical
   tags on daily, monthly, root, holidays, and muhurtham HTML,
   existence of each asserted `og:image` path under committed `web/`,
   sitemap XML structure and URL count 381, and `robots.txt` contents.
3. Pass `ruff check` on `naalmani` and `tests`, and the full unit
   suite.
4. Verify `data/2027/2027-10-18.json` `strip.thithi` = `திதி: சூன்ய`
   against the scraper's source URL/logic and the neighboring days'
   tithi sequence. IF the value is authentic source language (சூன்ய
   திதி / soonya thithi), THEN the dataset SHALL remain unchanged and
   the pull request summary SHALL report that finding. IF and only if
   a scraper bug is proven, THEN fix the scraper and regenerate the
   affected day JSON — never silently overwrite valid source data.

- Given design source after this feature
- When design.md lint runs
- Then it reports 0 errors and 0 warnings
- Given the test suite
- When SEO tests run
- Then each `REQ-SEO-001`…`005` has at least one tagged test
- Given Oct 18 2027 verification
- When the PR summary is written
- Then it states whether `சூன்ய` is source-authentic or a bug fix

## Out of scope

Years other than 2027. Dynamic OG image rendering. Search Console
submission. Rewriting soonya thithi when the source publishes it.
Changing sheet rasters, directory bodies, or the `007` PDF. Playwright
for v1. `404.html` social-card parity beyond existing shell head.

## Open questions

None.

`status` values and transitions: [workflow](../../_shared/workflow.md).
