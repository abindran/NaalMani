# Tasks: Festival search and public README

## Source spec

`SDD/specs/014-readme-and-search/spec.md`

## Tasks

- [x] T1. `REQ-SEARCH-006`. Update `SDD/design/DESIGN.md` and
  `SDD/design/layouts/web-shell.md` for Search nav, directory
  search, and `/search/`; pass design.md lint 0/0.
- [x] T2. `REQ-SEARCH-001`. Implement `naalmani/search_index.py` and
  emit deterministic `web/assets/search-index-2027.json` from
  `build_web`.
- [x] T3. `REQ-SEARCH-002`. Add search inputs + combined filter logic
  on `/holidays/` and `/muhurtham/` with English-default i18n.
- [x] T4. `REQ-SEARCH-003`. Add `/search/` page, header Search link,
  result cards, and en/ta dictionary keys.
- [x] T5. `REQ-SEARCH-004`. Update SW precache/runtime caching and
  `sitemap.xml` for `/search/` and the search index.
- [x] T6. `REQ-SEARCH-005`. Polish public `README.md` with verified
  badges, previews, features, and quickstart.
- [x] T7. `REQ-SEARCH-006`. Rebuild with `--skip-images`; add
  `tests/test_search_and_readme.py`; run ruff, unittest, design.md
  lint; verify WebP/PDF unchanged.
