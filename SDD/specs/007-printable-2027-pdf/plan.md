---
status: Approved
---

# Plan: Printable 2027 monthly PDF

## Source spec

`SDD/specs/007-printable-2027-pdf/spec.md`

## Approach

1. **Design source.** Extend `SDD/design/DESIGN.md` and
   `layouts/web-shell.md` for the printable PDF bundle and the
   **2027 PDF பதிவிறக்கு (12 மாதங்கள்)** CTA (action-bar sibling on
   monthly pages; landing + directory banner/footer). Reuse existing
   web action tokens; add only what the CTA needs. Keep
   `npx @google/design.md lint SDD/design/DESIGN.md` at 0/0.

2. **PDF module.** Add `naalmani/monthly_pdf.py` that loads
   `web/monthly/2027-01.webp`…`2027-12.webp` (or PNG equivalents),
   scales each from the locked `1800×1272` raster onto the 300 DPI
   A4 landscape pixel grid (`3508×2480`), JPEG-embeds them
   (quality `80`, no optimize) into a deterministic 12-page PDF with
   A4 landscape MediaBoxes, fixed metadata (Title / Creator /
   `D:20270101000000Z`), and writes
   `web/downloads/naalmani-2027-monthly.pdf`. Use Pillow plus a small
   deterministic PDF writer so rebuilds stay byte-identical. Fail
   hard if any month raster is missing.

3. **CLI.** Expose `python3 -m naalmani.monthly_pdf` with `--output`
   and a thin `naalmani render-monthly-pdf` subcommand. Document the
   command in `SDD/project/tech-stack.md`.

4. **Web CTAs.** Update `naalmani/web_build.py` (and regenerated
   `web/` HTML/CSS) so monthly action bars, `monthly/index.html`,
   `/holidays/`, and `/muhurtham/` include the PDF download anchor.
   Keep WebP Download / Print / Share behavior from `006`.

5. **Artifact + tests + visuals.** Commit the generated PDF under
   `web/downloads/`. Add `tests/test_monthly_pdf.py` tagged
   `REQ-PDF-*`. Render page 1 and page 4 to PNG for visual QA;
   screenshot monthly CTA desktop/mobile. Run ruff, full unittest,
   and design.md lint before the PR.

## Risks

- **File size vs embed grid:** full-bleed JPEGs can exceed 12 MB;
  mitigated by locked quality `80` settings verified in tests
  (`< 25 MiB` and `≤ 12 MB` both required).
- **Non-determinism** from JPEG encoders or PDF clocks; mitigated by
  fixed metadata dates, `optimize=False`, and a byte-identical
  rebuild test.
- **Action-bar wrap** on narrow phones with a fourth control;
  mitigated by existing flex-wrap styles and visual mobile check.
- **Missing rasters** after a partial monthly render; mitigated by
  fail-fast build and CI/tests that require all twelve inputs.

`status` values and transitions: [workflow](../../_shared/workflow.md).
