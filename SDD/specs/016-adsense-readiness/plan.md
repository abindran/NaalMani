---
status: Approved
---

# Plan: AdSense readiness, trust pages, and indexable day text

## Source spec

`SDD/specs/016-adsense-readiness/spec.md`

## Approach

1. **Design source first.** Update `SDD/design/DESIGN.md`,
   `layouts/web-shell.md`, and `tokens/sheet.json` (footer / day-details
   spacing as needed) for the site footer, trust pages, visible
   day-details section, editorial intros, optional ads.txt headers, and
   `naalmani-v1-016`. Hold design.md lint at 0/0.

2. **Trust pages + footer.** Add `about_html`, `privacy_html`,
   `contact_html`, and shared `site_footer_html()` in `web_build.py`.
   Wire the footer into every shell page writer. Contact reads optional
   `NAALMANI_CONTACT_EMAIL`; never invent an address.

3. **Day details.** Add `day_details_html(document)` that emits
   additive `<section class="day-details">` HTML under the sheet
   (does not rebuild sheet cells; `REQ-WEB-005` image layout stays)
   from verified `data/2027/` fields (omit nulls), including a short
   English lede and authentic Tamil values. Insert it in `day_html`
   below the sheet frame. Reuse `clean_tithi` /
   `extract_nakshatra` (same helper as day meta) and extract yogam
   only when a `… யோகம்` token appears in summary prose.

4. **Editorial intros.** Extend monthly landing, month pages,
   `holidays_body_html`, `muhurtham_body_html`, and `search_body_html`
   with short intro paragraphs and i18n keys.

5. **AdSense scaffolding.** Read optional `NAALMANI_ADSENSE_PUB_ID`;
   when valid, write `ads.txt` and optional head tags; otherwise write
   neither. Extend `web_headers()` so `/ads.txt` is
   `text/plain; charset=utf-8`.

6. **Sitemap + PWA.** Add trust URLs to `sitemap_xml()`; bump
   `CACHE_NAME` to `naalmani-v1-016`; precache `/about/`, `/privacy/`,
   `/contact/`.

7. **i18n.** Add complete EN + TA keys for footer, trust pages,
   day-details labels, and editorial intros in `site_js()`.

8. **Rebuild HTML only.** Run
   `python3 -m naalmani.web_build --skip-images`.

9. **Tests + PR.** Add `tests/test_adsense_readiness.py`; update
   sitemap count and CACHE_NAME asserts in existing tests; run ruff,
   unittest, design.md lint; open one PR against `main`.

## Risks

- **Sitemap count drift** when adding three hubs; mitigated by updating
  `test_seo.py` expected locs to 385.
- **i18n key gaps** for long privacy copy; mitigated by full-key
  coverage tests.
- **Accidental image/PDF rebuild**; mitigated by `--skip-images` and
  byte-unchanged tests.
- **Fake publisher ID leakage**; mitigated by default-off env hook and
  explicit test asserting no `pub-0000` in committed `web/`.
- **Stale PWA assets**; mitigated by `naalmani-v1-016` bump.

`status` values and transitions: [workflow](../../_shared/workflow.md).
