---
status: Approved
---

# Plan: Single-logo horizontal year datehead

## Source spec

`SDD/specs/008-single-logo-horizontal-year/spec.md`

## Approach

1. Update design narrative and tokens: document three datehead
   modes in `SDD/design/DESIGN.md` and
   `SDD/design/layouts/daily-sheet.md`; add
   `icon-single-gap` and `icon-single-scale-min` to
   `DESIGN.md` / `tokens/sheet.json`. Amend `REQ-ICON-008` in
   `004` so classic stacked-year banner applies only for logo
   count ≥ 2.
2. Extend `_datehead_html` in `naalmani/render.py` to branch on
   `len(icons) + len(banner_notes)`: 0 unchanged; 1 emits
   horizontal `D-M-YYYY` + compact single-mark banner (no
   `year-stack`); ≥2 keeps existing scatter + year stack.
3. Add CSS for `.datehead.single-logo` / `.icon-banner.single` so
   the mark is `flex: 0 0 auto` beside the date (no wide flex
   canvas).
4. Compute optical date width + mark box; apply uniform scale when
   needed; assert non-overlap in unit tests for all 1-logo 2027
   days and named wide fixtures.
5. Update `tests/test_icons_2027.py` (and add HEAD-focused cases)
   for 0 / 1 / 2+ modes; rebuild 2027 `web/images/` WebPs; run
   unittest, ruff, and `design.md` lint.

## Risks

- Wide `DD-MM-YYYY` plus a long Tamil pill may need scale below
  1.0; floor token must keep numerals readable.
- Existing tests assume any non-empty icons imply `year-stack`;
  those assertions must split by logo count.

`status` values and transitions: [workflow](../../_shared/workflow.md).
