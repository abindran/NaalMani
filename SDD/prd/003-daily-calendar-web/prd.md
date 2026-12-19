---
status: Delivered
supersedes: []
---

# PRD: Daily calendar web

## Problem

The repository holds a complete 2027 Tamil daily sheet dataset and
a print sheet renderer, but visitors have no public way to browse
a day on the web. A lightweight static site is needed so any civil
day in 2027 can be opened, shared, and read on a phone or desktop,
and so the site can deploy on Cloudflare Workers Static Assets with
no build step at deploy time.

## Users

People who want to read one Tamil daily calendar day in a browser,
and operators who regenerate, commit, and deploy the static site.

## Goals

- Pre-render one static HTML page for every civil day of 2027 from
  `data/2027/YYYY-MM-DD.json`, sharing one stylesheet and a tiny
  script, and pre-render the print sheet image for that day with
  `naalmani/render.py` into committed `web/images/`.
- Commit the generated static site directory in the repository so
  Cloudflare Workers Static Assets deploys it directly.
- Root `index.html` sends visitors to their local civil date when
  it is in 2027, otherwise the nearest available 2027 day, with a
  subtle fallback cue only for that out-of-range clamp.
- Previous and Next are real links between day pages (usable
  without JavaScript), with Left/Right keys, swipe, and a compact
  2027 date picker as enhancements.
- Keep the warm-paper Tamil aesthetic from the design source by
  showing the exact print sheet image, not a second HTML layout.
- Document regenerate and deploy commands; site is served at
  `https://naalmani.uyil.org`.

## Non-goals

- Scraping or regenerating the 2027 dataset JSON.
- Changing the print sheet PNG renderer layout contract.
- Recreating the tear-off sheet bands in day-page HTML/CSS.
- Runtime fetching of day JSON in the browser.
- Server-side rendering, accounts, or a heavy frontend framework.
- Years other than 2027.
- Computing panchangam or planetary positions.
- A Cloudflare build step that regenerates pages on deploy.

## Changes

- `REQ-WEB-001` added. A Python web generator pre-renders one
  static HTML page per civil day of 2027 at
  `web/YYYY-MM-DD/index.html` (public URL `/YYYY-MM-DD/`), plus
  shared stylesheet and script under `web/assets/`, root
  `web/index.html`, and one sheet image per day under
  `web/images/YYYY-MM-DD.webp`. The full `web/` directory is
  committed. Output is deterministic for the same inputs.
- `REQ-WEB-002` added. With JavaScript, root `index.html` redirects
  to `/YYYY-MM-DD/` for the visitor's local civil date when that
  day is in 2027. When the local date is before 2027, it opens
  `/2027-01-01/`; when after 2027, `/2027-12-31/`. Only those
  clamped redirects mark the day page with a subtle fallback cue.
  Browsing another 2027 day via Prev/Next, the date picker, or a
  shared link does not show that cue. Without JavaScript, root
  still offers a usable entry to a 2027 day page (no blank page).
- `REQ-WEB-003` added. Previous and Next day controls are
  prominent, touch-friendly real `<a href>` links between
  pre-generated day pages (work without JavaScript). At the 2027
  year boundaries the missing neighbor is not a link. Left/Right
  arrow keys and horizontal swipe move one day when focus is not
  in a form field.
- `REQ-WEB-004` added. A compact date picker accepts only
  `2027-01-01` through `2027-12-31` and navigates to that day's
  pre-generated page. Each `/YYYY-MM-DD/` URL is the shareable
  link.
- `REQ-WEB-005` added. Each day page is `lang="ta"` and displays
  that day's pre-rendered sheet image from `web/images/` (built by
  the print renderer from `data/2027/YYYY-MM-DD.json`) with
  explicit width and height, crisp responsive sizing, and
  descriptive Tamil/English `alt` text. The page does not rebuild
  the sheet bands in HTML.
- `REQ-WEB-006` added. Visual design reuses the warm-paper palette
  and Noto Sans Tamil / Noto Sans Display (Google Fonts in the
  browser, with system fallbacks) for the web shell chrome. A
  web-shell layout design spec and any web/breakpoint tokens are
  added under `SDD/design/` without changing print sheet token
  values used by the PNG renderer. The sheet image stays readable
  on mobile and desktop without horizontal overflow.
- `REQ-WEB-007` added. `wrangler.jsonc` names the Worker
  `naalmani`, points `assets.directory` at committed `web/`, sets a
  current `compatibility_date`, and routes
  `{ "pattern": "naalmani.uyil.org", "custom_domain": true }`.
  Unknown paths use a committed `web/404.html`. README and
  canonical or meta links use `https://naalmani.uyil.org`. Deploy
  needs no Cloudflare build step.
- `REQ-WEB-008` added. Unit tests under `tests/` prove the
  generator rewrites `web/` cleanly, that committed `web/` has all
  365 day pages, 365 sheet images, and shared assets, that day
  pages reference the matching image paths, and cover Python
  helpers (including date clamp and navigation href logic).
  Generated HTML and script content are asserted for root redirect
  wiring, Prev/Next anchors, keyboard and swipe handlers, and date
  picker bounds so every REQ-WEB behavior is tagged without
  requiring Playwright for v1.
- `REQ-WEB-009` added. `SDD/project/tech-stack.md` records the
  static web shell, `naalmani build-web`, committed `web/`
  (including sheet images), and Cloudflare Workers Static Assets
  deploy at `https://naalmani.uyil.org`.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
