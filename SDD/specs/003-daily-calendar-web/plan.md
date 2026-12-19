---
status: Approved
---

# Plan: Daily calendar web

## Source spec

`SDD/specs/003-daily-calendar-web/spec.md`

## Approach

1. Extend design source for the web shell: add
   `SDD/design/layouts/web-shell.md`, extend `DESIGN.md` and
   `tokens/sheet.json` with web/breakpoint tokens only (leave
   existing print values untouched), keep `design.md` lint clean.
2. Add `naalmani/web_build.py` (stdlib) that loads `data/2027/`,
   emits token CSS custom properties, writes
   `web/assets/site.css`, `web/assets/site.js`, `web/index.html`,
   `web/404.html`, and `web/YYYY-MM-DD/index.html` for each day.
3. Wire `naalmani build-web` in `cli.py`; run it and commit `web/`.
4. Add `wrangler.jsonc` pointing at `web/` with the
   `naalmani.uyil.org` custom domain; update `tech-stack.md` and
   `README.md`.
5. Add `tests/test_web_build.py` covering REQ-WEB-001 through
   REQ-WEB-009 via unittest tags.
6. Verify with ruff, unittest, design.md lint, and local screenshots.

## Risks

- Committing 365 HTML files grows the repo; mitigated by
  deterministic generation and drift tests.
- Print token accidental mutation; mitigated by tests that lock
  known print values and by adding only new keys.

`status` values and transitions: [workflow](../../_shared/workflow.md).
