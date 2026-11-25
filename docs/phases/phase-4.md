# Phase 4

Manual data for 2027, each file naming its source. The build reads these files. It does not fetch them.

## What was collected

On 25 November 2026, one request at a time:

- Festival list and muhurtham tables from tamildailycalendar.com.
- Twelve English-year and twelve Tamil-year Rasi Palan pages from the same site.
- The 2027 year page from dailycalendartamil.com, for government holidays.
- Weekday clocks from the 10 to 16 January 2027 sheet images.

The monthly Rasi Palan URL for 2027 returned HTTP 500. The weekly index has no prediction text. Daily text for 2027 is not published. tamildailycalendar.com has no 2027 government-holiday list.

## Counts

| File                  | Count                                                                                                             |
| --------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Festivals             | 40. June has none on the source page                                                                              |
| Muhurtham dates       | 74. Tamil day numbers match Chennai                                                                               |
| Holidays              | 23, from the second reference. February, July, and November are marked as having none                             |
| Rasi Palan            | 12 signs for the English year and 12 for the Tamil year. The two texts match. Monthly, weekly, and daily are gaps |
| Nalla Neram and Gowri | 7 weekdays. Thursday evening Nalla Neram is blank on the sheet                                                    |

## Festival cross-check

Most named thithi and star festivals fall on the computed day. Three do not, and their dates were left as the source printed them:

- Mahalaya Amavasai, 29 September, is Chathurdashi at Chennai sunrise.
- Vijayadasami, 9 October, is Navami at sunrise.
- Aavani Avittam, 16 August, is Thiruvonam at sunrise.

The full list is in `docs/manual/coverage-2027.md`.

## Tests

`pnpm verify` passed: format, lint with zero warnings, typecheck, 90 tests, and the static build. Coverage on `src/lib` is 100 percent statements, branches, functions, and lines.

`pnpm check:data` matched `data/2027` sha256 `3be5ed2f7c77c0780c6779c4e1e8917435ae588816cd53f395a949c0f3b72abd`.

`pnpm check:repro` passed. Two static builds matched: sha256 `29c9609c6c62cec9658f28ae12286f8915568398d59997c983afd3ab9c89467c`, 12 files.
