# நாள்மணி · NaalMani

Sivakasi-style Tamil daily and monthly calendar sheets for **2027**, with an English-default web UI, Tamil (`தமிழ்`) chrome toggle, subscribeable calendar feeds, offline PWA, and instant festival search.

[![CI](https://github.com/abindran/NaalMani/actions/workflows/ci.yml/badge.svg)](https://github.com/abindran/NaalMani/actions/workflows/ci.yml)
[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-blue.svg)](LICENSE)

**Live site:** [https://naalmani.uyil.org](https://naalmani.uyil.org)

## Preview

Daily sheet (Thai Pongal, 15 January 2027):

![NaalMani daily sheet 2027-01-15](web/images/2027-01-15.webp)

Monthly sheet (January 2027):

![NaalMani monthly sheet 2027-01](web/monthly/2027-01.webp)

## Features

- **2027 daily sheets** — 365 Sivakasi-style tear-off pages at `/YYYY-MM-DD/`
- **2027 monthly sheets** — 12 landscape wall sheets at `/monthly/YYYY-MM/`
- **Printable PDF** — 12-page A4 landscape bundle at [`/downloads/naalmani-2027-monthly.pdf`](https://naalmani.uyil.org/downloads/naalmani-2027-monthly.pdf)
- **English-default web UI** with live `EN | தமிழ்` i18n (calendar sheet art stays authentic Tamil)
- **RFC 5545 `.ics` feeds** — holidays, festivals, Subha Muhurtham, and all-events under `/feeds/`
- **Installable PWA** with offline support (`manifest.webmanifest` + `/sw.js`)
- **Instant search** — Tamil + English/transliterated festival, holiday, and muhurtham search on `/holidays/`, `/muhurtham/`, and `/search/`
- **Automated CI/CD** — GitHub Actions CI plus Cloudflare Workers Static Assets deploy

## Quickstart

Python 3.11+, Chrome/Chromium, and Noto fonts (`NotoSansTamil-Regular.ttf`, `NotoSansTamil-Bold.ttf`, `NotoSansDisplay-Bold.ttf`, `NotoSans-Regular.ttf`). On Debian/Ubuntu: `fonts-noto-core`. Optional: `NAALMANI_FONT_DIR`, `NAALMANI_CHROME`.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

### Scrape and render

```bash
naalmani scrape 2027-01-01 -o out/2027-01-01.json
naalmani sheet 2027-01-01 -o out/2027-01-01.png --json out/2027-01-01.json
naalmani render examples/1-1-2027.json -o out/1-1-2027.png
```

### Build the static site

```bash
# Full rebuild (HTML + sheet WebPs; needs Chrome + fonts + Pillow)
naalmani build-web
# Or:
python3 -m naalmani.web_build

# HTML / CSS / JS / feeds / search index / PWA only (keep existing WebPs + PDF)
python3 -m naalmani.web_build --skip-images
```

Serve or deploy from `web/` with Wrangler (`wrangler.jsonc`):

```bash
npx wrangler dev
npx wrangler deploy
```

### Tests and lint

```bash
ruff check naalmani tests
python3 -m unittest discover -s tests -v
npx @google/design.md lint SDD/design/DESIGN.md
```

## Project layout

| Path | Role |
| --- | --- |
| `data/2027/` | Verified 2027 day JSON (source of truth for the site) |
| `naalmani/` | Scraper, sheet renderer, web build, ICS, PWA, search index |
| `web/` | Committed static site (HTML, assets, WebPs, PDF, feeds, SW) |
| `tests/` | Unit tests tagged with requirement IDs |
| `SDD/` | Specs, PRDs, design tokens, and agent workflow |
| `SDD/design/DESIGN.md` | Visual / design.md source of truth |
| `.github/workflows/` | CI and Cloudflare deploy |

Product requirements and shipped contracts live under `SDD/prd/` and `SDD/specs/`. Start from `SDD/AI_ROOT.md` when changing behavior.

## License

GNU Affero General Public License v3.0. See [`LICENSE`](LICENSE).
