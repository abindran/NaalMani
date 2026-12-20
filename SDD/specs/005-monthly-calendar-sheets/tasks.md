# Tasks: Monthly calendar sheets

## Source spec

`SDD/specs/005-monthly-calendar-sheets/spec.md`

## Tasks

- [x] T1. `REQ-MONTH-002` `REQ-MONTH-003` `REQ-MONTH-004`
  `REQ-MONTH-005` `REQ-MONTH-007`. Author
  `SDD/design/layouts/monthly-sheet.md` and extend `DESIGN.md` +
  `tokens/sheet.json` with monthly geometry, type, and density
  tokens; keep design.md lint clean (SDD-only package).
- [x] T2. `REQ-MONTH-001` `REQ-MONTH-003` `REQ-MONTH-004`
  `REQ-MONTH-005` `REQ-MONTH-006` `REQ-MONTH-007`. Implement
  `naalmani/monthly.py` month model (header spans, Sun–Sat grid,
  cell view, footer digests) from day JSON + icon catalog only.
- [x] T3. `REQ-MONTH-002` `REQ-MONTH-005` `REQ-MONTH-008`. Add
  `naalmani/templates/monthly.html` and `naalmani/monthly.css`;
  emit tokens; capture PNG + write `web/monthly/2027-MM.webp` via
  `python3 -m naalmani.monthly_render`.
- [x] T4. `REQ-MONTH-009`. Extend `naalmani/web_build.py`,
  `web/assets/site.js`, and `web/assets/site.css` for Daily /
  Monthly toggle, month nav/picker, download/print, and deep links.
- [x] T5. `REQ-MONTH-001` `REQ-MONTH-004` `REQ-MONTH-006`
  `REQ-MONTH-007` `REQ-MONTH-010`. Add `tests/test_monthly_2027.py`
  per [traceability](../../_shared/traceability.md).
- [x] T6. `REQ-MONTH-010`. Screenshot Jan, May, Oct (6-row) and
  Dec 2027 (dense 5-row); run design.md lint + ruff; rebuild
  monthly WebPs; redeploy `https://naalmani.uyil.org` after owner
  approval.
