---
status: Approved
supersedes: []
---

# PRD: Festival search and public README

## Problem

Visitors who know a festival by English transliteration (`pongal`,
`deepavali`, `diwali`) or Tamil (`பொங்கல்`) must scroll month lists
on `/holidays/` and `/muhurtham/` with no text search. Contributors
landing on `https://github.com/abindran/NaalMani` see a scraper-first
README that under-sells the live 2027 site (sheets, PDF, i18n, ICS,
PWA).

## Users

Visitors who want to find a 2027 holiday, festival, or Subha
Muhurtham date by Tamil or English/transliterated query on phone or
desktop; open-source contributors who need an accurate public README
to understand, run, and contribute.

## Goals

- Ship a compact deterministic static search index for all 2027
  holidays, festivals/vrathams, and Subha Muhurtham dates with Tamil
  + English/transliteration keywords.
- Add instant search on `/holidays/` and `/muhurtham/` (alongside
  existing filters) and a lightweight `/search/` page linked from
  the header, English-default with full Tamil i18n.
- Keep the PWA service worker caching the search index (and `/search/`
  when present) so search works offline once cached.
- Polish `README.md` as a welcoming public showcase with live-site
  link, CI/license badges, sheet previews, feature overview, and
  verified quickstart.
- Keep sheet WebPs and the monthly PDF bytes unchanged (HTML/static
  rebuild path only).
- Lock design.md lint 0/0, ruff, and unit tests before the pull
  request.

## Non-goals

- Server-side search, fuzzy ranking libraries, or a search backend.
- Years other than 2027.
- Regenerating `.webp` sheets or `naalmani-2027-monthly.pdf`.
- Translating calendar sheet rasters into English.
- A third locale beyond English and Tamil.
- Replacing directory filters with search-only UX.

## Changes

- `REQ-SEARCH-001` added. Deterministic
  `web/assets/search-index-2027.json` built from the verified 2027
  day JSON: ISO date, English month/date, Tamil month/day,
  Tamil title, category (`holiday` / `festival` / `muhurtham`),
  optional muhurtham timing details, day link, and ASCII/English plus
  Tamil search keywords (including common transliterations).
- `REQ-SEARCH-002` added. Instant client-side search inputs on
  `/holidays/` (festivals & holidays) and `/muhurtham/` (month,
  Tamil month, date, timing) that work with existing category/month
  filters; English-default placeholders, empty states, and
  `aria-label`s with full Tamil i18n.
- `REQ-SEARCH-003` added. Lightweight `/search/` page (header nav
  link) that searches the full index and shows clickable result cards
  linking to `/YYYY-MM-DD/`; English-default with full Tamil i18n.
- `REQ-SEARCH-004` added. `web/sw.js` precache and/or runtime cache
  covers `search-index-2027.json` and `/search/`; `sitemap.xml`
  includes `/search/` when the page exists.
- `REQ-SEARCH-005` added. Polished public `README.md` with title,
  tagline, CI + AGPL badges, live site link, sheet image previews
  from committed `web/` paths, accurate feature overview (sheets,
  PDF, i18n, ICS, PWA, search, CI/CD), verified quickstart and layout.
- `REQ-SEARCH-006` added. Design source documents search chrome;
  unit tests cover index, UI/i18n, and README facts; WebP/PDF bytes
  stay unchanged on HTML-only rebuild; design.md lint 0/0.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
