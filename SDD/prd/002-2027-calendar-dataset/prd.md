---
status: Delivered
supersedes: []
---

# PRD: 2027 calendar dataset

## Problem

The scraper cannot fill sheet regions that exist only in the
published JPEG (quote, Hijri, rasi chart, rasi palan, and related
lines). A complete 2027 year of those sheet documents is needed in
the repository so render and tests can use every civil day without
relying on the live site.

## Users

People who render or inspect a 2027 Tamil daily sheet, and the
tests that lock dataset coverage and chart rules.

## Goals

- Ship one sheet JSON file for every civil day in 2027.
- Keep the files compatible with the existing sheet renderer.
- Normalize each `rasi_chart` cell to newline-separated planet
  abbreviations.
- Lock year coverage, schema, rasi palan, and chart rules with
  tests.

## Non-goals

- Computing planetary positions from an ephemeris.
- Scraping or OCR of new years.
- Changing the scraper or the sheet layout.
- Hosting a website.

## Changes

- `REQ-DATA-001` added. The repository stores one sheet JSON per
  civil day of 2027 under `data/2027/YYYY-MM-DD.json`.
- `REQ-DATA-002` added. Each file covers exactly that civil date
  and uses the sheet document fields the renderer expects.
- `REQ-DATA-003` added. Every day has all twelve `rasi_palan`
  keys with non-empty text.
- `REQ-DATA-004` added. Every day lists all eight planets in
  `rasi_chart`, with Rahu and Ketu opposite, and each cell uses
  newline-separated planet abbreviations.
- `REQ-DATA-005` added. The sheet renderer accepts sample days
  from the dataset without error.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
