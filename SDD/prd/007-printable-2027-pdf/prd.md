---
status: Approved
supersedes: []
---

# PRD: Printable 2027 monthly PDF

## Problem

The site ships twelve refined landscape monthly sheets for 2027 as
WebP and page images, but visitors who want one print-ready wall
calendar must download and print each month separately. Without a
single deterministic A4 landscape PDF bundle and a clear download
CTA, operators would hand-assemble pages in external tools or skip
print distribution altogether.

## Users

People who print a Tamil wall calendar for home, temple, shop, or
office; mobile and desktop visitors on `https://naalmani.uyil.org`
who want one download; operators who regenerate the static site and
PDF after monthly sheet updates.

## Goals

- Ship one deterministic **12-page A4 landscape** PDF
  (`297mm × 210mm`) that bundles monthly sheets `2027-01` …
  `2027-12` at crisp print resolution (300 DPI target), with clean
  PDF metadata and a mobile-friendly file size (ideally ≤ 8–12 MB,
  always under Cloudflare's 25 MiB single-asset limit).
- Expose `python3 -m naalmani.monthly_pdf` (and a thin CLI hook) that
  writes the committed artifact
  `web/downloads/naalmani-2027-monthly.pdf`.
- Add a Sivakasi-styled **2027 PDF பதிவிறக்கு (12 மாதங்கள்)**
  download control on every monthly sheet page action bar, the
  `/monthly/` fallback landing, and `/holidays/` plus `/muhurtham/`
  directory pages, using a real `<a download>` link.
- Lock unit/integration tests, ruff, design.md lint 0/0, and visual
  inspection of PDF page previews plus the monthly CTA before the
  pull request.

## Non-goals

- Years other than 2027.
- Redesigning monthly sheet artwork or daily tear-off sheets.
- Interactive PDF forms, bookmarks UI, or a print shop storefront.
- Server-side PDF generation on each request; Cloudflare must serve
  the committed static file.
- Hardcoding per-month festival content inside the PDF module.

## Changes

- `REQ-PDF-001` added. The system builds one deterministic 12-page
  PDF from the refined `2027-01`…`2027-12` monthly sheet rasters;
  identical inputs yield identical PDF bytes.
- `REQ-PDF-002` added. Every page is exact A4 landscape
  (`297mm × 210mm`) with the corresponding month sheet filling the
  page at a 300 DPI print target.
- `REQ-PDF-003` added. PDF metadata sets Title to
  `NaalMani 2027 Tamil Monthly Calendar` and Creator to `NaalMani`,
  with fixed deterministic dates (no wall-clock timestamps).
- `REQ-PDF-004` added. The committed artifact is
  `web/downloads/naalmani-2027-monthly.pdf`; size stays under
  Cloudflare's 25 MiB asset limit and targets ≤ 12 MB.
- `REQ-PDF-005` added. CLI `python3 -m naalmani.monthly_pdf` writes
  that artifact (optional output path override).
- `REQ-PDF-006` added. Site download CTAs on monthly pages, the
  monthly landing fallback, `/holidays/`, and `/muhurtham/` link to
  `/downloads/naalmani-2027-monthly.pdf` with
  `download="naalmani-2027-monthly.pdf"`.
- `REQ-PDF-007` added. Quality gates: design.md lint 0/0, ruff,
  tagged tests for page count/geometry/size/links, and visual review
  of at least January and April PDF page previews plus the monthly
  CTA on desktop/mobile.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
