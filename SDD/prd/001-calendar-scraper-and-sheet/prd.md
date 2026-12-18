---
status: Delivered
supersedes: []
---

# PRD: Calendar scraper and sheet

## Problem

A Tamil daily sheet is needed for any civil date. The public page
at tamildailycalendar.com mixes two sources: a JPEG that follows
the requested date, and an HTML table that stays on the server's
today. A sheet must not present today's table as another day.

## Users

People who want one day's Tamil calendar sheet, and the tests that
lock that behavior.

## Goals

- Fetch one date and write structured JSON.
- Say which fields belong to that date.
- Render a tear-off sheet from those fields and from
  `SDD/design/tokens/sheet.json`.
- Leave missing fields empty.

## Non-goals

- Computing tithi, nakshatra, or planetary positions.
- Reading the JPEG with a model.
- Scraping rasi-palan images.
- Hosting a website.

## Changes

- `REQ-CAL-001` added. The daily URL is a GET with day, zero-padded month, year, and Submit.
- `REQ-CAL-002` added. The sheet image path is `{year}/{day}{month:02d}{year}.jpg`.
- `REQ-CAL-003` added. A table whose heading is not the requested date stays under `server_today`, and `panchangam` is null.
- `REQ-CAL-004` added. A table whose heading is the requested date fills `panchangam`.
- `REQ-CAL-005` added. The parser keeps the HTML table's labeled fields, including separate Nalla Neram and Gowri Nalla Neram.
- `REQ-CAL-006` added. Weekday and the Tamil name of the English month come from the civil date.
- `REQ-CAL-007` added. The sheet mapper copies `panchangam` only, never a mismatched `server_today`.
- `REQ-CAL-008` added. The sheet HTML is `lang="ta"`, uses Noto Sans Tamil, and escapes text.
- `REQ-CAL-009` added. With Chrome and the Noto fonts, render writes a PNG at the token size times the scale.
- `REQ-CAL-010` added. Every scrape document lists the site limitations.
- `REQ-CAL-011` added. A missing sheet field leaves the cell and does not print `None`.
- `REQ-CAL-012` added. Sheet colors and lengths come from `SDD/design/tokens/sheet.json`.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
