# 2027 rasi_chart audit and fix

Generated 2026-12-18 (IST). Chart fixes from this audit landed on `main`.

## Result
- Days checked: **365/365**. All 365 chart crops were re-read with Claude Code vision (Opus, `claude-opus-5-5`), 4 crops per call.
- Days whose `rasi_chart` did not match the printed sheet before the fix: **248**.
  - 240 fixed from the Opus re-read, which agreed with the earlier image-verified transcription (`golden/normalized/2027/*.yml`).
  - 8 fixed after I checked enlarged crops myself, because the re-read and the earlier transcription disagreed: 2027-02-02, 02-03, 02-04, 02-05, 02-28, 03-01, 08-24, 12-16.
- Already correct and left byte-identical: **117**.
- Remaining mismatches against the printed sheets: **0**. Every day now has all 8 planets (சூ செ பு வி சு சனி ரா கே), with none missing, duplicated or unknown. Rahu and Ketu are opposite on 365/365 days (99 days failed before).
- Extractor validator (`extract.validate_record`): **365/365 valid**. All other fields are unchanged.

## Ephemeris check (Lahiri, 06:00 IST, mean node)
| | agrees | boundary-only difference | hard disagreement |
|---|---|---|---|
| before | 60 | 10 | 295 |
| after | 117 | 27 | 221 |

The 221 remaining Lahiri disagreements are **not extraction errors**. The printed sheets use traditional (vakya-style) positions. For example, the sheet's own transit note "20 மக-புத" puts Mercury's entry into Makaram on Margazhi 20 (2027-01-04), while Lahiri puts it around 2027-01-10. Most of these differences are Mercury (135 planet-days) and Saturn (116). Saturn stays in Meenam on every printed sheet all year. Every one of these days matches the printed chart, confirmed by the Opus re-read plus the earlier verified transcription, with visual checks where those two disagreed. So the Lahiri check alone could not decide which days were wrong. I used it only as a flag, and treated the image as the source of truth.

## Examples
- 2027-01-01: Ketu `mithunam` -> `katakam`.
- 2027-03-15: Sun+Saturn `mesham` -> `meenam`.
- 2027-05-20: Mercury `mithunam` -> `rishabam` (with Sun).
- 2027-07-04: Saturn `mesham` -> `meenam`, and the missing Venus restored to `mithunam`.
- 2027-12-16: Sun had been read as `சு` in viruchigam. It is now `சூ` in viruchigam, and Venus stays with Rahu in makaram.

## Notes
- The Oct-Dec sheets put the chart on the left and use a different layout. The first crop cut off the bottom chart row, so those 92 days were re-cropped and re-read.
- 16 days originally kept the extractor's spacing inside a cell instead of `\n` (for example `பு\nரா சூ` and `செ\nசுபு`). Those cells were subsequently normalized to newline-separated planet marks on `main`, so zero committed `data/2027/*.json` chart cells contain spaces. The planet-to-sign mapping was already correct.
- Files: `chart_audit_report.json` (per-day before/after/re-read/ephemeris/status), working files in `chart_audit/`.
