# Tasks: AdSense readiness, trust pages, and indexable day text

## Source spec

`SDD/specs/016-adsense-readiness/spec.md`

## Tasks

- [x] T1. `REQ-ADS-004` `REQ-ADS-005` `REQ-ADS-007` `REQ-ADS-008`.
  Update design source (`DESIGN.md`, `web-shell.md`,
  `tokens/sheet.json` as needed) for footer, day-details, trust
  pages, ads.txt headers, and `naalmani-v1-016`; pass design.md lint
  0/0.
- [x] T2. `REQ-ADS-001` `REQ-ADS-002` `REQ-ADS-003` `REQ-ADS-004`.
  Implement About, Privacy, Contact pages, optional contact email
  hook, and site-wide footer with EN|TA i18n.
- [x] T3. `REQ-ADS-005`. Implement visible `day-details` section from
  `data/2027/` on all daily pages.
- [x] T4. `REQ-ADS-006`. Add editorial intros on monthly, holidays,
  muhurtham, and search.
- [x] T5. `REQ-ADS-007` `REQ-ADS-008`. AdSense pub-id scaffolding,
  ads.txt headers, sitemap trust URLs, SW cache `naalmani-v1-016` +
  precache.
- [x] T6. `REQ-ADS-001`…`008`. Rebuild with `--skip-images`; add
  `tests/test_adsense_readiness.py` with `[REQ-ADS-…]` test names per
  traceability; update related asserts; run ruff, unittest,
  design.md lint; verify WebP/PDF unchanged.
