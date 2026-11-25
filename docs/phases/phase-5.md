# Phase 5

The site is static HTML. Tamil is at `/`. English is under `/en/`. Chennai is written into the pages. The other 15 cities are `public/cities/2027/*.json`, loaded in the browser when the city menu changes. The choice is kept in `localStorage`.

## Pages

782 pages. That is under the 2,000-page plan.

- Home, year, 12 months, and all 365 days, in both languages.
- Today. The page reads the visitor's clock and opens the 2027 day. Outside 2027 it says the calendar is for 2027 only.
- Festivals, holidays, muhurtham, Amavasai, Pournami, Pradosham, Sashti, Ekadashi, and Karthigai.
- Rasi Palan shows the yearly text. Daily and weekly text is not published, and the page says so.
- Search is a static list of festivals and holidays. Searching `பொங்கல்` matches Thai Pongal. Pagefind was not used: its index can carry build metadata, and the two-build check has to stay byte-identical.

The day page has the summary, the south-Indian chart, a detailed toggle, previous and next links, print, and a browser-only image download. No upload.

## Checks

`pnpm test`: 95 tests. Coverage of `src/lib` is 100 percent.

`pnpm build`: 782 pages.

`pnpm check:links`: 782 pages, internal links resolve, and the HTML has no placeholder wording.

`pnpm check:repro`: sha256 `d6b2e8c8a4a8fbed428dae15aafbf3cf2343974206b705d1c978e8215f73feb2`, 808 files.

`pnpm check:data`: sha256 `3be5ed2f7c77c0780c6779c4e1e8917435ae588816cd53f395a949c0f3b72abd`.
