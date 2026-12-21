---
status: Approved
---

# Plan: Installable PWA with offline support

## Source spec

`SDD/specs/013-pwa-offline-support/spec.md`

## Approach

1. **Design source first.** Update `SDD/design/DESIGN.md` Web shell
   narrative and components, and `layouts/web-shell.md`, for the
   installable PWA (manifest colors, icons, Install App control,
   offline page). Hold
   `npx @google/design.md lint SDD/design/DESIGN.md` at 0/0.

2. **PWA module.** Add `naalmani/pwa.py` to generate deterministic
   PNG icons with the existing Pillow dependency (same stack as
   WebP encoding), `manifest.webmanifest`, `sw.js`, offline HTML
   body/page helpers, and PWA `_headers` rules. Keep generation
   free of wall-clock timestamps. Update `tech-stack.md` so Pillow
   is also authorized for committed PWA icon PNGs.

3. **Wire `build_web`.** Extend `shell_head` with manifest /
   apple-touch / theme-color / apple-mobile-web-app tags. Emit the
   Install App control in the site header (hidden by default). Write
   icons, manifest, SW, offline page, and combined `_headers`
   (preserve ICS feed rules). Extend `site_js` / `site_css` for SW
   registration, `beforeinstallprompt` Install UI, and offline /
   install i18n keys (`en` + `ta`).

4. **Deploy smoke.** Add `/manifest.webmanifest` and `/sw.js` to
   `.github/workflows/deploy.yml` smoke URLs; update tech-stack notes
   for PWA artifacts.

5. **Rebuild HTML only.** Run
   `python3 -m naalmani.web_build --skip-images` so committed HTML,
   assets, manifest, SW, offline page, icons, and `_headers` update
   without regenerating WebPs or the PDF.

6. **Tests.** Add `tests/test_pwa_offline.py` tagged `[REQ-PWA-*]`.
   Adjust ICS headers exact-equality if `_headers` grows. Run
   unittest, ruff, and design.md lint. Open one PR against `main`
   (do not merge).

## Risks

- **Precache bloat** if daily WebPs or the PDF are added to install;
  mitigated by an explicit shell allowlist and a test that forbids
  PDF / all-WebP precache.
- **Stale HTML after deploy** if navigations were cache-first;
  mitigated by network-first HTML with cache and `/offline/`
  fallbacks.
- **Header / ICS regression** when extending `_headers`; mitigated
  by preserving the feeds block and updating the ICS rebuild test to
  assert containment rather than exclusive equality.
- **Accidental image/PDF rebuild**; mitigated by `--skip-images`
  and byte-preservation assertions.
- **Install button clutter** on unsupported browsers; mitigated by
  keeping the control hidden until `beforeinstallprompt`.

`status` values and transitions: [workflow](../../_shared/workflow.md).
