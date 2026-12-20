---
status: Ready
supersedes: []
---

# PRD: Web site polish and directories

## Problem

The public site at `https://naalmani.uyil.org` ships 365 daily sheets
and 12 monthly sheets, but bare `/monthly/` 404s, daily pages lack a
parity Download / Print / Share action bar, and visitors have no
deterministic directory of 2027 government holidays, festivals, Subha
Muhurtham days, or key viratham dates. Without those surfaces,
operators would hardcode date lists or leave discoverability to
manual browsing of day pages.

## Users

Visitors who browse, download, print, or share Tamil daily and
monthly sheets on phone or desktop; people looking up 2027 holidays,
festivals, Subha Muhurtham, and viratham dates; operators who
regenerate the static `web/` shell after dataset updates.

## Goals

- Stop `/monthly/` from 404ing with a clean current-month redirect
  for 2027 (and a January 2027 default outside 2027), plus a no-JS
  fallback listing all twelve months.
- Put a sleek Sivakasi-themed Download / Print / Share action bar on
  every daily (`/YYYY-MM-DD/`) and monthly (`/monthly/YYYY-MM/`)
  page, with crisp `@media print` that prints only the sheet
  (portrait daily, landscape monthly).
- Generate static `/holidays/` and `/muhurtham/` directory pages
  100% from `data/2027/*.json` (no hardcoded dates), with month
  grouping, day and month sheet links, and filter tabs / pills.
- Wire header nav `தினசரி | மாதாந்திரம் | விடுமுறைகள் | முகூர்த்தம்`
  to match the cream / navy / vermilion / temple green / marigold
  design source on desktop and mobile.
- Lock design.md lint 0/0, `ruff`, unit/integration tests, and
  desktop + mobile visual inspection before the pull request.

## Non-goals

- Years other than 2027.
- An interactive calendar app, scheduler, reminders, or accounts.
- Computing festivals or muhurtham from an ephemeris; inventing
  dates absent from day JSON / icons.
- Redesigning the daily or monthly print sheet rasters.
- Hardcoding holiday, festival, muhurtham, or viratham date tables.
- Server-side rendering or a Cloudflare build step that regenerates
  pages on deploy.

## Changes

- `REQ-POLISH-001` added. `web/monthly/index.html` redirects bare
  `/monthly/` to the visitor's local `2027-MM` month page when the
  local date is in 2027; outside 2027 it defaults to
  `/monthly/2027-01/`; without JavaScript it still exposes links to
  all twelve month pages so `/monthly/` never 404s.
- `REQ-POLISH-002` added. Every daily and monthly sheet page shows a
  Sivakasi-themed action bar with Download (`பதிவிறக்கு`) as a real
  `<a download>` of the high-res WebP
  (`naalmani-2027-MM-DD.webp` / `naalmani-2027-MM.webp`), Print
  (`அச்சிடு`) via `window.print()` with `@media print` that hides
  chrome and prints only the sheet (A4 portrait daily, landscape
  monthly), and Share (`பகிர்`) via Web Share API with a Copy Link
  fallback and Tamil toast `இணைப்பு நகலெடுக்கப்பட்டது`.
- `REQ-POLISH-003` added. `web/holidays/index.html` lists all 2027
  Tamil Nadu government holidays (`அரசு விடுமுறை`, from
  `govt_holiday_emblem`) and major festivals (`பண்டிகைகள்`, from
  `tier_3_festival` icons) derived only from `data/2027/*.json`,
  grouped by month, with links to `/YYYY-MM-DD/` and
  `/monthly/YYYY-MM/`, plus filter tabs `அனைத்தும்` /
  `அரசு விடுமுறை` / `பண்டிகைகள்`.
- `REQ-POLISH-004` added. `web/muhurtham/index.html` lists all 2027
  Subha Muhurtham (`சுபமுகூர்த்த நாட்கள்`, from `suba_muhurtham`)
  and key viratham dates (`அமாவாசை`, `பௌர்ணமி`, `பிரதோஷம்`,
  `ஏகாதசி`, `சஷ்டி`, `சதுர்த்தி`, `கார்த்திகை`) derived only from
  day JSON icons, grouped by month, with day/month sheet links and
  interactive category filter pills.
- `REQ-POLISH-005` added. Site header navigation exposes
  `தினசரி | மாதாந்திரம் | விடுமுறைகள் | முகூர்த்தம்` on daily,
  monthly, directory, and related shell pages, styled from
  `SDD/design/` (cream `#FBF4E6`, navy `#1B2A6B`, vermilion
  `#C4352A`, temple green `#085C34`, marigold `#F6C85A`) without
  wrap chaos on mobile.
- `REQ-POLISH-006` added. Design source updates
  (`DESIGN.md`, web-shell layout, and web UI tokens in
  `sheet.json` when needed) specify the action bar and directory
  pages; `npx @google/design.md lint SDD/design/DESIGN.md` stays
  0 errors / 0 warnings. Unit/integration tests cover the monthly
  landing page, action-bar markup, deterministic holiday /
  muhurtham extraction and HTML, and link integrity across
  generated pages. Validation includes `ruff`, the full test suite,
  and desktop (`1280×800`) plus mobile (`390×844`) screenshot
  inspection of a daily page, a monthly page, `/holidays/`, and
  `/muhurtham/`.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
