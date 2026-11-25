# Sources

Collected pages are snapshots. The build does not fetch them again.

| Source                  | What it is used for                                               | Permission                                                                   |
| ----------------------- | ----------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| tamildailycalendar.com  | 2027 special-day table, muhurtham day numbers, daily sheet images | Owner's statement on 25 November 2026. See `docs/permissions/collection.md`. |
| dailycalendartamil.com  | Second reference for Tamil dates, festivals, and holidays         | Same statement.                                                              |
| Swiss Ephemeris 2.10.03 | Sun, Moon, and sunrise                                            | AGPL-3.0-or-later. See `ephe/NOTICE.md`.                                     |
| astronomy-engine 2.1.19 | Development cross-check only                                      | Not shipped in the site.                                                     |

The Tamil Nadu government holiday order for 2027 was not on tamildailycalendar.com on 25 November 2026. The holidays page for `Year=2027` has no list. The 23 holidays in `data/manual/holidays-2027.json` come from dailycalendartamil.com instead. They are not compared with a government order.

Rasi Palan text for the English year 2027 and the Tamil year 2027 is in `data/raw/rasi-palan/`. Both pages carry the same general description for each sign. Monthly 2027 returned HTTP 500. Weekly and daily 2027 text is not published. See `docs/manual/coverage-2027.md`.
