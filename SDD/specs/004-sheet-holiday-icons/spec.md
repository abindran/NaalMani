---
status: Approved
---

# Spec: Sheet holiday icons

This file holds the proposed contract for 2027 sheet holiday and
observance icons. Follow [workflow](../../_shared/workflow.md).
Shipped behavior lands here only after Deliver.

## Source PRD

`SDD/prd/004-sheet-holiday-icons/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-ICON-001

The system shall record the verified 2027 holiday and observance
icon coverage used by the dataset and renderer: **128** distinct
canonical icons appear across **271** of **365** civil days (**94**
days have none). Per-day icon counts are 0:94, 1:139, 2:89, 3:29,
4:11, and 5:3. Peak days with five icons are `2027-01-16`,
`2027-01-17`, and `2027-12-11`. Eight days carry a `banner_notes`
callout:

| Date | `banner_notes` text |
| --- | --- |
| `2027-01-15` | பொங்கல் வைக்க நல்லநேரம் காலை 09.15 – 10.15 |
| `2027-03-26` | GOOD FRIDAY |
| `2027-04-07` | Happy Ugadi |
| `2027-04-14` | இனிய தமிழ் புத்தாண்டு நல்வாழ்த்துக்கள் |
| `2027-08-03` | ஆடி பெருக்கு |
| `2027-09-15` | அறிஞர் அண்ணா பிறந்த நாள் |
| `2027-10-08` | ஆயுத பூஜை வாழ்த்துக்கள் |
| `2027-10-28` | இனிய தீபாவளி வாழ்த்துக்கள் |

- Given the 2027 day JSON set and the icon catalog
- When coverage is counted
- Then exactly 128 distinct icon ids appear across the year
- Then exactly 271 days have one or more icons and 94 have none
- Then the per-day count histogram matches 0:94, 1:139, 2:89,
  3:29, 4:11, 5:3
- Then `2027-01-16`, `2027-01-17`, and `2027-12-11` each list five
  icons
- Then the eight banner note dates above hold exactly those strings

### REQ-ICON-002

WHEN a 2027 dataset file is read, the system shall expose `icons`
and `banner_notes` in addition to the existing sheet fields.
`icons` is an array of objects
`{ "id", "kind", "render_tier", "tamil_label", "english_label" }`.
`kind` is one of `emblem`, `badge`, or `illustration`.
`render_tier` is one of `tier_1_badge`, `tier_2_observance`,
`tier_3_festival`, or `tier_4_label_badge`. Both labels are
non-empty strings. WHEN a day has no icons, `icons` is `[]`.
WHEN a day has no banner notes, `banner_notes` is `[]`. Icons are
ordered with emblem and badge kinds before illustration kinds, and
within each kind group by `render_tier` ascending (then stable
array order). Existing sheet fields stay unchanged.

- Given `data/2027/2027-01-01.json`
- When the JSON is loaded
- Then `icons` and `banner_notes` keys are present
- Then every prior sheet field used by the renderer is still present
- Given a day with no holiday marks
- When `icons` and `banner_notes` are read
- Then both are empty arrays
- Given a day with both badges and illustrations
- When `icons` is read
- Then every emblem or badge entry appears before every illustration
  entry
- Given any icon entry
- When labels are read
- Then `tamil_label` and `english_label` are non-empty strings

### REQ-ICON-003

The system shall store the master catalog of all 128 canonical
icons at `data/icons/icon_catalog_2027.json`. Each catalog entry
shall include `id`, `kind`, `render_tier`, `tamil_label`,
`english_label`, and `asset` (relative path under `data/icons/` to
the SVG or illustration file, or `null` while a tier-4 id still
renders as a labelled pill). WHEN tests for this feature run, the
system shall prove that every day-file icon `id` exists in the
catalog, that every catalog id used in day files has non-null
non-empty Tamil and English labels on both the catalog and the day
entry, and that date occurrence counts match the verified coverage
in `REQ-ICON-001` (no dangling ids, no missing required days, exact
count parity).

- Given `data/icons/icon_catalog_2027.json` and `data/2027/`
- When catalog drift tests run
- Then every catalog entry has `id`, `kind`, `render_tier`,
  `tamil_label`, `english_label`, and `asset`
- Then every `icons[].id` in every day file is defined in the
  catalog
- Then no day file uses a null or empty `tamil_label` or
  `english_label`
- Then the set of dates and per-day icon counts matches
  `REQ-ICON-001`

### REQ-ICON-004

WHEN a sheet is rendered and the day lists `tier_1_badge` icons,
the system shall draw them as crisp original vector/SVG badge
artwork in the datehead left zone first, sized 44–56px, stacking
vertically up to three badges on dense days. The twelve tier-1
ids are `govt_holiday_emblem`, `tamilnadu_day_emblem`,
`karinaal_sun`, `navami_triangle`, `ashtami_square`,
`karthigai_star`, `amavasai_disc`, `pournami_circle`,
`chandra_darisanam`, `pradosham_nandi`, `ekadashi_icon`, and
`thiruvonam_icon`.

- Given a day whose `icons` include `govt_holiday_emblem` and
  `karinaal_sun`
- When the sheet HTML/CSS for `header.datehead` is built
- Then both badges render as original SVG (or equivalent vector)
  artwork in the left icon zone at 44–56px
- Given `2027-01-16` with three or more tier-1 badges
- When the datehead is shown
- Then at most three badges stack in the left zone before overflow
  rules apply

### REQ-ICON-005

WHEN a sheet is rendered and the day lists `tier_2_observance`
icons, the system shall draw them as crisp original illustrations
in the datehead right zone first. The five tier-2 ids are
`suba_muhurtham`, `sarva_ekadashi`, `pradosham`,
`chathurthi_viratham`, and `sashti_viratham`.

- Given a day whose `icons` include `suba_muhurtham`
- When the datehead is shown
- Then an original observance illustration appears in the right
  icon zone before any spill to the left zone

### REQ-ICON-006

WHEN a sheet is rendered and the day lists `tier_3_festival`
icons, the system shall draw bespoke original illustrations for
these thirty-one major festival and government-holiday ids:
`bhogi`, `thai_pongal`, `maattu_pongal`, `thiruvalluvar_day`,
`uzhavar_thirunal`, `thaipusam`, `republic_day`,
`maha_shivaratri`, `ramzan`, `holi`, `good_friday`, `easter`,
`ugadi`, `ambedkar_birthday`, `tamil_new_year`,
`mahavir_jayanti`, `may_day`, `bakrid`, `muharram`,
`independence_day`, `milad_un_nabi`, `gokulashtami`,
`vinayagar_chaturthi`, `onam`, `gandhi_jayanthi`,
`ayudha_poojai`, `saraswathi_poojai`, `vijayadashami`,
`deepavali`, `thiruvannamalai_karthigai_deepam`, and `christmas`.
IF artwork would be copied from a scraped copyrighted reference
JPEG or clipart pack, THEN the system shall not ship that asset.

- Given a day whose `icons` include `thai_pongal`
- When the datehead is shown
- Then a bespoke original festival illustration is used
- Given the repository icon assets
- When provenance is reviewed
- Then no asset is a scraped copyrighted clipart from the
  reference calendar site
- Given the icon catalog
- When `tier_3_festival` entries are counted
- Then there are exactly thirty-one ids and they match the list
  above

### REQ-ICON-007

WHEN a sheet is rendered and the day lists `tier_4_label_badge`
icons, the system shall draw clean styled Tamil labelled
badges/pills that match the sheet ink/paper palette, up to 110px
wide, with 16–18px Tamil text and at most two lines. A later
upgrade from pill to custom artwork MUST keep the same `id` and
schema.

- Given a day whose only icons are `tier_4_label_badge` entries
- When the datehead is shown
- Then each appears as a Tamil labelled pill using sheet palette
  tokens
- Given a future asset upgrade for one tier-4 id
- When day JSON is read
- Then `id`, `kind`, `render_tier`, and labels remain valid without
  a schema change

### REQ-ICON-008

WHEN icons are placed in `header.datehead` on the 1446×748 sheet,
the system shall keep Gregorian date numerals at 286px, hyphens at
156px, and their colors and centering unchanged. Icons MUST keep a
minimum 16px clearance from the date numeral block. The left icon
zone runs from `x=22` to `(date left - 16)`. The right icon zone
runs from `(date right + 16)` to `x=1424`. Tier-1 badges fill the
left zone first. Tiers 2–4 fill the right zone first, drawn in
`render_tier` order (`tier_2_observance`, then `tier_3_festival`,
then `tier_4_label_badge`) and then by array order within a tier:
tier 2/3 illustrations are up to 120px wide on single-digit dates
and 96px on two-digit dates, with a 16–18px Tamil caption; tier-4
pills are up to 110px wide. Overflow spills to the opposite zone.
Each side holds at most two items per row. Icons MUST NOT extend
into the quote line or the ruled frame. Zone and size values MUST
come from `SDD/design/tokens/sheet.json` and the narrative in
`SDD/design/DESIGN.md`.

- Given any day with icons
- When the datehead layout is measured
- Then date numeral and hyphen token sizes are unchanged from the
  pre-feature print tokens
- Then every icon stays at least 16px clear of the date numerals
- Then no icon overlaps the quote or the ruled frame
- Given a single-digit Gregorian day such as `2027-01-01`
- When a tier-2 or tier-3 illustration is shown
- Then its width is at most 120px
- Given a two-digit Gregorian day such as `2027-10-28`
- When a tier-2 or tier-3 illustration is shown
- Then its width is at most 96px

### REQ-ICON-009

WHEN `banner_notes` is non-empty, the system shall render each
note beneath the icon group when icons are present, otherwise
centered under the date block, without overlapping date numerals.
IF `icons` is empty, THEN the rendered sheet for that day SHALL be
visually unchanged versus the same day inputs before this feature
(byte-for-byte for identical capture settings where the pipeline is
deterministic).

- Given `2027-01-15` with icons and its Pongal banner note
- When the sheet is rendered
- Then the banner text sits under the icon group without covering
  numerals
- Given a day with `banner_notes` and `icons: []`
- When the sheet is rendered
- Then the banner text is centered under the date block without
  covering numerals
- Given a day with `icons: []` and `banner_notes: []`
- When the sheet is rendered with the same capture settings as
  before this feature
- Then the output matches the pre-feature sheet for that day

### REQ-ICON-010

WHEN this feature is implemented, the system shall capture
verification screenshots for `2027-01-15`, `2027-01-16`,
`2027-01-17`, `2027-12-11`, `2027-04-14`, `2027-10-28`, the
single-digit date `2027-01-01`, and at least one zero-icon day;
rebuild all 365 `web/images/YYYY-MM-DD.webp` files; and redeploy
`https://naalmani.uyil.org`.

- Given the implementation branch after icon rendering lands
- When visual verification runs
- Then screenshots exist for the densest days, a single-digit date,
  and a zero-icon day
- When `naalmani build-web` (or the documented image rebuild) runs
- Then all 365 WebP files under `web/images/` are regenerated
- When deploy completes
- Then `https://naalmani.uyil.org` serves the rebuilt images

## Out of scope

Scraped copyrighted clipart. Ephemeris festival computation. Years
other than 2027. Changes to panchangam, rasi, quote, or ruled-frame
bands. Changing date numeral typography or colors. Replacing every
tier-4 pill with custom art in v1.

## Open questions

None. Coverage counts, banner strings, tier lists, and datehead
geometry were verified with the owner before this draft.

`status` values and transitions: [workflow](../../_shared/workflow.md).
