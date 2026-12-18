---
status: Delivered
---

# Spec: 2027 calendar dataset

This file records the behavior implemented for the 2027 Tamil
daily sheet dataset. Follow [workflow](../../_shared/workflow.md).

## Source PRD

`SDD/prd/002-2027-calendar-dataset/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-DATA-001

The system shall store one UTF-8 JSON sheet document for each
civil day of 2027 at `data/2027/YYYY-MM-DD.json`.

- Given the repository tree
- When the 2027 dataset is listed
- Then it contains exactly 365 files named `2027-01-01.json`
  through `2027-12-31.json`

### REQ-DATA-002

WHEN a 2027 dataset file is read, the system shall expose a sheet
document whose `date` matches the file name and whose required
fields are present for the renderer. A field may be null when the
printed sheet omits that region.

- Given `data/2027/2027-03-15.json`
- When the JSON is loaded
- Then `date` is `2027-03-15`
- Then the document includes `weekday_ta`, `month_ta`, `quote`,
  `tamil`, `hijri`, `summary`, `strip`, `gowri_nalla_neram`,
  `nalla_neram`, `soolam`, `parigaram`, `karanam`,
  `raahu_kaalam`, `kuligai`, `yemagandam`, `note`, `rasi_palan`,
  `chandirashtamam`, and `rasi_chart`
- Given a day whose printed sheet has no quote
- When that file is loaded
- Then `quote` may be null and the renderer still accepts the
  document

### REQ-DATA-003

WHEN a 2027 dataset file is read, the system shall provide
non-empty text for every Tamil rasi label in `rasi_palan`.

- Given any file under `data/2027/`
- When `rasi_palan` is read
- Then it has keys மேஷம், ரிஷபம், மிதுனம், கடகம், சிம்மம்,
  கன்னி, துலாம், விருச்சி, தனுசு, மகரம், கும்பம், and மீனம்
- Then each value is a non-empty string

### REQ-DATA-004

WHEN a 2027 dataset file is read, the system shall place all
eight planet abbreviations in `rasi_chart`, keep Rahu and Ketu
six signs apart, and separate multiple planets in one cell with
newlines only.

- Given any file under `data/2027/`
- When `rasi_chart` is read
- Then the cells together contain exactly சூ, செ, பு, வி, சு,
  சனி, ரா, and கே once each
- Then the sign that holds ரா and the sign that holds கே differ
  by six positions in the South Indian sign order
- Then no cell contains a space or a concatenated planet pair
  such as `சுபு`

### REQ-DATA-005

WHEN a sample day from the 2027 dataset is rendered to HTML, the
system shall accept the document without raising.

- Given `data/2027/2027-01-01.json`, `data/2027/2027-06-15.json`,
  and `data/2027/2027-12-31.json`
- When each is passed through `document_to_sheet` and `build_html`
- Then HTML is returned and no render error is raised

## Out of scope

Ephemeris computation. OCR. Other calendar years. Changes to
scrape URL building or sheet CSS.

## Open questions

None.

`status` values and transitions: [workflow](../../_shared/workflow.md).
