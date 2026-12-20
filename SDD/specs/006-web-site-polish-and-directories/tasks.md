# Tasks: Web site polish and directories

## Source spec

`SDD/specs/006-web-site-polish-and-directories/spec.md`

## Tasks

- [x] T1. `REQ-POLISH-002` `REQ-POLISH-005` `REQ-POLISH-006`. Update
  `SDD/design/DESIGN.md`, `layouts/web-shell.md` (document
  `/monthly/` landing, `/holidays/`, `/muhurtham/`, additive header
  vs view toggle), and `tokens/sheet.json` for site header, action
  bar, directory filters, and toast; keep design.md lint at 0/0.
- [x] T2. `REQ-POLISH-003` `REQ-POLISH-004`. Implement deterministic
  holiday and muhurtham extraction from `data/2027/*.json` icons.
- [x] T3. `REQ-POLISH-001` `REQ-POLISH-002` `REQ-POLISH-005`. Extend
  `naalmani/web_build.py` for monthly landing, action bar on daily
  and monthly pages, site header nav, print CSS, and share/copy JS.
- [x] T4. `REQ-POLISH-003` `REQ-POLISH-004` `REQ-POLISH-005`. Generate
  `web/holidays/index.html` and `web/muhurtham/index.html` with
  filters, month groups, and day/month links; wire header nav.
- [x] T5. `REQ-POLISH-001`…`006`. Add tagged unit/integration tests;
  rebuild committed `web/` HTML with `--skip-images`.
- [x] T6. `REQ-POLISH-006`. Run ruff, full tests, design.md lint;
  capture desktop/mobile screenshots; open PR against `main`.
