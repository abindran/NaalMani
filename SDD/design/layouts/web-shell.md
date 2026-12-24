---
status: Ready
---

# Design spec: Web shell

This file holds the design contract for the public calendar site.
Daily view behavior from `003` and Monthly view from `005` stay;
polish surfaces from `006` (site header, sheet action bar,
`/monthly/` landing, `/holidays/`, `/muhurtham/`) land here;
English-default chrome and the `EN | தமிழ்` toggle from `011`
land here; installable PWA manifest, icons, Install App control,
service worker offline behavior, and `/offline/` from `013` land
here; festival / holiday / muhurtham search and `/search/` from
`014` land here; mobile UX polish (compact header, sheet lightbox,
feeds drawer, skip link, favicon, search polish) from `015` lands
here; AdSense readiness (trust pages, site footer, day-details,
editorial intros, optional ads.txt) from `016` lands here. Follow
[design source](../README.md) and [DESIGN.md](../DESIGN.md).

## Tokens used

Color, type, spacing, radius, breakpoint, and z-index come from
`SDD/design/tokens/sheet.json`. Web-specific sizes use the `web*`
keys for navigation chrome, the cream navy sheet frame, the site
header, brand, skip link, lightbox, the language toggle, the sheet
action bar, directory filters, search inputs (`webSearchInput` =
`1rem`), and the share toast. Print sheet sizes stay for the PNG
renderer that builds each day's sheet image. The outer canvas uses
`--color-page` (`#FFFFFF`). The framed sheet uses `--color-paper`
fill, `--color-primary` border, `--space-webFrameLine`,
`--space-webFramePad` / `--space-webFramePadLg`, and
`--radius-webFrame`. Compact mobile chrome uses
`--breakpoint-compact` (`40rem`); desktop chrome uses
`--breakpoint-desktop` (`48rem`). Lightbox stacking uses
`--z-lightbox`; the skip link uses `--z-skip`.

## Structure

Root `/` redirects to a day and preserves `?lang=en|ta` when present.
Each day page is `/YYYY-MM-DD/`. Dedicated monthly pages live at
`/monthly/YYYY-MM/`. Bare `/monthly/` is a landing page that redirects
to the visitor's local 2027 month (or `/monthly/2027-01/` outside
2027) with noscript links to all twelve months. Directory pages
`/holidays/` and `/muhurtham/` list observances derived from day JSON.

Every shell page defaults to **English UI chrome** with
`html lang="en"` in committed HTML (works without JavaScript). The
body opens with a skip link to `#main-content`. The head includes a
PNG favicon at `/assets/icons/icon-192.png`. A compact site header
carries the brand wordmark plus Daily | Monthly | Holidays |
Muhurtham | Search (Tamil: தினசரி | மாதாந்திரம் | விடுமுறைகள் |
முகூர்த்தம் | தேடல்). At compact widths the header is two rows:
brand + language/install tools, then a horizontal-scroll pill nav.
Href rules and path-based active states follow `REQ-POLISH-005` plus
`/search/` from `REQ-SEARCH-003`. A segmented **EN | தமிழ்** language
control (`REQ-I18N-002` / `003`) sits in the header tools — switches
chrome via `data-i18n*` keys (including `data-i18n-placeholder` for
search fields), persists `naalmani.lang` on toggle click, and honors
visit-scoped `?lang=` without rewriting storage. The header is
additive to the existing Daily / Monthly **view toggle** on day and
monthly pages (in-page monthly view + `#monthly/YYYY-MM` and
`?view=monthly&month=2027-MM` deep links from `005`); that view
toggle is hidden at compact/mobile widths.

Below the header: view toggle (day/month pages, desktop), local nav
(prev / picker / next), optional fallback cue, sheet action bar
(Download / Print / Share, plus **Download 2027 PDF (12 Months)**
on monthly pages), then the framed sheet image with a tap-to-zoom
lightbox (1× / 1.75× / 2.5× and overflow pan). Max content width
uses `--space-webMax`. Frame padding is even on desktop and
slightly tighter on mobile with no horizontal overflow. On daily
pages, a visible `<section class="day-details">` follows the sheet
with English-default labels, authentic Tamil values from day JSON,
a short lede, and present panchangam / observance fields — additive
indexable text, not a rebuilt sheet cell layout. The `/monthly/`
landing, month pages, `/holidays/`, `/muhurtham/`, and `/search/`
carry brief editorial intro paragraphs. Trust pages `/about/`,
`/privacy/`, and `/contact/` sit in the same shell. Every HTML shell
ends with a compact `<footer class="site-footer">` linking About,
Privacy Policy, Contact, Uyil, and GitHub (≥40px tap targets). The
`/monthly/` landing fallback and `/holidays/` / `/muhurtham/`
directory pages expose the same PDF download CTA
(`href="/downloads/naalmani-2027-monthly.pdf"`,
`download="naalmani-2027-monthly.pdf"`) as a banner CTA so visitors
can fetch the twelve-page A4 landscape bundle without opening each
month. Directory search and filters precede a
`<details class="feeds-drawer">` Subscribe summary that starts
collapsed on compact/mobile; `/holidays/` exposes All plus
government-holidays and festivals `.ics` feeds; `/muhurtham/`
exposes All plus Subha Muhurtham; the homepage feeds section also
lists all four under `/feeds/` for noscript and crawlers
(`webcal://` subscribe plus HTTPS download).

In Daily view, local nav is previous / date picker / next for civil
days. The image is `/images/YYYY-MM-DD.webp`. Day bands live inside
that image; day-details HTML complements it for accessibility and
crawlers without replacing the sheet.

In Monthly view, local nav is previous month / month picker / next
month for `2027-01`…`2027-12`. The image is `/monthly/2027-MM.webp`.

Directory pages group entries by Gregorian month with filter tabs
(holidays) or category pills (muhurtham). Each directory exposes an
English-default search field (short placeholders; `1rem` font size)
that filters rows by Tamil titles and English/transliteration
keywords in `data-search`, AND-combined with the active category
filter; empty month blocks hide when no rows remain. Filter and
search chrome default to English and switch to Tamil with the
language toggle; data-row festival and observance names stay Tamil.
Entry rows keep ≥40px tap height. Filters and search are progressive
enhancement; without JavaScript every entry stays visible. Dedicated
`/search/` loads `/assets/search-index-2027.json`, shows a live
result count, and lists clickable result rows to `/YYYY-MM-DD/`
across holidays, festivals, and muhurtham (Tamil month names in date
labels when UI language is Tamil).

Calendar sheet WebPs and the monthly PDF stay authentic Sivakasi
Tamil and are never rewritten by the language toggle.

Every shell HTML page head includes absolute canonical URL, meta
description, Open Graph, and Twitter Card tags, plus PWA tags:
favicon, `manifest.webmanifest`, apple-touch-icon, vermilion
`theme-color`, and apple-mobile-web-app capable/title. Daily pages
use `/images/YYYY-MM-DD.webp` at the locked daily sheet size. Monthly
pages use `/monthly/YYYY-MM.webp` at the locked monthly size. Root
`/` uses `/images/2027-01-01.webp`. `/monthly/`, `/holidays/`,
`/muhurtham/`, and `/search/` use `/monthly/2027-01.webp`. Root `/`
also includes JSON-LD `WebSite`. The build writes deterministic
`sitemap.xml` (every canonical HTML URL, including `/search/`,
`/about/`, `/privacy/`, and `/contact/` at weekly priority 0.8) and
`robots.txt` (`Allow: /` plus the sitemap URL) at the site root,
plus `manifest.webmanifest`, `sw.js` (`naalmani-v1-016`), PWA icons
under `/assets/icons/`, `/offline/`, and
`/assets/search-index-2027.json`. Optional `web/ads.txt` is written
only when `NAALMANI_ADSENSE_PUB_ID` matches `^pub-[0-9]+$`;
`_headers` serves `/ads.txt` as `text/plain; charset=utf-8`.

The header may show an **Install App** control only after
`beforeinstallprompt`. The service worker precaches a light shell
(`/`, `/monthly/`, `/holidays/`, `/muhurtham/`, `/search/`,
`/about/`, `/privacy/`, `/contact/`, `/offline/`, CSS, JS, search
index, manifest, icon-192), uses network-first HTML with `/offline/`
fallback, and cache-first / SWR for visited static assets including
`.json`. It does not precache all daily WebPs or the monthly PDF on
install.

## States

- Previous on `2027-01-01` and Next on `2027-12-31` are inert in
  Daily view.
- Previous on `2027-01` and Next on `2027-12` are inert in Monthly
  view.
- Fallback cue shows only when `?fallback=1` is present on a day
  page.
- Header active link uses temple green for the current section.
- Language toggle pressed segment uses temple green; inactive
  segment stays navy on cream.
- Share toast shows briefly after clipboard copy fallback.
- Install App control stays hidden until `beforeinstallprompt`.
- Offline fallback page is used when a navigation misses network
  and cache.
- Sheet lightbox opens from the framed image or zoom cue; closes on
  Escape, backdrop, or the ≥44×44 close control.
- Feeds drawer starts collapsed at compact widths; may open on
  desktop.
- Print media hides chrome (including the language toggle, install
  control, skip link, lightbox, site footer, and day-details) and
  prints only the sheet (portrait daily, landscape monthly).
- A missing day or monthly image path is a build failure; the site
  does not invent a substitute.

## Out of scope

Print PNG capture internals beyond calling the renderer. A second
theme. Motion beyond page navigation, swipe, the share toast, and
lightbox zoom scale. An interactive month scheduler. Locales beyond
English and Tamil. Rewriting sheet WebPs for English.

## Open questions

None.
