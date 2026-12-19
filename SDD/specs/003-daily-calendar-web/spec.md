---
status: Delivered
---

# Spec: Daily calendar web

This file records the behavior implemented for the 2027 daily calendar
static site. Follow [workflow](../../_shared/workflow.md).

## Source PRD

`SDD/prd/003-daily-calendar-web/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-WEB-001

WHEN the web site is generated, the system shall write deterministic
static files under committed `web/`: one day page at
`web/YYYY-MM-DD/index.html` for every civil day of 2027, shared
assets at `web/assets/site.css` and `web/assets/site.js`, root
`web/index.html`, and `web/404.html`. The generator is Python 3.11+
standard library only and is invoked as `naalmani build-web`.

- Given `data/2027/` with 365 day JSON files
- When `naalmani build-web` runs
- Then `web/2027-01-01/index.html` through `web/2027-12-31/index.html`
  exist (365 day pages)
- Then `web/index.html`, `web/404.html`, `web/assets/site.css`, and
  `web/assets/site.js` exist
- Given the same inputs
- When the generator runs twice
- Then the second run produces the same file bytes as the first

### REQ-WEB-002

WHEN a visitor opens `/`, with JavaScript available the system shall
redirect to `/YYYY-MM-DD/` for the visitor's local civil date if that
date is in 2027. IF the local date is before `2027-01-01`, THEN it
shall open `/2027-01-01/?fallback=1`. IF the local date is after
`2027-12-31`, THEN it shall open `/2027-12-31/?fallback=1`. WHILE a
day page is opened with `fallback=1`, the system shall show a subtle
fallback cue. IF the day is opened without `fallback=1`, THEN the
system shall not show that cue. WITHOUT JavaScript on `/`, the system
shall still expose a usable link into a 2027 day page.

- Given a visitor whose local date is `2027-06-15`
- When they open `/` with JavaScript
- Then they are sent to `/2027-06-15/` without a fallback cue
- Given a visitor whose local date is `2026-12-19`
- When they open `/` with JavaScript
- Then they are sent to `/2027-01-01/?fallback=1` and that page shows
  the fallback cue
- Given `/2027-03-01/` opened without `fallback=1`
- When the page is shown
- Then the fallback cue is absent
- Given JavaScript is disabled on `/`
- When the root page is shown
- Then it includes a working link to a 2027 day page

### REQ-WEB-003

WHEN a day page is shown, the system shall provide prominent
touch-friendly Previous and Next controls as real `<a href>`
elements to `/YYYY-MM-DD/` neighbors. IF the day is `2027-01-01`,
THEN Previous is not a link. IF the day is `2027-12-31`, THEN Next
is not a link. WHEN Left or Right is pressed and focus is not in a
form field, the system shall navigate to the previous or next day
page when that neighbor exists.

- Given `web/2027-06-15/index.html`
- When the markup is read
- Then Previous href is `/2027-06-14/` and Next href is `/2027-06-16/`
- Given `web/2027-01-01/index.html`
- When the markup is read
- Then Previous is not an enabled day link and Next href is
  `/2027-01-02/`
- Given `web/2027-12-31/index.html`
- When the markup is read
- Then Next is not an enabled day link and Previous href is
  `/2027-12-30/`
- Given a day page script
- When Left/Right handlers are inspected
- Then they navigate via the Prev/Next hrefs only when focus is
  outside form controls

### REQ-WEB-004

WHEN a day page is shown, the system shall include a compact date
input whose allowed range is `2027-01-01` through `2027-12-31`.
WHEN the visitor picks a date in that range, the system shall
navigate to `/YYYY-MM-DD/` for that date. The shareable URL for a
day is `https://naalmani.uyil.org/YYYY-MM-DD/`.

- Given any day page
- When the date picker is read
- Then `min` is `2027-01-01` and `max` is `2027-12-31`
- Given the picker value `2027-08-20`
- When a date is chosen
- Then navigation targets `/2027-08-20/`
- Given day `2027-08-20`
- When the canonical link is read
- Then it is `https://naalmani.uyil.org/2027-08-20/`

### REQ-WEB-005

WHEN a day page is built from `data/2027/YYYY-MM-DD.json`, the
system shall set `lang="ta"`, HTML-escape text, and render Gregorian
date parts, `weekday_ta`, `month_ta`, Tamil year/month/day, Hijri
month/day, quote, each `summary` line, strip sunrise/lagna/thithi,
Gowri Nalla Neram, Nalla Neram, Soolam, Parigaram, Karanam, Raahu
Kaalam, Kuligai, Yemagandam, note, all twelve South Indian
`rasi_chart` houses, all twelve `rasi_palan` rows, and
Chandirashtamam. IF a field is missing or null, THEN the slot stays
empty and the text `None` is not printed.

- Given `data/2027/2027-01-01.json`
- When `web/2027-01-01/index.html` is generated
- Then the page contains the quote, Tamil day, Hijri day, summary
  lines, strip values, neram times, soolam, chart planet marks,
  each rasi palan label, and Chandirashtamam from that JSON
- Given a null quote in a day document
- When that day page is generated
- Then the quote slot is empty and does not contain `None`

### REQ-WEB-006

WHEN the web shell is styled, the system shall use colors and type
faces from the design source, including the full sheet palette and
Noto Sans Tamil, Noto Sans Display, and Noto Sans via Google Fonts
with system fallbacks. The system shall add
`SDD/design/layouts/web-shell.md`, extend `SDD/design/DESIGN.md`
and `SDD/design/tokens/sheet.json` together for web/breakpoint
tokens, and emit CSS custom properties into `web/assets/site.css`.
The stylesheet shall use those custom properties and shall not
hard-code a color, font family, or length. Print sheet token values
already used by the PNG renderer shall stay unchanged. The day page
shall remain readable at a mobile width and a desktop width.

- Given `SDD/design/DESIGN.md` and `SDD/design/tokens/sheet.json`
- When the web stylesheet is built
- Then every color, font family, and length in `site.css` is a
  `var(--...)` custom property emitted from the design tokens
- Given the print token values for sheet width, date size, and
  primary color before this feature
- When those keys are read after the web tokens are added
- Then those print values are unchanged
- Given a day page at 390 CSS pixels wide and at 1280 CSS pixels wide
- When the layout is shown
- Then primary content is readable without horizontal clipping of
  the sheet body

### REQ-WEB-007

The system shall ship `wrangler.jsonc` with `name` `naalmani`,
`assets.directory` `web`, a current `compatibility_date`, and
route `{ "pattern": "naalmani.uyil.org", "custom_domain": true }`.
Committed `web/404.html` handles unknown paths. README documents
`naalmani build-web` and `wrangler deploy`. Canonical and meta
links use `https://naalmani.uyil.org`.

- Given the repository root
- When `wrangler.jsonc` is read
- Then `assets.directory` is `web` and the custom domain pattern is
  `naalmani.uyil.org`
- Given an unknown path on the deployed site
- When it is requested
- Then `web/404.html` is the not-found page
- Given `README.md`
- When build and deploy docs are read
- Then they name `naalmani build-web` and `wrangler deploy`

### REQ-WEB-008

WHEN tests for this feature run, the system shall prove under
`tests/` that `naalmani build-web` regenerates `web/`, that
committed `web/` contains all 365 day pages and shared assets, that
day page content matches `data/2027/` with no drift, and that
helpers for date clamping and neighbor hrefs are correct. Tests
shall also assert generated markup/script for root redirect and
`fallback=1` wiring, Prev/Next anchors, keyboard handler presence,
and date picker bounds, with each REQ-WEB id tagged.

- Given the committed tree
- When web drift tests run
- Then every `data/2027/YYYY-MM-DD.json` has a matching
  `web/YYYY-MM-DD/index.html` whose rendered fields match that JSON
- Given Python helpers for clamp and neighbors
- When unit tests run
- Then dates before 2027 clamp to `2027-01-01` with fallback, dates
  after 2027 clamp to `2027-12-31` with fallback, and in-range dates
  have no fallback

### REQ-WEB-009

WHEN the tech stack doc is updated for this feature, the system
shall record the static web shell under committed `web/`, the
`naalmani build-web` command, standard-library-only generation, and
Cloudflare Workers Static Assets deploy to
`https://naalmani.uyil.org` with no deploy-time page build.

- Given `SDD/project/tech-stack.md`
- When it is read after this feature
- Then it describes `naalmani build-web`, committed `web/`, and
  Workers Static Assets at `https://naalmani.uyil.org`
- Then it no longer claims the tool does not deploy a site

## Out of scope

Ephemeris computation. Scraping. Changing PNG sheet layout.
Runtime JSON fetch. Other calendar years. Playwright coverage for
v1. A Cloudflare build that regenerates pages on deploy.

## Open questions

None.

`status` values and transitions: [workflow](../../_shared/workflow.md).
