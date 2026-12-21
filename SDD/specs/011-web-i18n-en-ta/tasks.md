# Tasks: English-default web UI with Tamil i18n

## Source spec

`SDD/specs/011-web-i18n-en-ta/spec.md`

## Tasks

- [x] T1. `REQ-I18N-006`. Update `SDD/design/DESIGN.md` and
  `layouts/web-shell.md` for English-default chrome and the
  `EN | தமிழ்` toggle; pass design.md lint 0/0.
- [x] T2. `REQ-I18N-001`. Change `web_build.py` / `directories.py`
  generators so committed shell HTML defaults to English chrome with
  `html lang="en"` and `data-i18n*` keys.
- [x] T3. `REQ-I18N-002`. Emit the header language toggle markup and
  tokenized CSS on every shell page.
- [x] T4. `REQ-I18N-003`. Implement the `en`/`ta` dictionaries,
  `localStorage` + `?lang=` resolution, and live apply logic in
  `site_js()` / `web/assets/site.js`.
- [x] T5. `REQ-I18N-004`. English-default directory headings, filters,
  and month labels while preserving Tamil data-row observance names.
- [x] T6. `REQ-I18N-005`. Rebuild HTML/CSS/JS with images skipped;
  verify no `.webp` or monthly PDF content change.
- [x] T7. `REQ-I18N-006`. Add `[REQ-I18N-*]` unit tests; update
  existing chrome assertions; run unittest, ruff, and design.md lint.
