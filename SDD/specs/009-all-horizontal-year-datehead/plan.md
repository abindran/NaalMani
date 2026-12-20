---
status: Approved
---

# Plan: All-horizontal year datehead

## Source spec

`SDD/specs/009-all-horizontal-year-datehead/spec.md`

## Approach

1. Update design narrative and tokens: document multi-logo
   horizontal-year cluster in `SDD/design/DESIGN.md` and
   `SDD/design/layouts/daily-sheet.md`; add
   `icon-multi-scale-min` to `DESIGN.md` / `tokens/sheet.json`.
   Amend `REQ-ICON-008` in `004` and `REQ-HEAD-001` in `008` so
   multi-logo days no longer use a vertical year stack.
2. Extend `_datehead_html` in `naalmani/render.py`: logo count ≥ 2
   emits horizontal `D-M-YYYY` + content-sized multi cluster (no
   `year-stack`). Reuse editorial unit building from scatter, but
   pack compactly (min clearance, no edge-pin gulf on 2-logo days).
   Apply uniform `--datehead-scale` with pill/note shrink when
   needed. Leave 0-logo and 1-logo code paths untouched.
3. Add CSS for `.datehead.multi-logo` mirroring single-logo
   centering/gap/scale; banner is `flex: 0 0 auto` with fixed
   content width (not `flex: 1` space-between).
4. Update tests: all 365 days have no `year-stack`; multi-logo
   non-overlap across 2027; keep single-logo tests; update 004
   assertions that still expect stacked year on multi days.
5. Rebuild the 132 multi-logo 2027 `web/images/` WebPs; verify
   SHA-256 unchanged for all 0-logo and 1-logo days; run unittest,
   ruff, and `design.md` lint; open PR against `main`.

## Risks

- Wide `DD-MM-YYYY` plus five dense marks may need pill shrink
  under the scale floor; floor token must keep numerals readable.
- Existing multi-logo tests assume `year-stack`; those assertions
  must flip to horizontal year.

`status` values and transitions: [workflow](../../_shared/workflow.md).
