---
status: Approved
---

# Spec: Printable 2027 monthly PDF

This file holds the proposed contract for the 2027 printable monthly
PDF bundle and download CTAs. Follow
[workflow](../../_shared/workflow.md). Shipped behavior lands here
only after Deliver.

## Source PRD

`SDD/prd/007-printable-2027-pdf/prd.md`

## Requirements

Follow [requirements format](../../_shared/requirements-format.md).

### REQ-PDF-001

The system shall build one printable PDF that contains exactly twelve
pages, one per Gregorian month `2027-01` through `2027-12` in
calendar order, each page derived from that month's refined monthly
sheet raster (`web/monthly/2027-MM.webp` or an equivalent printable
PNG produced by `naalmani.monthly_render`). IF a required monthly
raster is missing, THEN the build shall fail — the system shall not
invent a substitute page. The same twelve input rasters SHALL produce
the same PDF bytes.

- Given the twelve refined monthly sheet rasters for 2027
- When the PDF is built twice with identical inputs
- Then both runs emit byte-identical PDF files
- Then the PDF has exactly 12 pages in order January…December
- Given any missing `2027-MM` raster among the twelve
- When the PDF build runs
- Then it fails without writing a partial substitute bundle

### REQ-PDF-002

WHEN the PDF is built, the system shall set every page's MediaBox to
exact A4 landscape: width `297mm` and height `210mm` (PDF points
`297×72/25.4` by `210×72/25.4`). Each page SHALL embed that month's
refined monthly raster (locked `1800×1272` from feature `005`) scaled
onto a **300 DPI A4 landscape pixel grid**
(`round(297/25.4×300)` × `round(210/25.4×300)` = `3508×2480`) before
JPEG embedding so the PDF page is print-sized; source artwork remains
the `005` raster (no redesign). Orientation is landscape on every
page.

- Given a generated PDF
- When each page MediaBox is read
- Then width equals A4 landscape width and height equals A4
  landscape height within floating-point tolerance of PDF writers
- Given page 1 and page 4
- When inspected
- Then they show January 2027 and April 2027 monthly sheets
  respectively, landscape, edge-to-edge on the page

### REQ-PDF-003

WHEN the PDF is written, the system shall set document metadata:

| Field | Value |
| --- | --- |
| Title | `NaalMani 2027 Tamil Monthly Calendar` |
| Creator | `NaalMani` |
| CreationDate / ModDate | `D:20270101000000Z` (fixed) |

JPEG embedding SHALL use quality `80`, `optimize=False`,
`progressive=False`, `subsampling=0`. Rebuilds with identical input
rasters SHALL be byte-identical (no wall-clock timestamps).

- Given a generated PDF
- When Info / metadata is read
- Then Title is `NaalMani 2027 Tamil Monthly Calendar`
- Then Creator is `NaalMani`
- Given identical inputs built on two different clock times
- When PDF bytes are compared
- Then the files are identical

### REQ-PDF-004

WHEN the PDF build completes successfully, the system shall write the
committed static artifact at
`web/downloads/naalmani-2027-monthly.pdf`. The file size SHALL be
strictly less than Cloudflare Workers Static Assets' **25 MiB**
single-asset limit (`25 × 1024 × 1024` bytes). Under the locked JPEG
settings in `REQ-PDF-003`, the file size SHALL also be at or under
**12 MB** (`12 × 1000 × 1000` bytes) so mobile downloads stay
practical.

- Given a successful PDF build
- When `web/downloads/naalmani-2027-monthly.pdf` is inspected
- Then the file exists
- Then its size is `< 25 MiB`
- Then its size is `≤ 12 MB`

### REQ-PDF-005

WHEN `python3 -m naalmani.monthly_pdf` runs, the system shall generate
the twelve-page PDF from the monthly rasters under the repository
(default output `web/downloads/naalmani-2027-monthly.pdf`). An
optional `--output` path SHALL override the destination. The
`naalmani` CLI SHALL expose a thin `render-monthly-pdf` subcommand
wrapping the same entry point. Module boundary:
`naalmani/monthly_pdf.py` (plus `__main__` module path).

- Given the twelve monthly WebP (or PNG) rasters
- When `python3 -m naalmani.monthly_pdf` completes
- Then `web/downloads/naalmani-2027-monthly.pdf` exists and meets
  `REQ-PDF-001`…`004`
- Given `--output /tmp/custom.pdf`
- When the command completes
- Then `/tmp/custom.pdf` is written

### REQ-PDF-006

WHEN the public site is regenerated, the system shall expose a
Sivakasi-styled download control labeled
**2027 PDF பதிவிறக்கு (12 மாதங்கள்)** that links to
`/downloads/naalmani-2027-monthly.pdf` with
`download="naalmani-2027-monthly.pdf"` on:

1. Every monthly sheet page `/monthly/2027-MM/` in the sheet action
   bar alongside Download WebP / Print / Share. This amends the
   monthly action bar from feature `006` (`REQ-POLISH-002` three
   controls) by adding this fourth PDF control on monthly pages
   only; daily pages keep the three-control bar.
2. The `/monthly/index.html` fallback landing (visible without
   relying on the JS redirect alone).
3. `/holidays/` and `/muhurtham/` directory pages as a crisp CTA
   banner or footer link.

Colors and type SHALL come from `SDD/design/` tokens. The control
MUST NOT break existing action-bar layout on desktop or mobile.

- Given `web/monthly/2027-01/index.html`
- When the markup is read
- Then it contains an `<a>` with
  `href="/downloads/naalmani-2027-monthly.pdf"` and
  `download="naalmani-2027-monthly.pdf"` and the Tamil PDF label
- Given `web/monthly/index.html`, `web/holidays/index.html`, and
  `web/muhurtham/index.html`
- When each is read
- Then each includes the same PDF download href and download
  filename
- Given monthly action-bar layout after the change
- When viewed at desktop and mobile widths
- Then WebP download, Print, Share, and the PDF control remain
  usable without overflow regressions

### REQ-PDF-007

WHEN this feature is implemented, the system shall pass these quality
gates before owner merge:

1. `npx @google/design.md lint SDD/design/DESIGN.md` — 0 errors, 0
   warnings.
2. `ruff check naalmani tests` — zero warnings.
3. Unit/integration tests under `tests/` tagged `REQ-PDF-*` covering
   page count, A4 landscape geometry, file-size limit, metadata,
   determinism, CLI output path, and PDF download links across
   generated HTML pages.
4. Visual inspection of PDF page previews for at least January 2027
   (page 1) and April 2027 (page 4), plus a desktop and mobile
   screenshot of a monthly page showing the new PDF button.

- Given the implementation branch
- When design.md lint, ruff, and `REQ-PDF-*` tests run
- Then each gate passes
- When the January and April PDF page previews and monthly CTA
  screenshots are reviewed
- Then print sharpness and layout are acceptable with no CTA
  overflow

## Out of scope

Years other than 2027. Redesign of monthly or daily sheet rasters.
On-request server PDF generation. Interactive PDF widgets.
Per-month manual content tables inside the PDF module.

## Open questions

None. Locked: A4 landscape MediaBox; embed grid `3508×2480` scaled
from `005` rasters `1800×1272`; JPEG quality `80` /
`optimize=False` / `progressive=False` / `subsampling=0`; metadata
dates `D:20270101000000Z`; artifact
`web/downloads/naalmani-2027-monthly.pdf`.

`status` values and transitions: [workflow](../../_shared/workflow.md).
