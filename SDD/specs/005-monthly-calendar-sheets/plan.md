---
status: Approved
---

# Plan: Monthly calendar sheets

## Source spec

`SDD/specs/005-monthly-calendar-sheets/spec.md`

## Approach

1. **Design source first.** Add `SDD/design/layouts/monthly-sheet.md`
   with ASCII wireframe, cell anatomy, 5-row vs 6-row density rules,
   and footer digest structure. Extend `SDD/design/DESIGN.md` and
   `SDD/design/tokens/sheet.json` with monthly sheet size
   (`monthlySheetWidth` / `monthlySheetHeight` locked to one A4
   landscape pair), header/cell/footer type scales, grid gaps, and
   mini-icon sizes. Keep daily-sheet tokens unchanged. Hold
   `npx @google/design.md lint SDD/design/DESIGN.md` at 0 errors and
   0 warnings. (SDD-only package lands this design work before code.)

2. **Month model module.** Add `naalmani/monthly.py` that, for a given
   `YYYY-MM`, loads that month's day JSON files, computes Sunday-first
   week rows, header spans (Tamil year(s), dual Tamil months, Hijri
   months), per-cell view models (English date, Tamil date +
   changeover label, Tier 1–2 mini-icon ids, one festival label), and
   footer digests (festivals/holidays, viratham groups, symbol
   legend). Read icons only from day JSON +
   `data/icons/icon_catalog_2027.json`. No per-month tables.

3. **HTML/CSS capture.** Add `naalmani/templates/monthly.html` and
   `naalmani/monthly.css`. Emit CSS custom properties from
   `sheet.json` the same way the daily renderer does. Capture with
   headless Chrome to PNG at the locked landscape size; encode WebP
   into `web/monthly/2027-MM.webp`.

4. **CLI.** Expose `python3 -m naalmani.monthly_render` (and wire a
   thin `naalmani` subcommand if the package CLI pattern requires it)
   to render one month or all twelve. Leave `naalmani/render.py` and
   daily `web/images/` untouched.

5. **Web shell.** Update `naalmani/web_build.py`, `web/assets/site.js`,
   and `web/assets/site.css` for a தினசரி / மாதாந்திரம் toggle,
   month prev/next + picker, download/print, and deep links
   (`#monthly/2027-MM`, `?view=monthly&month=2027-MM`). Monthly view
   shows `/monthly/2027-MM.webp` inside the existing cream frame
   pattern. Daily view keeps the `003` contract.

6. **Tests and visuals.** Add `tests/test_monthly_2027.py` tagged
   `REQ-MONTH-*` for all twelve months (row counts, changeovers,
   rollups, no overflow markers). Screenshot the three 6-row months
   (Jan, May, Oct) and dense December 2027. Run ruff and design.md
   lint. Redeploy `https://naalmani.uyil.org` after owner approval
   of the implementation PR.

## Risks

- **6-row density** (Jan, May, Oct) can clip labels; mitigated by
  density type scales in tokens, prefer dropping secondary mini-icons
  before clipping Tamil, and screenshot gates.
- **Dual Tamil years in April** and sparse Hijri nulls in June; mitigated
  by scanning day JSON and omitting null Hijri months from the span.
- **Icon id aliases** (e.g. `pradosham` vs `pradosham_nandi`); mitigated
  by the explicit id sets in `REQ-MONTH-005` / `REQ-MONTH-007`.
- **Web shell regression** on Daily view; mitigated by keeping day
  URLs and `003` controls unchanged and covering both views in tests.
- **Accidental daily-sheet token drift**; mitigated by adding only
  `monthly*` keys and locking existing daily sizes in review.

`status` values and transitions: [workflow](../../_shared/workflow.md).
