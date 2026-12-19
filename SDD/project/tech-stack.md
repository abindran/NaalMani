# Tech stack

## Runtime

- MUST use Python 3.11 or newer.
- The scraper, the sheet model, and the web generator use the
  standard library only.
- MUST NOT add a web framework or a calculation engine.

## App

- Package `naalmani`.
- `naalmani scrape` fetches one daily page and writes JSON.
- `naalmani render` draws a sheet JSON or a scrape JSON.
- `naalmani sheet` does both.
- `naalmani build-web` generates the committed static site under
  `web/` from `data/2027/`.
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
- Colors, type sizes, spacing, and radii come from
  `SDD/design/tokens/sheet.json`.
  The narrative spec is `SDD/design/DESIGN.md`.

## Web

- The public site is static HTML, CSS, and a tiny script under
  committed `web/`.
- Day URLs are `/YYYY-MM-DD/` for every civil day of 2027.
- Browser fonts load from Google Fonts with system fallbacks.
- `wrangler.jsonc` deploys `web/` with Cloudflare Workers Static
  Assets to `https://naalmani.uyil.org`.
- Deploy uses `wrangler deploy` with no Cloudflare build that
  regenerates pages.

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

## Release

Tagging and version bumps live only in
[git](../_shared/skills/git/SKILL.md).
Production site deploys follow that release path for tagged
versions. Local or manual `wrangler deploy` from `web/` is for
operators verifying the static assets.
