# Tasks: Mobile UX and visual polish

## Source spec

`SDD/specs/015-mobile-ux-polish/spec.md`

## Tasks

- [x] T1. `REQ-MOBILE-009`. Update design source (`DESIGN.md`,
  `web-shell.md`, `tokens/sheet.json`) for compact header, lightbox,
  feeds drawer, skip link, and search input size; pass design.md lint
  0/0.
- [x] T2. `REQ-MOBILE-002` `REQ-MOBILE-007` `REQ-MOBILE-008`. Implement
  brand + compact header CSS, favicon, skip link, `#main-content`, and
  directory tap targets.
- [x] T3. `REQ-MOBILE-001`. Add sheet lightbox markup, CSS, JS, and
  i18n keys on Daily/Monthly pages.
- [x] T4. `REQ-MOBILE-003` `REQ-MOBILE-004`. Reorder directory search
  before feeds drawer; shorten placeholders (EN + TA).
- [x] T5. `REQ-MOBILE-005` `REQ-MOBILE-006`. Preserve `?lang=` on root
  redirect; set search input font-size to 1rem via token.
- [x] T6. `REQ-MOBILE-009`. Clean dash placeholders; search count +
  Tamil dates; bump `CACHE_NAME` to `naalmani-v1-015`.
- [x] T7. `REQ-MOBILE-001`…`009`. Rebuild with `--skip-images`; add
  `tests/test_mobile_ux_polish.py`; run ruff, unittest, design.md lint;
  verify WebP/PDF unchanged.
