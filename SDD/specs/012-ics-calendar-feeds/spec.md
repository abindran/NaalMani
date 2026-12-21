---
status: Approved
---

# Spec: Subscribeable 2027 ICS calendar feeds

This file holds the proposed contract for deterministic RFC 5545
calendar feeds and subscribe/download UI. Follow
[workflow](../../_shared/workflow.md). Shipped behavior lands here
only after Deliver.

## Source PRD

`SDD/prd/012-ics-calendar-feeds/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-ICS-001

WHEN `naalmani build-web` / `python3 -m naalmani.web_build` runs, the
system shall write these deterministic feeds under `web/feeds/` from
the verified 2027 day JSON dataset (same icon rules as the holiday
and muhurtham directories):

| File | Events |
| --- | --- |
| `naalmani-2027-holidays.ics` | Government holidays (`icons[].id == "govt_holiday_emblem"`) |
| `naalmani-2027-festivals.ics` | Festivals (`render_tier == "tier_3_festival"`) plus viratham observances from the muhurtham category table excluding `suba_muhurtham` |
| `naalmani-2027-muhurtham.ics` | Subha Muhurtham days (`icons[].id == "suba_muhurtham"`) |
| `naalmani-2027-all.ics` | Union of the three feeds above, deduplicated by UID |

Each VEVENT `SUMMARY` SHALL use the authentic Tamil `tamil_label`
from the matching icon (or the directory fallback Tamil label).
Event dates SHALL be the civil day `YYYY-MM-DD` of the source
document. Feeds SHALL be regenerated on every HTML/static rebuild
and committed under `web/feeds/`.

- Given the 2027 dataset after a web build
- When `web/feeds/` is listed
- Then the four `.ics` files above exist and are non-empty
- Given holiday extraction counts from day JSON
- When `naalmani-2027-holidays.ics` VEVENT count is read
- Then it equals the government-holiday directory entry count

### REQ-ICS-002

WHEN an `.ics` feed is generated, the system shall emit RFC 5545
bytes that:

- Use CRLF (`\r\n`) line endings throughout
- Fold any content line longer than 75 octets per RFC 5545
  (CRLF + single space continuation)
- Escape TEXT values with `\\`, `\;`, `\,`, and `\n` as required
- Represent all-day events with `DTSTART;VALUE=DATE:YYYYMMDD` and
  exclusive `DTEND;VALUE=DATE:` of the next civil day
- Assign stable UIDs of the form
  `<icon-id>-YYYYMMDD@naalmani.uyil.org`
- Set `DTSTAMP` deterministically from the calendar year (for 2027:
  `20270101T000000Z`), NEVER from wall-clock `datetime.now()`

Repeated builds with the same dataset SHALL produce byte-identical
`.ics` files.

- Given the same 2027 documents
- When `naalmani-2027-all.ics` is generated twice
- Then the two byte sequences are identical
- Given any generated feed
- When lines are split on CRLF
- Then every unfolded content line is at most 75 octets and
  DTSTART/DTEND use VALUE=DATE with DTEND = DTSTART + 1 day

### REQ-ICS-003

WHEN an `.ics` calendar is written, the system shall include:

- `BEGIN:VCALENDAR` / `END:VCALENDAR` with `VERSION:2.0`
- `PRODID:-//NaalMani//2027 Tamil Calendar//EN`
- `METHOD:PUBLISH`
- `CALSCALE:GREGORIAN`
- `X-WR-CALNAME` naming the feed (English, feed-specific)
- `X-WR-TIMEZONE:Asia/Kolkata`
- Per VEVENT: `UID`, `DTSTAMP`, `DTSTART`, `DTEND`, `SUMMARY`,
  `URL:https://naalmani.uyil.org/YYYY-MM-DD/` for the event day

For Subha Muhurtham events, `DESCRIPTION` SHALL include available
auspicious timing fields from the day document when present:
`strip.lagna`, `nalla_neram` morning/evening, and
`gowri_nalla_neram` morning/evening (Tamil field labels allowed).

- Given `naalmani-2027-muhurtham.ics`
- When a VEVENT for a day with lagna and nalla neram is read
- Then DESCRIPTION includes those timing strings
- Given any feed
- When calendar properties are read
- Then PRODID, METHOD:PUBLISH, and X-WR-TIMEZONE:Asia/Kolkata are
  present and each VEVENT URL points at the matching day page

### REQ-ICS-004

WHEN `/holidays/`, `/muhurtham/`, or `/` is generated, the system
shall render compact Sivakasi-styled calendar-feed controls with
English-default chrome and `data-i18n` / `data-i18n-aria` keys fully
covered in `en` and `ta` dictionaries:

| Page | Feeds exposed |
| --- | --- |
| `/holidays/` | All + Holidays + Festivals |
| `/muhurtham/` | All + Muhurtham |
| `/` (homepage feeds section) | All + Holidays + Festivals + Muhurtham |

Directory pages are the primary discoverable Subscribe surfaces
(homepage still redirects JS visitors to the local day; its feeds
block remains for noscript and crawlers).

For each exposed feed the chrome SHALL offer:

- Subscribe via `webcal://naalmani.uyil.org/feeds/<file>.ics`
- Download via `/feeds/<file>.ics` with a `download` attribute
- Copy URL for the HTTPS feed URL (progressive enhancement; may
  reuse the share toast pattern)

Labels, headings, and `aria-label`s SHALL default to English with
Tamil translations. Calendar sheet WebPs and directory data-row
Tamil names remain unchanged.

- Given `web/holidays/index.html` without JavaScript
- When markup is read
- Then it links `naalmani-2027-all.ics`,
  `naalmani-2027-holidays.ics`, and
  `naalmani-2027-festivals.ics` with English Subscribe/Download
  chrome and matching `data-i18n*` keys
- Given `web/muhurtham/index.html`
- When markup is read
- Then it links `naalmani-2027-all.ics` and
  `naalmani-2027-muhurtham.ics`
- Given `web/index.html`
- When markup is read
- Then a feeds section links all four feeds
- Given every HTML file under `web/`
- When `data-i18n*` keys are collected
- Then each key exists in both `en` and `ta` dictionaries

### REQ-ICS-005

WHEN the static site is deployed with Cloudflare Workers Static
Assets, `web/_headers` SHALL map `/feeds/*.ics` to
`Content-Type: text/calendar; charset=utf-8` and a public cache
policy suitable for immutable yearly feeds (for example
`Cache-Control: public, max-age=3600`). The HTML-only rebuild path
(`--skip-images` / `render_images=False`) SHALL write feeds and
`_headers` without modifying any committed `.webp` under
`web/images/` or `web/monthly/`, and without modifying
`web/downloads/naalmani-2027-monthly.pdf`.

- Given `web/_headers`
- When the file is read
- Then `/feeds/*.ics` sets `Content-Type: text/calendar; charset=utf-8`
- Given an HTML-only rebuild
- When git status is inspected for binary calendar assets
- Then no `.webp` and no `naalmani-2027-monthly.pdf` content changed

### REQ-ICS-006

WHEN this feature ships, `SDD/design/DESIGN.md` and
`SDD/design/layouts/web-shell.md` SHALL document the calendar-feed
subscribe/download chrome.
`npx @google/design.md lint SDD/design/DESIGN.md` SHALL report 0
errors and 0 warnings. Unit tests under `tests/test_ics_feeds.py`
(and related web tests as needed) SHALL cover REQ-ICS-001…005 with
`[REQ-ICS-*]` names. `ruff check naalmani tests` and
`python3 -m unittest discover -s tests -v` SHALL pass. Deploy smoke
in `.github/workflows/deploy.yml` MAY include
`https://naalmani.uyil.org/feeds/naalmani-2027-holidays.ics`.

- Given the design source after the feature lands
- When design.md lint runs
- Then it reports 0 errors and 0 warnings
- Given the test suite
- When `[REQ-ICS-*]` tests run
- Then RFC, determinism, count, HTML, headers, and i18n assertions
  pass

## Out of scope

- Years other than 2027.
- Regenerating sheet WebPs or the monthly PDF.
- Timed (non-all-day) VEVENT expansions or full VTIMEZONE blocks.
- Server-side ICS generation at request time.
- Invented English `SUMMARY` replacements for Tamil observance names.

## Open questions

None.

`status` values and transitions: [workflow](../../_shared/workflow.md).
