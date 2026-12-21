---
status: Approved
supersedes: []
---

# PRD: Subscribeable 2027 ICS calendar feeds

## Problem

Visitors who plan Tamil festivals, government holidays, and Subha
Muhurtham dates cannot subscribe those observances into Apple
Calendar, Google Calendar, or Outlook. The site already lists the
dates on `/holidays/` and `/muhurtham/`, but there is no RFC 5545
`.ics` feed to download or subscribe.

## Users

Visitors who want recurring calendar subscriptions for 2027 Tamil
festivals, public holidays, and auspicious muhurtham days; operators
who regenerate the static `web/` shell after dataset updates.

## Goals

- Emit deterministic RFC 5545 `.ics` feeds under `web/feeds/` from
  the verified 2027 day JSON dataset.
- Ship four feeds: government holidays, festivals & viratham
  observances, Subha Muhurtham (with timing details when present),
  and a combined all-events feed.
- Expose Sivakasi-styled Subscribe / Download / Copy-URL controls on
  `/holidays/` and `/muhurtham/` (including the combined All feed)
  plus a homepage feeds section for noscript/crawlers, with
  English-default chrome and full Tamil i18n.
- Serve `/feeds/*.ics` with `text/calendar; charset=utf-8` via
  Cloudflare Workers Static Assets `_headers`.
- Keep sheet WebPs and the monthly PDF bytes unchanged (HTML/static
  rebuild path only).
- Lock design.md lint 0/0, ruff, and unit tests before the pull
  request.

## Non-goals

- Years other than 2027.
- Regenerating `.webp` sheets or `naalmani-2027-monthly.pdf`.
- A live ICS API, authenticated feeds, or per-user calendars.
- Translating Tamil observance names inside `.ics` `SUMMARY` fields
  into invented English titles.
- VTIMEZONE expansion beyond `X-WR-TIMEZONE:Asia/Kolkata` for
  all-day DATE events.

## Changes

- `REQ-ICS-001` added. Build emits four deterministic RFC 5545 feeds
  under `web/feeds/` from 2027 day JSON icons/directories.
- `REQ-ICS-002` added. Feeds use CRLF, 75-octet folding, text
  escaping, all-day DATE DTSTART/exclusive DTEND, stable UIDs, and a
  deterministic DTSTAMP (not wall-clock now).
- `REQ-ICS-003` added. Calendar metadata includes PRODID, METHOD,
  X-WR-CALNAME, X-WR-TIMEZONE Asia/Kolkata, and URL to the matching
  day page; muhurtham DESCRIPTION includes lagna/nalla neram details
  when present.
- `REQ-ICS-004` added. Web UI exposes Subscribe (webcal), Download
  `.ics`, and Copy URL controls on `/holidays/`, `/muhurtham/`, and
  the homepage feeds section, English-default with Tamil i18n.
- `REQ-ICS-005` added. `web/_headers` serves `/feeds/*.ics` as
  `text/calendar; charset=utf-8` with appropriate caching; HTML-only
  rebuild does not modify WebP or PDF bytes.
- `REQ-ICS-006` added. Design source documents calendar-feed chrome;
  unit tests cover RFC formatting, determinism, counts, HTML links,
  and i18n key coverage; deploy smoke may check one feed URL.

Status, shipped specs, and append-only PRDs: [workflow](../../_shared/workflow.md).
