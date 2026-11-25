# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.8.0] - 2026-11-25

### Added

- A service worker caches pages after they are opened, and a manifest names the installed site.
- `naalmani-2027.ics` is a fixed calendar of the 2027 festivals and holidays.
- Plans for accounts, D1, AdSense, and Razorpay stay in `docs/plans`. They are not built.

## [0.7.0] - 2026-11-25

### Added

- Cloudflare Pages `_headers` and `_redirects`.
- Handover, rollback, and rebuild notes in `docs/launch`. There is no daily cron.

## [0.6.0] - 2026-11-25

### Added

- Canonical, hreflang, Open Graph, and JSON-LD on every page. Titles include "Tamil Daily Calendar" and stay within 60 characters.
- `sitemap.xml`, `robots.txt`, and a self-hosted social image.
- About, method, privacy, and sources pages in Tamil and English.
- The Cloudflare analytics beacon is included only when `PUBLIC_CF_BEACON_TOKEN` is set.

## [0.5.0] - 2026-11-25

### Added

- Static Tamil and English pages for every 2027 date, the month and year grids, festival and holiday lists, Rasi Palan, search, and the today page.
- City values for the other 15 cities load in the browser from `public/cities/2027`.

## [0.4.0] - 2026-11-25

### Added

- Festivals, muhurtham dates, government holidays, weekday good times, and the 2027 Rasi Palan text, each with its source.
- `docs/manual/coverage-2027.md` for the gaps: no monthly text, no daily text, and no Tamil Nadu government order yet.

## [0.3.0] - 2026-11-25

### Changed

- Tamil months start at sunset, and the ayanamsa is True Chitra, so the 2027 month starts match the muhurtham day numbers.
- The accuracy report, decisions, and source notes record what was compared and what was left pending.

### Added

- A polite collector, parser tests on saved pages, and `docs/accuracy/2027.md`.
- `AGENTS.md`, this changelog, and markdownlint in the lint gate.

## [0.2.0] - 2026-11-25

### Added

- The 2027 calculation engine for 16 cities, Swiss Ephemeris files, and `docs/methodology.md`.
- `pnpm compute` and `pnpm check:data`.

The package version was still `0.0.0` when this phase merged. This entry records it.

## [0.1.0] - 2026-11-25

### Added

- The Astro site shell, Tamil and English routes, theme tokens, self-hosted fonts, and the CI gate.

The package version was still `0.0.0` when this phase merged. This entry records it.

[Unreleased]: https://github.com/abindran/NaalMani/compare/v0.8.0...HEAD
[0.8.0]: https://github.com/abindran/NaalMani/compare/v0.7.0...v0.8.0
[0.7.0]: https://github.com/abindran/NaalMani/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/abindran/NaalMani/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/abindran/NaalMani/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/abindran/NaalMani/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/abindran/NaalMani/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/abindran/NaalMani/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/abindran/NaalMani/releases/tag/v0.1.0
