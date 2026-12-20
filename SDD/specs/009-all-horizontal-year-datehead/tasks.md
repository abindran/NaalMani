# Tasks: All-horizontal year datehead

## Source spec

`SDD/specs/009-all-horizontal-year-datehead/spec.md`

## Tasks

- [x] T1. `REQ-HEAD-001` `REQ-HEAD-003`. Update `DESIGN.md`,
      `layouts/daily-sheet.md`, `tokens/sheet.json`, and amend
      `004` / `008` for all-horizontal year modes.
- [x] T2. `REQ-HEAD-001` `REQ-HEAD-003`. Implement multi-logo
      horizontal datehead branch and CSS in `naalmani/render.py`
      and `naalmani/sheet.css` without changing 0/1-logo paths.
- [x] T3. `REQ-HEAD-001` `REQ-HEAD-003`. Add/update unit tests for
      all 365 days (no year stack) and multi-logo non-overlap.
- [x] T4. `REQ-HEAD-003`. Rebuild 132 multi-logo 2027 WebPs; verify
      0/1-logo SHA-256 unchanged; run unittest, ruff, and
      design.md lint; open PR against `main`.
