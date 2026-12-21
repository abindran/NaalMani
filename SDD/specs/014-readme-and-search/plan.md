---
status: Approved
---

# Plan: Festival search and public README

## Source spec

`SDD/specs/014-readme-and-search/spec.md`

## Approach

1. **Design source first.** Update `SDD/design/DESIGN.md` Web shell
   narrative/components/Do’s and `SDD/design/layouts/web-shell.md`
   for the Search nav link, directory search field, `/search/`
   results surface, and index asset. Reuse cream / navy /
   temple-green filter tokens; add CSS structure only as needed.
   Hold design.md lint at 0/0.

2. **Search index module.** Add `naalmani/search_index.py` that
   extracts holiday / festival / muhurtham records from day documents
   using directory / `MUHURTHAM_CATEGORIES` classification rules
   (not ICS feed grouping), builds deterministic keywords (English
   labels, icon ids, transliteration aliases, Tamil labels, month
   names, ISO dates), optional muhurtham timing details via existing
   `muhurtham_description`, and serializes a top-level JSON array to
   `web/assets/search-index-2027.json`.

3. **Directory search UI.** Extend `directories.py` and
   `site_js()` / CSS so `/holidays/` and `/muhurtham/` gain an
   English-default search input with i18n keys; combine text query
   with `data-dir-filter`; embed `data-search` keywords on rows for
   instant filtering without a network round-trip.

4. **`/search/` page + header.** Add `search_page_html` in
   `web_build.py`, write `web/search/index.html`, add Search to
   `site_header_html`, extend en/ta dictionaries, update sitemap.

5. **PWA cache.** Bump `CACHE_NAME`, add `/search/` and
   `/assets/search-index-2027.json` to PRECACHE, and extend
   `isStaticAsset` to match `.json` for runtime cache.

6. **README.** Rewrite `README.md` as the public showcase with
   badges, live link, relative WebP previews, feature list, and
   verified quickstart — no invented claims.

7. **Rebuild HTML only.** Run
   `python3 -m naalmani.web_build --skip-images` so HTML/CSS/JS/
   index/sitemap/sw update without regenerating images or the PDF.

8. **Tests + PR.** Add `tests/test_search_and_readme.py` tagged
   `[REQ-SEARCH-*]`; update PWA tests for new precache entries; run
   ruff, unittest, design.md lint; open one PR against `main` (do
   not merge).

## Risks

- **Header overflow** with five nav links plus language/install
  controls; mitigated by compact Search label and existing flex wrap
  rules from the PWA/i18n header.
- **Keyword gaps** for common transliterations; mitigated by an
  explicit alias table plus icon `english_label` / `id` tokens, and
  tests for `pongal`, `deepavali`, `amavasai`, Tamil Unicode.
- **Missing i18n keys** after new chrome; mitigated by the existing
  full-key-coverage i18n test pattern.
- **Accidental image/PDF rebuild**; mitigated by `--skip-images` and
  a byte-unchanged assertion.
- **PWA cache staleness**; mitigated by bumping `CACHE_NAME` and
  precaching the new index URL.

`status` values and transitions: [workflow](../../_shared/workflow.md).
