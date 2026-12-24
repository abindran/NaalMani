# Tech stack

## Runtime

- MUST use Python 3.11 or newer.
- The scraper and the sheet model use the standard library only.
- `naalmani build-web` may use Pillow to encode committed WebP
  sheet images after Chrome captures the print sheet, and to
  generate deterministic PWA icon PNGs under `web/assets/icons/`.
- MUST NOT add a web framework or a calculation engine.

## App

- Package `naalmani`.
- `naalmani scrape` fetches one daily page and writes JSON.
- `naalmani render` draws a sheet JSON or a scrape JSON.
- `naalmani sheet` does both.
- `naalmani build-web` generates the committed static site under
  `web/` from `data/2027/`, including one WebP sheet image per day
  under `web/images/` via the print renderer.
- `python3 -m naalmani.monthly_pdf` (and `naalmani render-monthly-pdf`)
  builds the committed twelve-page A4 landscape PDF at
  `web/downloads/naalmani-2027-monthly.pdf` from the refined monthly
  sheet rasters (Pillow for JPEG embedding; deterministic PDF writer
  in `naalmani/monthly_pdf.py`).
- The daily page is
  `https://www.tamildailycalendar.com/tamil_daily_calendar.php`.
- The form is GET. Fields are `day`, `month`, `year`, and `Submit`.
- Sheet images are `{year}/{day}{month:02d}{year}.jpg` on that host.
- A JPEG request MUST send a Referer from that host.
  Without it the host redirects to `NoHotLinking.jpg`.

## Sheet

- MUST render HTML and capture it with headless Chrome or Chromium.
- MUST shape Tamil with Noto Sans Tamil.
- Gregorian numerals use Noto Sans Display.
- Latin fallback is Noto Sans.
- `NAALMANI_CHROME` selects the browser.
- `NAALMANI_FONT_DIR` selects the font directory.
- `NAALMANI_TOKENS` selects the token file.
- `NAALMANI_ADSENSE_PUB_ID` (optional, `pub-` + digits) writes
  `web/ads.txt` and optional AdSense head tags during `build_web`.
- `NAALMANI_CONTACT_EMAIL` (optional) renders a mailto on `/contact/`.
- Colors, type sizes, spacing, and radii come from
  `SDD/design/tokens/sheet.json`.
  The narrative spec is `SDD/design/DESIGN.md`.

## Web

- The public site is static HTML, CSS, a tiny script, and
  pre-rendered sheet images under committed `web/`.
- Day URLs are `/YYYY-MM-DD/` for every civil day of 2027.
- Each day page shows `/images/YYYY-MM-DD.webp` from the print
  renderer; it does not rebuild the tear-off sheet in HTML.
- `python3 -m naalmani.web_build --skip-images` regenerates HTML
  and assets only while keeping existing `web/images/`.
- `python3 -m naalmani.web_build --workers N` sets the parallel
  Chrome worker count for sheet images. Those flags are on
  `python3 -m naalmani.web_build`, not on `naalmani build-web`.
- `build_web` also writes deterministic `web/sitemap.xml` and
  `web/robots.txt` for crawlers, every HTML head carries Open
  Graph / Twitter Card tags pointing at committed WebP sheet images,
  deterministic RFC 5545 feeds under `web/feeds/*.ics`,
  `web/manifest.webmanifest`, `web/sw.js`, `web/offline/`, PWA
  icons under `web/assets/icons/`, and `web/_headers` so
  `/feeds/*.ics` is `text/calendar; charset=utf-8`, `/sw.js` is
  `Cache-Control: no-cache`, `/manifest.webmanifest` is
  `application/manifest+json; charset=utf-8`, and `/ads.txt` is
  `text/plain; charset=utf-8` when generated.
- Browser fonts load from Google Fonts with system fallbacks for
  the navigation chrome.
- `wrangler.jsonc` deploys `web/` with Cloudflare Workers Static
  Assets to `https://naalmani.uyil.org`.
- Deploy uses `wrangler deploy` (locally or via
  `.github/workflows/deploy.yml`) with no Cloudflare build that
  regenerates pages. The GitHub Actions deploy step MUST set
  `wranglerVersion: "4"` on `cloudflare/wrangler-action@v3`
  so Wrangler 4 reads `wrangler.jsonc` Workers Static Assets.

## Tests

- MUST use `unittest`.
- Tests live under `tests/`.
- A test name carries `[REQ-...]`.
- Parser tests MUST use saved HTML.
  They MUST NOT fetch the website.
- The PNG test runs only when Chrome and the Noto fonts are present.

## Lint

- MUST use Ruff 0.8.6.
- `ruff check naalmani tests` MUST pass with zero warnings.
- Source MUST NOT contain inline comments.
- Public functions MUST have a docstring.

## License

- MUST use AGPL-3.0-only.
- The repo root `LICENSE` file is that license text.
- `pyproject.toml` `license` MUST be `AGPL-3.0-only`.

## CI

- GitHub Actions workflow `.github/workflows/ci.yml` runs on
  pull requests to `main`, pushes to `main`, and manual
  dispatch.
- CI installs the package with `pip install -e ".[dev]"`
  (Ruff 0.8.6 via optional `dev` extras), runs
  `ruff check naalmani tests`, runs
  `python3 -m unittest discover -s tests -v`, and runs
  `npx --yes @google/design.md lint SDD/design/DESIGN.md`.
- CI MUST pass before the owner merges.

## Release

Tagging and version bumps live only in
[git](../_shared/skills/git/SKILL.md).
Production static-site deploy for `https://naalmani.uyil.org`
runs from `.github/workflows/deploy.yml` on qualifying pushes
to `main` (and manual dispatch) using repository secrets
`CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`, with
`wranglerVersion: "4"` so Workers Static Assets deploy from
`wrangler.jsonc` succeeds. Local or manual `wrangler deploy`
from `web/` is for operators verifying the static assets.
