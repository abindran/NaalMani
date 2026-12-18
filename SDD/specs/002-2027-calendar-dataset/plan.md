---
status: Delivered
---

# Plan: 2027 calendar dataset

## Source spec

`SDD/specs/002-2027-calendar-dataset/spec.md`

## Approach

1. Place the audited 2027 sheet JSON files under `data/2027/`,
   one file per civil day named `YYYY-MM-DD.json`.
2. Normalize the sixteen days whose `rasi_chart` cells used
   spaces or concatenated abbreviations so every planet mark is
   newline-separated, matching `examples/1-1-2027.json` and the
   renderer `_br` split.
3. Add unittest coverage under `tests/` tagged with the REQ IDs
   for year coverage, schema fields, rasi palan, chart rules, and
   a renderer smoke check on sample days.
4. Run Ruff and the unittest suite before opening the pull
   request.

## Risks

- Visual audit mismatches would ship wrong planet placements.
  The feature audit summary
  `SDD/specs/002-2027-calendar-dataset/chart-audit-summary.md`
  reports zero remaining mismatches against the printed sheets.
  Tests lock the eight-planet and Rahu/Ketu opposite rules.
- `examples/1-1-2027.json` is a layout specimen only. It is not
  the source of truth for planet placement. The 2027 dataset
  follows the printed sheets (traditional vakya positions).
- Normalization must not change which sign holds which planet.
  Only cell separators are rewritten.

`status` values and transitions: [workflow](../../_shared/workflow.md).
