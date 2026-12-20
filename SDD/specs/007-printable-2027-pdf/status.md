---
status: Approved
---

# Status

File: `SDD/specs/007-printable-2027-pdf/status.md`.

`status` values and transitions: [workflow](../../_shared/workflow.md).

## Phase

Current phase: Verify

Fresh-context document and code review Pass after Should-fix
resolutions. Ready for pull request.

## Approvals

| Date | Gate | Owner's words |
| --- | --- | --- |
| 2026-12-20 | PRD, Spec, Plan | "Approve the PRD / Spec / Plan for 007-printable-2027-pdf" and "Please DO NOT stop at intermediate PRD/Spec approval gates—author the complete SDD docs AND implement, test, visually verify, and open a single clean PR against `main` (do not merge)." |

## Review

### Document review (PRD, Spec, Plan)

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Should-fix | `spec.md` REQ-PDF-002 | 300 DPI vs locked `1800×1272` rasters | Clarified: MediaBox A4 + embed grid `3508×2480` scaled from `005` rasters; no redesign. |
| Should-fix | `spec.md` REQ-PDF-004 | SHOULD ≤12 MB vs hard Then | Both `< 25 MiB` and `≤ 12 MB` are SHALL under locked JPEG settings. |
| Should-fix | `spec.md` REQ-PDF-006 vs POLISH-002 | Fourth action-bar control | Spec amends monthly bar only; daily stays three controls. |
| Should-fix | `spec.md` Open questions | Dates/JPEG unset | Locked `D:20270101000000Z` and JPEG `80` / no optimize. |
| Nit | `plan.md` `--root` | Extra vs spec | Dropped from plan requirements; optional CLI flag kept for parity with other modules. |
| Nit | PRD vs spec CLI | MAY vs Goals | Spec CLI subcommand is SHALL. |

Verdict: Pass

### Code review

| Severity | Where | Finding | Resolution |
| --- | --- | --- | --- |
| Should-fix | `web_build.py` PDF CTA | Marigold left border vs DESIGN vermilion accent | PDF control uses vermilion left border like other sheet actions. |
| Should-fix | `monthly_pdf.py` write | 12 MB target not enforced on write | `write_monthly_pdf` fails if size `> TARGET_MAX_BYTES`. |
| Should-fix | `tech-stack.md` | Missing `render-monthly-pdf` | Documented alongside `python3 -m naalmani.monthly_pdf`. |
| Should-fix | `site.js` applyLocation | Monthly pages forced to daily on load | Respect `data-view="monthly"` when no hash/query override. |
| Nit | tests page order | Only implied by MONTH_KEYS | Assert Jan/Apr JPEG payloads appear in order inside the PDF. |
| Nit | `--root` CLI | Extra vs locked `--output` | Harmless; matches other naalmani CLIs. |

Verdict: Pass

## Validation

Each check is one of `local`, `CI`, `unavailable`, or `not applicable`.

| Check | Record |
| --- | --- |
| npx @google/design.md lint SDD/design/DESIGN.md | local (0 errors, 0 warnings) |
| ruff check naalmani tests | local |
| python -m unittest discover -s tests -v | local (88 tests OK, 1 skipped) |
| PDF page count / A4 geometry / size | local (12 pages; A4 landscape; ~10.9 MB ≤ 12 MB) |
| Visual PDF page previews (Jan, Apr) | local |
| Monthly CTA desktop/mobile screenshots | local |
| GitHub Actions CI | not applicable (no `.github/workflows`) |

NEVER record a check as passed that did not run.
