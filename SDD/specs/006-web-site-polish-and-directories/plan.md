---
status: Approved
---

# Plan: Web site polish and directories

## Source spec

`SDD/specs/006-web-site-polish-and-directories/spec.md`

## Approach

1. **Design source first.** Extend `SDD/design/DESIGN.md`,
   `layouts/web-shell.md` (Structure: `/monthly/` landing,
   `/holidays/`, `/muhurtham/`, additive site header beside the
   existing Daily/Monthly view toggle), and `tokens/sheet.json` with
   action-bar, site-header, directory-filter, and toast
   tokens/components. Keep print-sheet geometry unchanged. Hold
   `npx @google/design.md lint SDD/design/DESIGN.md` at 0/0.

2. **Directory extraction module.** Add a small pure helper (in
   `naalmani/web_build.py` or `naalmani/directories.py`) that scans
   `data/2027/*.json` icons and emits deterministic holiday and
   muhurtham entry lists per `REQ-POLISH-003` / `004`. No hardcoded
   dates.

3. **Web generator.** Extend `naalmani/web_build.py` to emit:
   - `web/monthly/index.html` (meta refresh + JS month redirect +
     noscript month links)
   - `web/holidays/index.html` and `web/muhurtham/index.html`
   - site header nav on day, month, directory, root, and 404 pages
   - unified sheet action bar (Download / Print / Share) on every
     daily and monthly page, replacing monthly-only
     `month-actions` partials
   - shared CSS/JS for print rules, share/copy toast, and directory
     filter tabs/pills

4. **Rebuild HTML.** Run
   `python3 -m naalmani.web_build --skip-images` so committed `web/`
   HTML/CSS/JS update without regenerating 365 sheet WebPs.

5. **Tests.** Add `tests/test_web_polish.py` (and extend
   `test_web_build.py` as needed) tagged `[REQ-POLISH-*]` for landing
   redirect, action-bar markup, directory extraction/HTML,
   header nav, and link integrity.

6. **Visual gate.** Serve `web/` locally; capture desktop
   `1280×800` and mobile `390×844` screenshots of a daily page, a
   monthly page, `/holidays/`, and `/muhurtham/`. Run ruff and
   design.md lint. Open one PR against `main` (do not merge).

## Risks

- **Nav wrap on mobile** with four Tamil labels; mitigated by
  compact tokenized header, flex/gap from design tokens, and
  screenshot gates at 390px.
- **Duplicate Daily/Monthly entry points** (header vs view toggle);
  mitigated by keeping `REQ-MONTH-009` toggle for in-page monthly
  view while header `மாதாந்திரம்` deep-links to `/monthly/` pages,
  documented in `web-shell.md` and `REQ-POLISH-005`.
- **Print CSS regressions** hiding the sheet; mitigated by
  explicit print selectors that keep `.sheet-frame` / `.sheet-image`
  and hide chrome only.
- **Share API gaps** on desktop; mitigated by clipboard + toast
  fallback required in the spec.
- **Icon id aliases** for viratham categories; mitigated by the
  explicit substring table in `REQ-POLISH-004`.
- **Accidental image rebuild cost**; mitigated by `--skip-images`
  for HTML-only regeneration.

`status` values and transitions: [workflow](../../_shared/workflow.md).
