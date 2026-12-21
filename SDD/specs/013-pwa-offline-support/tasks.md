# Tasks: Installable PWA with offline support

## Source spec

`SDD/specs/013-pwa-offline-support/spec.md`

## Tasks

- [x] T1. `REQ-PWA-006`. Update `SDD/design/DESIGN.md` and
  `layouts/web-shell.md` for PWA manifest, icons, install control,
  SW offline behavior, and offline page; pass design.md lint 0/0.
- [x] T2. `REQ-PWA-001`. Add `naalmani/pwa.py` icon + manifest
  generation; write icons and `web/manifest.webmanifest` from
  `build_web`.
- [x] T3. `REQ-PWA-002`. Extend `shell_head` with manifest,
  apple-touch-icon, theme-color, and apple-mobile-web-app tags on
  every shell page including `/offline/`.
- [x] T4. `REQ-PWA-003`. Generate deterministic `web/sw.js` with
  versioned cache, light shell precache, activate cleanup, and
  fetch strategies.
- [x] T5. `REQ-PWA-004`. Generate `web/offline/index.html` with
  English-default + Tamil i18n; register SW in `site_js`.
- [x] T6. `REQ-PWA-005`. Add Install App UI + i18n; extend `_headers`;
  add deploy smoke URLs for manifest and SW.
- [x] T7. `REQ-PWA-006`. Add `[REQ-PWA-*]` tests; HTML-only rebuild;
  run unittest, ruff, and design.md lint.
