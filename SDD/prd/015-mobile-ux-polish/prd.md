---
status: Approved
supersedes: []
---

# PRD: Mobile UX and visual polish

## Problem

A live mobile audit of `https://naalmani.uyil.org` found P1 and quick
P2 issues that make Sivakasi sheets hard to read, bury Search on
directory pages, waste ~26% of a phone viewport on a four-row header,
truncate search placeholders, drop `?lang=` on the root redirect, and
leave smaller accessibility and PWA polish gaps (favicon 404, iOS
input zoom, missing skip link, weak tap targets, dash placeholders in
search snippets).

## Users

Mobile visitors (≈320–414px) reading daily and monthly Tamil sheets,
searching holidays and muhurtham, and switching `EN | தமிழ்`; returning
PWA users who need a clean cache bump after chrome updates.

## Goals

- Ship an accessible fullscreen sheet lightbox with zoom and pan on
  Daily and Monthly pages.
- Compact the mobile header to two rows (≤ ~115px) with a horizontal
  scroll nav, and hide the redundant Daily/Monthly view toggle on
  mobile.
- Bring Search, filters, and first directory entries above the fold on
  `/holidays/` and `/muhurtham/` by reordering and/or collapsing ICS
  feeds into a `<details class="feeds-drawer">`.
- Shorten search placeholders so they do not clip at 390px; set search
  inputs to `1rem` / 16px; preserve `?lang=en|ta` across the root
  redirect; add favicon + skip link; polish `/search/` count and Tamil
  dates; strip dash placeholders from search details; bump SW cache to
  `naalmani-v1-015`.
- Keep sheet WebPs and the monthly PDF bytes unchanged (HTML/static
  rebuild only). English-default chrome with full Tamil i18n.
- Lock design.md lint 0/0, ruff, and unit tests before the pull
  request.

## Non-goals

- Regenerating `.webp` sheets or `naalmani-2027-monthly.pdf`.
- Years other than 2027.
- A third locale beyond English and Tamil.
- Rewriting calendar sheet rasters into English.
- A native mobile app or major desktop IA redesign.

## Changes

- `REQ-MOBILE-001` added. Tap-to-zoom fullscreen lightbox on Daily and
  Monthly sheet images with accessible dialog chrome, close controls,
  Escape/backdrop dismiss, and 1× / 1.75× / 2.5× zoom plus scroll/pan.
- `REQ-MOBILE-002` added. Compact ≤640px header (brand + lang/install;
  horizontal pill nav) totaling ≤ ~115px; hide secondary Daily/Monthly
  view toggle on mobile.
- `REQ-MOBILE-003` added. Directory search/filters before feeds; feeds
  in a collapsed-on-mobile `<details class="feeds-drawer">`.
- `REQ-MOBILE-004` added. Shorter EN/TA search placeholders on
  `/search/`, `/holidays/`, and `/muhurtham/` that fit at 390px.
- `REQ-MOBILE-005` added. Root `/` redirect preserves `?lang=en|ta`
  while keeping visit-scoped `REQ-I18N-003` behavior.
- `REQ-MOBILE-006` added. Search inputs use `font-size: 1rem` (16px) to
  avoid iOS Safari focus zoom.
- `REQ-MOBILE-007` added. Favicon link on every built HTML page.
- `REQ-MOBILE-008` added. Skip-to-main link on every page; larger
  directory date/title tap targets.
- `REQ-MOBILE-009` added. Live search result count; Tamil date labels
  on `/search/` when `lang=ta`; strip `-{3,}` placeholders from search
  index details; bump `CACHE_NAME` to `naalmani-v1-015`. Design source
  and tests cover the feature; WebP/PDF unchanged on HTML rebuild.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
