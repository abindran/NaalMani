---
status: Approved
---

# Plan: Sheet holiday icons

## Source spec

`SDD/specs/004-sheet-holiday-icons/spec.md`

## Approach

1. Extend the design source for datehead icon zones: update
   `SDD/design/DESIGN.md`, `SDD/design/layouts/daily-sheet.md`, and
   `SDD/design/tokens/sheet.json` with icon clearance, zone edges,
   badge/illustration/pill sizes, and caption type. Keep existing
   print date and layout tokens unchanged. Keep
   `npx @google/design.md lint SDD/design/DESIGN.md` at 0 errors
   and 0 warnings.
2. Add `data/icons/icon_catalog_2027.json` with all 128 canonical
   definitions: `id`, `kind`, `render_tier`, `tamil_label`,
   `english_label`, and `asset` (path under `data/icons/`, or
   `null` for tier-4 pills). Author original SVG badges for the
   twelve tier-1 ids and original illustrations for tiers 2–3;
   ship tier-4 as labelled pills first. Never copy reference-site
   clipart.
3. Extend every `data/2027/YYYY-MM-DD.json` with ordered `icons`
   and `banner_notes` arrays per `REQ-ICON-002`, matching the
   verified coverage in `REQ-ICON-001`.
4. Teach `naalmani/render.py` (and `sheet.css` via emitted tokens)
   to place tiered artwork in `header.datehead` using the two side
   zones, overflow rules, and banner-note placement. Days with
   empty `icons` keep the current datehead markup path so output
   stays unchanged.
5. Add unittest coverage under `tests/` tagged `REQ-ICON-*` for
   catalog parity, schema/labels, ordering, and render smoke on
   dense, single-digit, and zero-icon days.
6. Capture verification screenshots for the densest days, a
   single-digit date, and a zero-icon day; run
   `naalmani build-web` to rebuild all 365 WebP images; redeploy
   `https://naalmani.uyil.org`.

## Risks

- Dense days (five icons) can crowd the datehead; mitigated by
  fixed clearance, max stack/row caps, and overflow to the opposite
  zone, verified with screenshots.
- Accidental mutation of date numeral tokens; mitigated by adding
  only new icon keys and locking known print date sizes in tests.
- Copyrighted reference clipart; mitigated by an original-art-only
  rule in the spec and a provenance check before commit.
- Editing 365 JSON files risks schema drift; mitigated by the
  master catalog and automated parity tests.

`status` values and transitions: [workflow](../../_shared/workflow.md).
