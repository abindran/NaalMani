---
status: Approved
---

# Spec: Monthly calendar sheets

This file holds the proposed contract for 2027 printable Tamil
monthly calendar sheets. Follow [workflow](../../_shared/workflow.md).
Shipped behavior lands here only after Deliver.

## Source PRD

`SDD/prd/005-monthly-calendar-sheets/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-MONTH-001

The system shall derive every monthly sheet for `2027-01` through
`2027-12` deterministically from `data/2027/YYYY-MM-DD.json` and
`data/icons/icon_catalog_2027.json`, using each day's existing
`icons` array from feature `004`. IF a field needed for the monthly
sheet is absent on a day, THEN that cell or digest entry stays empty
— the system shall not invent festivals, virathams, Hijri months, or
Tamil dates. The same inputs SHALL produce the same output bytes.
Manual per-month hardcoding of dates, labels, icon placements, or
footer lists is forbidden.

- Given `data/2027/` with 365 day JSON files and the icon catalog
- When monthly sheets for all twelve months are built twice
- Then both runs emit identical PNG and WebP bytes for each month
- Given any month
- When cell labels and footer digests are inspected
- Then every festival, holiday, and viratham entry resolves to a day
  JSON field and/or a catalog id present on that civil date
- Given the monthly renderer sources
- When searched for hardcoded per-month festival tables
- Then none exist

### REQ-MONTH-002

WHEN a monthly sheet is rendered, the system shall use the warm-paper
Tamil wall-calendar palette and landscape print geometry from
`SDD/design/DESIGN.md` and `SDD/design/tokens/sheet.json`:

| Role | Token | Value |
| --- | --- | --- |
| Paper ground | `color.paper` | `#FBF4E6` |
| Sundays, govt emblems & Tier-3 festivals | `color.vermilion` | `#C4352A` |
| Tamil dates | `color.templeGreen` | `#085C34` |
| Borders / body ink | `color.primary` | `#1B2A6B` |
| Gold accents | `color.marigold` | `#F6C85A` |
| Inner cell fill | `color.surface` | `#FFFDF8` |

The locked landscape raster is either `1600×1131` or `1800×1272`
CSS pixels (A4 landscape proportion ≈ √2), chosen once in the design
tokens as `monthlySheetWidth` × `monthlySheetHeight`. All colors,
type sizes, and spacings for the monthly sheet MUST come from those
tokens — no hard-coded lengths in the monthly stylesheet.

- Given `SDD/design/tokens/sheet.json`
- When monthly spacing tokens are read
- Then `monthlySheetWidth` and `monthlySheetHeight` are set to one of
  the locked pairs above and match the rendered viewport
- Given a rendered monthly sheet
- When colors are sampled against the design tokens
- Then paper, vermilion, temple green, primary, and marigold match
  the table above

### REQ-MONTH-003

WHEN a monthly sheet for Gregorian month `YYYY-MM` is rendered, the
system shall print a centered header banner that includes:

1. Tamil month name + year in primary indigo (`#1B2A6B`) and English
   month name + year in vermilion (`#C4352A`) on one line, e.g.
   `ஜனவரி 2027 · JANUARY 2027` (Tamil month name from `month_ta` on
   days of that month; English from the civil month).
2. The Tamil year(s) spanned that month with the dual Tamil solar
   months spanned in temple green (`#085C34`), e.g.
   `ஸ்ரீ பராபவ · மார்கழி – தை` (or both Tamil years when a Tamil new
   year falls inside the month, as in April 2027: `பராபவ` /
   `பிலவங்க` with `பங்குனி – சித்திரை`), then a `|` separator, then
   the Hijri month name(s) spanned in primary indigo by days that
   carry a non-null `hijri.month` in that Gregorian month.
3. A marigold (`#F6C85A`) hairline rule under the banner.

Header values are computed by scanning that month's day JSON only.

- Given January 2027 day files
- When the monthly header is built
- Then it shows centered `ஜனவரி 2027` (indigo) and `JANUARY 2027`
  (vermilion)
- Then it shows temple-green Tamil year `பராபவ` with Tamil months
  `மார்கழி` and `தை`, then `|`, then indigo Hijri months `ரஜப்` and
  `ஷஃபான்`
- Given April 2027 day files
- When the monthly header is built
- Then both Tamil years `பராபவ` and `பிலவங்க` appear with Tamil
  months `பங்குனி` and `சித்திரை`

### REQ-MONTH-004

WHEN a monthly sheet is rendered, the system shall draw a 7-column
Sunday–Saturday grid for that Gregorian month. Leading and trailing
cells outside the month stay empty (ruled or blank per the layout
spec) and do not invent another month's dates. The grid SHALL use
exactly as many week rows as the civil month requires under a
Sunday-first week:

| Month | Week rows (2027) |
| --- | --- |
| Jan, May, Oct | 6 |
| Feb, Mar, Apr, Jun, Jul, Aug, Sep, Nov, Dec | 5 |

IF a month needs only 5 rows, THEN the sheet shall not reserve a
sixth empty week row that bloats the layout. IF a month needs 6
rows, THEN all six rows fit inside the locked raster with no
overflow and no clipped cell content.

- Given January 2027 (starts Friday)
- When the grid is built
- Then it has exactly 6 week rows and columns Sun…Sat
- Given February 2027 (starts Monday)
- When the grid is built
- Then it has exactly 5 week rows
- Given May 2027 and October 2027
- When the grid is built
- Then each has exactly 6 week rows with no cell overflow

### REQ-MONTH-005

WHEN a grid cell is populated for civil date `YYYY-MM-DD`, the
system shall show:

1. **English date numeral** — bold Gregorian day-of-month. Vermilion
   when the weekday is Sunday (`ஞாயிறு`), or the day's `icons`
   include `govt_holiday_emblem`, or the day's `icons` include any
   `tier_3_festival` entry; otherwise primary indigo. Do not read
   summary prose for color.
2. **Tamil date** — temple-green Tamil day number from
   `tamil.day`. On Gregorian day 1 of the month, and on every Tamil
   day 1 changeover inside the month, a temple-green Tamil month
   badge (`tamil.month`, e.g. `மார்கழி`, `தை`) prints with the Tamil
   day so the changeover is readable without a separate legend.
3. **Observance mini-icons** — compact original SVGs reused from
   `004` Tier 1–2 assets for ids present that day among:
   `amavasai_disc`, `pournami_circle`, `pradosham_nandi` /
   `pradosham`, `ekadashi_icon` / `sarva_ekadashi`, `karthigai_star`,
   `ashtami_square`, `navami_triangle`, `suba_muhurtham`,
   `karinaal_sun`, `govt_holiday_emblem`, plus Tier-2
   `chathurthi_viratham` and `sashti_viratham` when present.
4. **Adaptive observance writing (owner rule)** — for each Tier 1–2
   mini-icon (and Tier-4 observance labels when present), WHEN the
   cell has comfortable free space, THEN render the Tamil name
   alongside the symbol inside the day cell (e.g. icon +
   `சர்வ ஏகாதசி`, icon + `பிரதோஷம்`). WHEN the cell is busy
   (single-festival with Tier-3 art + festival label, or
   multi-festival stacked labels), THEN prioritize festival content
   and show **symbols only** in the top-right corner — no extra
   observance writing. Never invent labels; use catalog /
   day-JSON `tamil_label` only.
5. **Compact daily panchangam (plain / roomy cells)** — WHEN the
   cell is plain (or otherwise has ample remaining space after
   observance writing), THEN fill the open middle with two subtle
   secondary lines: primary **nakshatra** name and primary **tithi**
   name derived from that day's JSON (`summary[0]` nakshatra match;
   cleaned `strip.thithi` without time ranges). WHEN the cell is a
   festival layout or crowded with multiple observance labels, THEN
   omit both panchangam lines automatically. Hierarchy: English
   date + festival labels boldest; observance writing crisp medium;
   tithi/nakshatra muted secondary.
6. **Cell layout by festival count** (Tier-3 festival icons only;
   prefer each entry's `tamil_label`):
   - **Plain** (zero Tier-3): English date top-left; adaptive
     observance rows and/or top-right symbols; optional subtle
     tithi/nakshatra; Tamil date bottom-right.
   - **Single festival** (exactly one Tier-3): Tamil date tucked
     under the English date on the left; small Tier-3 festival
     illustration centered above the Tamil festival label;
     Tier 1–2 as top-right symbols only (no observance writing).
   - **Multi festival** (two or more Tier-3): show up to two stacked
     Tamil festival labels with zero clipping/overlap; omit Tier-3
     art; Tier 1–2 as top-right symbols only.
7. Labels MUST not clip or ellipsize; IF space is insufficient on a
   dense 6-row month, THEN omit secondary mini-icons first, then
   drop panchangam lines, then drop observance writing (keep
   symbols), never cut Tamil glyph shapes mid-character.

Empty `icons` days still show English + Tamil dates and, when
derivable, the subtle tithi/nakshatra pair (plain layout).

The weekday header band is marigold with Sunday (`ஞாயிறு`) in deep
vermilion (`#8E1E16`, AA on marigold) and other weekday names in
indigo.

- Given `2027-01-03` (Sarva Ekadashi, Sunday)
- When its cell is rendered
- Then it shows the Ekadashi symbol with Tamil `சர்வ ஏகாதசி` and
  subtle nakshatra/tithi lines without clipping
- Given `2027-01-20` (Pradosham + Suba Muhurtham)
- When its cell is rendered
- Then both symbols appear with their Tamil names when space
  allows; panchangam may drop if crowded
- Given `2027-01-15` (Thai Pongal, govt holiday, Ashtami, Karinaal)
- When its cell is rendered
- Then the English date is vermilion, Tamil day `1` shows with
  month badge `தை`, mini-icons are symbols-only (no observance
  writing beside them), Tier-3 art is present, and the festival
  label is `தைப்பொங்கல்` without clipping
- Given `2027-01-16` (Maattu Pongal + Thiruvalluvar Day)
- When its cell is rendered
- Then two stacked Tamil festival labels appear, Tier-3 art is
  omitted, mini-icons are symbols-only, and nothing clips or
  overlaps
- Given `2027-05-01` (May Day / govt holiday with emblem)
- When its cell is rendered
- Then the English date is vermilion and a government-holiday mark
  or festival label is present
- Given `2027-12-25` (Christmas `tier_3_festival`, Saturday)
- When its cell is rendered
- Then the English date is vermilion from the festival icon rule
  without reading summary prose
- Given a day with `icons: []`
- When its cell is rendered
- Then English and Tamil dates appear, with subtle tithi/nakshatra
  when those fields can be derived

### REQ-MONTH-006

WHEN the monthly footer is built, the system shall auto-compute the
**பண்டிகைகள் & அரசு விடுமுறைகள்** list for that Gregorian month:
every civil date whose `icons` include a `tier_3_festival` entry
and/or `govt_holiday_emblem` (or equivalent government-holiday
mark), sorted by date ascending, each line showing the Gregorian
day number and the Tamil label. Days that carry
`govt_holiday_emblem` also show an `அரசு விடுமுறை` pill tag. Days
with neither festival nor government-holiday icons are omitted. The
list is derived only from that month's day JSON — never
hand-authored per month.

- Given January 2027
- When the festivals digest is computed
- Then it includes Pongal-week and Republic Day entries present in
  day `icons`, each with date + Tamil name, and government-holiday
  days show the `அரசு விடுமுறை` pill
- Given February 2027 (no government holidays in the dataset)
- When the festivals digest is computed
- Then it lists only festival icons present that month, not invented
  holidays

### REQ-MONTH-007

WHEN the monthly footer is built, the system shall auto-compute the
**விரத & சுப நாட்கள்** digest for that month from day `icons`,
grouping dates under these labels when the matching icon ids appear:

| Digest label | Icon ids (any present) |
| --- | --- |
| சுப முகூர்த்தம் | `suba_muhurtham` |
| அமாவாசை | `amavasai_disc` |
| பௌர்ணமி | `pournami_circle` |
| பிரதோஷம் | `pradosham_nandi`, `pradosham` |
| ஏகாதசி | `ekadashi_icon`, `sarva_ekadashi` |
| கார்த்திகை | `karthigai_star` |
| சஷ்டி | `sashti_viratham` |
| சதுர்த்தி | `chathurthi_viratham` |
| கரிநாள் | `karinaal_sun` |

Empty groups are omitted. The footer also prints **குறியீடுகள்** —
a compact symbol legend for the Tier 1–2 mini-icons actually used on
that month's grid (icon + Tamil name), crisp and unclipped, so a
printed sheet stays self-explanatory.

- Given a month that contains Amavasai and Suba Muhurtham days
- When the viratham digest is built
- Then those groups list the matching Gregorian dates only
- Given a month that never uses `navami_triangle`
- When the symbol legend is built
- Then Navami is absent from the legend

### REQ-MONTH-008

WHEN `python3 -m naalmani.monthly_render` runs, the system shall
write, for each month `2027-01`…`2027-12`:

- a printable PNG at the locked landscape raster size, and
- a web-optimized WebP at `web/monthly/2027-MM.webp`.

Output is deterministic for the same inputs. The module boundary is
`naalmani/monthly.py` with template `naalmani/templates/monthly.html`
and stylesheet `naalmani/monthly.css` (tokens emitted from
`SDD/design/tokens/sheet.json`). Daily sheet rendering
(`naalmani/render.py`) stays unchanged.

- Given `data/2027/` and the icon catalog
- When `python3 -m naalmani.monthly_render` completes
- Then `web/monthly/2027-01.webp` through `web/monthly/2027-12.webp`
  exist
- Then twelve printable PNGs exist at the locked width×height
- Given identical inputs
- When the command runs twice
- Then corresponding outputs are byte-identical

### REQ-MONTH-009

WHEN the public site is regenerated, the system shall extend the
existing web shell so visitors can switch between தினசரி (Daily)
and மாதாந்திரம் (Monthly) views without leaving `naalmani.uyil.org`.
WHILE Monthly view is active, the system shall show the pre-rendered
month image from `/monthly/2027-MM.webp`, provide previous/next month
controls, a month picker covering `2027-01`…`2027-12`, and
download/print actions for the current month. Deep links SHALL open
Monthly view for a given month via `#monthly/2027-MM` or
`?view=monthly&month=2027-MM`. Daily view behavior from feature
`003` remains intact. Implementation updates
`naalmani/web_build.py` and `web/assets/site.js` /
`web/assets/site.css` (no heavy framework).

- Given the deployed site after this feature
- When a visitor selects மாதாந்திரம்
- Then they can browse all twelve months with prev/next and a picker
- Given `#monthly/2027-10` or `?view=monthly&month=2027-10`
- When the page loads with JavaScript
- Then October 2027's monthly sheet is shown
- Given Daily view
- When Prev/Next day and the date picker are used
- Then behavior matches the shipped `003` contract

### REQ-MONTH-010

WHEN this feature is implemented, the system shall pass these quality
gates before owner merge:

1. `npx @google/design.md lint SDD/design/DESIGN.md` — 0 errors, 0
   warnings.
2. `ruff check naalmani tests` — zero warnings.
3. Full unit tests under `tests/` tagged `REQ-MONTH-*` covering all
   twelve months: 5-row vs 6-row grids, Tamil month changeovers,
   festival and viratham rollups, and zero text overflow / clipping
   in rendered markup for dense months.
4. Visual screenshot inspection of all three 6-row months
   (`2027-01`, `2027-05`, `2027-10`) and dense 5-row December
   (`2027-12`).

- Given the implementation branch
- When design.md lint, ruff, and monthly unit tests run
- Then each gate passes
- When screenshots for Jan, May, Oct (6-row) and Dec 2027 (dense
  5-row) are reviewed
- Then header, grid, mini-icons, labels, and footer digests are
  legible with no overflow

## Out of scope

Interactive scheduling or event editing. Years other than 2027.
Ephemeris computation. Redesign of the daily tear-off sheet.
Scraped copyrighted monthly artwork. Per-month manual hardcoding.
Recreating full daily tear-off bands (quote, neram grid, rasi
chart) inside monthly cells — compact tithi/nakshatra lines only.

## Open questions

None. Landscape raster is locked at `1800×1272` in
`SDD/design/tokens/sheet.json` (`monthlySheetWidth` /
`monthlySheetHeight`).

`status` values and transitions: [workflow](../../_shared/workflow.md).
