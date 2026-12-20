---
status: Approved
---

# Spec: Web site polish and directories

This file holds the proposed contract for web polish, sheet action
bars, and 2027 directory pages. Follow
[workflow](../../_shared/workflow.md). Shipped behavior lands here
only after Deliver.

## Source PRD

`SDD/prd/006-web-site-polish-and-directories/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-POLISH-001

WHEN the web site is generated, the system shall write
`web/monthly/index.html` for bare `/monthly/`. WITH JavaScript, that
page shall redirect to `/monthly/YYYY-MM/` for the visitor's local
civil month when the local date is in 2027. IF the local date is
before `2027-01-01` or after `2027-12-31`, THEN it shall open
`/monthly/2027-01/`. WITHOUT JavaScript, the page shall still expose
working links to all twelve `/monthly/2027-MM/` pages so `/monthly/`
never 404s. A `<meta http-equiv="refresh">` SHALL default to
`/monthly/2027-01/` only as a no-script / slow-JS safety net; the
JavaScript redirect (when it runs) SHALL replace that with the
local-month target above and MUST run before relying on the meta
delay (meta delay ≥ 2 seconds).

- Given committed `web/` after `naalmani build-web` (or HTML-only
  rebuild)
- When `web/monthly/index.html` is read
- Then the file exists and is not an HTTP 404 asset gap
- Given a visitor whose local date is `2027-06-15`
- When they open `/monthly/` with JavaScript
- Then they are sent to `/monthly/2027-06/`
- Given a visitor whose local date is `2026-12-19`
- When they open `/monthly/` with JavaScript
- Then they are sent to `/monthly/2027-01/`
- Given JavaScript is disabled on `/monthly/`
- When the page is shown
- Then it includes working links to each of
  `/monthly/2027-01/` … `/monthly/2027-12/`
- Then meta refresh targets `/monthly/2027-01/` with delay ≥ 2s

### REQ-POLISH-002

WHEN a daily page (`/YYYY-MM-DD/`) or monthly page
(`/monthly/YYYY-MM/`) is shown, the system shall render a Sivakasi-
themed sheet action bar with three controls, placed with or
immediately adjacent to the framed sheet (not buried in footer-only
chrome):

1. **Download (`பதிவிறக்கு`)** — a real `<a>` with a `download`
   filename of `naalmani-2027-MM-DD.webp` on daily pages (href
   `/images/YYYY-MM-DD.webp`) and `naalmani-2027-MM.webp` on monthly
   pages (href `/monthly/YYYY-MM.webp`).
2. **Print (`அச்சிடு`)** — a control that triggers `window.print()`.
   `@media print` CSS shall hide site chrome (header nav, view
   toggle, day/month nav, action bar, fallback cue, directory UI)
   and print only the calendar sheet image, crisply centered, at
   full A4: portrait for daily pages, landscape for monthly pages.
3. **Share (`பகிர்`)** — WHEN `navigator.share` is available, the
   system shall share the page URL (and a short Tamil title). IF
   share is unavailable or fails, THEN the system shall copy the
   page URL to the clipboard and show a subtle inline toast
   `இணைப்பு நகலெடுக்கப்பட்டது`.

Action-bar colors and type SHALL come from `SDD/design/` tokens
(cream paper, navy primary, vermilion accents, temple green active
states, marigold toast). The stylesheet shall not hard-code those
values.

- Given `web/2027-01-01/index.html`
- When the markup is read
- Then it contains Download with
  `download="naalmani-2027-01-01.webp"` and href
  `/images/2027-01-01.webp`, a Print control, and a Share control
- Given `web/monthly/2027-01/index.html`
- When the markup is read
- Then Download uses `download="naalmani-2027-01.webp"` and href
  `/monthly/2027-01.webp`
- Given `web/assets/site.css`
- When `@media print` rules are read
- Then chrome selectors are hidden and the sheet remains visible
- Given `web/assets/site.js`
- When Share handlers are inspected
- Then they prefer `navigator.share` and fall back to clipboard copy
  with the Tamil toast text

### REQ-POLISH-003

WHEN the web site is generated, the system shall write
`web/holidays/index.html` at `/holidays/`. The page SHALL list every
2027 Tamil Nadu government holiday and major festival derived only
from `data/2027/*.json` icons:

| Kind | Source on day JSON |
| --- | --- |
| `அரசு விடுமுறை` | icon id `govt_holiday_emblem` |
| `பண்டிகைகள்` | any icon with `render_tier` `tier_3_festival` |

Entries are grouped by Gregorian month. Each entry links to that
day's sheet (`/YYYY-MM-DD/`) and that month's sheet
(`/monthly/YYYY-MM/`). Filter tabs `அனைத்தும்` / `அரசு விடுமுறை` /
`பண்டிகைகள்` SHALL show or hide entries by kind without inventing
dates. WITHOUT JavaScript, every entry remains visible (filters are
progressive enhancement). Manual hardcoded holiday date tables are
forbidden. The same inputs SHALL produce the same HTML bytes.

- Given `data/2027/` with 365 day JSON files
- When `/holidays/` is built twice
- Then both runs emit identical `web/holidays/index.html` bytes
- Given New Year's Day 2027 (`govt_holiday_emblem`)
- When `/holidays/` is read
- Then an entry for `2027-01-01` appears under January with links to
  `/2027-01-01/` and `/monthly/2027-01/`
- Given the holidays generator sources
- When searched for hardcoded per-year festival date tables
- Then none exist
- Given the filter tabs with JavaScript
- When `அரசு விடுமுறை` is selected
- Then only government-holiday entries remain visible
- Given JavaScript is disabled on `/holidays/`
- When the page is shown
- Then government-holiday and festival entries are all visible

### REQ-POLISH-004

WHEN the web site is generated, the system shall write
`web/muhurtham/index.html` at `/muhurtham/`. The page SHALL list
2027 Subha Muhurtham days and key viratham dates derived only from
day JSON icons, grouped by Gregorian month, with links to
`/YYYY-MM-DD/` and `/monthly/YYYY-MM/`. Category membership is by
icon id (substring match, case-sensitive ASCII id):

| Category | Icon id rule |
| --- | --- |
| `சுபமுகூர்த்தம்` | id equals `suba_muhurtham` |
| `அமாவாசை` | id contains `amavasai` |
| `பௌர்ணமி` | id contains `pournami` |
| `பிரதோஷம்` | id contains `pradosham` |
| `ஏகாதசி` | id contains `ekadash` |
| `சஷ்டி` | id contains `sashti` |
| `சதுர்த்தி` | id contains `chathurthi` |
| `கார்த்திகை` | id contains `karthigai` |

Interactive filter pills SHALL show or hide entries by those
categories. WITHOUT JavaScript, every entry remains visible. A day
MAY appear once per matching category label on that day (dedupe by
date + category). Manual hardcoded muhurtham date tables are
forbidden. Output is deterministic.

- Given day JSON that includes `suba_muhurtham` on `2027-08-20`
- When `/muhurtham/` is read
- Then August lists that date with links to `/2027-08-20/` and
  `/monthly/2027-08/`
- Given filter pill `அமாவாசை` with JavaScript
- When selected
- Then only entries whose source icon ids contain `amavasai` remain
  visible
- Given JavaScript is disabled on `/muhurtham/`
- When the page is shown
- Then muhurtham and viratham entries are all visible
- Given the muhurtham generator sources
- When searched for hardcoded date lists
- Then none exist

### REQ-POLISH-005

WHEN shell pages are generated (daily, monthly, holidays,
muhurtham, root, and 404), the system shall include a site header
nav with Tamil links:

| Label | Href rule |
| --- | --- |
| `தினசரி` | On a day page: that day's `/YYYY-MM-DD/`. On a monthly page: the first civil day of that month. On holidays, muhurtham, root, and 404: `/`. |
| `மாதாந்திரம்` | On a day or monthly page: `/monthly/YYYY-MM/` for the page's month. On holidays, muhurtham, root, and 404: `/monthly/`. |
| `விடுமுறைகள்` | `/holidays/` |
| `முகூர்த்தம்` | `/muhurtham/` |

The header is additive to shipped `003` / `005` chrome: day
prev/next + date picker, monthly prev/next + month picker, and the
தினசரி / மாதாந்திரம் **view toggle** on day and monthly pages
(including `#monthly/YYYY-MM` and `?view=monthly&month=YYYY-MM`
deep links from `REQ-MONTH-009`) SHALL remain. Header active state
is path-based (`/holidays/` → விடுமுறைகள், `/muhurtham/` →
முகூர்த்தம், `/monthly` paths → மாதாந்திரம், day paths and root →
தினசரி) and uses temple green. Layout SHALL stay a single compact
row without chaotic wrap on a 390 CSS-pixel viewport and at 1280
CSS pixels, using design tokens for cream / navy / vermilion /
temple green / marigold. This feature SHALL NOT regress
`REQ-WEB-002`…`REQ-WEB-007` or `REQ-MONTH-009`.

- Given `web/2027-06-15/index.html`
- When the header is read
- Then `தினசரி` href is `/2027-06-15/`, `மாதாந்திரம்` href is
  `/monthly/2027-06/`, and both directory links are present
- Then the day view-toggle and prev/next controls are still present
- Given `web/monthly/2027-06/index.html`
- When the header is read
- Then `தினசரி` href is `/2027-06-01/` and `மாதாந்திரம்` href is
  `/monthly/2027-06/`
- Given `web/holidays/index.html` and `web/muhurtham/index.html`
- When each header is read
- Then `தினசரி` href is `/`, `மாதாந்திரம்` href is `/monthly/`,
  and the matching section link is marked active
- Given `web/index.html` and `web/404.html`
- When each is read
- Then the four-link header nav is present
- Given `/holidays/` and `/muhurtham/` at 390px and 1280px wide
- When each is shown
- Then the header nav does not overflow horizontally or wrap into
  an unreadable multi-line scramble

### REQ-POLISH-006

WHEN this feature is validated, the system shall keep
`npx @google/design.md lint SDD/design/DESIGN.md` at 0 errors and 0
warnings after design updates for the action bar, site header, and
directory pages (`DESIGN.md`, `layouts/web-shell.md` Structure for
`/monthly/`, `/holidays/`, `/muhurtham/`, and `tokens/sheet.json`
web UI keys as needed). Unit/integration tests under `tests/` SHALL
cover `REQ-POLISH-001`…`006` with `[REQ-POLISH-…]` tags: monthly
landing markup/redirect script, Download/Print/Share on daily and
monthly pages, deterministic holiday and muhurtham extraction and
HTML, header nav presence (including root/404), link integrity for
every generated day, month, holidays, and muhurtham href that
targets committed `web/` paths, and a tagged check that design
tokens used by the new chrome are emitted into `site.css` without
hard-coded palette hex in the generator CSS template. Operators
SHALL run `ruff check` on `naalmani` and `tests`, the full unit
suite, and desktop (`1280×800`) plus mobile (`390×844`) screenshot
inspection of one daily page, one monthly page, `/holidays/`, and
`/muhurtham/`.

- Given design source after this feature
- When design.md lint runs
- Then it reports 0 errors and 0 warnings
- Given the test suite
- When polish tests run
- Then each `REQ-POLISH-001`…`006` has at least one tagged test
- Given screenshots at the locked viewports
- When daily, monthly, holidays, and muhurtham pages are inspected
- Then the action bar / directories / header show no layout overflow

## Out of scope

Years other than 2027. Ephemeris computation. Inventing dates
absent from day JSON icons. Redesigning daily or monthly print
rasters. Interactive scheduling. Playwright coverage for v1 (unit
tests + screenshots suffice). Hardcoded holiday/muhurtham tables.
Removing the `005` in-page Daily/Monthly view toggle.

## Open questions

None.

`status` values and transitions: [workflow](../../_shared/workflow.md).
