# Tasks: Sheet holiday icons

## Source spec

`SDD/specs/004-sheet-holiday-icons/spec.md`

## Tasks

- [x] T1. `REQ-ICON-008`. Extend DESIGN.md, daily-sheet layout, and
  sheet tokens for icon zones and sizes; keep design.md lint clean
  (done in the SDD-only package; implementation emits CSS from these
  tokens).
- [ ] T2. `REQ-ICON-001` `REQ-ICON-003`. Author
  `data/icons/icon_catalog_2027.json` for all 128 canonical icons.
- [ ] T3. `REQ-ICON-002` `REQ-ICON-001`. Add `icons` and
  `banner_notes` to every `data/2027/YYYY-MM-DD.json` with verified
  coverage and ordering.
- [ ] T4. `REQ-ICON-004` `REQ-ICON-005` `REQ-ICON-006`
  `REQ-ICON-007`. Create original tier-1 SVG badges, tier-2/3
  illustrations, and tier-4 pill styles (no scraped clipart).
- [ ] T5. `REQ-ICON-008` `REQ-ICON-009`. Render icons and banner
  notes in `header.datehead`; leave empty-icon days unchanged.
- [ ] T6. `REQ-ICON-003`. Add catalog/schema/parity tests per
  [traceability](../../_shared/traceability.md).
- [ ] T7. `REQ-ICON-010`. Screenshot dense, single-digit, and
  zero-icon days; rebuild all 365 WebP images; redeploy
  `https://naalmani.uyil.org`.
