# நாள்மணி

Scrape a date from [tamildailycalendar.com](https://www.tamildailycalendar.com) and render a Tamil daily calendar sheet. Browse the committed 2027 daily site at [https://naalmani.uyil.org](https://naalmani.uyil.org).

The sheet is drawn as HTML and captured with headless Chrome, using Noto Sans Tamil so vowel signs and ligatures shape correctly. Colors, type sizes, and spacing come from `SDD/design/tokens/sheet.json`. The visual spec is `SDD/design/DESIGN.md`.

## Setup

Python 3.11 or newer, plus Chrome or Chromium, and the Noto fonts used for Tamil and the large date numbers:

- `NotoSansTamil-Regular.ttf`
- `NotoSansTamil-Bold.ttf`
- `NotoSansDisplay-Bold.ttf`
- `NotoSans-Regular.ttf`

On Debian or Ubuntu those are in `fonts-noto-core` (typically under `/usr/share/fonts/truetype/noto`). `NAALMANI_FONT_DIR` can point at another directory. `NAALMANI_CHROME` can point at the browser binary.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage

```bash
# Structured JSON for 1 January 2027.
naalmani scrape 2027-01-01 -o out/2027-01-01.json

# Also check that the sheet JPEG is a real image (sends the site Referer).
naalmani scrape 2027-01-01 --check-image -o out/2027-01-01.json

# Scrape and render a sheet. Fields the site does not provide are left blank.
naalmani sheet 2027-01-01 -o out/2027-01-01.png --json out/2027-01-01.json

# Render a sheet JSON or a scrape JSON that you already have.
naalmani render examples/1-1-2027.json -o out/1-1-2027.png
```

`examples/1-1-2027.json` is a layout specimen transcribed from a published 1 January 2027 sheet. It fills every region so the layout can be checked. It is not a live scrape.

Dates accept `YYYY-MM-DD`, `DD-MM-YYYY`, or `DD/MM/YYYY`.

## What the site actually returns

The daily page is `tamil_daily_calendar.php`. Its form is `method="get"` with `day`, `month` (zero-padded), `year`, and `Submit`. POST of the same fields returns the same document.

For a requested date the response splits in two:

1. **The sheet image follows the date.** The page embeds `{year}/{day}{month:02d}{year}.jpg`. 1 January 2027 is `2027/1012027.jpg`. 18 December 2026 is `2026/18122026.jpg`. The daywise and monthwise pages are galleries of those same files. A request for the JPEG without a `Referer` from `tamildailycalendar.com` is redirected to `NoHotLinking.jpg`. With that referer, the JPEG is returned.

2. **The HTML panchangam table does not follow the date.** The table under the image is the server's current day. Checked with the requested date, yesterday, tomorrow, previous/next links, and POST, the heading stayed on the server's today while the image URL changed. The table and the image agree only when you ask for today.

When the table matches, the scraper fills `panchangam` with:

Date, Today, Nalla Neram, Gowri Nalla Neram, Raahu Kaalam, Yemagandam, Kuligai, Soolam, Parigaram, Chandirashtamam, Naal, Lagnam, Sun Rise, Sraardha Thithi, Thithi, Star, Subakariyam.

When it does not match, those fields stay under `server_today` and `panchangam` is null. The renderer will not paint today's panchangam onto another day.

These classic sheet regions are not in the HTML at all. They exist only inside the JPEG, when they exist: the daily quote, Hijri date, planetary longitudes, yoga, festival lines, karanam, the 12-house chart, and the twelve rasi palan lines. The rasi palan page is a set of images under `astro_images/` and is not parameterized by the requested date.

Gregorian weekday and the Tamil spelling of the English month (`ஜனவரி`, not the solar month) are derived from the civil date so the header can still be labeled. The Tamil solar day, month, and year come only from the HTML table. Each scrape JSON repeats this in `limitations` and `coverage`.

## Web site (2027)

The static site under `web/` is pre-rendered from `data/2027/` and committed. Each day is `/YYYY-MM-DD/` and shows that day's print sheet as `/images/YYYY-MM-DD.webp` (built with the same `render.py` layout as PNG output). Root `/` redirects to the visitor’s local civil date when it is in 2027, otherwise the nearest 2027 day.

`naalmani build-web` needs Chrome or Chromium and the Noto fonts (same as `naalmani render`), plus Pillow for WebP encoding.

```bash
# Regenerate web/ HTML, assets, and all 365 sheet images, then commit web/.
naalmani build-web

# Or:
python3 -m naalmani.web_build

# HTML/assets only (keep existing web/images/):
python3 -m naalmani.web_build --skip-images

# Parallel Chrome workers for sheet images (default: 2):
python3 -m naalmani.web_build --workers 4
```

`--skip-images` and `--workers` are flags on `python3 -m naalmani.web_build`, not on `naalmani build-web`.

Deploy to Cloudflare Workers Static Assets (no Cloudflare build step):

```bash
wrangler deploy
```

`wrangler.jsonc` serves `web/` as `naalmani` on `naalmani.uyil.org`.

## Tests

```bash
python -m unittest discover -s tests -v
```

Parser tests use saved HTML and do not touch the network. The PNG test runs only when Chrome and the Noto fonts are installed.

## License

GNU AGPL v3. See `LICENSE`.
