---
status: Approved
supersedes: []
---

# PRD: Sheet holiday icons

## Problem

The 2027 daily tear-off sheets omit the holiday and observance
artwork that the published reference JPEGs show beside the
Gregorian date. Without a recorded catalog, schema, and render
contract, icons cannot be added to `data/2027/` or drawn in
`header.datehead` without inventing layout or scraping copyrighted
clipart.

## Users

People who read a 2027 Tamil daily sheet (print PNG or web WebP),
and operators who maintain the day JSON, icon catalog, tests, and
redeploy of `https://naalmani.uyil.org`.

## Goals

- Record every 2027 holiday and observance icon verified across
  all 365 reference daily sheets: **128** distinct canonical icons
  on **271** of 365 days (94 days have none), with the observed
  per-day distribution and eight `banner_notes` callouts.
- Extend every `data/2027/YYYY-MM-DD.json` with `icons` and
  `banner_notes` arrays (existing fields unchanged), and ship a
  master catalog at `data/icons/icon_catalog_2027.json`.
- Render tiered **original** artwork in `<header class="datehead">`
  on the 1446×748 sheet without overlapping date numerals, with
  empty-icon days unchanged.
- Lock catalog parity, labels, and date/count coverage with
  automated tests; rebuild all 365 WebP images and redeploy the
  public site in the implementation phase after owner approval.

## Non-goals

- Scraping or copying copyrighted clipart from reference sites.
- Changing date numeral size, hyphen size, colors, or centering.
- Changing panchangam, rasi, quote, or ruled-frame layout below
  the date head.
- Years other than 2027.
- Computing festivals from an ephemeris.
- Upgrading every tier-4 labelled badge to custom art in v1.

## Changes

- `REQ-ICON-001` added. The repository records the verified 2027
  icon coverage: 128 canonical icons across 271 days; per-day
  counts 0:94, 1:139, 2:89, 3:29, 4:11, 5:3; peak of five icons on
  `2027-01-16`, `2027-01-17`, and `2027-12-11`; and the eight
  `banner_notes` strings on their civil dates.
- `REQ-ICON-002` added. Every `data/2027/YYYY-MM-DD.json` gains
  `icons` (ordered emblem and badge kinds before illustration
  kinds, then by `render_tier` ascending within each kind group;
  `[]` when none) and `banner_notes` (string array; `[]` when
  none). Each icon entry is
  `{ "id", "kind", "render_tier", "tamil_label", "english_label" }`
  with non-empty labels. Existing fields stay unchanged.
- `REQ-ICON-003` added. `data/icons/icon_catalog_2027.json` holds
  all 128 canonical icon definitions. Tests validate all 365 day
  files against the catalog: no dangling ids, no null or empty
  labels, exact date and count parity with the verified coverage.
- `REQ-ICON-004` added. Twelve `tier_1_badge` emblems render as
  crisp original vector/SVG badges (44–56px) in the datehead left
  zone first: `govt_holiday_emblem`, `tamilnadu_day_emblem`,
  `karinaal_sun`, `navami_triangle`, `ashtami_square`,
  `karthigai_star`, `amavasai_disc`, `pournami_circle`,
  `chandra_darisanam`, `pradosham_nandi`, `ekadashi_icon`,
  `thiruvonam_icon`.
- `REQ-ICON-005` added. Five `tier_2_observance` icons render as
  crisp original illustrations in the right zone first:
  `suba_muhurtham`, `sarva_ekadashi`, `pradosham`,
  `chathurthi_viratham`, `sashti_viratham`.
- `REQ-ICON-006` added. Thirty-one `tier_3_festival` icons render
  as bespoke original illustrations for major Tamil/Indian
  festivals and government holidays. Artwork is 100% original;
  scraped copyrighted clipart is forbidden.
- `REQ-ICON-007` added. Eighty `tier_4_label_badge` icons render
  as clean Tamil labelled pills matching the ink/paper palette,
  upgradeable to custom art later without a schema change.
- `REQ-ICON-008` added. Inside `header.datehead`, date numerals
  (286px), hyphens (156px), colors, and centering stay unchanged.
  Icons keep at least 16px clearance from numerals. Left zone is
  `x=22` to `(date left - 16)`; right zone is `(date right + 16)`
  to `x=1424`. Tier 1 fills left first (stack up to 3); tiers 2–4
  fill right first (tier 2/3 up to 120px on single-digit dates,
  96px on two-digit dates, Tamil caption 16–18px; tier 4 pill up
  to 110px, Tamil text 16–18px, max 2 lines). Overflow spills to
  the opposite zone; max 2 items per row per side; never into the
  quote line or ruled frame. Design tokens for zones and sizes
  live in `SDD/design/`.
- `REQ-ICON-009` added. `banner_notes` render beneath the icon
  group or centered under the date block without overlapping
  numerals. Days with `icons: []` render byte-for-byte / visually
  unchanged versus the pre-feature sheet for the same inputs.
- `REQ-ICON-010` added. Implementation verifies densest days
  (`2027-01-15`, `2027-01-16`, `2027-01-17`, `2027-12-11`,
  `2027-04-14`, `2027-10-28`), a single-digit date (`2027-01-01`),
  and a zero-icon day with screenshots; rebuilds all 365
  `web/images/YYYY-MM-DD.webp`; and redeploys
  `https://naalmani.uyil.org`.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
