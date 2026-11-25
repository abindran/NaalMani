# 5. Manual data sources for 2027

## Status

Accepted on 25 November 2026.

## Context

Festivals, muhurtham dates, holidays, good times, and Rasi Palan are not astronomy. Each file has to name a source. tamildailycalendar.com publishes festivals, muhurtham dates, and yearly Rasi Palan. Its 2027 government-holiday page has no list. dailycalendartamil.com publishes a 2027 holiday list. The Tamil Nadu government order is not available.

The daily sheet images print Nalla Neram and Gowri Nalla Neram as fixed clocks, not as a fraction of daylight. Thursday evening Nalla Neram is a blank row. The parigaram on those sheets is a substance, not a direction.

## Decision

- Festivals and muhurtham dates come from tamildailycalendar.com. English names and the one-line festival descriptions are written here. The Tamil names are the page text.
- Holidays come from dailycalendartamil.com, with that source on the file. They will be compared with the government order when it exists.
- Nalla Neram and Gowri Nalla Neram are the printed clocks. Thursday evening Nalla Neram is null.
- The parigaram remedy is the substance printed on the same sheets. The calculated direction in the day record is unchanged.
- Rasi Palan keeps the page text. Missing monthly, weekly, and daily periods are listed and not invented.

## Consequences

`pnpm build:manual` rewrites the JSON from the snapshots. The test fails if the committed files drift. A festival whose thithi or star does not match Chennai is reported in `docs/manual/coverage-2027.md` and is not given a different date.
