---
status: Approved
supersedes: []
---

# PRD: Monthly calendar sheets

## Problem

The repository ships 365 Tamil daily tear-off sheets for 2027 and a
public day browser at `https://naalmani.uyil.org`, but visitors and
print users have no month-at-a-glance wall calendar. Without a
deterministic monthly sheet derived from `data/2027/` and the `004`
icon catalog, operators would invent layout, hand-edit twelve months,
or rebuild an interactive calendar app the product does not need.

## Users

People who want a printable Tamil monthly wall calendar for 2027
(home, temple, shop, or office), visitors who browse months on
`https://naalmani.uyil.org`, and operators who regenerate monthly
rasters, tests, and the static web shell after dataset or icon
updates.

## Goals

- Ship **12** landscape monthly sheet images for `2027-01` through
  `2027-12`, derived only from `data/2027/*.json` and the `004` icon
  catalog / day `icons` arrays — no per-month hardcoding.
- Match authentic Tamil monthly wall-calendar grammar on warm paper:
  bilingual month header, Tamil year with dual Tamil months and Hijri
  span, Sun–Sat grid that adapts to 5- and 6-week months in 2027,
  vermilion Sundays, government-holiday emblems, and Tier-3 festival
  days, temple-green Tamil dates,
  compact Tier 1–2 observance mini-icons, concise festival labels,
  and an auto-computed footer digest plus symbol legend.
- Emit print-ready PNG and web-optimized WebP via
  `python3 -m naalmani.monthly_render`, and integrate a clean
  தினசரி / மாதாந்திரம் (Daily / Monthly) toggle into the existing
  web shell so visitors can browse, deep-link, download, and print
  any month.
- Lock grid row counts, Tamil month changeovers, auspicious rollups,
  zero text overflow, design.md lint, ruff, and unit tests before
  redeploy.

## Non-goals

- An interactive calendar app, scheduler, reminders, or event editor.
- Drag-and-drop planning, multi-year browsing, or years other than
  2027.
- Replacing or redesigning the daily tear-off sheet (`001`/`004`).
- Computing festivals from an ephemeris; inventing observances not
  present in day JSON / the icon catalog.
- Scraping or copying copyrighted monthly clipart.
- Per-month manual layout tweaks or hardcoded festival lists.

## Changes

- `REQ-MONTH-001` added. All twelve monthly sheets
  (`2027-01`…`2027-12`) are derived deterministically from
  `data/2027/*.json` and `data/icons/icon_catalog_2027.json` (plus
  each day's `icons` array); zero manual per-month hardcoding.
- `REQ-MONTH-002` added. Each sheet uses the warm-paper Tamil wall
  calendar palette and landscape A4-proportioned print geometry from
  `SDD/design/` (`paper`, `vermilion`, `temple-green`, `primary`,
  `marigold`).
- `REQ-MONTH-003` added. The header banner prints Tamil and English
  month + year, the Tamil year with dual Tamil months spanned, and
  the Hijri months spanned for that Gregorian month.
- `REQ-MONTH-004` added. A 7-column Sunday–Saturday grid adapts to
  5- and 6-week months in 2027 with no overflow and no empty-row
  bloat.
- `REQ-MONTH-005` added. Each populated cell shows the bold English
  date (vermilion on Sundays, `govt_holiday_emblem` days, and
  `tier_3_festival` days), the Tamil date (with Tamil month name on
  Gregorian day 1 and on Tamil day 1 changeover), compact Tier 1–2
  observance mini-icons reused from `004`, and a concise
  festival/holiday Tamil label when applicable, with zero clipping.
- `REQ-MONTH-006` added. The footer auto-lists that month's festivals
  and government holidays (date + Tamil name).
- `REQ-MONTH-007` added. The footer auto-lists a Viratham & auspicious
  dates digest and a compact symbol legend for the mini-icons used.
- `REQ-MONTH-008` added. CLI `python3 -m naalmani.monthly_render`
  writes printable PNG and `web/monthly/2027-MM.webp` for all twelve
  months at the locked landscape raster size.
- `REQ-MONTH-009` added. The public web shell gains a Daily / Monthly
  view toggle with prev/next month, month picker, download/print, and
  deep-link support (`#monthly/2027-MM` or
  `?view=monthly&month=2027-MM`).
- `REQ-MONTH-010` added. Implementation gates: design.md lint 0/0,
  `ruff check`, full unit tests for all twelve months (row counts,
  changeovers, rollups, no overflow), and visual screenshot inspection
  of the three 6-row months (Jan, May, Oct 2027) plus dense December
  2027.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
