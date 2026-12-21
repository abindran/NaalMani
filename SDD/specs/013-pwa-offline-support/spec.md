---
status: Approved
---

# Spec: Installable PWA with offline support

This file holds the proposed contract for an installable Progressive
Web App and offline support on `https://naalmani.uyil.org`. Follow
[workflow](../../_shared/workflow.md). Shipped behavior lands here
only after Deliver.

## Source PRD

`SDD/prd/013-pwa-offline-support/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-PWA-001

WHEN the web site is generated, the system shall write a
deterministic `web/manifest.webmanifest` JSON file with at least:

| Field | Value |
| --- | --- |
| `name` | A product name including NaalMani |
| `short_name` | `NaalMani` |
| `start_url` | `/` |
| `scope` | `/` |
| `display` | `standalone` |
| `background_color` | Design paper token `#FBF4E6` |
| `theme_color` | Design vermilion token `#C4352A` |
| `icons` | Paths under `/assets/icons/` including 192 and 512 PNG, plus a maskable 512 |
| `shortcuts` | At least Today (`/`), Monthly (`/monthly/`), Holidays (`/holidays/`), Muhurtham (`/muhurtham/`) |

The system shall also write these PNG icons under
`web/assets/icons/`:

- `icon-192.png` — 192×192
- `icon-512.png` — 512×512
- `icon-maskable-512.png` — 512×512 with safe-zone padding for
  Android adaptive icons
- `apple-touch-icon.png` — 180×180

Icons SHALL use the Sivakasi brand palette from `SDD/design/`
(vermilion / cream / indigo / marigold accents) with a clean
geometric calendar motif.

- Given `web/manifest.webmanifest` after build
- When the file is parsed as JSON
- Then it has `short_name` `NaalMani`, `start_url` `/`, `scope` `/`,
  `display` `standalone`, matching theme/background colors, icons,
  and the four shortcuts
- Given `web/assets/icons/`
- When each required PNG is opened
- Then dimensions are exactly 192, 512, 512 (maskable), and 180

### REQ-PWA-002

WHEN `build_web` writes any shell HTML page, the system shall include
in the document head:

- `<link rel="manifest" href="/manifest.webmanifest">`
- `<link rel="apple-touch-icon" href="/assets/icons/apple-touch-icon.png">`
- `<meta name="theme-color" content="#C4352A">` (vermilion token)
- `<meta name="apple-mobile-web-app-capable" content="yes">`
- `<meta name="apple-mobile-web-app-title" content="NaalMani">`

Shell pages include at least `/`, day pages, `/monthly/`, monthly
pages, `/holidays/`, `/muhurtham/`, `/offline/`, and `404.html`.

- Given committed `web/2027-01-01/index.html` after HTML rebuild
- When the markup head is read
- Then it contains the manifest link, apple-touch-icon link,
  theme-color meta, and apple-mobile-web-app meta tags
- Given `web/offline/index.html`
- When the markup head is read
- Then the same PWA head tags are present

### REQ-PWA-003

WHEN the site is built, the system shall write a dependency-free
`web/sw.js` with an explicit versioned cache name (for example
`naalmani-v1-…`). On `install`, the worker SHALL precache only a
light app shell including at least:

`/`, `/monthly/`, `/holidays/`, `/muhurtham/`, `/offline/`,
`/assets/site.css`, `/assets/site.js`, `/manifest.webmanifest`,
`/assets/icons/icon-192.png`

The worker SHALL NOT precache all daily WebPs under `/images/` or
`web/downloads/naalmani-2027-monthly.pdf` on install. On `activate`,
old caches with other `naalmani-` prefixes SHALL be deleted. On
`fetch`:

- Same-origin HTML navigations: network-first, then cache, then
  `/offline/` if both miss
- Same-origin static assets (`.webp`, `.png`, `.css`, `.js`, `.ics`,
  fonts): cache-first or stale-while-revalidate
- Cross-origin requests: not intercepted (pass through)

- Given `web/sw.js`
- When the script is inspected
- Then it handles `install`, `activate`, and `fetch`, names a
  versioned cache, lists the light shell precache, references
  `/offline/`, deletes other `naalmani-` caches on activate, uses
  network-first for HTML navigations with `/offline/` fallback, uses
  cache-first or stale-while-revalidate for same-origin static
  assets, and does not list `/downloads/naalmani-2027-monthly.pdf`
  or a glob of all daily WebPs in the install precache

### REQ-PWA-004

WHEN the site is built, the system shall write
`web/offline/index.html` as a Sivakasi-styled offline fallback with
`html lang="en"`, English-default copy explaining the visitor is
offline, links to `/`, `/monthly/`, `/holidays/`, and `/muhurtham/`,
and full `data-i18n*` coverage with matching `en` and `ta` entries
in `web/assets/site.js`. `site.js` SHALL register `/sw.js` only when
`'serviceWorker' in navigator`, without throwing console errors when
unsupported.

- Given `web/offline/index.html`
- When markup is read without JavaScript
- Then English offline copy and the four core links are present with
  `html lang="en"`
- Given `web/assets/site.js`
- When the script is inspected
- Then it registers `/sw.js` behind a `'serviceWorker' in navigator`
  guard and every offline-page `data-i18n*` key exists in both
  dictionaries

### REQ-PWA-005

WHEN a shell page loads on a browser that fires
`beforeinstallprompt`, the system shall reveal an unobtrusive
English-default **Install App** control (Tamil via i18n) that
triggers the deferred install prompt. IF `beforeinstallprompt` does
not fire, THEN the system shall keep the Install App control hidden
so it does not clutter desktop or iOS. `web/_headers` shall set
`Cache-Control: no-cache` for `/sw.js` and
`Content-Type: application/manifest+json; charset=utf-8` for
`/manifest.webmanifest` while preserving existing `/feeds/*.ics`
`Content-Type: text/calendar; charset=utf-8` and
`Cache-Control: public, max-age=3600` rules.
`.github/workflows/deploy.yml` smoke checks shall include
`https://naalmani.uyil.org/manifest.webmanifest` and
`https://naalmani.uyil.org/sw.js`.

- Given `web/_headers`
- When the file is read
- Then `/sw.js` has `Cache-Control: no-cache`,
  `/manifest.webmanifest` has
  `Content-Type: application/manifest+json; charset=utf-8`, and
  `/feeds/*.ics` still has `text/calendar; charset=utf-8` with
  `Cache-Control: public, max-age=3600`
- Given `.github/workflows/deploy.yml`
- When smoke URLs are listed
- Then both `/manifest.webmanifest` and `/sw.js` are present
- Given `web/assets/site.js` and shell header markup
- When inspected
- Then an Install App control exists, stays hidden until
  `beforeinstallprompt`, and has `en`/`ta` dictionary keys

### REQ-PWA-006

WHEN this feature ships, `SDD/design/DESIGN.md` and
`SDD/design/layouts/web-shell.md` SHALL document the PWA manifest,
icons, install control, service worker offline behavior, and offline
page. `npx @google/design.md lint SDD/design/DESIGN.md` SHALL report
0 errors and 0 warnings. Unit tests tagged `[REQ-PWA-*]` SHALL cover
manifest validity, icon dimensions, SW behavior contracts, offline
i18n, HTML head tags, headers, and deploy smoke URLs. An HTML-only
rebuild (`--skip-images` / `render_images=False`) SHALL NOT modify
any `.webp` under `web/images/` or `web/monthly/`, nor
`web/downloads/naalmani-2027-monthly.pdf`.
`python3 -m ruff check naalmani tests` and
`python3 -m unittest discover -s tests -v` SHALL pass.

- Given the design source after the feature lands
- When `npx @google/design.md lint SDD/design/DESIGN.md` runs
- Then it reports 0 errors and 0 warnings
- Given an HTML-only rebuild in a temp tree that preserves sample
  WebP/PDF bytes
- When those binaries are compared after rebuild
- Then their bytes are unchanged

## Out of scope

- Precaching all daily/monthly WebP rasters or the monthly PDF on
  service-worker install.
- Push notifications, background sync, or periodic sync.
- Locales other than English and Tamil.
- Regenerating calendar sheet WebPs or the monthly PDF.
- Caching or rewriting cross-origin responses.

## Open questions

None.

`status` values and transitions: [workflow](../../_shared/workflow.md).
