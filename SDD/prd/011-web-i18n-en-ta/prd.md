---
status: Approved
supersedes: []
---

# PRD: English-default web UI with Tamil i18n

## Problem

The public site at `https://naalmani.uyil.org` ships every chrome
string in Tamil. Visitors who prefer English cannot read the
navigation, action bar, or directory filters without already knowing
Tamil, even though the calendar sheet images themselves are
authentically Sivakasi Tamil and should stay that way. There is no
live language toggle.

## Users

Visitors who browse, download, print, or share 2027 daily and monthly
sheets on phone or desktop and want English UI chrome by default,
with an option to switch the chrome to Tamil (`தமிழ்`); operators who
regenerate the static `web/` shell after dataset updates.

## Goals

- Render all shell UI chrome in English by default in committed HTML
  (no flash of Tamil, works with JavaScript disabled).
- Offer a compact Sivakasi-styled `EN | தமிழ்` header toggle that
  switches every chrome string, `aria-label`, and
  `document.documentElement.lang` live without a reload.
- Persist the choice in `localStorage` (`naalmani.lang`) and honor
  optional `?lang=en` / `?lang=ta` query overrides.
- Keep calendar sheet WebPs and the 2027 monthly PDF 100% authentic
  Tamil; preserve Tamil festival and observance names in directory
  data rows.
- Lock design.md lint 0/0, `ruff`, and unit tests before the pull
  request.

## Non-goals

- Translating calendar sheet WebP rasters or inventing English sheet
  art.
- Years other than 2027.
- Server-side localization, Accept-Language negotiation, or a
  Cloudflare build step that regenerates pages on deploy.
- Translating SEO/OG bilingual titles beyond the existing bilingual
  pattern, or changing sheet image alt Tamil authenticity.
- A third locale beyond English and Tamil.

## Changes

- `REQ-I18N-001` added. Default committed HTML for every shell page
  (`/`, `/YYYY-MM-DD/`, `/monthly/`, `/monthly/YYYY-MM/`,
  `/holidays/`, `/muhurtham/`, `404.html`) renders English UI chrome
  (header nav, view toggle, action bar, nav controls, directory
  headings/filters, fallback cue, share toast, landing and 404 copy)
  with `html lang="en"`, so the English default works with JavaScript
  disabled and without a Tamil flash.
- `REQ-I18N-002` added. Every shell page header exposes a compact
  Sivakasi-styled segmented language control `EN | தமிழ்` with
  `aria-pressed` / `aria-label`, crisp on mobile, that selects English
  or Tamil chrome.
- `REQ-I18N-003` added. `web/assets/site.js` ships deterministic `en`
  and `ta` dictionaries and applies `data-i18n` / `data-i18n-aria` /
  `data-i18n-title` keys; persists `naalmani.lang` as `"en"` or
  `"ta"` (default `"en"`); honors `?lang=en` / `?lang=ta`; updates
  `document.documentElement.lang` and all chrome strings instantly
  without reload.
- `REQ-I18N-004` added. `/holidays/` and `/muhurtham/` page headings,
  filter tabs and pills, and month headings default to English and
  switch to Tamil; authentic Tamil festival and observance names in
  data rows stay Tamil in both locales.
- `REQ-I18N-005` added. No `.webp` under `web/images/` or
  `web/monthly/`, and no `naalmani-2027-monthly.pdf`, is modified by
  this feature; sheets remain authentic Sivakasi Tamil.
- `REQ-I18N-006` added. Design source (`DESIGN.md`, web-shell layout)
  documents English-default chrome and the language toggle;
  `npx @google/design.md lint SDD/design/DESIGN.md` stays 0/0; unit
  tests cover English default markup, toggle presence, and full
  dictionary key coverage for every `data-i18n` / `data-i18n-aria`
  key used in HTML.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
