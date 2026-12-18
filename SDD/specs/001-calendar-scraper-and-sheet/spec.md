---
status: Delivered
---

# Spec: Calendar scraper and sheet

This file records the behavior implemented for the daily scraper
and the tear-off sheet. Follow [workflow](../../_shared/workflow.md).

## Source PRD

`SDD/prd/001-calendar-scraper-and-sheet/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-CAL-001

WHEN a civil date is requested, the system shall build
`tamil_daily_calendar.php` with `day` unpadded, `month` zero-padded,
`year`, and `Submit=Submit`.

- Given 1 January 2027
- When the page URL is built
- Then it contains `day=1`, `month=01`, `year=2027`, and `Submit=Submit`

### REQ-CAL-002

WHEN a civil date is requested, the system shall name the sheet
image `{year}/{day}{month:02d}{year}.jpg` and record whether that
path is on the page.

- Given 1 January 2027
- When the image path is built
- Then the path is `2027/1012027.jpg`
- Given the saved page for that URL
- When it is parsed
- Then `sheet_image.found_on_page` is true

### REQ-CAL-003

IF the HTML table heading is not the requested date, THEN the
system shall set `panchangam` to null and keep the table under
`server_today`.

- Given the saved page whose table heading is 18 December 2026
- When it is parsed for 1 January 2027
- Then `panchangam` is null and `server_today.date` is `2026-12-18`

### REQ-CAL-004

WHEN the HTML table heading is the requested date, the system
shall put the parsed fields in `panchangam`.

- Given a page whose heading is 1 January 2027 Friday
- When it is parsed for that date
- Then `panchangam.tamil_date.day` is 17 and the Tamil month is மார்கழி

### REQ-CAL-005

WHEN the HTML table is present, the system shall keep Date, Today,
Nalla Neram, Gowri Nalla Neram, Raahu Kaalam, Yemagandam, Kuligai,
Soolam, Parigaram, Chandirashtamam, Naal, Lagnam, Sun Rise,
Sraardha Thithi, Thithi, Star, and Subakariyam as separate fields.

- Given the saved 18 December 2026 table
- When the fields are read
- Then Nalla Neram morning is `09:15 - 10:15` and Gowri morning is `12:15 - 01:15`
- Then Soolam Tamil is மேற்கு and its English is Merkku

### REQ-CAL-006

The system shall derive the English weekday, the Tamil weekday,
the English month, and the Tamil spelling of that English month
from the civil date, and shall mark those four as derived.

- Given 1 January 2027
- When the page is parsed
- Then `weekday_ta` is வெள்ளி and `month_ta` is ஜனவரி

### REQ-CAL-007

WHEN a scrape document is turned into a sheet, the system shall
copy fields from `panchangam` only.

- Given a scrape whose table is 18 December 2026 and whose request is 1 January 2027
- When the sheet is built
- Then the Tamil day and Nalla Neram are empty and the summary does not contain நவமி
- Given a scrape whose table matches 1 January 2027
- When the sheet is built
- Then the Tamil month is மார்கழி and the sunrise strip starts with `சூ.உ.`

### REQ-CAL-008

WHEN a sheet is rendered to HTML, the system shall set `lang="ta"`,
load Noto Sans Tamil, and escape text.

- Given the 1 January 2027 layout specimen
- When HTML is built
- Then the page contains the quote and does not contain the text `>None<`
- Given a note `a < b & c`
- When HTML is built
- Then the note is escaped
- Given a date that is not `YYYY-MM-DD`
- When HTML is built
- Then rendering is rejected

### REQ-CAL-009

WHEN Chrome and the Noto fonts are available, the system shall
write a PNG whose pixel size is the token sheet size times the scale.

- Given the layout specimen and scale 2
- When the PNG is rendered
- Then the file is a PNG at least the token sheet size times the scale

### REQ-CAL-010

The system shall include the site limitations in every scrape
document, including that the HTML table does not follow the
requested date and that a JPEG without the site Referer redirects
to `NoHotLinking.jpg`.

- Given the saved page
- When it is parsed
- Then the limitations mention the HTML table and `NoHotLinking`
- Then `quote` and `hijri` are listed as absent from the HTML

### REQ-CAL-011

IF a sheet field is missing, THEN the system shall keep the
surrounding labels and shall not print `None`.

- Given a sheet with only the civil date, weekday, month, and a note
- When HTML is built
- Then கௌரி நல்ல நேரம், சந்திராஷ்டமம், and மேஷம் are present
- Then the note is escaped and `None` is not printed

### REQ-CAL-012

The system shall take sheet colors and lengths from
`SDD/design/tokens/sheet.json`, and the stylesheet shall not
contain a hex color.

- Given the token file and `DESIGN.md`
- When HTML is built
- Then the page contains the token marigold and primary colors
- Then `naalmani/sheet.css` contains no `#`

## Out of scope

Computing a panchangam. Optical character recognition of the JPEG.
Rasi palan images. A hosted site.

## Open questions

None.

`status` values and transitions: [workflow](../../_shared/workflow.md).
