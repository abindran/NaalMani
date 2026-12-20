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

Logo count is `len(icons) + len(banner_notes)`. WHEN logo count is
exactly 1, the system shall keep horizontal `D-M-YYYY` beside the
single mark per `SDD/specs/008-single-logo-horizontal-year/spec.md`
(`REQ-HEAD-001`, `REQ-HEAD-002`) — no vertical year stack. WHEN
logo count is 2 or more, the system shall render
`header.datehead` in the classic Tamil daily calendar banner layout.
Left: bold `DD-M` numerals (day vermilion, hyphen near-black, month
temple green) with no trailing hyphen after the month. Far right:
the four year digits stacked vertically top-to-bottom in primary
navy. Center: an open 2D artwork canvas whose left edge sits
tightly after the actual `DD-M` character width plus ~20px breath,
and whose right edge sits ~20px before the stacked year, spanning
the full available banner height above the motto. Icons live only
on that canvas in a **tiered editorial composition** (not one
baseline, not corner-bunched):

- **Density scale** (on multi-logo days: 2 icons = roomy, 3–4 =
  mid, 5+ = dense): art and captions grow when a day has fewer
  marks so the canvas stays visually full.
- **Micro-badges** (`tier_1_badge`): roomy 78–90px / mid 58–68px /
  dense 52–60px art + matching 14–17px bold Tamil caption, 4px
  pair gap; tuck into the left optical pocket near `DD-M` when
  heroes are also present.
- **Observance** (`tier_2_observance`): unboxed roomy 105–120px /
  mid 85–98px / dense 76–88px art + 15–18px caption, 4px pair gap;
  sit in the central hero field with gentle vertical stagger.
- **Hero festival** (`tier_3_festival`): unboxed roomy 130–145px /
  mid 115–130px / dense 98–112px art + 16–20px caption, 4px pair
  gap; command the broad central field. SVG viewBoxes are
  tight-cropped so visible ink fills the art box.
- **Label pills** (`tier_4_label_badge`): 15–20px bold Tamil,
  parchment fill, 2px navy border, generous padding, up to 260px /
  two lines; balance in the right/lower pocket near the year.
- Items MUST span roughly 88–95% of the canvas width and use the
  full banner height so no empty gulf larger than ~80px sits beside
  `DD-M` or `2027`. Item-to-item clearance 14–22px. Placement is
  seeded from the ISO date (`sha256`) for organic micro-offsets
  inside each pocket. Every icon+caption box MUST stay in-bounds
  and MUST NOT overlap any other icon, `banner_note`, `DD-M`,
  stacked year, motto, or ruled frame. Captions MUST NOT use
  `overflow: hidden`, `text-overflow: ellipsis`, or line-clamp.
  Tokens come from `SDD/design/tokens/sheet.json` and
  `SDD/design/DESIGN.md`.

- Given `2027-01-15` with micro-badges, a hero festival, and a note
- When the datehead is shown
- Then micro-badges sit near `DD-M`, the hero commands the center,
  and the note balances on the right without overlaps
- Given the same ISO date rendered twice
- When icon positions are compared
- Then left/top coordinates match exactly
- Given `2027-01-16` with five icons
- When the canvas is shown
- Then items span width and height with tiered scale and zero
  mutual overlap
- Given a tier-2 or tier-3 illustration
- When it is drawn
- Then it has no white rectangular frame/card behind the art

### REQ-ICON-009

WHEN `banner_notes` is non-empty on a classic-banner day, the
system shall place each note as a bold stacked editorial callout
(maroon/crimson, 19–21px, line-height ~1.25, max-width
190–240px, 2–4 centered lines) filling the open right column
beside the hero artwork on single-hero days, or as a lower strip
when four or more icons already span the upper canvas. Placement
is seeded with the same ISO date and MUST NOT touch numerals or
icons. IF both `icons` and `banner_notes` are empty, THEN the
datehead SHALL keep the pre-feature centered horizontal
`D-M-YYYY` layout and the rendered sheet SHALL be visually
unchanged versus the same day inputs before this feature
(byte-for-byte for identical capture settings where the pipeline
is deterministic).

- Given `2027-01-15` with icons and its Pongal banner note
- When the sheet is rendered
- Then the note sits as a compact stacked callout without covering
  numerals or icons
- Given a day with exactly one `banner_notes` entry and `icons: []`
- When the sheet is rendered
- Then the single-logo horizontal `D-M-YYYY` datehead is used (see
  `REQ-HEAD-001`) and the note sits beside the date without
  covering numerals
- Given a day with `icons: []` and `banner_notes: []`
- When the sheet is rendered with the same capture settings as
  before this feature
- Then the output matches the pre-feature centered `D-M-YYYY`
  sheet for that day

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
