# Phase 2

Merged as pull request 2 on 25 November 2026.

Swiss Ephemeris 2.10.03 runs through `@kuntay/swisseph` 0.2.2. The planet and Moon files are in `ephe/` with checksums. `pnpm compute --year 2027 --city all` writes one JSON file per city. The rules are in `docs/methodology.md`.

Thiyajyam offsets were left pending. Ayanamsa, sunrise, and the Tamil month rule were switches. Phase 3 locked them from the reference pages.
