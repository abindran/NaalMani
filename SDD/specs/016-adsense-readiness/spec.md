---
status: Approved
---

# Spec: AdSense readiness, trust pages, and indexable day text

This file holds the proposed contract for AdSense content, policy,
transparency, and technical readiness on the public static site.
Follow [workflow](../../_shared/workflow.md). Shipped behavior lands
here only after Deliver.

## Source PRD

`SDD/prd/016-adsense-readiness/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-ADS-001

WHEN the static site is built, the system SHALL write
`web/about/index.html` at `/about/` with English-default chrome
(`html lang="en"`), a multi-paragraph About page that explains what
NaalMani is, what a Sivakasi-style Tamil daily tear-off calendar is,
what the 2027 daily and monthly sheets and `.ics` feeds include, how
`data/2027/` day JSON is structured and verified, that the project is
open source under AGPL-3.0-only, and links to `https://uyil.org` and
`https://github.com/abindran/NaalMani`. Every title, heading, paragraph,
and link label SHALL carry matching `data-i18n*` keys with complete
English and Tamil (`தமிழ்`) translations in `site.js`.

- Given committed `web/about/index.html`
- When the body is read
- Then multiple original paragraphs describe NaalMani, Sivakasi-style
  calendars, 2027 sheets/feeds, `data/2027/`, and AGPL-3.0-only, and the
  Uyil and GitHub URLs are present with English-default i18n keys

### REQ-ADS-002

WHEN the static site is built, the system SHALL write
`web/privacy/index.html` at `/privacy/` with an English-default
Privacy Policy whose effective/updated date is December 2026 and that
links to `/contact/`. The policy SHALL disclose that third-party
vendors, including Google, use cookies to serve ads based on a user's
prior visits to this website or other websites; that Google's use of
advertising cookies enables it and its partners to serve ads based on
visits to this site and/or other sites on the Internet; and SHALL
include explicit opt-out links to Google Ads Settings
(`https://myadcenter.google.com/` or `https://adssettings.google.com/`),
`https://www.aboutads.info/`, and Google's partner-sites policy
(`https://policies.google.com/technologies/partner-sites`). The policy
SHALL honestly disclose local browser storage: `naalmani.lang` in
`localStorage` and PWA service-worker cache — with no user accounts,
no sign-ups, and no personal data collected directly by NaalMani.
Every policy heading, paragraph, and link label SHALL have matching
English and Tamil `data-i18n*` keys (full page i18n, not chrome-only).

- Given `web/privacy/index.html`
- When the markup is read
- Then the Google advertising-cookie disclosure, the three opt-out /
  partner URLs, localStorage `naalmani.lang`, service-worker cache
  disclosure, December 2026 date, and `/contact/` link are present,
  and policy paragraphs carry `data-i18n` keys covered in both locales

### REQ-ADS-003

WHEN the static site is built, the system SHALL write
`web/contact/index.html` at `/contact/` with English-default copy that
directs data corrections, bugs, and sponsorship/ad inquiries to
GitHub Issues at `https://github.com/abindran/NaalMani/issues`, and
links the repository `https://github.com/abindran/NaalMani` and
`https://uyil.org`. IF `NAALMANI_CONTACT_EMAIL` is set in the build
environment to a non-empty address, THEN the page SHALL also render
that address as a `mailto:` contact. IF it is unset or empty, THEN the
page SHALL NOT invent or render a fabricated email such as
`hello@uyil.org` or `contact@naalmani.uyil.org`. Every heading,
paragraph, and link label SHALL have matching English and Tamil
`data-i18n*` keys.

- Given a build without `NAALMANI_CONTACT_EMAIL`
- When `/contact/` is read
- Then GitHub Issues, repository, and Uyil links are present and no
  fabricated `mailto:` appears
- Given a build with `NAALMANI_CONTACT_EMAIL` set
- When `/contact/` is read
- Then that address appears as a `mailto:` link

### REQ-ADS-004

WHEN any HTML shell page is generated (root, day, month, directories,
search, offline, 404, and trust pages), the system SHALL include a
compact Sivakasi-styled `<footer class="site-footer">` after main
content with English-default links About (`/about/`), Privacy Policy
(`/privacy/`), Contact (`/contact/`), Uyil (`https://uyil.org`), and
GitHub (`https://github.com/abindran/NaalMani`), each with `data-i18n*`
keys and Tamil translations. Footer link tap targets SHALL be at least
40px tall, and layout SHALL keep zero horizontal page overflow on
compact viewports.

- Given any committed shell HTML under `web/`
- When the markup is read
- Then a `site-footer` with About, Privacy, Contact, Uyil, and GitHub
  links is present
- Given `site.css`
- When compact footer rules are read
- Then footer links use a min-height of at least 40px (token-backed)
  and the footer avoids horizontal overflow

### REQ-ADS-005

WHEN a daily page `/YYYY-MM-DD/` is generated from `data/2027/`, the
system SHALL render a visible (not collapsed) `<section
class="day-details">` below the sheet image and its controls. This
section is additive indexable HTML for humans, screen readers, and
crawlers; it does not replace or rebuild the tear-off sheet image
layout required by shipped `REQ-WEB-005`. The section SHALL present
that day's verified fields that are present in the JSON: Gregorian
date, Tamil weekday / month name, Tamil year / month / day, Hijri when
present, Thithi (from `strip.thithi`), Nakshatram when found by the
same `extract_nakshatra` helper used for day meta descriptions,
Yogam when a `… யோகம்` token appears in summary prose, Karanam when
present, Nalla Neram, Gowri Nalla Neram, Raahu Kaalam, Yemagandam,
Kuligai, Soolam when present, Parigaram when present,
Chandirashtamam when present, sunrise / lagna when present, festivals
/ vrathams / public holidays / Subha Muhurtham labels from `icons`
and `banner_notes` when present, and the day's `summary` prose. A
brief readable English-default lede sentence SHALL summarize the day
while preserving authentic Tamil observance names. Field labels SHALL
use English defaults with Tamil i18n; values SHALL remain the
authentic data strings. Null or absent fields SHALL be omitted. The
section SHALL significantly increase indexable body text beyond the
prior ~400-character chrome-only pages.

- Given `day_html` for `2027-01-15` (Thai Pongal)
- When `section.day-details` is read
- Then an English-default lede, a structured definition list including
  thithi and at least one timing or festival field, summary prose, and
  the festival label தைப்பொங்கல் are present, and stripped body text
  length is substantially above 399 characters
- Given a day JSON field that is null or absent (for example Soolam on
  late-2027 days)
- When day-details is rendered
- Then that field is omitted rather than fabricated

### REQ-ADS-006

WHEN `/monthly/` (landing and month pages), `/holidays/`,
`/muhurtham/`, and `/search/` body HTML is generated, the system SHALL
include a brief original English-default editorial intro paragraph
(with Tamil i18n) explaining what the view shows and how to use it.

- Given each of those pages' HTML
- When the body is read
- Then an intro paragraph with a `data-i18n` key is present near the
  page heading

### REQ-ADS-007

WHEN `build_web` runs, IF `NAALMANI_ADSENSE_PUB_ID` is set to a
non-empty publisher id matching `^pub-[0-9]+$` (for example
`pub-1234567890123456`), THEN the build SHALL write `web/ads.txt`
containing exactly one line
`google.com, <pub-id>, DIRECT, f08c47fec0942fa0` and MAY inject
optional AdSense verification `<meta>` and/or loader `<script>` tags
using that publisher id. IF the env var is unset, empty, or does not
match `^pub-[0-9]+$`, THEN the build SHALL NOT write `web/ads.txt` and
SHALL NOT inject AdSense script or meta tags. The committed default
site SHALL NEVER contain a fabricated publisher id such as
`pub-0000000000000000`, and the default committed tree SHALL NOT
include `web/ads.txt`. `web/_headers` SHALL include a rule so
`/ads.txt` is served as `text/plain; charset=utf-8` when the file is
present.

- Given a default build without `NAALMANI_ADSENSE_PUB_ID`
- When `web/` is inspected
- Then `web/ads.txt` is absent and no live AdSense `ca-pub-` script
  for NaalMani appears in committed site HTML
- Given `NAALMANI_ADSENSE_PUB_ID=pub-1234567890123456`
- When `build_web` runs
- Then `ads.txt` contains
  `google.com, pub-1234567890123456, DIRECT, f08c47fec0942fa0`
- Given `NAALMANI_ADSENSE_PUB_ID=not-a-pub-id`
- When `build_web` runs
- Then `ads.txt` is not written

### REQ-ADS-008

WHEN PWA and crawl assets are written for this feature, `CACHE_NAME`
SHALL be `naalmani-v1-016`, `PRECACHE_URLS` SHALL include `/about/`,
`/privacy/`, and `/contact/` (in addition to the existing light shell),
and `sitemap.xml` SHALL list `/about/`, `/privacy/`, and `/contact/`
as weekly priority `0.8` hub URLs. Every new chrome and trust-page
string SHALL have matching English and Tamil dictionary entries with
100% HTML key coverage. HTML/static rebuild with `render_images=False`
/ `--skip-images` SHALL leave existing `.webp` sheet bytes and
`/downloads/naalmani-2027-monthly.pdf` bytes unchanged. Design source
(`DESIGN.md`, `layouts/web-shell.md`, tokens as needed) SHALL document
the footer, day-details, trust pages, and cache bump.

- Given `CACHE_NAME` and `PRECACHE_URLS`
- When they are read
- Then the cache is `naalmani-v1-016` and trust paths are precached
- Given `sitemap.xml`
- When locs and priorities are listed
- Then `/about/`, `/privacy/`, and `/contact/` are present with
  changefreq `weekly` and priority `0.8`
- Given an HTML-only rebuild
- When WebP and PDF bytes are compared
- Then they match the pre-rebuild bytes

## Out of scope

- Live ad unit placement or invented ad layouts.
- Fabricating contact emails or publisher IDs.
- Regenerating sheet WebPs or the monthly PDF.
- Years other than 2027.
- Locales beyond English and Tamil.
- Rewriting sheet image pixels for English.
- Expanding nakshatra alias coverage beyond the existing
  `extract_nakshatra` helper already used for day meta descriptions.

## Open questions

None. Optional `NAALMANI_CONTACT_EMAIL` and `NAALMANI_ADSENSE_PUB_ID`
are build-time configuration hooks documented here for the owner.

`status` values and transitions: [workflow](../../_shared/workflow.md).
