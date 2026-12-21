---
status: Approved
---

# Plan: English-default web UI with Tamil i18n

## Source spec

`SDD/specs/011-web-i18n-en-ta/spec.md`

## Approach

1. **Design source first.** Update `SDD/design/DESIGN.md` Web shell
   narrative and components, and `layouts/web-shell.md`, for
   English-default chrome plus the `EN | தமிழ்` header language
   toggle. Reuse existing web header / surface / temple-green
   tokens; add CSS structure only as needed. Hold
   `npx @google/design.md lint SDD/design/DESIGN.md` at 0/0.

2. **HTML generators default to English.** Change
   `naalmani/web_build.py` and `naalmani/directories.py` so every
   shell string visitors read as chrome is English in committed
   markup, wrapped with `data-i18n` / `data-i18n-aria` /
   `data-i18n-title` keys. Set `html lang="en"`. Keep Tamil festival
   / observance names in directory data rows. Do not touch WebP or
   PDF binaries.

3. **Language toggle + CSS.** Emit a segmented `EN | தமிழ்` control
   in the site header bar on every shell page. Style it from design
   tokens (cream / navy / temple-green active). Keep the mobile
   header layout from wrapping or clipping the toggle.

4. **Client i18n engine.** Extend `site_js()` so `web/assets/site.js`
   ships paired `en` / `ta` dictionaries, resolves
   `?lang=` → `localStorage naalmani.lang` → `"en"`, applies all
   marked strings, updates `document.documentElement.lang` and
   `aria-pressed`, and persists the choice — all without reload.

5. **Rebuild HTML only.** Run
   `python3 -m naalmani.web_build --skip-images` (or equivalent) so
   committed `web/**/*.html`, `web/assets/site.js`, and
   `web/assets/site.css` update without regenerating images or the
   PDF.

6. **Tests.** Add `tests/test_web_i18n.py` tagged `[REQ-I18N-*]` for
   English defaults across surfaces, toggle markup, and dictionary
   key coverage. Update existing polish/web assertions that expected
   Tamil chrome as the default. Run unittest, ruff, and design.md
   lint. Open one PR against `main` (do not merge).

## Risks

- **Mobile header overflow** with four nav links plus a language
  toggle; mitigated by compact segmented control, tokenized gaps,
  and flex/grid rules that keep both chrome and toggle visible.
- **Missing dictionary keys** after generator edits; mitigated by
  a test that collects every `data-i18n*` key from HTML and asserts
  both `en` and `ta` entries exist.
- **FOUC for Tamil preference** when HTML is English-first; accepted
  for the English-default / no-JS requirement; Tamil applies as soon
  as `site.js` runs.
- **Accidental image/PDF rebuild**; mitigated by `--skip-images` /
  `render_images=False` and a verification that binaries are
  untouched.
- **Regression of REQ-POLISH chrome behavior**; mitigated by keeping
  action-bar / filter / share mechanics and only swapping default
  locale strings plus additive i18n attributes.

`status` values and transitions: [workflow](../../_shared/workflow.md).
