---
status: Approved
---

# Spec: Mobile UX and visual polish

This file holds the proposed contract for mobile UX and visual polish
on the public static site. Follow [workflow](../../_shared/workflow.md).
Shipped behavior lands here only after Deliver.

## Source PRD

`SDD/prd/015-mobile-ux-polish/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-MOBILE-001

WHEN a Daily or Monthly sheet page is generated, the system shall make
the sheet `<img data-sheet-image>` activatable (tap/click and keyboard)
and expose an English-default zoom cue (for example "Tap sheet to zoom"
/ "Zoom") with matching `data-i18n*` keys. Activating the sheet SHALL
open a fullscreen lightbox with `role="dialog"`, `aria-modal="true"`,
an English-default accessible name, a close control whose hit target is
at least 44×44px, Escape-key dismiss, and backdrop-click dismiss.
WHILE the lightbox is open, keyboard focus SHALL stay inside the dialog
(Tab cycle). WHEN the dialog closes, focus SHALL return to the trigger
that opened it. Inside the lightbox the high-resolution sheet SHALL
render inside an `overflow: auto` scroller so the visitor can pan, and
zoom SHALL toggle among `1`, `1.75`, and `2.5` via labeled controls.
Tamil translations SHALL cover every new lightbox string. Without
JavaScript the sheet image remains visible (progressive enhancement).

- Given a Daily or Monthly page HTML
- When markup is read
- Then a sheet image with lightbox hooks and English zoom cue i18n
  keys is present
- Given the lightbox open with JavaScript
- When Escape or the close control or the backdrop is used
- Then the dialog closes and focus returns to a sensible trigger

### REQ-MOBILE-002

WHEN the site CSS is generated, at viewports `max-width: 40rem`
(640px) the site header SHALL lay out as at most two rows whose total
height is at most ~115px:

1. Brand (`NaalMani` English default / `நாள்மணி` Tamil via i18n) on the
   left; `EN | தமிழ்` and the optional Install App control on the right
2. A single-line horizontal-scroll pill nav
   (`overflow-x: auto; white-space: nowrap; scrollbar-width: none`)
   for Daily, Monthly, Holidays, Muhurtham, Search with tap targets at
   least 40px tall and no horizontal page overflow

WHILE the viewport is `max-width: 40rem`, the secondary Daily/Monthly
`.view-toggle` on day and monthly pages SHALL be hidden, because those
destinations already appear in the compact top nav.

- Given `site.css`
- When compact-header rules are read
- Then a `40rem` (or token-equivalent) max-width block defines the
  two-row header and hides `.view-toggle`
- Given day/month HTML
- When the brand link is read
- Then it targets `/` with an English-default label and i18n key

### REQ-MOBILE-003

WHEN `/holidays/` or `/muhurtham/` body HTML is generated, the search
input and category filters SHALL appear before the calendar-feeds
block. The feeds block SHALL be wrapped in
`<details class="feeds-drawer">` with an English-default summary such
as "Subscribe to Calendar (.ics)" and a Tamil `data-i18n` translation.
The drawer SHALL start collapsed on compact/mobile viewports
(`max-width: 40rem`) so Search, filters, and the first entries remain
above the fold.

- Given `holidays_body_html` / `muhurtham_body_html` output
- When element order is inspected
- Then `data-dir-search` appears before `feeds-drawer` / `feeds-cta`
- Given the feeds markup
- When it is read
- Then a `<details class="feeds-drawer">` summary with i18n is present
  and the details element is not marked `open` in committed HTML
  (starts collapsed; desktop may open via progressive enhancement)

### REQ-MOBILE-004

WHEN search inputs are generated for `/search/`, `/holidays/`, and
`/muhurtham/`, English and Tamil placeholders SHALL be short enough not
to truncate at 390px width. English defaults SHALL be at most the
concise forms:

- `/search/`: `Search festivals, dates, muhurtham…`
- `/holidays/`: `Search holidays or festivals…`
- `/muhurtham/`: `Search month or date…`

with matching concise Tamil strings in `site.js`.

- Given the three placeholders in HTML and the en/ta dictionaries
- When they are read
- Then each matches the concise contract and both locales define the
  keys

### REQ-MOBILE-005

WHEN the root `/` redirect script runs, IF the current URL query
contains `lang=en` or `lang=ta`, THEN the redirect target SHALL preserve
that `lang` parameter (for example
`/2027-01-01/?fallback=1&lang=ta` or `/2027-01-01/?lang=ta`). Visit-
scoped `?lang=` behavior from `REQ-I18N-003` remains unchanged (query
wins for the visit; toggle persistence rules stay as shipped).

- Given `root_html()` redirect script
- When `?lang=ta` is present on `/`
- Then the constructed redirect URL includes `lang=ta`

### REQ-MOBILE-006

WHEN `site.css` styles `input[type="search"]` / `.dir-search-input` /
`.search-input`, the system shall set `font-size` to `1rem` (16px)
via a design token so iOS Safari does not auto-zoom on focus.

- Given `site.css` and design tokens
- When the search-input rule is read
- Then font-size resolves to `1rem` / 16px through a token custom
  property

### REQ-MOBILE-007

WHEN any shell HTML page is generated, the document head SHALL include
`<link rel="icon" href="/assets/icons/icon-192.png" type="image/png">`
so browsers stop requesting a missing `/favicon.ico` as the only icon.

- Given `shell_head` output for day, month, directory, search, root,
  offline, and 404 pages
- When the head is read
- Then the favicon link is present

### REQ-MOBILE-008

WHEN any shell HTML page is generated, the body SHALL begin with a
visually-hidden-until-focused skip link
`<a class="skip-link" href="#main-content">` whose English default is
"Skip to main content" with full Tamil i18n. The primary content
wrapper on each page SHALL expose `id="main-content"`. Directory
`.dir-entry` date/title rows SHALL provide a comfortable tap target of
at least 40px height (padding and/or min-height).

- Given any generated shell page
- When body markup is read
- Then a `.skip-link` targeting `#main-content` exists and main
  content carries that id
- Given `site.css`
- When `.dir-entry` rules are read
- Then min-height or padding yields ≥40px tap area

### REQ-MOBILE-009

WHEN `/search/` renders results, the system shall show a live English-
default result count (for example `264 results` / `3 results`) with
Tamil i18n and an `aria-live` status region so assistive tech hears
updates. WHILE `document.documentElement.lang` is `ta`, result date
labels SHALL use Tamil Gregorian month names (for example
`15 ஜனவரி 2027`). WHEN the search index is built, details and keywords
SHALL NOT retain raw placeholder dash runs of three or more (`-{3,}`);
empty evening/morning windows that are only dashes SHALL be omitted.
WHEN PWA assets are written, `CACHE_NAME` SHALL be `naalmani-v1-015`.
An HTML-only rebuild SHALL NOT change WebP or PDF bytes. Design source
and unit tests SHALL stay in sync with this feature.

- Given `search-index-2027.json` after build
- When details/keywords are scanned
- Then no raw `----` (three or more dashes) placeholder tokens remain
- Given `CACHE_NAME`
- When it is read
- Then it equals `naalmani-v1-015`
- Given `/search/` with JavaScript and a query
- When results render
- Then a live count is shown (with `aria-live`) and Tamil UI uses
  Tamil month names in date labels

## Out of scope

- Regenerating calendar sheet WebPs or the monthly PDF.
- Years other than 2027.
- Locales other than English and Tamil.
- Desktop information-architecture redesign beyond shared chrome.

## Open questions

None.

`status` values and transitions: [workflow](../../_shared/workflow.md).
