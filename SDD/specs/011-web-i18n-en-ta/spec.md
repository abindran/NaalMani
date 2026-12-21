---
status: Approved
---

# Spec: English-default web UI with Tamil i18n

This file holds the proposed contract for English-default UI chrome
and a live Tamil language toggle. Follow
[workflow](../../_shared/workflow.md). Shipped behavior lands here
only after Deliver.

## Source PRD

`SDD/prd/011-web-i18n-en-ta/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-I18N-001

WHEN the web site is generated, the system shall write every shell
HTML page with **English** UI chrome as the default rendered text,
and with `html lang="en"`. The English default SHALL include at
least:

| Surface | English default | Tamil (`தமிழ்`) |
| --- | --- | --- |
| Site header nav | Daily \| Monthly \| Holidays \| Muhurtham | தினசரி \| மாதாந்திரம் \| விடுமுறைகள் \| முகூர்த்தம் |
| View toggle | Daily / Monthly | தினசரி / மாதாந்திரம் |
| Action bar | Download / Print / Share | பதிவிறக்கு / அச்சிடு / பகிர் |
| PDF CTA | Download 2027 PDF (12 Months) | 2027 PDF பதிவிறக்கு (12 மாதங்கள்) |
| Share toast | Link copied | இணைப்பு நகலெடுக்கப்பட்டது |

Navigation prev/next visible labels MAY be short (`Prev` / `Next`)
while accessible names SHALL be `Previous day` / `Next day` or
`Previous month` / `Next month` as appropriate. Date and month
picker labels, the out-of-2027 fallback cue, `/monthly/` landing
copy, and `404.html` copy SHALL also default to English. WITHOUT
JavaScript, the visitor SHALL still see English chrome (no
client-only English rewrite required for the default).

- Given committed `web/2027-01-01/index.html` after HTML rebuild
- When the markup is read without executing JavaScript
- Then visible action-bar text includes `Download`, `Print`, and
  `Share`, header nav includes `Daily`, and `html` has `lang="en"`
- Given `web/monthly/2027-01/index.html`
- When the markup is read without JavaScript
- Then the PDF control text is `Download 2027 PDF (12 Months)`
- Given `web/404.html`
- When the markup is read without JavaScript
- Then page copy is English and `html` has `lang="en"`

### REQ-I18N-002

WHEN a shell page is shown, the system shall render a compact
Sivakasi-styled segmented language control in the header bar with
segments `EN` and `தமிழ்`. The active segment SHALL expose
`aria-pressed="true"` and the inactive `aria-pressed="false"`. The
control SHALL carry an accessible name (for example `Language` /
`மொழி`). Layout SHALL stay crisp on mobile (no awkward wrap or
overflow that hides a segment). Colors and type SHALL come from
`SDD/design/` tokens (cream / navy / temple green / vermilion
accent language), not hard-coded hex in the stylesheet.

- Given any committed shell HTML page under `web/`
- When the markup is read
- Then it contains the `EN` and `தமிழ்` language-toggle segments
  with `aria-pressed` attributes
- Given `web/assets/site.css`
- When language-toggle rules are read
- Then they use custom properties emitted from design tokens

### REQ-I18N-003

WHEN `web/assets/site.js` loads, the system shall apply a
deterministic translation dictionary with locales `en` and `ta` to
every element marked `data-i18n`, `data-i18n-aria`, or
`data-i18n-title`. Language resolution order SHALL be:

1. Query `?lang=en` or `?lang=ta` when present and valid
2. Else `localStorage` key `naalmani.lang` when `"en"` or `"ta"`
3. Else `"en"`

Choosing a language via the header toggle SHALL write
`naalmani.lang`, set `document.documentElement.lang` to `"en"` or
`"ta"`, update every marked string and aria/title attribute, and
update language-toggle `aria-pressed` state, all without a full page
reload. A valid `?lang=` override SHALL apply for that page load and
MUST NOT rewrite `naalmani.lang` (visit-scoped override). Every
`data-i18n` / `data-i18n-aria` / `data-i18n-title` key used in any
generated HTML page SHALL exist in both `en` and `ta`
dictionaries.

- Given `web/assets/site.js`
- When the script is inspected
- Then it defines `en` and `ta` dictionaries and reads
  `naalmani.lang` plus optional `?lang=`
- Given a day page with JavaScript enabled and `localStorage`
  `naalmani.lang=ta`
- When the page loads without `?lang=`
- Then chrome strings switch to Tamil and
  `document.documentElement.lang` is `ta`
- Given `?lang=en` while `localStorage` holds `ta`
- When the page loads
- Then English chrome is shown for that visit and `naalmani.lang`
  remains `ta`
- Given every HTML file under `web/`
- When all `data-i18n`, `data-i18n-aria`, and `data-i18n-title`
  keys are collected
- Then each key exists in both `en` and `ta` dictionaries

### REQ-I18N-004

WHEN `/holidays/` or `/muhurtham/` is generated, page headings,
filter tabs/pills (`All`, `Government Holidays`, `Festivals`,
`Subha Muhurtham`, `Amavasai`, `Pournami`, `Ekadasi`, `Pradosham`,
and the other viratham categories from `REQ-POLISH-004`), and month
headings SHALL default to English and switch to Tamil via the same
i18n engine. Authentic Tamil festival and observance names in
directory **data rows** SHALL remain Tamil in both locales (not
replaced by English invented names).

- Given `web/holidays/index.html`
- When markup is read without JavaScript
- Then filter chrome includes English `All` / `Government Holidays`
  / `Festivals` and data-row labels still include Tamil observance
  names from day JSON
- Given `web/muhurtham/index.html`
- When markup is read without JavaScript
- Then category pills default to English and Subha Muhurtham /
  viratham entry labels stay Tamil

### REQ-I18N-005

WHEN this feature is built or the HTML shell is regenerated, the
system shall NOT modify any committed `.webp` under `web/images/`
or `web/monthly/`, and shall NOT modify
`web/downloads/naalmani-2027-monthly.pdf`. Calendar sheets remain
authentic Sivakasi Tamil art.

- Given a HTML-only rebuild (`--skip-images` / `render_images=False`)
- When git status is inspected for binary calendar assets
- Then no `.webp` and no `naalmani-2027-monthly.pdf` content changed

### REQ-I18N-006

WHEN this feature ships, `SDD/design/DESIGN.md` and
`SDD/design/layouts/web-shell.md` SHALL document English-default UI
chrome and the `EN | தமிழ்` header toggle.
`npx @google/design.md lint SDD/design/DESIGN.md` SHALL report 0
errors and 0 warnings. Unit tests SHALL cover English default
markup across daily, monthly, `/`, `/monthly/`, `/holidays/`,
`/muhurtham/`, and `404.html`; toggle markup presence; and full
dictionary key coverage. `python3 -m ruff check naalmani tests`
and `python3 -m unittest discover -s tests -v` SHALL pass.

- Given the design source after the feature lands
- When `npx @google/design.md lint SDD/design/DESIGN.md` runs
- Then it reports 0 errors and 0 warnings
- Given the test suite
- When unit tests tagged `[REQ-I18N-*]` run
- Then English defaults, toggle presence, and dictionary coverage
  assertions pass

## Out of scope

- Translating or regenerating calendar sheet WebP rasters.
- Locales other than English and Tamil.
- HTTP `Accept-Language` negotiation or server-side rendering.
- Changing day-JSON festival Tamil labels into English.
- Redesigning print-sheet geometry or the monthly PDF page art.

## Open questions

None.

`status` values and transitions: [workflow](../../_shared/workflow.md).
