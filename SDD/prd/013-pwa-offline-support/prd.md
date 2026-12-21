---
status: Approved
supersedes: []
---

# PRD: Installable PWA with offline support

## Problem

Visitors on phones cannot install `https://naalmani.uyil.org` as a
home-screen app, and returning to a previously opened day or monthly
sheet fails when the network drops. There is no Web App Manifest,
service worker, or offline fallback page.

## Users

Visitors who browse 2027 daily and monthly sheets on phone or desktop
and want an installable app shell with useful offline reading of
visited pages; operators who regenerate the static `web/` shell after
dataset updates.

## Goals

- Ship a deterministic Web App Manifest, Sivakasi-styled app icons,
  and Apple touch icon so supported browsers can install the site.
- Register a dependency-free service worker that precaches a light
  app shell, uses network-first HTML with `/offline/` fallback, and
  cache-first / stale-while-revalidate for static assets visited
  offline — without precaching all 365+ WebPs or the monthly PDF.
- Offer an unobtrusive English-default + Tamil i18n Install App
  control only when `beforeinstallprompt` fires.
- Wire `_headers` so `/sw.js` is `no-cache` and
  `/manifest.webmanifest` is `application/manifest+json`.
- Keep sheet WebPs and the monthly PDF bytes unchanged (HTML/static
  rebuild path only).
- Lock design.md lint 0/0, ruff, and unit tests before the pull
  request.

## Non-goals

- Precaching every daily/monthly WebP or the 10.4 MiB PDF on install.
- A push-notification or background-sync product.
- Years other than 2027.
- Regenerating `.webp` sheets or `naalmani-2027-monthly.pdf`.
- A third locale beyond English and Tamil.
- Intercepting or caching cross-origin requests (fonts CDNs, etc.).

## Changes

- `REQ-PWA-001` added. Deterministic `web/manifest.webmanifest` with
  name, short_name `NaalMani`, start_url `/`, scope `/`, display
  `standalone`, theme/background colors from design tokens, icons,
  and shortcuts for Today, Monthly, Holidays, Muhurtham; crisp icons
  under `web/assets/icons/` (192, 512, maskable 512, apple-touch 180).
- `REQ-PWA-002` added. Every shell HTML page built by `build_web`
  links the manifest, apple-touch-icon, theme-color, and
  apple-mobile-web-app capable/title meta tags.
- `REQ-PWA-003` added. Deterministic `web/sw.js` with versioned cache
  name, install precache of the light shell, activate cleanup,
  network-first HTML with `/offline/` fallback, cache-first /
  SWR static assets, no cross-origin interception, and no full
  WebP/PDF precache.
- `REQ-PWA-004` added. `web/offline/index.html` Sivakasi-styled
  English-default offline page with full Tamil i18n and links to
  core cached views; `site.js` registers `/sw.js` when supported.
- `REQ-PWA-005` added. Optional Install App button (English + Tamil
  i18n) shown only on `beforeinstallprompt`; `web/_headers` sets
  `/sw.js` Cache-Control no-cache and manifest Content-Type; deploy
  smoke checks include `/manifest.webmanifest` and `/sw.js`.
- `REQ-PWA-006` added. Design source documents PWA chrome; unit tests
  cover manifest, icons, SW, offline page, headers, HTML head links,
  and i18n key coverage; WebP/PDF bytes stay unchanged on HTML-only
  rebuild.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
