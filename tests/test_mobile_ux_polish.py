"""Tests for mobile UX polish (lightbox, header, feeds, search, a11y)."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path

from naalmani.directories import (
    extract_holiday_entries,
    extract_muhurtham_entries,
    holidays_body_html,
    load_year_documents,
    muhurtham_body_html,
)
from naalmani.ics_feeds import muhurtham_description
from naalmani.pwa import CACHE_NAME
from naalmani.search_index import extract_search_records, search_index_json
from naalmani.web_build import (
    build_web,
    day_dates,
    day_html,
    feeds_cta_html,
    month_html,
    not_found_html,
    offline_html,
    root_html,
    search_html,
    site_css,
    site_header_html,
    site_js,
)
from tests.tags import publish

ROOT = Path(__file__).resolve().parents[1]
DATA_2027 = ROOT / "data" / "2027"
WEB = ROOT / "web"

I18N_ATTRS = ("data-i18n", "data-i18n-aria", "data-i18n-title", "data-i18n-placeholder")


def _parse_dicts(js: str) -> dict[str, dict[str, str]]:
    match = re.search(
        r"var I18N = \{\s*en:\s*(\{.*?\}),\s*ta:\s*(\{.*?\})\s*\};",
        js,
        flags=re.DOTALL,
    )
    assert match, "I18N dictionary block not found in site.js"
    return {
        "en": json.loads(match.group(1)),
        "ta": json.loads(match.group(2)),
    }


def _collect_keys(html: str) -> set[str]:
    keys: set[str] = set()
    for attr in I18N_ATTRS:
        keys.update(re.findall(rf'{attr}="([^"]+)"', html))
    return keys


class MobileUxPolishTests(unittest.TestCase):
    """REQ-MOBILE coverage."""


def lightbox_on_daily_and_monthly(self):
    document = json.loads((DATA_2027 / "2027-01-01.json").read_text(encoding="utf-8"))
    day = day_html(
        document,
        width=1446,
        height=748,
        monthly_width=1800,
        monthly_height=1272,
    )
    month = month_html(
        "2027-01",
        daily_width=1446,
        daily_height=748,
        monthly_width=1800,
        monthly_height=1272,
    )
    js = site_js()
    for page in (day, month):
        self.assertIn('data-sheet-image', page)
        self.assertIn('data-sheet-lightbox', page)
        self.assertIn('role="dialog"', page)
        self.assertIn('aria-modal="true"', page)
        self.assertIn("data-sheet-lightbox-close", page)
        self.assertIn("data-sheet-zoom", page)
        self.assertIn("data-zoom-level", page)
        self.assertIn("data-sheet-lightbox-scroller", page)
        self.assertIn('data-i18n="zoom.cue"', page)
    self.assertIn("openLightbox", js)
    self.assertIn("closeLightbox", js)
    self.assertIn("setLightboxZoom", js)
    self.assertIn('Escape', js)


def favicon_and_skip_link(self):
    document = json.loads((DATA_2027 / "2027-01-01.json").read_text(encoding="utf-8"))
    pages = [
        root_html(),
        search_html(),
        not_found_html(),
        offline_html(),
        day_html(
            document,
            width=1446,
            height=748,
            monthly_width=1800,
            monthly_height=1272,
        ),
        month_html(
            "2027-01",
            daily_width=1446,
            daily_height=748,
            monthly_width=1800,
            monthly_height=1272,
        ),
    ]
    for page in pages:
        self.assertIn(
            '<link rel="icon" href="/assets/icons/icon-192.png" type="image/png">',
            page,
        )
        self.assertIn('class="skip-link"', page)
        self.assertIn('href="#main-content"', page)
        self.assertIn('id="main-content"', page)
        self.assertIn('data-i18n="skip.main"', page)
    self.assertIn('aria-live="polite"', search_html())
    self.assertIn("lightboxFocusables", site_js())


def root_redirect_preserves_lang(self):
    root = root_html()
    self.assertIn('params.get("lang")', root)
    self.assertIn('lang === "en" || lang === "ta"', root)
    self.assertIn('query.push("lang=" + lang)', root)
    self.assertIn('query.push("fallback=1")', root)


def compact_header_search_css_and_feeds_order(self):
    css = site_css()
    header = site_header_html(active="daily", daily_href="/", monthly_href="/monthly/")
    self.assertIn("site-brand", header)
    self.assertIn('data-i18n="brand.name"', header)
    self.assertIn("header-top", header)
    self.assertIn("overflow-x: auto", css)
    self.assertIn("scrollbar-width: none", css)
    self.assertIn("--size-webSearchInput", css)
    self.assertIn("font-size: var(--size-webSearchInput)", css)
    self.assertIn("input[type=\"search\"]", css)
    self.assertIn("--space-webDirEntryMin", css)
    self.assertIn("min-height: var(--space-webDirEntryMin)", css)
    self.assertIn(".view-toggle", css)
    self.assertRegex(css, r"@media \(min-width: 40rem\)")
    self.assertIn("feeds-drawer", css)

    documents = load_year_documents(DATA_2027)
    feeds = feeds_cta_html(keys=("all", "holidays", "festivals"))
    holidays = holidays_body_html(
        extract_holiday_entries(documents), feeds_cta=feeds
    )
    muhurtham = muhurtham_body_html(
        extract_muhurtham_entries(documents),
        feeds_cta=feeds_cta_html(keys=("all", "muhurtham")),
    )
    for body in (holidays, muhurtham):
        search_at = body.index("data-dir-search")
        feeds_at = body.index("feeds-drawer")
        self.assertLess(search_at, feeds_at)
        self.assertIn('<details class="feeds-drawer"', body)
        self.assertIn('data-i18n="feeds.drawer"', body)
    self.assertIn("Search holidays or festivals…", holidays)
    self.assertIn("Search month or date…", muhurtham)
    search_page = search_html()
    self.assertIn("Search festivals, dates, muhurtham…", search_page)
    self.assertIn("data-search-count", search_page)


def search_index_no_dash_placeholders_and_cache_bump(self):
    documents = load_year_documents(DATA_2027)
    payload = search_index_json(extract_search_records(documents))
    self.assertNotRegex(payload, r"-{3,}")
    for document in documents:
        details = muhurtham_description(document)
        self.assertNotRegex(details, r"-{3,}")
    self.assertEqual(CACHE_NAME, "naalmani-v1-015")
    self.assertIn("naalmani-v1-015", site_js() + CACHE_NAME)
    self.assertIn("search.results", site_js())
    self.assertIn("formatSearchDate", site_js())


def i18n_key_coverage_for_mobile_polish(self):
    document = json.loads((DATA_2027 / "2027-01-01.json").read_text(encoding="utf-8"))
    pages = [
        root_html(),
        search_html(),
        site_header_html(active="search", daily_href="/", monthly_href="/monthly/"),
        day_html(
            document,
            width=1446,
            height=748,
            monthly_width=1800,
            monthly_height=1272,
        ),
        month_html(
            "2027-01",
            daily_width=1446,
            daily_height=748,
            monthly_width=1800,
            monthly_height=1272,
        ),
        holidays_body_html([], feeds_cta=feeds_cta_html(keys=("all",))),
        muhurtham_body_html([], feeds_cta=feeds_cta_html(keys=("all",))),
    ]
    dicts = _parse_dicts(site_js())
    used: set[str] = set()
    for page in pages:
        used |= _collect_keys(page)
    for key in used:
        self.assertIn(key, dicts["en"], key)
        self.assertIn(key, dicts["ta"], key)
    for key in (
        "brand.name",
        "skip.main",
        "zoom.cue",
        "zoom.dialog_aria",
        "zoom.close_aria",
        "feeds.drawer",
        "search.results",
        "dir.search_placeholder_holidays",
        "dir.search_placeholder_muhurtham",
        "search.placeholder",
    ):
        self.assertIn(key, dicts["en"])
        self.assertIn(key, dicts["ta"])


def html_rebuild_preserves_binaries(self):
    day_webp = WEB / "images" / "2027-01-01.webp"
    month_webp = WEB / "monthly" / "2027-01.webp"
    pdf = WEB / "downloads" / "naalmani-2027-monthly.pdf"
    before = {
        "day": day_webp.read_bytes(),
        "month": month_webp.read_bytes(),
        "pdf": pdf.read_bytes(),
    }
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        data = root / "data" / "2027"
        data.mkdir(parents=True)
        for day in day_dates():
            src = DATA_2027 / f"{day.isoformat()}.json"
            (data / src.name).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        design = root / "SDD" / "design" / "tokens"
        design.mkdir(parents=True)
        (design / "sheet.json").write_text(
            (ROOT / "SDD" / "design" / "tokens" / "sheet.json").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        web_out = root / "web"
        web_out.mkdir()
        (web_out / "images").mkdir()
        (web_out / "monthly").mkdir()
        downloads = web_out / "downloads"
        downloads.mkdir()
        (web_out / "images" / "2027-01-01.webp").write_bytes(before["day"])
        (web_out / "monthly" / "2027-01.webp").write_bytes(before["month"])
        (downloads / "naalmani-2027-monthly.pdf").write_bytes(before["pdf"])
        build_web(root, clean=True, render_images=False)
        self.assertEqual((web_out / "images" / "2027-01-01.webp").read_bytes(), before["day"])
        self.assertEqual((web_out / "monthly" / "2027-01.webp").read_bytes(), before["month"])
        self.assertEqual(
            (downloads / "naalmani-2027-monthly.pdf").read_bytes(),
            before["pdf"],
        )
        sw = (web_out / "sw.js").read_text(encoding="utf-8")
        self.assertIn("naalmani-v1-015", sw)
        index = (web_out / "assets" / "search-index-2027.json").read_text(encoding="utf-8")
        self.assertNotRegex(index, r"-{3,}")


def favicon_skip_for_008(self):
    favicon_and_skip_link(self)


def compact_header_for_003(self):
    compact_header_search_css_and_feeds_order(self)


def compact_header_for_004(self):
    compact_header_search_css_and_feeds_order(self)


def compact_header_for_006(self):
    compact_header_search_css_and_feeds_order(self)


publish(MobileUxPolishTests, "REQ-MOBILE-001", lightbox_on_daily_and_monthly)
publish(MobileUxPolishTests, "REQ-MOBILE-002", compact_header_search_css_and_feeds_order)
publish(MobileUxPolishTests, "REQ-MOBILE-003", compact_header_for_003)
publish(MobileUxPolishTests, "REQ-MOBILE-004", compact_header_for_004)
publish(MobileUxPolishTests, "REQ-MOBILE-005", root_redirect_preserves_lang)
publish(MobileUxPolishTests, "REQ-MOBILE-006", compact_header_for_006)
publish(MobileUxPolishTests, "REQ-MOBILE-007", favicon_and_skip_link)
publish(MobileUxPolishTests, "REQ-MOBILE-008", favicon_skip_for_008)
publish(MobileUxPolishTests, "REQ-MOBILE-009", search_index_no_dash_placeholders_and_cache_bump)
publish(MobileUxPolishTests, "REQ-MOBILE-009", i18n_key_coverage_for_mobile_polish)
publish(MobileUxPolishTests, "REQ-MOBILE-009", html_rebuild_preserves_binaries)


if __name__ == "__main__":
    unittest.main()
