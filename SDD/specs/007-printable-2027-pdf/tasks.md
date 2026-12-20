# Tasks: Printable 2027 monthly PDF

## Source spec

`SDD/specs/007-printable-2027-pdf/spec.md`

## Tasks

- [x] T1. `REQ-PDF-006` `REQ-PDF-007`. Update `SDD/design/DESIGN.md`
  and `layouts/web-shell.md` for the PDF bundle CTA; keep design.md
  lint at 0/0.
- [x] T2. `REQ-PDF-001`…`005`. Implement `naalmani/monthly_pdf.py` and
  `python3 -m naalmani.monthly_pdf`; update tech-stack / CLI wiring;
  generate `web/downloads/naalmani-2027-monthly.pdf`.
- [x] T3. `REQ-PDF-006`. Extend `web_build` for PDF download CTAs on
  monthly pages, monthly landing, `/holidays/`, and `/muhurtham/`;
  regenerate committed HTML/CSS.
- [x] T4. `REQ-PDF-001`…`007`. Add tagged unit/integration tests for
  geometry, size, metadata, determinism, CLI, and download links.
- [x] T5. `REQ-PDF-007`. Run ruff, full tests, design.md lint; capture
  PDF page previews (Jan, Apr) and monthly CTA screenshots; open PR
  against `main`.
