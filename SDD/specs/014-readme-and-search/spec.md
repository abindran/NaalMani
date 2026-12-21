---
status: Approved
---

# Spec: Festival search and public README

This file holds the proposed contract for client-side festival /
holiday / muhurtham search and a polished public README. Follow
[workflow](../../_shared/workflow.md). Shipped behavior lands here
only after Deliver.

## Source PRD

`SDD/prd/014-readme-and-search/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-SEARCH-001

WHEN the web site is generated, the system shall write a
deterministic compact JSON search index at
`web/assets/search-index-2027.json` derived only from the verified
2027 day JSON under `data/2027/`. The index SHALL be a top-level JSON
array of records covering:

- Every icon with `id == "govt_holiday_emblem"` as category
  `holiday`
- Every icon with `render_tier == "tier_3_festival"` as category
  `festival`
- Every Subha Muhurtham and muhurtham/viratham category already used
  by `/muhurtham/` (`icons[].id == "suba_muhurtham"` or matching
  `MUHURTHAM_CATEGORIES` keys `amavasai`, `pournami`, `pradosham`,
  `ekadash`, `sashti`, `chathurthi`, `karthigai`) as category
  `muhurtham`

Each record SHALL include at least:

| Field | Content |
| --- | --- |
| `iso` | `YYYY-MM-DD` |
| `month_en` | English Gregorian month name |
| `date_en` | Human-readable English date (for example `15 January 2027`) |
| `tamil_month` | Tamil solar month from day JSON when present |
| `tamil_day` | Tamil solar day from day JSON when present |
| `title_ta` | Observance title in Tamil |
| `category` | `holiday`, `festival`, or `muhurtham` |
| `details` | Optional muhurtham timing text (nalla neram / gowri) when available; empty string otherwise |
| `href` | `/YYYY-MM-DD/` |
| `keywords` | Array of lowercase ASCII/English transliterations and Tamil Unicode tokens used for matching |

Keywords SHALL match common queries including `pongal`, `deepavali`,
`diwali`, `amavasai`, `pournami`, `ekadashi`, `pradosham`, `sashti`,
`krithigai` / `karthigai`, `muhurtham`, Tamil month names such as
`chithirai` / `thai`, English month names such as `may`, ISO dates
such as `2027-01-15`, and Tamil Unicode such as `பொங்கல்`,
`அமாவாசை`, `முகூர்த்தம்`. Serialization SHALL be deterministic
(stable sort, stable JSON key order, trailing newline).

- Given `web/assets/search-index-2027.json` after build
- When the file is parsed as JSON
- Then it is non-empty and contains `holiday`, `festival`, and
  `muhurtham` entries
- Given the index
- When keywords are searched for `pongal`, `deepavali`, `amavasai`,
  `muhurtham`, `பொங்கல்`, and `அமாவாசை`
- Then each query matches at least one entry
- Given two identical builds from the same dataset
- When both index files are compared
- Then their bytes are identical

### REQ-SEARCH-002

WHEN `/holidays/` or `/muhurtham/` is generated, the system shall
render an English-default search input above or beside the existing
directory filters. The input SHALL carry an English-default
`placeholder` attribute, `data-i18n-aria` for the accessible name,
and `data-i18n-placeholder` so `site.js` updates the placeholder
when the language toggles (extend the i18n engine to honor
`data-i18n-placeholder`). Each directory row SHALL expose a
`data-search` attribute built from the same keyword set as
`REQ-SEARCH-001` (Tamil title, English/transliteration aliases,
month names, ISO date, optional timing text) so transliteration
queries work without fetching the index. Matching SHALL be
case-insensitive substring against the normalized query and the
row's `data-search` text (Unicode as stored; ASCII folded to
lowercase). Client-side filtering SHALL:

- On `/holidays/`, search across festival and holiday rows using
  that keyword set
- On `/muhurtham/`, search by month, Tamil month, date, observance
  label, or timing details via the same keyword set
- Combine with the active category filter (AND): a row shows only
  when both filter and query match
- Hide month blocks whose visible child count is zero while a
  query or non-`all` filter is active; restore them when cleared
- Without JavaScript, leave every row and month block visible
  (progressive enhancement)

Empty-state copy when no rows match SHALL be English-default with a
`data-i18n` key and Tamil translation.

- Given `web/holidays/index.html`
- When markup is read without JavaScript
- Then a search input with English placeholder/aria exists and all
  directory rows remain visible
- Given `/holidays/` with JavaScript and query `pongal`
- When the input value is applied
- Then Thai Pongal (and related) rows remain visible and unrelated
  rows hide, while category filters still apply
- Given `/muhurtham/` with query `அமாவாசை`
- When the input value is applied
- Then Amavasai rows remain visible

### REQ-SEARCH-003

WHEN the site is built, the system shall write a lightweight
`/search/` page (`web/search/index.html`) with English-default chrome
(`html lang="en"`) that loads `search-index-2027.json` and filters
instantly across all holidays, festivals, and muhurtham dates.
Result cards SHALL show the Tamil title, English date, category, and
link to `/YYYY-MM-DD/`. Empty and loading cues SHALL use `data-i18n*`
keys with full English and Tamil coverage. The site header SHALL
include a **Search** nav link (Tamil via i18n) to `/search/` on every
shell page that already carries Daily | Monthly | Holidays |
Muhurtham.

- Given `web/search/index.html`
- When markup is read without JavaScript
- Then `html lang="en"`, an English search control, and i18n keys are
  present
- Given `/search/` with JavaScript and query `deepavali`
- When results render
- Then at least one card links to the Deepavali day page
- Given any shell header
- When nav links are read
- Then a Search link targets `/search/`

### REQ-SEARCH-004

WHEN PWA assets are written, `web/sw.js` SHALL precache both
`/search/` and `/assets/search-index-2027.json`, bump the versioned
`CACHE_NAME` so clients pick up the new precache list, and treat
`.json` as a cacheable static asset in the fetch handler (alongside
existing `.webp` / `.css` / `.js` / `.ics` rules).
`web/sitemap.xml` SHALL include `https://naalmani.uyil.org/search/`
with weekly changefreq and priority consistent with other directory
pages (0.8).

- Given `web/sw.js`
- When the source is read
- Then `/search/` and `/assets/search-index-2027.json` appear in
  PRECACHE, `CACHE_NAME` differs from the prior release, and the
  static-asset matcher includes `.json`
- Given `web/sitemap.xml`
- When URLs are listed
- Then `/search/` is present

### REQ-SEARCH-005

WHEN this feature ships, `README.md` at the repository root SHALL be
a polished public showcase for `https://github.com/abindran/NaalMani`
that includes:

- Project title and short tagline
- CI badge pointing at
  `https://github.com/abindran/NaalMani/actions/workflows/ci.yml/badge.svg`
- AGPL-3.0 license badge
- Prominent link to `https://naalmani.uyil.org`
- Visual preview using existing committed sheet images under `web/`
  via relative paths (at least one daily and one monthly WebP that
  exist in the repo)
- Feature overview covering live capabilities: 2027 daily (365) and
  monthly (12) sheets, printable PDF, English-default UI with
  `EN | தமிழ்` i18n, RFC 5545 `.ics` feeds, installable PWA with
  offline support, instant Tamil + English/transliterated search,
  GitHub Actions CI + Cloudflare Workers Static Assets CD
- Quickstart: local setup, build commands, tests (`ruff`, unittest,
  design.md lint), and project layout including the SDD pointer

Every path, command, URL, and claimed feature SHALL exist in the
repository or shipped site contracts. No invented features.

- Given `README.md`
- When the file is read
- Then it links `https://naalmani.uyil.org`, includes the CI badge
  URL, mentions AGPL, references real `web/` image paths, and
  documents `ruff` / unittest / design.md lint commands that match
  CI

### REQ-SEARCH-006

WHEN this feature ships, `SDD/design/DESIGN.md` and
`SDD/design/layouts/web-shell.md` SHALL document the search input,
`/search/` page, and Search nav link using existing Sivakasi cream /
navy / temple-green tokens (no second palette).
`npx @google/design.md lint SDD/design/DESIGN.md` SHALL report 0
errors and 0 warnings. Unit tests in
`tests/test_search_and_readme.py` SHALL cover REQ-SEARCH-001…005
(index shape and keyword hits, search UI + i18n key coverage, README
facts). An HTML-only rebuild SHALL NOT modify any `.webp` under
`web/images/` or `web/monthly/`, nor
`web/downloads/naalmani-2027-monthly.pdf`.
`python3 -m ruff check naalmani tests` and
`python3 -m unittest discover -s tests -v` SHALL pass.

- Given the design source after the feature lands
- When design.md lint runs
- Then it reports 0 errors and 0 warnings
- Given an HTML-only rebuild
- When WebP and PDF bytes are compared to the pre-rebuild copies
- Then they are unchanged
- Given the test suite
- When `[REQ-SEARCH-*]` tests run
- Then they pass

## Out of scope

- Server-side or third-party search engines.
- Regenerating calendar sheet WebPs or the monthly PDF.
- Years other than 2027.
- Locales other than English and Tamil.
- Replacing category filters on directory pages.

## Open questions

None.

`status` values and transitions: [workflow](../../_shared/workflow.md).
