# Phase 3

## What was compared

The special-day table and the muhurtham day numbers were saved from tamildailycalendar.com on 25 November 2026. The date form on the text daily page ignores the requested day and keeps showing the server's today, so daily values were read from the sheet images under `/2027/`. Three of those images are in `data/reference/snapshots/sheets/`.

`robots.txt` on both reference sites allows the paths that were fetched. Requests were one at a time, at least three seconds apart. None returned 403 or 429.

## Decisions

- True Chitra ayanamsa.
- Apparent sunrise.
- Tamil month starts at sunset.
- Tabular Hijri, because no collected page prints a Hijri day.
- Ekadashi arunodaya and a 96-minute Pradosham window stay as they were.
- Thiyajyam offsets stay empty. The sheet prints one figure, not a clock range.
- dailycalendartamil.com is the second reference. No printed book was named.

The records are in `docs/decisions/`. The numbers are in `docs/accuracy/2027.md`.

## Match rates

Chennai month starts inferred from muhurtham rows that fall inside a Tamil month: 9 checked, 0 differing. Aadi, Purattasi, and Margazhi are not entered by a row on those pages. Computed Aadi 1 is 17 July, Purattasi 1 is 17 September, and Margazhi 1 is 16 December. July 16 is still Aani 32 on the page, which is the day before computed Aadi 1.

| Column                | Same date                | Notes                                                                                                                            |
| --------------------- | ------------------------ | -------------------------------------------------------------------------------------------------------------------------------- |
| Amavasai              | 13 of 13                 |                                                                                                                                  |
| Pournami              | 12 of 12 reference dates | 19 June is also Pournami at sunrise                                                                                              |
| Pradosham             | 25 of 25 reference dates | 13 October is extra                                                                                                              |
| Ekadashi              | 23 shared                | Site table has 18 January and 29 July. Engine has 19 January, 3 March, and 30 July. The 19 January sheet says Vaishnava Ekadashi |
| Shukla Sashti         | 11 of 12                 | June is the 10th in the engine and the 9th on the table                                                                          |
| Karthigai             | 7 of 13                  | The other six are one day later in the engine                                                                                    |
| Thiruvonam at sunrise | 13 of 13 reference dates | Two extra dates where the star is still up at sunrise                                                                            |

15 January sunrise differs by 1 minute (sheet 06:34, engine 06:35). Saptami end differs by 270 minutes. Revathi end differs by about four hours. Thithi does not move when the ayanamsa changes, so that clock was not patched.

## Tests and digest

`pnpm verify` passed: format, lint with zero warnings, typecheck, 88 tests, and the static build. Coverage on `src/lib` is 100 percent statements, branches, functions, and lines.

`pnpm check:data` regenerated all 16 files and matched the commit.

`data/2027` sha256 `3be5ed2f7c77c0780c6779c4e1e8917435ae588816cd53f395a949c0f3b72abd` (16 files).

`pnpm check:repro` passed. Two static builds matched: sha256 `b09a48892a7c79e9cd6b684e612da0483ea61c3aef69d931663841ad417f617c`, 12 files.

## Owner steps still open

Branch protection, Cloudflare Pages, the domain, Web Analytics, and Search Console. The 2027 government holiday order is not on the reference site yet.
