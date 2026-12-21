---
status: Approved
---

# Plan: Subscribeable 2027 ICS calendar feeds

## Source spec

`SDD/specs/012-ics-calendar-feeds/spec.md`

## Approach

1. **Design source first.** Extend `SDD/design/DESIGN.md` and
   `layouts/web-shell.md` with calendar-feed subscribe/download
   chrome (reuse cream / navy / vermilion sheet-action language; no
   new palette). Keep design.md lint at 0/0.

2. **ICS module.** Add `naalmani/ics_feeds.py` that:
   - Reuses directory icon rules (govt / festival / viratham /
     `suba_muhurtham`)
   - Builds all-day VEVENT models with Tamil SUMMARY, day URL, and
     muhurtham DESCRIPTION timings from day JSON
   - Serializes RFC 5545 with CRLF, folding, escaping, stable UIDs,
     and year-fixed DTSTAMP
   - Writes the four feeds under `web/feeds/`

3. **Web generator.** Extend `naalmani/web_build.py` /
   `directories.py` to emit feed CTA markup on `/holidays/`,
   `/muhurtham/`, and `/`; extend `site_js` / `site_css` for Copy URL
   and compact feed controls; write `web/_headers` for
   `/feeds/*.ics`. Preserve `images/`, `monthly/`, and `downloads/`
   on `--skip-images` clean.

4. **Rebuild HTML/feeds only.** Run
   `python3 -m naalmani.web_build --skip-images` so WebP and PDF
   bytes stay unchanged.

5. **Tests & smoke.** Add `tests/test_ics_feeds.py` tagged
   `[REQ-ICS-*]`; extend i18n coverage as needed; add holidays feed
   URL to deploy smoke checks.

6. **Validate & PR.** Run ruff, unittest, and design.md lint. Open
   one PR against `main` (do not merge).

## Risks

- **MIME defaults for `.ics`:** Wrangler may not emit
  `text/calendar`; mitigated by committed `web/_headers`.
- **UID collisions** when multiple icons share a day; mitigated by
  including `icon-id` in the UID.
- **Line-folding UTF-8 Tamil:** folding is octet-based; mitigated by
  octet-aware fold helper and tests with Tamil SUMMARY text.
- **Accidental image rebuild:** mitigated by `--skip-images` only.
- **webcal:// client variance:** mitigated by also offering HTTPS
  download and copy-URL.

`status` values and transitions: [workflow](../../_shared/workflow.md).
