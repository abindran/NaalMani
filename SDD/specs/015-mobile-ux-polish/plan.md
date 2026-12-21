---
status: Approved
---

# Plan: Mobile UX and visual polish

## Source spec

`SDD/specs/015-mobile-ux-polish/spec.md`

## Approach

1. **Design source first.** Update `SDD/design/DESIGN.md`,
   `layouts/web-shell.md`, and `tokens/sheet.json` for the compact
   mobile header, brand, sheet lightbox, feeds drawer, skip link,
   search input `1rem` size, lightbox z-index, and `40rem` compact
   breakpoint. Hold design.md lint at 0/0.

2. **Shell chrome.** Extend `shell_head` (favicon), shared skip link +
   `#main-content`, and `site_header_html` (brand row + tools + nav).
   Update `site_css()` for compact two-row header, scrollable pill nav,
   hidden mobile view-toggle, 16px/1rem search inputs, directory tap
   targets, lightbox, feeds drawer, and skip-link styles — tokens only.

3. **Lightbox.** Add lightbox markup on Daily/Monthly pages and
   `site_js()` open/close/zoom/pan behavior with full en/ta keys.

4. **Directories & feeds.** Reorder `holidays_body_html` /
   `muhurtham_body_html` so search + filters precede feeds; wrap
   `feeds_cta_html` in `<details class="feeds-drawer">` without
   `open` in HTML (collapsed by default on mobile). Optionally open
   on desktop via matchMedia progressive enhancement. Shorten
   placeholders.

5. **Root redirect.** Preserve `lang=en|ta` in `root_html()` redirect
   script when present.

6. **Search polish.** Live result count; Tamil date labels; clean
   dash placeholders in `ics_feeds._format_window` (and thus the search
   index); bump `pwa.CACHE_NAME` to `naalmani-v1-015`.

7. **Rebuild HTML only.** Run
   `python3 -m naalmani.web_build --skip-images`.

8. **Tests + PR.** Add `tests/test_mobile_ux_polish.py`; update
   CACHE_NAME / placeholder asserts in existing tests as needed; run
   ruff, unittest, design.md lint; open one PR against `main`.

## Risks

- **Header height regression** if brand + tools wrap; mitigated by
  explicit flex row and nowrap nav with horizontal scroll.
- **i18n key gaps** for lightbox / skip / feeds drawer / count;
  mitigated by full-key-coverage tests.
- **ICS description change** from dash stripping; intentional polish,
  covered by index asserts.
- **Accidental image/PDF rebuild**; mitigated by `--skip-images` and
  byte-unchanged tests.
- **Stale PWA assets**; mitigated by `naalmani-v1-015` bump.

`status` values and transitions: [workflow](../../_shared/workflow.md).
