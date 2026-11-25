# Swiss Ephemeris data

`sepl_18.se1` and `semo_18.se1` are the Swiss Ephemeris planetary and lunar files for 1800–2399. Astrodienst AG produced them from NASA/JPL DE441. They are the files shipped with `@kuntay/swisseph-data` 0.2.2, which vendors Swiss Ephemeris 2.10.03.

Swiss Ephemeris is dual-licensed. This project uses it under AGPL-3.0-or-later, which is compatible with Naalmani's AGPL-3.0-only license. The WebAssembly binding is `@kuntay/swisseph` 0.2.2.

`checksums.sha256` is the SHA-256 of those two files. The test `src/lib/ephemeris/checksums.test.ts` fails if either file changes.
