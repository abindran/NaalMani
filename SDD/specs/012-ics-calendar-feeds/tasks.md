# Tasks: Subscribeable 2027 ICS calendar feeds

## Source spec

`SDD/specs/012-ics-calendar-feeds/spec.md`

## Tasks

- [x] T1. `REQ-ICS-006`. Document calendar-feed chrome in
  `SDD/design/DESIGN.md` and `layouts/web-shell.md`; keep design.md
  lint 0/0.
- [x] T2. `REQ-ICS-001` `REQ-ICS-002` `REQ-ICS-003`. Implement
  `naalmani/ics_feeds.py` and wire feed writes into `build_web`.
- [x] T3. `REQ-ICS-004`. Add Subscribe / Download / Copy-URL UI on
  `/holidays/`, `/muhurtham/`, and `/` with English defaults and
  Tamil i18n dictionary keys.
- [x] T4. `REQ-ICS-005`. Write `web/_headers` for `/feeds/*.ics` and
  ensure HTML-only rebuild preserves WebP/PDF bytes.
- [x] T5. `REQ-ICS-006`. Add `tests/test_ics_feeds.py` and update
  deploy smoke; run ruff, unittest, and design.md lint.
- [x] T6. `REQ-ICS-006`. Fresh-context review Pass, then open the
  pull request against `main`.
