---
status: Approved
supersedes: []
---

# PRD: AdSense readiness, trust pages, and indexable day text

## Problem

Google AdSense content and policy review for `https://naalmani.uyil.org`
expects original multi-paragraph trust pages (About, Privacy, Contact),
clear advertising-cookie disclosures with opt-out links, site-wide
transparency chrome, and indexable HTML text on daily pages. Today
daily pages are image-first (~400 characters of HTML chrome) because
panchangam lives inside `.webp` sheets — a known AdSense rejection
pattern for insufficient text / low-value content. There is no
footer, no privacy policy, no `ads.txt` scaffolding, and no honest
local-storage / PWA disclosure.

## Users

Visitors reading 2027 Sivakasi-style Tamil daily and monthly sheets;
screen-reader users who need panchangam outside the image; search and
AdSense crawlers indexing body text; the site owner preparing a future
AdSense application without committing a fake publisher ID.

## Goals

- Ship original English-default `/about/`, `/privacy/`, and `/contact/`
  pages with full Tamil i18n, linking verified GitHub and Uyil URLs
  only (optional `NAALMANI_CONTACT_EMAIL` when configured).
- Add a compact Sivakasi-styled footer on every HTML shell page.
- Render rich, always-visible `<section class="day-details">` HTML
  under each daily sheet from verified `data/2027/` fields so pages
  are readable by humans, assistive tech, and crawlers.
- Add brief editorial intros on `/monthly/`, `/holidays/`,
  `/muhurtham/`, and `/search/`.
- Support optional `NAALMANI_ADSENSE_PUB_ID` so `ads.txt` and AdSense
  tags are written only when a real publisher ID is configured — never
  a fake `pub-0000…` in committed `web/`.
- Bump the PWA cache to `naalmani-v1-016`, list trust pages in
  `sitemap.xml` and the SW precache, and serve `/ads.txt` as plain
  text when generated.
- Keep HTML/static rebuild only (`--skip-images`); WebP and PDF bytes
  unchanged. Hold design.md lint 0/0, ruff, and unit tests.

## Non-goals

- Regenerating `.webp` sheets or `naalmani-2027-monthly.pdf`.
- Years other than 2027.
- A third locale beyond English and Tamil.
- Inventing a public contact email or a live AdSense publisher ID.
- Placing live ads or inventing ad placements in the layout.
- Rewriting calendar sheet rasters into English.

## Changes

- `REQ-ADS-001` added. `/about/` explains NaalMani, Sivakasi-style
  tear-off calendars, 2027 sheets and `.ics` feeds, `data/2027/`
  structure, AGPL-3.0-only, and links to Uyil and GitHub.
- `REQ-ADS-002` added. `/privacy/` is an AdSense-ready Privacy Policy
  with Google advertising cookie disclosure, required opt-out URLs,
  localStorage / service-worker honesty, December 2026 effective date,
  and a link to `/contact/`.
- `REQ-ADS-003` added. `/contact/` points to GitHub Issues for
  corrections, bugs, and sponsorship/ad inquiries, plus repository and
  Uyil links, and optional `NAALMANI_CONTACT_EMAIL` when set.
- `REQ-ADS-004` added. Compact site footer on all HTML pages with
  About, Privacy Policy, Contact, Uyil, and GitHub links.
- `REQ-ADS-005` added. Visible `<section class="day-details">` on every
  `/YYYY-MM-DD/` page from verified day JSON (dates, panchangam
  timings present in data, festivals/icons, summary prose).
- `REQ-ADS-006` added. Brief editorial intro paragraphs on monthly
  landing/month pages, holidays, muhurtham, and search.
- `REQ-ADS-007` added. Optional `NAALMANI_ADSENSE_PUB_ID` scaffolding
  for `ads.txt` and AdSense head tags; never commit a fake publisher
  ID; `_headers` serves `/ads.txt` as `text/plain; charset=utf-8`.
- `REQ-ADS-008` added. Sitemap includes trust pages; SW cache
  `naalmani-v1-016` with trust-page precache; English-default chrome
  with complete EN|தமிழ் i18n; HTML rebuild leaves WebP/PDF unchanged;
  tests lock the contract.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
